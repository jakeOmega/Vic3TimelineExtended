"""Private Actors, concessions: Corporate Concessions revived (spec
docs/superpowers/specs/2026-11-28-private-actors-second-pass-design.md § 6.5, "Corporate Concessions, revived", § 7
fact 3 and § 11 call 7; plan docs/superpowers/plans/2026-11-29-private-actors-concessions.md Task C6).

What is pinned here:

- the article is visible while the Private Actors rule is on, and names a company of the target country (the
  receiving side, the firm's home) that has a Private Actors record; the treaty designer's company picker lists the
  target's companies for it, as vanilla's monopoly article does, where every other company article lists the
  source's (the mod's own filter would have offered none);
- a host closed to the firm's home (te_pa_cn_host_closed) cannot ratify it, with a tooltip saying why, beside the
  duplicate check it kept;
- its country-wide modifiers are gone (the privilege is the concession's own now), and it keeps its cost, the target
  paying, its flags (hostile, enforceable, renegotiable), its usage limit, its freeze, its AI block and its war goal;
- its text says what it does now, and the pledge of rights (C5's tooltip and event) names it as one way to keep the
  pledge, its name spliced from the article's own key;
- it costs 10, a first guess under vanilla's 25 for investment rights: a license for one firm costs less than the
  right for all of a country's investors, and three firms' licenses more;
- the AI weighs it and locks nothing: the receiving side's old -1000 outside Laissez-Faire and Interventionism is a
  -20 tilt (private ownership, the legal gate, is in possible), no term is +-1000, and the receiving side scores it
  down hard where its country can already invest in the granting country (a subject, an investment rights treaty, a
  bloc: C1's bases 1-3), up where the named firm seeks or holds a concession there and down where it does neither;
  its company filter has the AI name only such a firm, and only where no stronger basis holds;
- the docs no longer call it hidden;
- the self-check cc_names_firm, run from the end of te_pa_rights_monthly (P25): found by the article's type and a
  party alone, it reads the very basis trigger (te_pa_cn_b_cc) for the firm the article names and for a company no
  article between the two can name, and skips the degenerate cases, so OK cannot be a false pass.

Run: .venv/bin/python -m pytest test_private_actors_corporate.py -q
"""

import re
import unittest

from test_private_actors_basis import ROOT, block, get, items, parse, text
from test_private_actors_rights import loc_keys

ARTICLE = "common/treaty_articles/104_corporate_concessions.txt"
RIGHTS_EFFECTS = "common/scripted_effects/te_pa_rights_effects.txt"
RIGHTS_TRIGGERS = "common/scripted_triggers/te_pa_rights_triggers.txt"
TRIGGERS = "common/scripted_triggers/te_pa_abroad_triggers.txt"
RIGHT_CLICK = "gui/right_click_menu.gui"
PLAYTEST = "docs/testing/private-actors-playtest.md"
README = "README.md"
TREATIES_DOC = "docs/systems/mod_systems/treaties.md"
REFERENCE = "docs/vanilla/treaty_articles_reference.md"


def article() -> dict:
    return parse(ARTICLE)["corporate_concessions"][1]


def flat(node) -> str:
    """A parsed block written out again on one line, for a containment test (a list of bare words as the words)."""
    if isinstance(node, list) and all(isinstance(part, str) for part in node):
        return " ".join(node)
    out = []
    for key, op, value in items(node):
        if isinstance(value, (dict, list)):
            out.append(f"{key} {op} {{ {flat(value)} }}")
        else:
            out.append(f"{key} {op} {value}")
    return " ".join(out)


def reference_section() -> str:
    source = (ROOT / REFERENCE).read_text(encoding="utf-8-sig")
    start = source.index("## Article 3:")
    return source[start:source.index("\n## ", start + 1)]


class ArticleTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.article = article()
        cls.source = text(ARTICLE)

    def test_the_article_is_visible_under_the_rule(self):
        self.assertEqual(flat(get(self.article, "visible")), "te_pa_on = yes")
        self.assertNotIn("WIP", self.source)

    def test_the_article_names_a_firm_of_the_target(self):
        self.assertEqual(flat(get(self.article, "required_inputs")), "company")
        valid = flat(get(self.article, "company_valid_trigger"))
        # root is the source in a valid trigger, scope:other_country the target (the firm's home)
        self.assertIn("exists = scope:other_country", valid)
        self.assertIn("scope:input = { owner = scope:other_country has_variable = te_pa_init }", valid)
        self.assertNotIn("root", valid)
        # the article is offered only where the target has such a firm to name, as vanilla's monopoly article
        # asks that its target owns a company
        target = flat(get(get(self.article, "possible"), "scope:other_country"))
        self.assertIn("any_company = { has_variable = te_pa_init }", target)
        # and the basis it gives reads the same direction: source the host, target the firm's home (through
        # te_pa_cn_cc_held, which also reads a subject host's top overlord: the 2026-12-13 pledges design)
        basis = block(text(TRIGGERS), "te_pa_cn_b_cc")
        self.assertIn("HOST = scope:te_pa_cn_bhost HOME = scope:te_pa_home", basis)
        own = block(text(TRIGGERS), "te_pa_cn_cc_own")
        self.assertIn("source_country = $HOST$", own)
        self.assertIn("target_country = $HOME$", own)

    def test_the_picker_offers_the_targets_firms(self):
        gui = text(RIGHT_CLICK)
        start = gui.index("\ttype article_input_company_generic = flowcontainer {")
        generic = gui[start:gui.index("\n\t}\n", start)]
        lists = re.findall(r"(article_input_company_list(?:_source_only)?) = \{\s*visible = \"\[(.*?)\]\"\s*"
                           r"parentanchor = hcenter\s*datamodel = \"\[(.*?)\]\"", generic)
        cc = "ArticleDraft.HasType('corporate_concessions')"
        war = "PdxGuiWidget.HasContext('WarGoalDraft')"
        found = {}
        for widget, visible, model in lists:
            for_cc = cc in visible and f"Not({cc})" not in visible
            in_war = war in visible and f"Not({war})" not in visible
            found[(for_cc, in_war)] = (widget, model)
        # Corporate Concessions names the target's company: in a war goal the holder's (the demander, as vanilla's
        # monopoly does), in a treaty the valid ones unfiltered (company_valid_trigger keeps the target's)
        self.assertEqual(found[(True, True)], ("article_input_company_list", "WarGoalDraft.GetHolder.GetCompanies"))
        self.assertEqual(found[(True, False)], ("article_input_company_list", "ArticleDraft.GetValidCompanies"))
        # every other company article keeps the source's
        self.assertEqual(found[(False, True)], ("article_input_company_list", "WarGoalDraft.GetTarget.GetCompanies"))
        self.assertEqual(found[(False, False)], ("article_input_company_list_source_only",
                                                 "ArticleDraft.GetValidCompanies"))
        self.assertEqual(len(lists), 4)

    def test_closed_forbids_ratifying(self):
        ratify = get(self.article, "can_ratify")
        tips = [v for k, _o, v in items(ratify) if k == "custom_tooltip"]
        texts = [get(t, "text") for t in tips]
        # the duplicate check it had
        self.assertIn("DUPLICATE_ARTICLE_SAME_INPUTS", texts)
        # and the host closed to the firm's home (a closed trade policy, no private ownership, an embargo either way)
        closed = [t for t in tips if "te_pa_cn_host_closed" in flat(t)]
        self.assertEqual(len(closed), 1)
        self.assertIn("scope:source_country = { NOT = { te_pa_cn_host_closed = { HOME = scope:target_country } } }",
                      flat(closed[0]))
        key = get(closed[0], "text")
        self.assertIn(key, loc_keys())

    def test_the_article_carries_no_modifiers(self):
        keys = [k for k, _o, _v in items(self.article)]
        for gone in ("source_modifier", "target_modifier", "mutual_modifier"):
            self.assertNotIn(gone, keys)
        kept = {k: v for k, _o, v in items(self.article) if not isinstance(v, (dict, list))}
        # a first guess (the coordinator, 2026-11-29), said so beside it: under investment rights' 25
        self.assertEqual(kept["cost"], "10")
        self.assertRegex(self.source, r"cost = 10 *# *First guess")
        self.assertEqual(kept["maintenance_paid_by"], "target_country")
        self.assertEqual(kept["usage_limit"], "once_per_side_with_same_inputs")
        self.assertEqual(kept["kind"], "directed")
        self.assertEqual(kept["max_target_involvement"], "1000")
        self.assertEqual(kept["target_involvement_applies_to"], "source_country")
        self.assertEqual(set(flat(get(self.article, "flags")).split()),
                         {"can_be_enforced", "can_be_renegotiated", "hostile"})
        self.assertEqual(flat(get(self.article, "unlocked_by_technologies")), "corporate_charters")
        for block_key in ("non_fulfillment", "ai", "wargoal"):
            self.assertIn(block_key, keys)
        self.assertIn("consequences = freeze", flat(get(self.article, "non_fulfillment")))
        ai = flat(get(self.article, "ai"))
        for line in ("article_ai_usage = { request }", "evaluation_chance", "inherent_accept_score"):
            self.assertIn(line, ai)
        # the AI's demand-weight review says why it has no weight, as the article now is
        tag = re.search(r"# REVIEWED (\d{4}-\d{2}-\d{2}) \(ai_demand_weight\): (.*)", self.source)
        self.assertIsNotNone(tag)
        self.assertGreaterEqual(tag.group(1), "2026-11-29")
        for stale in ("hidden", "WIP", "prestige", "construction efficiency"):
            self.assertNotIn(stale, tag.group(2))


