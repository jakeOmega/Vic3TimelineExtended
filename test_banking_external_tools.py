"""Scenario tests execute the new script values/effects with bounded engine inputs.

This is deliberately a small interpreter, not an engine emulator: unknown syntax
fails. Treasury/modifier writes can be deferred to test same-block visibility;
variable writes are immediate, as required by the monetary system's accounting.
"""
import math
import operator
import re
import unittest
from pathlib import Path

import test_banking_tool_roster as roster
from mod_state import split_loc_line
from paradox_file_parser import ParadoxFileParser

ROOT = Path(__file__).resolve().parent
TOOLS = ('restrict_inflows', 'sterilize_inflows', 'foreign_borrowing_limits',
         'fx_surrender', 'emergency_import_financing')


OPERATORS = {'=', '?=', '<', '>', '<=', '>=', '!='}


def parse_body(source):
    tokens = ParadoxFileParser().tokenize(source)
    pos = 0

    def body():
        nonlocal pos
        result = []
        while pos < len(tokens):
            key = tokens[pos]
            pos += 1
            if key == '}':
                return result
            if pos >= len(tokens) or tokens[pos] not in OPERATORS:
                # A bare list item, as in an outcome's `flags = { hidden invalid_outcome }`.
                result.append((key, None, None))
                continue
            op, value = tokens[pos], tokens[pos + 1]
            pos += 2
            result.append((key, op, body() if value == '{' else value.strip('"')))
        return result
    return body()


def definitions(path):
    return {key: value for key, _, value in parse_body((ROOT / path).read_text(encoding='utf-8-sig'))}


def substitute(node, params):
    """Fill a scripted effect's or trigger's $ARG$ slots, as the engine does per call."""
    if isinstance(node, list):
        return [(substitute(k, params), op, substitute(v, params)) for k, op, v in node]
    if isinstance(node, str):
        for name, value in params.items():
            node = node.replace(f'${name}$', value)
    return node


def call_body(definition, args):
    """The body a call runs: the definition, its $ARG$ slots filled when the call passes arguments."""
    if isinstance(args, list):
        return substitute(definition, {name: value for name, _, value in args})
    return definition


OVERDRAFT_WAIT = 'banking_overdraft_wait_a_pulse'


class Script:
    def __init__(self, *, cash=10000, deferred=False, **inputs):
        self.values = definitions('common/script_values/banking_external_values.txt')
        for file in ('te_monetary_script_values', 'te_monetary_fx_script_values'):
            self.values.update(definitions(f'common/script_values/{file}.txt'))
        self.triggers = definitions('common/scripted_triggers/banking_policy_triggers.txt')
        self.effects = definitions('common/scripted_effects/banking_external_effects.txt')
        self.effects.update(definitions('common/scripted_effects/banking_policy_effects.txt'))
        # The one effect of the banking cycle's file these call: the mark a lift leaves for the
        # overdraft chain (test_banking_overdraft_shed.py holds what the chain does with it).
        self.effects[OVERDRAFT_WAIT] = definitions('common/scripted_effects/banking_cycle_effects.txt')[OVERDRAFT_WAIT]
        # The guarded removal the tools' switch-on helper calls (banking_tool_before_switch_on, #1811),
        # and a law's lift of one tool.
        extra = definitions('common/scripted_effects/extra_effects.txt')
        for name in ('remove_modifier_if_exists_effect', 'banking_strip_tool'):
            self.effects[name] = extra[name]
        self.vars = {}
        self.tools = set()
        self.inputs = dict(gdp=1e6, gold_reserves=cash, export_reliance=.2,
                           te_mon_full_system=True, banking_is_market_economy=True,
                           journal=True, cycle=True, bank=True, dial=True, gold=True, crisis=True,
                           floats=False, pinned=False, anchored=False,
                           at_war=False, controls_locked=False, points=10)
        self.inputs.update(inputs)
        self.deferred = deferred
        self.cash_delta = 0
        self.pending_removals = set()
        self.shown = []
        # The adds a show_as_tooltip previews (name, multiplier); never run.
        self.previews = []

    def number(self, value):
        if isinstance(value, list):
            return self.value(value)
        if value.startswith('var:'):
            return self.vars[value[4:]]  # Fail on unguarded missing-variable reads.
        if value in self.inputs:
            return self.inputs[value]
        if value in self.values:
            return self.value(self.values[value])
        return float(value)

    def value(self, body, initial=0):
        n = initial
        matched = False
        for key, _, val in body:
            if key in ('if', 'else_if', 'else'):
                condition = key == 'else' or self.check(self.field(val, 'limit'))
                if (key == 'if' or not matched) and condition:
                    n = self.value([item for item in val if item[0] != 'limit'], n)
                    matched = True
                elif key == 'if':
                    matched = False
            elif key == 'desc':
                continue
            elif key == 'owner':
                # A JE-scope multiplier reads its owner, which is this country.
                n = self.value(val, n)
            else:
                x = self.number(val)
                operations = {'value': lambda: x, 'add': lambda: n+x,
                              'subtract': lambda: n-x, 'multiply': lambda: n*x,
                              'divide': lambda: n/x, 'min': lambda: max(n, x),
                              'max': lambda: min(n, x)}
                n = operations[key]()
        return n

    @staticmethod
    def field(body, name):
        return next(val for key, _, val in body if key == name)

    def check(self, body, mode='AND'):
        answers = []
        for key, op, val in body:
            if key == 'text':
                continue
            if key in ('OR', 'AND', 'NOT'):
                answer = self.check(val, key)
            elif key in ('custom_tooltip', 'hidden_trigger', 'market', 'je:je_banking_cycle'):
                answer = self.check(val)
            elif key == 'trigger_if':
                # The rest is tested only where the limit holds.
                answer = (not self.check(self.field(val, 'limit'))
                          or self.check([x for x in val if x[0] != 'limit']))
            elif key == 'has_variable':
                answer = val in self.vars
            elif key == 'has_modifier':
                # Read in the journal entry's scope: its tools.
                answer = val.removeprefix('banking_') in self.tools
            elif key == 'exists':
                answer = val == 'market'
            elif key == 'has_journal_entry':
                answer = self.inputs['journal']
            elif key == 'te_banking_cycle_running':
                # Every country holds the entry, dormant until its cycle starts
                # (the banking always-on spec, 2026-10-17): `cycle` is the latch.
                answer = (self.inputs['journal'] and self.inputs['cycle']) == (val == 'yes')
            elif key == 'has_law_or_variant':
                assert val == 'law_type:law_national_bank', val
                answer = self.inputs['bank']
            elif key == 'market_exports_reliance':
                _, comp, rhs = val[0]
                answer = self.compare(self.inputs['export_reliance'], comp, self.number(rhs))
            elif key.startswith('banking_tool_') and key.endswith('_active'):
                answer = (key[len('banking_tool_'):-len('_active')] in self.tools) == (val == 'yes')
            elif key in ('te_mon_has_gold_flows', 'te_mon_has_dial', 'te_mon_in_financial_crisis',
                         'te_mon_fx_floats', 'te_mon_fx_pinned_at_par', 'te_mon_is_anchored',
                         'is_at_war', 'modifier:country_banking_lock_capital_controls_bool'):
                # A test that stubs the trigger under its own name wins.
                name = key if key in self.inputs else dict(
                    te_mon_has_gold_flows='gold', te_mon_has_dial='dial',
                    te_mon_in_financial_crisis='crisis', te_mon_fx_floats='floats',
                    te_mon_fx_pinned_at_par='pinned', te_mon_is_anchored='anchored',
                    is_at_war='at_war',
                    **{'modifier:country_banking_lock_capital_controls_bool': 'controls_locked'})[key]
                answer = self.inputs[name] == (val == 'yes')
            elif key in ('banking_points_free', 'modifier:country_banking_intervention_max_add'):
                # The gates' count (test_banking_points_live.py runs it) and the engine's sum.
                answer = self.compare(self.inputs['points'], op, self.number(val))
            elif key in self.triggers and isinstance(val, list):
                answer = self.check(call_body(self.triggers[key], val))
            elif key in self.triggers:
                answer = self.check(self.triggers[key]) == (val == 'yes')
            elif key in self.inputs and isinstance(self.inputs[key], bool):
                answer = self.inputs[key] == (val == 'yes')
            else:
                answer = self.compare(self.number(key), op, self.number(val))
            answers.append(answer)
            # Guarded var reads and scoped conditions short circuit.
            if mode == 'AND' and not answer:
                return False
            if mode == 'OR' and answer:
                return True
        return not any(answers) if mode == 'NOT' else (any(answers) if mode == 'OR' else all(answers))

    @staticmethod
    def compare(a, op, b):
        return {'=': operator.eq, '>': operator.gt, '<': operator.lt,
                '>=': operator.ge, '<=': operator.le}[op](a, b)

    def effect(self, name):
        self.run(self.effects[name])

    def call(self, text):
        """Run one call as script writes it (`x = yes`, `x = { ARG = value }`), as effect() runs a name."""
        self.run(parse_body(text))

    def run(self, body):
        self.execute(body)
        self.inputs['gold_reserves'] += self.cash_delta
        self.cash_delta = 0
        self.tools.difference_update(self.pending_removals)
        self.pending_removals.clear()

    def execute(self, body):
        matched = False
        for key, _, val in body:
            if key in ('if', 'else_if', 'else'):
                condition = key == 'else' or self.check(self.field(val, 'limit'))
                if (key == 'if' or not matched) and condition:
                    self.execute([x for x in val if x[0] != 'limit'])
                    matched = True
                elif key == 'if':
                    matched = False
            elif key == 'set_variable' and isinstance(val, str):
                self.vars[val] = True       # the bare form: a flag
            elif key == 'set_variable' and not any(k == 'value' for k, _, _ in val):
                self.vars[self.field(val, 'name')] = True   # a timed flag: { name = x days = N }
            elif key == 'set_variable':
                self.vars[self.field(val, 'name')] = self.number(self.field(val, 'value'))
            elif key == 'change_variable':
                name = self.field(val, 'name')
                self.vars[name] = self.value([x for x in val if x[0] != 'name'], self.vars[name])
            elif key == 'clamp_variable':
                name = self.field(val, 'name')
                self.vars[name] = max(self.number(self.field(val, 'min')),
                                      min(self.number(self.field(val, 'max')), self.vars[name]))
            elif key == 'remove_variable':
                self.vars.pop(val, None)
            elif key == 'add_treasury':
                delta = self.number(val)
                if self.deferred:
                    self.cash_delta += delta
                else:
                    self.inputs['gold_reserves'] += delta
            elif key in ('je:je_banking_cycle', 'hidden_effect'):
                self.execute(val)
            elif key == 'remove_modifier':
                tool = val.removeprefix('banking_')
                if self.deferred:
                    self.pending_removals.add(tool)
                else:
                    self.tools.discard(tool)
            elif key == 'add_modifier':
                self.tools.add(self.field(val, 'name').removeprefix('banking_'))
            elif key == 'show_as_tooltip':
                # A preview: the tooltip draws it, the effect never runs it.
                for item, _, body in val:
                    assert item == 'add_modifier', item
                    self.previews.append((self.field(body, 'name'), self.field(body, 'multiplier')))
            elif key in ('te_history_record_banking_marker', 'te_demog_wc_shock'):
                # other systems' calls (the history chart, Wealth Concentration's crash shock):
                # no banking state
                continue
            elif key in ('add_radicals', 'add_loyalists'):
                # the toggle friction (test_banking_toggle_costs.py holds its size): pops only
                continue
            elif key == 'custom_tooltip':
                # Records the line the tooltip would draw; a block still runs.
                if isinstance(val, list):
                    self.shown.append(self.field(val, 'text'))
                    self.execute([x for x in val if x[0] != 'text'])
                else:
                    self.shown.append(val)
            elif key in self.effects:
                self.execute(call_body(self.effects[key], val))
            else:
                raise AssertionError(f'Unsupported effect {key}')