class BreachTest(unittest.TestCase):
    """non_fulfillment's conditions name the breach: a condition that holds means the source is contravening
    (vanilla's treaty_articles.md, "conditions"; its law_commitment and the mod's 106_religious_mission_rights.txt
    write the bad state). Written as the good state, every market-economy host was in breach from the first month and
    the article froze."""

    def test_in_breach_when_private_ownership_has_ended_at_the_source(self):
        nf = get(article(), "non_fulfillment")
        self.assertEqual(get(nf, "consequences"), "freeze")
        monthly = get(get(nf, "conditions"), "monthly")
        source = get(get(monthly, "scope:article"), "source_country")
        self.assertEqual([(k, v) for k, _o, v in items(source)], [("te_pa_private_ownership_ended", "yes")])
        # the mod's trigger is the bad state: either law that ends private ownership
        ended = block(text("common/scripted_triggers/te_pa_core_triggers.txt"), "te_pa_private_ownership_ended")
        self.assertRegex(ended, r"te_pa_private_ownership_ended = \{\s*OR = \{\s*has_law = law_type:law_command_economy"
                                r"\s*has_law = law_type:law_cooperative_ownership\s*\}\s*\}")
        # vanilla's default 0: frozen at the first month in breach, and a negative count is invalid
        self.assertNotIn("max_consecutive_contraventions", flat(nf))


class OutlivesNoFirmTest(unittest.TestCase):
    """An article in force breaks once the company it names is gone or no longer the receiving country's (vanilla's
    requirement_to_maintain, as its treaty port reads an input that goes), read only in force; never tied to the
    rule. And a receiving AI's acceptance from stacking licenses is capped as vanilla caps its monopoly article."""

    def test_it_breaks_when_its_firm_is_gone_or_another_countrys(self):
        keys = [k for k, _o, _v in items(article())]
        self.assertEqual(keys.count("requirement_to_maintain"), 1)
        self.assertLess(keys.index("possible"), keys.index("requirement_to_maintain"))
        req = get(get(article(), "requirement_to_maintain"), "trigger")
        tip = get(req, "custom_tooltip")
        self.assertIn(get(tip, "text"), loc_keys())
        when = get(tip, "trigger_if")
        self.assertEqual(get(get(when, "limit"), "exists"), "scope:is_treaty_active")
        self.assertEqual(flat(when).split("limit = { exists = scope:is_treaty_active } ")[1],
                         "scope:article.input_company ?= { owner = scope:article.target_country }")
        self.assertEqual(flat(get(tip, "trigger_else")), "always = yes")
        self.assertNotIn("te_pa_on", flat(req), "off pauses, on resumes: the rule never breaks an article")
        # vanilla's form for an input that goes, which this follows
        port = (ROOT.parent / "vic3" / "game" / "common" / "treaty_articles" / "14_treaty_port.txt")
        if port.is_file():
            self.assertIn("exists = scope:article.input_state", port.read_text(encoding="utf-8-sig"))

    def test_stacked_licenses_buy_little_more_acceptance(self):
        ai = get(article(), "ai")
        self.assertEqual(get(ai, "combined_acceptance_cap_max"), "50")
        source = text(ARTICLE)
        receiving = source[source.index("# Target (the firm's home) wants this"):]
        # one article on the usual terms: the base, the firm wants in, Laissez-Faire; under the cap
        usual = sum(int(re.search(rf'desc = "{d}"\s*value = (-?\d+)', receiving).group(1))
                    for d in ("DIPLOMATIC_ACCEPTANCE_BASE", "AI_CC_FIRM_WANTS_IN", "AI_LAISSEZ_FAIRE_ECONOMY"))
        self.assertEqual(usual, 45)
        self.assertLess(usual, 50)


class AiTest(unittest.TestCase):
    """The AI block: a wide gate weighted for the AI (the owner's rule for diplomacy), and no asking where the article
    buys nothing."""

    @classmethod
    def setUpClass(cls):
        cls.source = text(ARTICLE)
        cls.ai = block(cls.source.replace("\tai = {", "ai = {"), "ai")
        cls.score = block(cls.ai.replace("\t\tinherent_accept_score = {", "inherent_accept_score = {"),
                          "inherent_accept_score")
        cls.receiving = cls.score[cls.score.index("\t\telse = {"):]
        cls.triggers = text(RIGHTS_TRIGGERS)
        cls.loc = loc_keys()

    def test_no_term_is_a_lock(self):
        self.assertNotRegex(self.source, r"value = -?1000\b")
        self.assertNotIn("-1000", self.source)

    def test_outside_a_capitalist_economy_is_a_tilt(self):
        m = re.search(r"if = \{\s*limit = \{\s*NOR = \{\s*has_law = law_type:law_laissez_faire\s*"
                      r"has_law = law_type:law_interventionism\s*\}\s*\}\s*add = \{\s*"
                      r"desc = \"AI_NOT_CAPITALIST_ECONOMY\"\s*value = (-?\d+)\s*\}\s*\}\s*(\S+)", self.receiving)
        self.assertIsNotNone(m)
        self.assertEqual(m.group(1), "-20")
        # the other terms follow it, not an else of it: they apply under every economic law
        self.assertNotEqual(m.group(2), "else")
        self.assertIn("from not having a capitalist economy", self.loc["AI_NOT_CAPITALIST_ECONOMY"])
        # private ownership stays the legal gate, in possible
        self.assertIn("has_law = law_type:law_command_economy", block(self.source, "corporate_concessions"))

    def test_the_receiving_side_reads_the_bases_on_the_two_parties(self):
        for line in ("scope:target_country = { save_temporary_scope_as = te_pa_home }",
                     "scope:source_country = { save_temporary_scope_as = te_pa_cn_bhost }"):
            self.assertIn(line, self.receiving)
        invests = block(self.triggers, "te_pa_cc_home_invests")
        for basis in ("te_pa_cn_b_subject = yes", "te_pa_cn_b_treaty = yes", "te_pa_cn_b_bloc = yes"):
            self.assertIn(basis, invests)
        self.assertNotIn("te_pa_cn_b_open", invests)

    def test_no_asking_where_it_buys_nothing(self):
        # a firm its home pledged protection against the granting country is the exception (the 2026-12-13 pledges
        # design § 11): the article is what the pledge promised
        m = re.search(r"if = \{\s*limit = \{\s*NOT = \{ te_pa_cc_firm_pledged = yes \}\s*te_pa_cc_home_invests = yes\s*\}"
                      r"\s*add = \{\s*desc = \"(\w+)\"\s*value = (-?\d+)", self.receiving)
        self.assertIsNotNone(m)
        self.assertLessEqual(int(m.group(2)), -100)
        # the firm's terms read the article's company, once it is set, and only where no stronger basis holds
        rest = self.receiving[m.end():]
        self.assertRegex(rest, r"^\s*\}\s*\}\s*else_if = \{\s*limit = \{ exists = scope:article\.input_company \}")
        self.assertIn("scope:article.input_company = { save_temporary_scope_as = te_pa_cn_firm }", rest)
        firm = re.search(r"if = \{\s*limit = \{ OR = \{ te_pa_cc_firm_wants_in = yes te_pa_cc_firm_pledged = yes \} \}\s*"
                         r"add = \{\s*desc = \"(\w+)\"\s*"
                         r"value = (-?\d+)\s*\}\s*\}\s*else = \{\s*add = \{\s*desc = \"(\w+)\"\s*value = (-?\d+)", rest)
        self.assertIsNotNone(firm)
        self.assertGreater(int(firm.group(2)), 0)
        self.assertLess(int(firm.group(4)), 0)
        for key in (m.group(1), firm.group(1), firm.group(3)):
            with self.subTest(key=key):
                self.assertIn(key, self.loc)
                self.assertTrue(self.loc[key].startswith("from "))
        # the firm wants in: its last search's ask is in the granting country, or it holds a concession there
        wants = block(self.triggers, "te_pa_cc_firm_wants_in")
        self.assertIn("scope:te_pa_cn_firm = { var:te_pa_cn_ask_host ?= scope:te_pa_cn_bhost }", wants)
        self.assertIn("scope:te_pa_cn_bhost = { any_scope_state = { te_pa_cn_holds_firm = yes } }", wants)

    def test_the_ai_names_a_firm_that_wants_in(self):
        filt = block(self.ai.replace("\t\tcompany_input_filter = {", "company_input_filter = {"), "company_input_filter")
        # root is the source in an input filter, scope:other_country the target, scope:input the candidate firm
        for line in ("scope:input = { save_temporary_scope_as = te_pa_cn_firm }",
                     "scope:other_country = { save_temporary_scope_as = te_pa_home }",
                     "root = { save_temporary_scope_as = te_pa_cn_bhost }",
                     "NOT = { te_pa_cc_home_invests = yes }", "te_pa_cc_firm_wants_in = yes"):
            self.assertIn(line, filt)
        self.assertLess(filt.index("save_temporary_scope_as = te_pa_cn_bhost"), filt.index("te_pa_cc_home_invests"))


class TextTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.loc = loc_keys()

    def test_the_article_text_says_what_it_does(self):
        for suffix in ("", "_desc", "_effects_desc", "_article_short_desc"):
            self.assertIn("corporate_concessions" + suffix, self.loc)
        self.assertEqual(self.loc["corporate_concessions"], "Corporate Concessions")
        said = " ".join(self.loc["corporate_concessions" + s] for s in ("_desc", "_effects_desc", "_article_short_desc"))
        for gone in ("throughput", "prestige", "authority", "radical", "construction efficiency"):
            self.assertNotIn(gone, said.lower())
        effects = self.loc["corporate_concessions_effects_desc"]
        self.assertIn("concession", effects)
        # the figures it gives are the script's own: the ceiling's term and a licence's multiple
        self.assertIn("ScriptValue('te_pa_ceiling_cn_legal_cc')", effects)
        self.assertIn("ScriptValue('te_pa_cn_priv_mult_base')", effects)
        # the short desc names both sides (it is the one key where they resolve)
        short = self.loc["corporate_concessions_article_short_desc"]
        self.assertIn("SOURCE_COUNTRY", short)
        self.assertIn("TARGET_COUNTRY", short)

    def test_the_pledge_names_the_article(self):
        # C5's pledge of rights: a Corporate Concessions article naming the firm keeps it (P18), and is named now
        # that the article is visible, its name spliced from the article's own key
        for key in ("te_pa_rp_pledge_tt", "te_pa.160.d"):
            with self.subTest(key=key):
                self.assertIn("$corporate_concessions$", self.loc[key])