def declared(script, modifier):
    """The value je_banking_cycle declares `modifier` at (scaling_modifiers_while_active), run by the Script."""
    entry = definitions('common/journal_entries/je_banking.txt')['je_banking_cycle']
    blocks = [body for key, _, body in entry
              if key == 'scaling_modifiers_while_active' and Script.field(body, 'modifier') == modifier]
    assert len(blocks) == 1, (modifier, len(blocks))
    return script.value(Script.field(blocks[0], 'value'))


class ExternalPolicyScenarios(unittest.TestCase):
    def test_no_monetary_tools_in_simplified_mode(self):
        s = Script(te_mon_full_system=False)
        for tool in TOOLS:
            self.assertFalse(s.check(s.triggers['banking_possible_cb_'+tool]))

    def test_no_external_tool_before_the_cycle_starts(self):
        s = Script(cycle=False)
        for tool in TOOLS:
            self.assertFalse(s.check(s.triggers['banking_possible_cb_'+tool]))

    def test_regime_and_law_gates(self):
        s = Script(gold=False, dial=False)
        for tool in ('sterilize_inflows', 'fx_surrender', 'restrict_inflows'):
            self.assertFalse(s.check(s.triggers['banking_possible_cb_'+tool]))
        # 2026-11-14: the three flow tools need a rate of the country's own that
        # moves money: gold flows, or a floating currency with a dial. Commodity
        # money (a dial, neither) gets none of them.
        for gold, floats, dial, expected in ((True, False, True, True), (False, True, True, True),
                                             (False, False, True, False), (False, True, False, False)):
            s = Script(gold=gold, floats=floats, dial=dial)
            for tool in ('sterilize_inflows', 'fx_surrender', 'restrict_inflows'):
                with self.subTest(gold=gold, floats=floats, dial=dial, tool=tool):
                    self.assertEqual(s.check(s.triggers['banking_external_eligible_'+tool]), expected)
        s = Script(controls_locked=True)
        for tool in ('restrict_inflows', 'fx_surrender'):
            self.assertFalse(s.check(s.triggers['banking_external_eligible_'+tool]))
        s.inputs['at_war'] = True
        self.assertTrue(s.check(s.triggers['banking_external_eligible_restrict_inflows']))

    def test_funded_sterilization_only_offsets_positive_pressure(self):
        s = Script()
        s.effect('banking_effect_cb_sterilize_inflows')
        s.vars.update(te_gold_flow_pct=4, te_gold_flow=100)
        self.assertAlmostEqual(s.number('te_mon_pressure_gold_flow'), .5)
        s.vars.update(te_gold_flow_pct=-4, te_gold_flow=-100)
        self.assertAlmostEqual(s.number('te_mon_pressure_gold_flow'), -2)
        s.inputs['gold_reserves'] = 0
        s.effect('banking_external_monthly_update')
        self.assertNotIn('sterilize_inflows', s.tools)
        s.vars.update(te_gold_flow_pct=4, te_gold_flow=100)
        self.assertAlmostEqual(s.number('te_mon_pressure_gold_flow'), 2)

    def test_protection_matures_and_repeal_does_not_instantly_restore_risk(self):
        s = Script()
        s.tools.add('foreign_borrowing_limits')
        s.vars['te_fx_index'] = 80
        baseline = s.number('te_mon_premium_fx')
        for _ in range(24):
            s.effect('banking_external_monthly_update')
        self.assertAlmostEqual(s.number('te_mon_premium_fx'), baseline/2, places=4)
        s.effect('banking_effect_cb_disable_foreign_borrowing_limits')
        self.assertAlmostEqual(s.number('te_mon_premium_fx'), baseline/2, places=4)
        for _ in range(24):
            s.effect('banking_external_monthly_update')
        self.assertAlmostEqual(s.number('te_mon_premium_fx'), baseline)

    def test_purchase_conserves_cash_and_never_creates_hot_money(self):
        for cash, room, exports in ((100, 10000, .4), (10000, 100, .4), (10000, 10000, 0)):
            s = Script(cash=cash, export_reliance=exports)
            s.tools.add('fx_surrender')
            s.vars.update(te_bank_gold=200000-room, te_gold_hot_money=3000)
            initial = s.inputs['gold_reserves']+s.vars['te_bank_gold']
            s.effect('banking_external_purchase_reserves')
            self.assertEqual(initial, s.inputs['gold_reserves']+s.vars['te_bank_gold'])
            self.assertGreaterEqual(s.inputs['gold_reserves'], 0)
            self.assertLessEqual(s.vars['te_bank_gold'], 200000)
            self.assertEqual(s.vars['te_gold_hot_money'], 3000)
            if exports == 0:
                self.assertEqual(s.inputs['gold_reserves'], cash)

    def test_combined_monthly_bills_never_overdraw_even_with_deferred_treasury(self):
        for deferred in (False, True):
            for cash in (0, 99, 100, 550, 600, 1000):
                s = Script(cash=cash, deferred=deferred)
                s.tools.update(('sterilize_inflows', 'emergency_import_financing'))
                s.effect('banking_external_monthly_update')
                self.assertGreaterEqual(s.inputs['gold_reserves'], 0)
                if cash < 600:
                    self.assertNotIn('emergency_import_financing', s.tools)

    def test_the_two_bills_are_weekly_charges_at_a_quarter_of_the_month(self):
        """The owner, 2026-10-27 (BNK-14): Sterilization and
        Emergency Import Financing pay a weekly government expense of a
        month's cost / 4, not a monthly add_treasury, so the budget shows them;
        FX Surrender's purchase stays monthly, one sum moved treasury to vault.
        Since 1.15 (#1404) the entry declares each charge from a cache the
        Enable effect and the monthly update write, while the tool is on."""
        s = Script(cash=1e6)
        sterile = 'banking_external_sterilization_charge'
        imports = 'banking_external_import_charge'
        s.effect('banking_effect_cb_sterilize_inflows')
        s.effect('banking_effect_cb_emergency_import_financing')
        self.assertEqual(s.inputs['gold_reserves'], 1e6)            # nothing debited at once
        self.assertAlmostEqual(declared(s, sterile), s.number('banking_external_sterilization_cost') / 4)
        self.assertAlmostEqual(declared(s, imports), s.number('banking_external_import_cost') / 4)
        # Each Enable previews the charge the entry will declare, at the cached value.
        self.assertIn((sterile, 'banking_external_sterilization_weekly_charge'), s.previews)
        self.assertIn((imports, 'banking_external_import_weekly_charge'), s.previews)
        self.assertEqual(s.tools, {'sterilize_inflows', 'emergency_import_financing'})
        first = s.number('banking_external_import_cost')
        s.effect('banking_external_monthly_update')
        self.assertEqual(s.inputs['gold_reserves'], 1e6)            # and nothing each month
        self.assertAlmostEqual(declared(s, imports), first / 4)     # this month's rate, then the rise
        for _ in range(12):
            s.effect('banking_external_monthly_update')
        self.assertAlmostEqual(declared(s, imports), s.number('banking_external_import_cost') / 4)
        self.assertGreater(declared(s, imports), first / 4)
        s.effect('banking_effect_cb_disable_sterilize_inflows')
        s.effect('banking_effect_cb_disable_emergency_import_financing')
        self.assertEqual((declared(s, sterile), declared(s, imports)), (0, 0))
        self.assertEqual((s.vars[sterile + '_cached'], s.vars[imports + '_cached']), (0, 0))
        effects = (ROOT/'common/scripted_effects/banking_external_effects.txt').read_text(encoding='utf-8-sig')
        policy = (ROOT/'common/scripted_effects/banking_policy_effects.txt').read_text(encoding='utf-8-sig')
        self.assertNotIn('banking_external_sterilization_payment', effects + policy)
        self.assertNotIn('banking_external_import_payment', effects + policy)
        self.assertIn('add_treasury = banking_external_surrender_payment', effects)
        # one write of each charge, and a change of economic system ends both
        self.assertEqual(effects.count('value = banking_external_sterilization_weekly_charge }'), 1)
        self.assertEqual(effects.count('value = banking_external_import_weekly_charge }'), 1)
        strip = (ROOT/'common/scripted_effects/extra_effects.txt').read_text(encoding='utf-8-sig')
        self.assertIn('banking_external_end_charges = yes',
                      strip.split('remove_banking_market_modifiers_effect = {', 1)[1].split('\n}', 1)[0])

    def test_every_off_path_ends_the_declared_charge(self):
        """A charge is declared only while its tool is on and its cache holds a bill:
        the tool's Disable, a change of economic system (banking_external_end_charges),
        an unfunded month and a revolution (the winner inherits the cache, never the
        tool) each leave it at 0."""
        names = ('banking_external_sterilization_charge', 'banking_external_import_charge')

        def running():
            s = Script(cash=1e6)
            s.effect('banking_effect_cb_sterilize_inflows')
            s.effect('banking_effect_cb_emergency_import_financing')
            self.assertTrue(all(declared(s, n) > 0 for n in names))
            return s

        s = running()
        s.effect('banking_external_end_charges')
        self.assertEqual([declared(s, n) for n in names], [0, 0])
        s = running()
        s.inputs['gold_reserves'] = 0                                # the month cannot be funded
        s.effect('banking_external_monthly_update')
        self.assertEqual(s.tools, set())
        self.assertEqual([declared(s, n) for n in names], [0, 0])
        s = running()
        s.tools.clear()                                              # a revolution's winner: no modifiers
        self.assertEqual([declared(s, n) for n in names], [0, 0])
        self.assertTrue(all(s.vars[n + '_cached'] > 0 for n in names))
        s.effect('banking_external_monthly_update')                  # and the next month clears the cache
        self.assertEqual([s.vars[n + '_cached'] for n in names], [0, 0])
        # A country that never ran either tool gets no cache from the monthly update.
        s = Script(cash=1e6)
        s.effect('banking_external_monthly_update')
        self.assertFalse({n + '_cached' for n in names} & set(s.vars))
        self.assertEqual([declared(s, n) for n in names], [0, 0])

    def test_import_cost_escalates_caps_and_cannot_be_reset_by_toggling(self):
        s = Script(cash=1e6)
        s.tools.add('emergency_import_financing')
        for _ in range(30):
            s.effect('banking_external_monthly_update')
        self.assertEqual(s.number('banking_external_import_cost'), 1000)
        s.effect('banking_effect_cb_disable_emergency_import_financing')
        s.effect('banking_effect_cb_emergency_import_financing')
        self.assertEqual(s.number('banking_external_import_cost'), 1000)
        s.inputs['crisis'] = False
        s.effect('banking_external_monthly_update')
        self.assertNotIn('emergency_import_financing', s.tools)
        for _ in range(12):
            s.effect('banking_external_monthly_update')
        self.assertEqual(s.number('banking_external_import_cost'), 500)

    def test_regime_loss_cleans_up_gold_tools(self):
        s = Script(gold=False)
        s.tools.update(('sterilize_inflows', 'fx_surrender'))
        s.effect('banking_external_monthly_update')
        self.assertFalse(s.tools)
        # Each lift gave points back: the overdraft chain is told to sit this month out.
        self.assertIn('banking_overdraft_wait', s.vars)

    def test_a_month_that_lifts_nothing_leaves_no_mark_for_the_overdraft_chain(self):
        s = Script()
        s.tools.update(('sterilize_inflows', 'fx_surrender'))
        s.effect('banking_external_monthly_update')
        self.assertEqual(s.tools, {'sterilize_inflows', 'fx_surrender'})
        self.assertNotIn('banking_overdraft_wait', s.vars)

    # --- the floating versions (2026-11-14) ---------------------------------
    @staticmethod
    def floating(**inputs):
        s = Script(**{'gold': False, 'floats': True, 'te_mon_fx_inflation_read': 2.0,
                      'te_mon_capital_controls_in_force': False, **inputs})
        s.vars.update(te_policy_rate=8.0, te_mon_world_rate_now=3.0, te_fx_shadow=90.0, te_fx_index=90.0)
        return s

    def test_floating_sterilization_halves_the_index_step_while_funded(self):
        s = self.floating()
        plain = s.number('te_mon_fx_shadow_step')
        self.assertGreater(plain, 0)
        s.effect('banking_effect_cb_sterilize_inflows')
        self.assertIn('banking_nonmod_sterilize_float_tt', s.shown)
        self.assertNotIn('banking_nonmod_sterilize_inflows_tt', s.shown)
        self.assertAlmostEqual(s.number('te_mon_fx_shadow_step'), plain * s.number('banking_external_fx_sterilized_speed'))
        s.vars['te_fx_shadow'] = 110.0  # a fall is slowed as much as a rise
        falling = s.number('te_mon_fx_shadow_step')
        s.vars['banking_external_sterilization_funded'] = 0
        self.assertLess(falling, 0)
        self.assertAlmostEqual(s.number('te_mon_fx_shadow_step'), falling * 2)
        # It costs what it costs on gold, and stops when the treasury cannot pay.
        s.vars['banking_external_sterilization_funded'] = 1
        s.inputs['gold_reserves'] = 0
        s.effect('banking_external_monthly_update')
        self.assertNotIn('sterilize_inflows', s.tools)
        self.assertEqual(s.number('banking_external_fx_adjust_factor'), 1)

    def test_gold_sterilization_leaves_the_index_alone(self):
        s = Script(te_mon_fx_inflation_read=2.0)
        s.effect('banking_effect_cb_sterilize_inflows')
        self.assertIn('banking_nonmod_sterilize_inflows_tt', s.shown)
        self.assertEqual(s.number('banking_external_fx_adjust_factor'), 1)

    def test_floating_surrender_lifts_the_target_by_export_share_and_buys_nothing(self):
        points = Script().number('banking_external_surrender_fx_points')
        for reliance, share in ((0.5, 1), (0.2, .5), (0.05, .25), (0, 0)):
            with self.subTest(reliance=reliance):
                s = self.floating(export_reliance=reliance)
                s.vars['te_bank_gold'] = 0
                before = s.number('te_mon_fx_target_value')
                s.effect('banking_effect_cb_fx_surrender')
                self.assertIn('banking_nonmod_fx_surrender_float_tt', s.shown)
                self.assertAlmostEqual(s.number('te_mon_fx_target_value') - before, points * share)
                cash = s.inputs['gold_reserves']
                s.effect('banking_external_purchase_reserves')
                self.assertEqual(s.inputs['gold_reserves'], cash)
                self.assertEqual(s.vars['te_bank_gold'], 0)
                self.assertEqual(s.number('banking_external_surrender_purchase_display'), 0)
        s = Script(te_mon_fx_inflation_read=2.0)  # gold: the vault, not the target
        s.tools.add('fx_surrender')
        self.assertEqual(s.number('banking_external_surrender_fx_term'), 0)

    def test_floating_surrender_needs_exports_but_no_cash_or_vault(self):
        self.assertTrue(Script(gold=False, floats=True, cash=0).check(
            Script().triggers['banking_possible_cb_fx_surrender']))
        s = Script(gold=False, floats=True, export_reliance=0)
        self.assertFalse(s.check(s.triggers['banking_possible_cb_fx_surrender']))
        s = Script(cash=0)  # on gold the treasury pays
        self.assertFalse(s.check(s.triggers['banking_possible_cb_fx_surrender']))

    def test_borrowing_limits_are_hidden_and_lifted_on_metal_at_par(self):
        s = Script(pinned=True)
        self.assertFalse(s.check(s.triggers['banking_possible_cb_foreign_borrowing_limits']))
        s.tools.add('foreign_borrowing_limits')
        s.vars['banking_external_fx_protection'] = .3
        s.effect('banking_external_monthly_update')
        self.assertNotIn('foreign_borrowing_limits', s.tools)
        # The protection unwinds as after any repeal; it is not reset.
        self.assertAlmostEqual(s.vars['banking_external_fx_protection'],
                               .3 - s.number('banking_external_fx_protection_step'))
        self.assertTrue(Script().check(Script().triggers['banking_possible_cb_foreign_borrowing_limits']))
        sgui = (ROOT/'common/scripted_guis/banking_dashboard_scripted_gui.txt').read_text(encoding='utf-8-sig')
        row = sgui.split('banking_dash_enable_cb_foreign_borrowing_limits = {', 1)[1].split('\n}', 1)[0]
        buttons = (ROOT/'common/scripted_buttons/timeline_extended_scripted_buttons.txt').read_text(encoding='utf-8-sig')
        ai = buttons.split('\ncb_foreign_borrowing_limits = {', 1)[1].split('\n}', 1)[0]
        for block in (row, ai):
            shown = re.search(r'(?:is_shown|visible) = \{([^}]*)\}', block).group(1)
            self.assertIn('te_mon_fx_pinned_at_par = no', shown)

    def test_the_floating_ai_reasons(self):
        s = Script(gold=False, floats=True, te_mon_fx_index_display=90)
        self.assertTrue(s.check(s.triggers['banking_ai_core_cb_fx_surrender']))
        s.inputs['te_mon_fx_index_display'] = 98
        self.assertFalse(s.check(s.triggers['banking_ai_core_cb_fx_surrender']))
        for distance, expected in ((9, True), (8, True), (5, False)):
            s = Script(gold=False, floats=True, banking_external_fx_target_distance=distance)
            self.assertEqual(s.check(s.triggers['banking_ai_core_cb_sterilize_inflows']), expected)
        for index in (80.0, 120.0):
            s = self.floating()
            s.vars['te_fx_index'] = index
            self.assertAlmostEqual(s.number('banking_external_fx_target_distance'),
                                   abs(s.number('te_mon_fx_target_value') - index))

    def test_flow_restriction_halves_inflows_but_does_not_trap_exiting_gold(self):
        from scripts.analysis.banking_cycle_sim import Config, State, monetary_update_gold
        cfg = Config(currency='gold', points=6)
        for gap in (2, -2, 0):
            plain = State(policy_rate=3+gap, bank_gold=1e6, bank_gold_seeded=True,
                          gold_hot_money=100000)
            restricted = State(policy_rate=3+gap, bank_gold=1e6, bank_gold_seeded=True,
                               gold_hot_money=100000, tools={'restrict_inflows'})
            monetary_update_gold(cfg, plain, 3)
            monetary_update_gold(cfg, restricted, 3)
            expected = plain.gold_flow/2 if gap > 0 else plain.gold_flow
            self.assertAlmostEqual(restricted.gold_flow, expected)
            self.assertAlmostEqual(restricted.gold_hot_money,
                                   100000+restricted.gold_flow)

    def test_the_simulator_offers_restrict_inflows_where_the_script_does(self):
        from scripts.analysis.banking_cycle_sim import Config, State, tool_possible
        for currency, expected in (('gold', True), ('fiat', True), ('commodity', False)):
            with self.subTest(currency=currency):
                cfg = Config(currency=currency, points=6)
                self.assertEqual(tool_possible(cfg, State(), 'restrict_inflows'), expected)

    def test_new_flow_tools_are_unavailable_in_simplified_simulations(self):
        from scripts.analysis.banking_cycle_sim import Config, State, tool_possible
        cfg = Config(currency='gold', points=6, simplified=True)
        for tool in ('restrict_inflows', 'sterilize_inflows'):
            self.assertFalse(tool_possible(cfg, State(), tool))

    def test_existing_stocks_survive_monthly_initialization(self):
        s = Script()
        s.vars.update(banking_external_fx_protection=.4, banking_external_import_months=10)
        s.tools.add('foreign_borrowing_limits')
        s.effect('banking_external_monthly_update')
        self.assertGreater(s.vars['banking_external_fx_protection'], .4)
        self.assertEqual(s.vars['banking_external_import_months'], 9)

    def test_export_credit_and_all_new_rows_are_in_external_category(self):
        gui = (ROOT/'gui/journal_entry_widgets/banking_dashboard_widget.gui').read_text(encoding='utf-8-sig')
        external = gui.split('### External & Currency', 1)[1].split('### Crisis Response', 1)[0]
        for tool in (*TOOLS, 'export_credit_facility'):
            self.assertIn("banking_dash_enable_cb_"+tool, external)
        self.assertNotIn('banking_dash_enable_cb_export_credit_facility',
                         gui.split('### Directed Credit', 1)[1].split('### External & Currency', 1)[0])


class Copies(dict):
    """The entry's tools as copies of each modifier (a same-name add_modifier stacks), behind the set the Script uses."""

    def add(self, tool):
        self[tool] = self.get(tool, 0) + 1

    def discard(self, tool):
        self.pop(tool, None)

    def difference_update(self, tools):
        for tool in tools:
            self.discard(tool)

    def update(self, tools):
        for tool in tools:
            self.add(tool)


class OneCopyScenarios(unittest.TestCase):
    """#1811: three copies of Moral Suasion in a 1957 save. The Script's points are an input the tools' adds never
    change, which is the lag itself: a second press reads the budget as it stood before the first copy's cost."""

    PRESSED = ('cb_moral_suasion',) + tuple('cb_' + tool for tool in TOOLS)

    def script(self):
        s = Script(cash=1e6)
        s.tools = Copies()
        return s

    def modifier(self, tool):
        return 'banking_' + tool[len('cb_'):]

    def test_a_second_press_before_the_first_lands_is_refused(self):
        for tool in self.PRESSED:
            with self.subTest(tool=tool):
                s = self.script()
                gate = s.triggers['banking_possible_' + tool]
                self.assertTrue(s.check(gate))
                s.effect('banking_effect_' + tool)
                self.assertFalse(s.check(gate))     # the points still read 10
                self.assertEqual(s.tools, {tool[len('cb_'):]: 1})

    def test_switching_off_opens_the_gate_again_at_once(self):
        for tool in self.PRESSED:
            with self.subTest(tool=tool):
                s = self.script()
                s.effect('banking_effect_' + tool)
                s.call(roster._disable_call(tool))
                self.assertTrue(s.check(s.triggers['banking_possible_' + tool]))
                s.effect('banking_effect_' + tool)
                self.assertEqual(s.tools, {tool[len('cb_'):]: 1})

    def test_a_law_that_lifts_the_tool_opens_the_gate_again(self):
        for tool in self.PRESSED:
            with self.subTest(tool=tool):
                s = self.script()
                s.effect('banking_effect_' + tool)
                s.execute([('banking_strip_tool', '=', [('MODIFIER', '=', self.modifier(tool)),
                                                         ('MARK', '=', 'off_' + tool)])])
                self.assertEqual(s.tools, {})
                self.assertTrue(s.check(s.triggers['banking_possible_' + tool]))

    def test_a_press_past_the_gate_still_leaves_one_copy(self):
        # Where has_modifier already sees the first copy (the dashboard's is_valid never asked it), the switch-on
        # takes that copy off before it adds.
        for tool in self.PRESSED:
            with self.subTest(tool=tool):
                s = self.script()
                s.effect('banking_effect_' + tool)
                s.vars.pop('banking_pending_' + self.modifier(tool))
                s.effect('banking_effect_' + tool)
                self.assertEqual(s.tools, {tool[len('cb_'):]: 1})