class DocsTest(unittest.TestCase):
    def test_the_docs_no_longer_call_it_hidden(self):
        readme = (ROOT / README).read_text(encoding="utf-8")
        line = next(ln for ln in readme.splitlines() if "**Treaty articles with entity selection**" in ln)
        self.assertNotIn("hidden", line)
        self.assertIn("corporate_concessions", line)
        treaties = (ROOT / TREATIES_DOC).read_text(encoding="utf-8")
        for ln in treaties.splitlines():
            if "orporate Concessions" in ln or "corporate_concessions" in ln:
                with self.subTest(line=ln[:80]):
                    self.assertNotIn("WIP", ln)
                    self.assertNotIn("hidden", ln)
        section = reference_section()
        self.assertNotIn("always = no", section)
        for needed in ("te_pa_on", "company_valid_trigger", "te_pa_init", "te_pa_cn_b_cc", "te_pa_cn_host_closed"):
            self.assertIn(needed, section)
        # the cost is 10 wherever a doc states it
        self.assertIn("| **Cost** | 10 (a first guess)", section)
        self.assertNotRegex(section, r"\b100, paid by")
        cc = treaties[treaties.index("### Corporate Concessions"):treaties.index("### Privatization")]
        self.assertIn("cost 10", cc)
        self.assertNotIn("cost 100", cc)
        self.assertNotIn("-1000", section.replace("−", "-"))
        # the old country-wide designs are gone from the section
        for gone in ("country_company_throughput_bonus_add", "Option D"):
            self.assertNotIn(gone, section)

    def test_the_reference_stays_crlf(self):
        raw = (ROOT / REFERENCE).read_bytes()
        lines = raw.split(b"\n")
        self.assertEqual(sum(1 for ln in lines[:-1] if not ln.endswith(b"\r")), 0)


class SelfCheckTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.effects = text(RIGHTS_EFFECTS)
        cls.check = block(cls.effects, "te_pa_cc_check")

    def test_it_runs_last_in_the_rights_month(self):
        monthly = block(self.effects, "te_pa_rights_monthly")
        self.assertIn("te_pa_cc_check = yes", monthly)
        self.assertLess(monthly.index("te_pa_debug_rt_read = yes"), monthly.index("te_pa_cc_check = yes"))
        self.assertTrue(monthly.rstrip()[:-1].rstrip().endswith("te_pa_cc_check = yes"))

    def test_it_finds_the_article_by_type_and_party_alone(self):
        limit = self.check[:self.check.index("random_scope_treaty")]
        self.assertIn("NOT = { has_global_variable = te_pa_sc_cc_done }", limit)
        self.assertIn("has_type = corporate_concessions", limit)
        self.assertIn("target_country = scope:te_pa_home", limit)
        self.assertNotIn("input_company", limit)
        self.assertIn("input_company ?= { save_scope_as = te_pa_sc_cc_firm }", self.check)

    def test_it_reads_the_basis_for_the_named_firm_and_for_another(self):
        named = self.check.index("scope:te_pa_sc_cc_firm = { save_scope_as = te_pa_cn_firm }")
        other = self.check.index("scope:te_pa_sc_cc_other = { save_scope_as = te_pa_cn_firm }")
        self.assertLess(named, other)
        self.assertEqual(self.check.count("te_pa_cn_b_cc = yes"), 2)
        self.assertIn("scope:te_pa_sc_cc_host = { save_scope_as = te_pa_cn_bhost }", self.check)
        # the other company is a third country's, which no article between the two can name
        third = block(self.check.replace("\t\t\trandom_country", "random_country"), "random_country")
        self.assertIn("NOT = { this = scope:te_pa_home }", third)
        self.assertIn("NOT = { this = scope:te_pa_sc_cc_host }", third)
        # the degenerate cases wait for another article: a named company not a firm of the target's, no other company
        self.assertIn("has_variable = te_pa_init", self.check)
        self.assertIn("owner = scope:te_pa_home", self.check)
        self.assertIn("exists = scope:te_pa_sc_cc_other", self.check)
        # the pulse's own scopes are put back as they were
        for scope in ("te_pa_cn_firm", "te_pa_cn_bhost"):
            self.assertIn(f"scope:{scope} ?= {{ save_scope_as = te_pa_sc_cc_keep_{scope[6:]} }}", self.check)

    def test_it_has_its_lines_and_row(self):
        for verdict in ("OK", "BROKEN"):
            self.assertIn(f"TE_SELF_CHECK {verdict} cc_names_firm", self.effects)
        ok = re.search(r'"TE_SELF_CHECK OK cc_names_firm input=1 named=1 other=0', self.effects)
        self.assertIsNotNone(ok)
        done = block(self.effects, "te_pa_debug_cc_done")
        self.assertIn("set_global_variable = { name = te_pa_sc_cc_done value = 1 }", done)
        playtest = (ROOT / PLAYTEST).read_text(encoding="utf-8")
        self.assertIn("| `cc_names_firm`", playtest)


if __name__ == "__main__":
    unittest.main()