def english_loc():
    loc = {}
    for path in sorted((ROOT/'localization/english').glob('*.yml')):
        for line in path.read_text(encoding='utf-8-sig').splitlines():
            parsed = split_loc_line(line)
            if parsed:
                loc[parsed[0]] = parsed[1]
    return loc


def display_modifiers():
    """{name: {field: value}} for the display-only static modifiers (GUI audit
    BNK-6), from extra_modifiers.txt's "Display-only modifiers" section."""
    text = (ROOT/'common/static_modifiers/extra_modifiers.txt').read_text(encoding='utf-8-sig')
    out = {}
    for m in re.finditer(r'(?m)^(banking_monthly_\w+|te_mon_monetisation_step|te_mon_mandate_loosen_step) = \{\n(.*?)^\}',
                         text, re.S):
        out[m.group(1)] = {k: float(v) for k, v in re.findall(r'(?m)^\t(\w+) = (-?[\d.]+)', m.group(2))}
    return out


def tooltip_keys(effects, body):
    """Every custom_tooltip key an effect body can draw, in any branch, through helpers."""
    keys = []
    for key, _, val in body:
        if key == 'custom_tooltip':
            keys.append(next(v for k, _, v in val if k == 'text') if isinstance(val, list) else val)
        elif isinstance(val, list):
            keys += tooltip_keys(effects, val)
        elif key in effects and val == 'yes':
            keys += tooltip_keys(effects, effects[key])
    return keys


# The tools whose monthly pulse does work their modifier does not carry, and the
# not-a-modifier lines each effect draws (see the header of
# common/scripted_effects/banking_policy_effects.txt).
NONMOD_LINES = {
    'banking_effect_cb_open_market_ops': ('banking_nonmod_open_market_ops_tt',),
    'banking_effect_cb_capital_controls_outflow': ('banking_nonmod_capital_controls_tt',
                                                   'banking_nonmod_capital_controls_fatigue_tt',
                                                   'banking_nonmod_war_end_lift_tt'),
    'banking_effect_cb_disable_capital_controls_outflow': ('banking_nonmod_capital_controls_off_tt',),
    'banking_effect_cb_restrict_inflows': ('banking_nonmod_restrict_inflows_tt',
                                           'banking_nonmod_war_end_lift_tt'),
    'banking_effect_cb_sterilize_inflows': ('banking_nonmod_sterilize_inflows_tt', 'banking_nonmod_sterilize_float_tt'),
    'banking_effect_cb_foreign_borrowing_limits': ('banking_nonmod_foreign_borrowing_limits_tt',),
    'banking_effect_cb_disable_foreign_borrowing_limits': ('banking_nonmod_foreign_borrowing_limits_off_tt',),
    'banking_effect_cb_fx_surrender': ('banking_nonmod_fx_surrender_tt', 'banking_nonmod_fx_surrender_float_tt',
                                       'banking_nonmod_war_end_lift_tt'),
    'banking_effect_cb_emergency_import_financing': ('banking_nonmod_emergency_import_financing_tt',),
    'banking_effect_cb_disable_emergency_import_financing': ('banking_nonmod_emergency_import_financing_off_tt',),
}
# The dashboard row tooltip splices the same lines under its modifier list.
# Capital controls' fatigue lines stay out: the row's own lore line says it,
# with the live count.
ROW_LINES = {
    'open_market_ops': ('banking_nonmod_open_market_ops_tt',),
    'capital_controls_outflow': ('banking_nonmod_capital_controls_tt',),
    'restrict_inflows': ('banking_nonmod_restrict_inflows_tt',),
    'sterilize_inflows': ('banking_nonmod_sterilize_inflows_tt', 'banking_nonmod_sterilize_float_tt'),
    'foreign_borrowing_limits': ('banking_nonmod_foreign_borrowing_limits_tt',
                                 'banking_nonmod_foreign_borrowing_limits_off_tt'),
    'fx_surrender': ('banking_nonmod_fx_surrender_tt', 'banking_nonmod_fx_surrender_float_tt'),
    'emergency_import_financing': ('banking_nonmod_emergency_import_financing_tt',
                                   'banking_nonmod_emergency_import_financing_off_tt'),
}
LABELS = ('banking_nonmod_monthly_label', 'banking_nonmod_lifted_label', 'banking_nonmod_war_end_label')


class NonModifierTooltipTest(unittest.TestCase):
    """The work a tool does outside its modifier is named, marked, and true to the script."""

    @classmethod
    def setUpClass(cls):
        cls.script = Script()
        cls.loc = english_loc()

    def text(self, key):
        return re.sub(r'\$(\w+)\$', lambda m: self.text(m.group(1)) if m.group(1) in self.loc else m.group(0),
                      self.loc[key])

    def test_each_effect_draws_its_lines(self):
        for effect, keys in NONMOD_LINES.items():
            drawn = tooltip_keys(self.script.effects, self.script.effects[effect])
            for key in keys:
                with self.subTest(effect=effect, key=key):
                    self.assertIn(key, drawn)

    def test_every_line_opens_with_a_label(self):
        for label in LABELS:
            self.assertRegex(self.loc[label], r'^#title [^#]+:#!$')
        for key in {k for keys in NONMOD_LINES.values() for k in keys}:
            with self.subTest(key=key):
                self.assertRegex(self.loc[key], r'^\$(%s)\$(?: |\\n)' % '|'.join(LABELS))

    def test_dashboard_rows_splice_the_lines_under_the_modifier(self):
        # A line that differs by currency is spliced through a custom loc
        # (banking_ext_monthly_<tool>) whose branches are the keys.
        custom = definitions('common/customizable_localization/banking_dash_custom_loc.txt')
        for tool, keys in ROW_LINES.items():
            row = self.loc['banking_dash_tt_cb_' + tool]
            for key in keys:
                with self.subTest(tool=tool, key=key):
                    splice = '$%s$' % key
                    if splice not in row:
                        splice = "[Country.GetCustom('banking_ext_monthly_%s')]" % tool
                        branches = [Script.field(b, 'localization_key') for k, _, b in custom['banking_ext_monthly_' + tool] if k == 'text']
                        self.assertIn(key, branches)
                    self.assertIn(splice, row)
                    self.assertGreater(row.index(splice), row.index('.GetDesc]'))

    def test_war_end_line_shows_exactly_when_peace_would_lift_the_tool(self):
        for tool in ('restrict_inflows', 'fx_surrender'):
            for at_war, locked in ((True, True), (True, False), (False, False)):
                with self.subTest(tool=tool, at_war=at_war, locked=locked):
                    s = Script(at_war=at_war, controls_locked=locked)
                    s.effect('banking_effect_cb_' + tool)
                    self.assertEqual('banking_nonmod_war_end_lift_tt' in s.shown, at_war and locked)
            s = Script(at_war=True, controls_locked=True)
            s.effect('banking_effect_cb_' + tool)
            s.effect('banking_external_monthly_update')
            self.assertIn(tool, s.tools)
            s.inputs['at_war'] = False
            s.effect('banking_external_monthly_update')
            self.assertNotIn(tool, s.tools)

    def test_capital_controls_cleanup_spares_exactly_the_unlocked_laws(self):
        # Capital Controls' peace-time lift names laws rather than reading the
        # lock, so the war-end line is right only while the two lists agree.
        laws = (ROOT/'common/laws/extra_laws.txt').read_text(encoding='utf-8-sig')
        unlocked = {name for name, body in re.findall(r'(?ms)^(law_\w+) = \{\n(.*?)^\}', laws)
                    if 'group = lawgroup_financial_regulation' in body
                    and 'country_banking_lock_capital_controls_bool = yes' not in body}
        cleanup = (ROOT/'common/scripted_effects/banking_cycle_effects.txt').read_text(encoding='utf-8-sig')
        block = cleanup.split('banking_cycle_cleanup_capital_controls = {', 1)[1].split('\n}', 1)[0]
        self.assertEqual(set(re.findall(r'has_law = law_type:(law_\w+)', block)), unlocked)

    def test_figures_match_the_script_values(self):
        v, t, s = self.script.number, self.text, self.script

        # The figures a display modifier prints are DisplayModifierTest's.
        per_step, steps = v('te_mon_controls_months_per_step'), v('te_mon_controls_months_max') / v('te_mon_controls_months_per_step')
        self.assertIn('every #v %d#! months, up to #v %d#!' % (per_step, steps), t('banking_nonmod_capital_controls_fatigue_tt'))
        self.assertEqual(v('te_mon_controls_decay'), 3)
        self.assertIn('#v 3#! months a month, three times', t('banking_nonmod_capital_controls_off_tt'))

        step, cap = v('banking_external_fx_protection_step'), v('banking_external_fx_protection_cap')
        months = math.ceil(cap / step - 1e-9)
        self.assertIn('about #v %d%%#!' % round(100 * step), t('banking_nonmod_foreign_borrowing_limits_off_tt'))
        self.assertIn('to #v %g%%#! after #v %d#! months' % (100 * cap, months),
                      t('banking_nonmod_foreign_borrowing_limits_tt'))

        for key in ('banking_nonmod_sterilize_inflows_tt', 'banking_nonmod_sterilize_float_tt'):
            self.assertIn('#v %.2f%%#! of annual GDP a month' % (100 * v('banking_external_sterilization_share')), t(key))

        gdp, fatigue_cap = s.inputs['gdp'], v('banking_external_import_fatigue_cap')
        costs = []
        for months_funded in (0, fatigue_cap):
            s.vars['banking_external_import_months'] = months_funded
            costs.append(100 * v('banking_external_import_cost') / gdp)
        del s.vars['banking_external_import_months']
        self.assertIn('costs #v %.2f%%#! of annual GDP, rising to #v %.2f%%#! after #v %d#! funded months'
                      % (*costs, fatigue_cap), t('banking_nonmod_emergency_import_financing_tt'))
        for key in ('banking_nonmod_sterilize_inflows_tt', 'banking_nonmod_sterilize_float_tt',
                    'banking_nonmod_emergency_import_financing_tt'):
            self.assertIn("weekly government expense, 25% of the month's", t(key))

        holiday = s.effects['banking_effect_cb_bank_holiday']
        cooldown = next(val for key, _, val in holiday
                        if key == 'custom_tooltip' and ('text', '=', 'banking_bank_holiday_cooldown_set_tt') in val)
        days = s.field(s.field(cooldown, 'set_variable'), 'days')
        self.assertIn('#v %d#! years' % (int(days) // 365), t('banking_bank_holiday_cooldown_set_tt'))


class DisplayModifierTest(unittest.TestCase):
    """GUI audit BNK-6 (2026-10-27): what a tool or a control does outside an
    applied modifier prints as modifier lines, from display-only static
    modifiers no script applies. Each field is held to the script value the
    monetary pulse uses, so the line cannot drift from the effect."""

    @classmethod
    def setUpClass(cls):
        cls.script = Script()
        cls.mods = display_modifiers()
        cls.loc = english_loc()

    def test_each_field_is_its_script_value(self):
        v, m = self.script.number, self.mods
        close = lambda a, b: self.assertTrue(math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12), (a, b))
        close(m['banking_monthly_open_market_ops']['country_te_mon_asset_purchase_pressure_add'],
              v('te_mon_qe_pressure') / 100)
        close(m['banking_monthly_capital_controls']['country_te_mon_rate_gap_pull_mult'],
              v('te_mon_controls_damp_value') - 1)
        close(m['banking_monthly_restrict_inflows']['country_te_mon_inflow_pull_mult'],
              v('banking_external_inflow_factor') - 1)
        close(m['banking_monthly_sterilize_inflows']['country_te_mon_inflow_price_pressure_mult'],
              v('banking_external_sterilized_factor') - 1)
        close(m['banking_monthly_foreign_borrowing_limits']['country_te_mon_fx_debt_protection_add'],
              v('banking_external_fx_protection_step'))
        close(m['banking_monthly_fx_surrender']['country_te_mon_reserve_purchase_gdp_add'],
              v('banking_external_surrender_share'))
        close(m['banking_monthly_sterilize_float']['country_te_mon_fx_adjust_speed_mult'],
              v('banking_external_fx_sterilized_speed') - 1)
        close(m['banking_monthly_fx_surrender_float']['country_te_mon_fx_target_support_add'],
              v('banking_external_surrender_fx_points'))
        close(m['te_mon_monetisation_step']['country_te_mon_minting_gdp_add'], v('te_mon_monetisation_gdp_share'))
        close(m['te_mon_monetisation_step']['country_te_mon_printing_pressure_add'],
              v('te_mon_monetisation_pressure') / 100)
        close(m['te_mon_monetisation_step']['country_risk_premium_add'], v('te_mon_monetisation_premium') / 100)
        close(m['te_mon_mandate_loosen_step']['country_te_mon_expected_inflation_add'],
              v('te_mon_mandate_loosen_expectation') / 100)
        applied = (ROOT/'common/static_modifiers/extra_modifiers.txt').read_text(encoding='utf-8-sig')
        loosened = re.search(r'(?m)^te_mon_mandate_loosened = \{\n(.*?)^\}', applied, re.S).group(1)
        close(m['te_mon_mandate_loosen_step']['country_risk_premium_add'],
              float(re.search(r'country_risk_premium_add = ([\d.]+)', loosened).group(1)))

    def test_nothing_applies_them_and_their_types_are_display_only(self):
        types = (ROOT/'common/modifier_type_definitions/banking_cycle_modifier_types.txt').read_text(encoding='utf-8-sig')
        users = []
        for folder in ('common', 'events'):
            for path in (ROOT/folder).rglob('*.txt'):
                text = path.read_text(encoding='utf-8-sig')
                users += [(path.name, name) for name in self.mods if re.search(r'name = %s\b' % name, text)]
        self.assertEqual(users, [])
        for fields in self.mods.values():
            for field in fields:
                if field.startswith('country_te_mon_'):
                    with self.subTest(field=field):
                        block = re.search(r'(?m)^%s = \{\n(.*?)^\}' % field, types, re.S).group(1)
                        self.assertIn('script_only = yes', block)
                        self.assertIn(field + '_desc', self.loc)

    def test_each_is_printed(self):
        printed = {
            'banking_monthly_open_market_ops': 'banking_nonmod_open_market_ops_tt',
            'banking_monthly_capital_controls': 'banking_nonmod_capital_controls_tt',
            'banking_monthly_restrict_inflows': 'banking_nonmod_restrict_inflows_tt',
            'banking_monthly_sterilize_inflows': 'banking_nonmod_sterilize_inflows_tt',
            'banking_monthly_foreign_borrowing_limits': 'banking_nonmod_foreign_borrowing_limits_tt',
            'banking_monthly_fx_surrender': 'banking_nonmod_fx_surrender_tt',
            'banking_monthly_sterilize_float': 'banking_nonmod_sterilize_float_tt',
            'banking_monthly_fx_surrender_float': 'banking_nonmod_fx_surrender_float_tt',
            'te_mon_monetisation_step': 'banking_mon_monetise_step_tt',
            'te_mon_mandate_loosen_step': 'banking_mon_mandate_cost_tt',
        }
        self.assertEqual(set(printed), set(self.mods))
        for name, key in printed.items():
            with self.subTest(modifier=name):
                self.assertIn("[GetStaticModifier('%s').GetDesc]" % name, self.loc[key])


class OnYourCurrencyTest(unittest.TestCase):
    """Each exchange tool's dashboard tooltip has an "On this currency" line
    (2026-11-14, docs/superpowers/archive/specs/2026-11-14-external-currency-tools-design.md)
    whose figures are display values: the pulse's own formula with the tool's
    factor taken out or put in. Each "with the tool" figure is held to what the
    pulse computes with the tool on, and each "without" to what it computes
    with the tool off, so the line cannot drift from the effect."""

    ROWS = {'capital_controls_outflow': 'capital_controls', 'restrict_inflows': 'restrict_inflows',
            'sterilize_inflows': 'sterilize_inflows', 'fx_surrender': 'fx_surrender',
            'foreign_borrowing_limits': 'foreign_borrowing_limits'}

    @classmethod
    def setUpClass(cls):
        cls.loc = english_loc()
        cls.custom = definitions('common/customizable_localization/banking_dash_custom_loc.txt')

    def close(self, a, b):
        self.assertTrue(math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12), (a, b))

    def script(self, **inputs):
        s = Script(**{'te_mon_fx_inflation_read': 2.0, 'te_mon_capital_controls_in_force': False, **inputs})
        s.vars.update(te_policy_rate=5.0, te_mon_world_rate_now=3.0)
        return s

    def test_each_row_prints_its_line_and_every_branch_has_text(self):
        for row, custom in self.ROWS.items():
            with self.subTest(row=row):
                tooltip = self.loc['banking_dash_tt_cb_' + row]
                call = "[Country.GetCustom('banking_ext_now_%s')]" % custom
                self.assertIn(call, tooltip)
                self.assertLess(tooltip.index(call), tooltip.index('#title Requires:#!'))
                keys = [Script.field(body, 'localization_key')
                        for key, _, body in self.custom['banking_ext_now_' + custom] if key == 'text']
                self.assertTrue(keys)
                for key in keys:
                    self.assertTrue(self.loc[key].startswith('#title On this currency:#! '), key)
                # The last branch takes everything else: it has no trigger.
                last = [body for key, _, body in self.custom['banking_ext_now_' + custom] if key == 'text'][-1]
                self.assertNotIn('trigger', [k for k, _, _ in last])

    def test_the_rate_term_pairs_are_the_target_term_with_each_tool_off_and_on(self):
        for policy in (6.5, 1.0, 12.0, -4.0):  # positive and negative carry, both clamps
            for other_tool in (False, True):
                with self.subTest(policy=policy, other_tool=other_tool):
                    s = self.script()
                    s.vars['te_policy_rate'] = policy
                    if other_tool:
                        s.tools.add('restrict_inflows')
                    free, controlled = s.number('banking_ext_disp_rate_points_free'), s.number('banking_ext_disp_rate_points_controlled')
                    self.close(free, s.number('te_mon_fx_term_rate'))
                    s.inputs['te_mon_capital_controls_in_force'] = True
                    self.close(controlled, s.number('te_mon_fx_term_rate'))

                    s = self.script(te_mon_capital_controls_in_force=other_tool)
                    s.vars['te_policy_rate'] = policy
                    unrestricted, restricted = (s.number('banking_ext_disp_rate_points_unrestricted'),
                                                s.number('banking_ext_disp_rate_points_restricted'))
                    self.close(unrestricted, s.number('te_mon_fx_term_rate'))
                    s.tools.add('restrict_inflows')
                    self.close(restricted, s.number('te_mon_fx_term_rate'))
                    # A fall is not slowed.
                    if policy - 2.0 - 3.0 <= 0:
                        self.close(restricted, unrestricted)

    def test_the_rate_term_is_zero_without_a_dial(self):
        s = self.script(dial=False)
        for name in ('free', 'controlled', 'unrestricted', 'restricted'):
            self.assertEqual(s.number('banking_ext_disp_rate_points_' + name), 0)

    def test_the_gold_gap_pair_is_the_flow_gap_with_controls_off_and_on(self):
        for policy in (4.0, 0.0, 11.0, -6.0):
            with self.subTest(policy=policy):
                s = self.script()
                s.vars['te_policy_rate'] = policy
                self.close(s.number('banking_ext_disp_gold_gap'), s.number('te_mon_gold_gap_value'))
                s.inputs['te_mon_capital_controls_in_force'] = True
                self.close(s.number('banking_ext_disp_gold_gap_controlled'), s.number('te_mon_gold_gap_value'))

    def test_the_gold_pressure_pair_is_the_flow_pressure_unsterilized_and_sterilized(self):
        for pct in (0.8, 3.0, 20.0, -2.0):
            with self.subTest(pct=pct):
                s = self.script()
                s.vars.update(te_gold_flow_pct=pct, te_gold_flow=pct * 100)
                plain = s.number('te_mon_pressure_gold_flow')
                self.close(s.number('banking_ext_disp_gold_pressure'), max(plain, 0))
                s.tools.add('sterilize_inflows')
                s.vars['banking_external_sterilization_funded'] = 1
                sterilized = s.number('te_mon_pressure_gold_flow')
                self.close(s.number('banking_ext_disp_gold_pressure_sterilized'), max(sterilized, 0))

    def test_the_premium_pair_is_the_fx_premium_unprotected_and_protected(self):
        for index, protection in ((88.0, 0.0), (80.0, 0.25), (70.0, 0.5), (104.0, 0.3)):
            with self.subTest(index=index, protection=protection):
                s = self.script()
                s.vars.update(te_fx_index=index, banking_external_fx_protection=0.0)
                self.close(s.number('banking_ext_disp_fx_premium'), s.number('te_mon_premium_fx'))
                s.vars['banking_external_fx_protection'] = protection
                self.close(s.number('banking_ext_disp_fx_premium_protected'), s.number('te_mon_premium_fx'))
        self.assertEqual(Script().number('banking_ext_disp_fx_weak_points'), 0)  # unset index reads 0

    def test_the_index_step_pair_is_the_shadow_step_unsterilized_and_sterilized(self):
        for shadow in (80.0, 120.0):
            with self.subTest(shadow=shadow):
                s = self.script(gold=False, floats=True)
                s.vars.update(te_fx_shadow=shadow, te_fx_index=shadow)
                self.close(s.number('banking_ext_disp_fx_step'), s.number('te_mon_fx_shadow_step'))
                s.tools.add('sterilize_inflows')
                s.vars['banking_external_sterilization_funded'] = 1
                self.close(s.number('banking_ext_disp_fx_step_sterilized'), s.number('te_mon_fx_shadow_step'))
                # ...and the surrender requirement's reach is its target term.
                s.tools.add('fx_surrender')
                self.close(s.number('banking_external_surrender_fx_reach'), s.number('banking_external_surrender_fx_term'))


if __name__ == '__main__':
    unittest.main()
