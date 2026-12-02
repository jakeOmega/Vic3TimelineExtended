"""Audit of the organizations' identity bar (Private Actors; the organizations design § 13.4).

The owner, 2026-12-01: "is this action targeting the organization or the kind of people? If the former, it is okay
(even if tyrannical - it is good to have 'bad guys'), but let's avoid the latter except in mild or general forms."
Organizations' verbs may select by acceptance status; nothing may select by a named culture or religion.

It reads the organizations' script: every definition whose name starts `te_pa_org_`, `te_pa_osa_`, `te_pa_orgv_`,
`te_pa_ofv_` or `te_pa_ma_`, the generated `te_pa_gen_org_*` and `te_pa_gen_ma_*`, the organizations' events
(`te_pa_org.<n>`), scripted GUIs, scripted buttons, decisions, character interactions and journal entries (any of
those prefixes), and every scripted effect, trigger, value and event they reach, the mod's and vanilla's (vanilla's
through the committed snapshot `vanilla_parsed/`, #2258), and every entity they start (a journal entry, a decree, a
character's or an interest group's trait, an amendment, a state trait, a building, a production method, an
institution's level: ENTITY_STARTS, #2262's review): a call is followed with its arguments put in for the callee's
`$X$` names, an event an effect fires is followed, and a name still built from a parameter is followed to every
definition it can name. It fails on:

(a) a named identity anywhere in them: a `cu:` or `rel:` literal, in a quoted string too; a culture, religion or
    discrimination trait key (a heritage, a language, a tradition, a trait group) as a value or as a block's key (a
    `switch` case); a people named through a country (`is_primary_culture_of = c:JAP`, `c:JAP.religion`); a
    `$CULTURE$` or `$RELIGION$` parameter (any parameter whose name holds CULTURE or RELIGION, at a definition or a
    call); a culture or religion stored (a variable, a list or a saved scope) other than from the pop being iterated,
    as § 14's slot key `te_pa_mai<n>_who` from the movement's own link, or as a display copy for a ledger line's or a
    row's text (`te_pa_l_who`, `te_pa_r_who`, § 21.13, wherever the ledger or the row is written: a state action's
    line too); a display copy read by any script but the customizable localization (`a_display`); and, wherever in
    the mod one of them is
    called, a call that hands it a culture or religion (a literal, a key, or a value read through a culture or
    religion link);
(b) in a state action (the `te_pa_osa_*` scripted GUIs and effects, a scripted GUI, button, decision or interaction
    of any prefix above, `te_pa_org_ai_quarter`, `te_pa_org_ai_posture`, the organizations' events, and what they
    reach): any culture, religion, homeland or acceptance reading or argument at all (every engine trigger, effect and
    iterator whose name holds one, and every value read through a culture or religion link: no selecting states by
    their people's share or homeland either); `change_pop_culture`, `change_pop_religion`, `move_pop`,
    `move_partial_pop`, `kill_population*` or `create_mass_migration`; a change of a law of a group that acts by kind
    of people (`copy_laws` included, and a law the audit cannot read); or a modifier that acts by kind of people,
    added, removed or carried by an entity it starts (below); but where it decides only availability or price, a
    read of its own organization's people is allowed (below);
(c) in the organizations' own doing: a verb (the `te_pa_orgv_*` effects and what they reach) and every other of
    their effects a state action does not reach (their turn, a stage's change, the deed's verdict, a journal entry of
    theirs; #2262's review): an identity argument to `add_radicals*`, `add_loyalists*`, `kill_population*`,
    `move_partial_pop` or `create_mass_migration` that is not the iterated pop's own (`culture` / `this.culture` in
    the pop's own scope, `prev.culture` one scope below it, or `scope:<s>.culture` for a scope saved on the pop), or
    outside a pop iterator whose limit tests `pop_acceptance` (or `state_cultural_acceptance` /
    `state_religious_acceptance`) against `te_pa_org_victim_line` or `te_pa_org_accepted_line` as one of its own
    conditions (never under a NOT, OR or NOR); a test of culture or religion against a bare saved scope or a variable
    (any people at all; its own movement's, `scope:te_pa_org_mv.culture`, its slot key and the pop's are fine);
    **what chooses the people an act reaches** (a move, a kill, a change of a pop's type or identity,
    `kill_character`, and every act that takes a culture or religion): every limit above the act (an iterator's, an
    `if`'s, the failed `if`s before an `else`, and a scripted trigger they call) may test standing and, inside the pop
    iterator, the pop's own culture and religion, never a people (the movement's own, the state religion, a homeland,
    a trait: § 13.3's condition 2, the victims derived from standing); `kill_population*`, `move_partial_pop` or
    `move_pop` anywhere but inside such an iterator below `te_pa_org_victim_line`, and `create_mass_migration`
    anywhere (it moves a culture whatever its religion and standing, § 13.3); a change of who people are or their
    standing (`change_pop_culture`, `change_pop_religion`, `convert_population`, `remove_homeland`,
    `remove_primary_culture`, `set_state_religion`, `change_poptype`, `add_acceptance`); a law of a group that acts by
    kind; a modifier that acts by kind of people (a verb's allowed selection is the iterator by acceptance, never a
    modifier by kind); a `te_pa_org_victim_line` above 40, a `te_pa_org_accepted_line` below 80, or either line not a
    plain number (each copy of it, where it is defined twice).

(d) A read of identity in a trigger or a value (the organization's own movement's homeland, its people's acceptance)
is allowed outside a state action, and a verb may choose a state by its own movement's homeland (Disobedience,
Parallel Administration): only the forms above fail.

**Availability and price** (decided by the owner, 2026-12-02: "I think this is fair to allow, I think."): a state
action may read its own organization's people where that decides only whether it can be taken or what the government
pays, never whom or what its effect acts on or how hard. How the audit tells them apart, by position, not by name:

- The gates (`gate_roots`): a scripted GUI's, button's, decision's or interaction's GATE_FIELDS (`is_shown`,
  `is_valid`, `possible`, `ai_chance`, ...); a country event's own `trigger` and an option's `trigger`,
  `show_as_unavailable` and `ai_chance` (a state event's are its effect's: its root is a state); in the AI's own
  decision (`te_pa_org_ai_*` and STATE_NAMES) the limits of an `if` / `else_if` / `else` chain every branch of which
  only takes actions (ACTION_PREFIXES, ACTION_NAMES; a `te_pa_org_ai_*` helper counts only if it too only takes
  actions) and keeps its books; and the prices: the multiplier and term of a modifier every line of which is a cost
  of the sign the government pays (`cost_modifiers`: COST_TYPES, COST_SIGN) under a multiplier read as 0 or more, the
  `BY` handed to `te_pa_favor_set` in the organization's own scope while its body uses it for Favor alone (FAVOR_SINKS;
  else `b_price`) and read as 0 or less, the value of `add_treasury` in the government's own scope read as 0 or less,
  and the limits of a ladder every branch of which only adds or removes such a modifier (the literal multipliers a
  timed modifier needs; in the government's own scope too), removing only what it adds again. A chain's limits decide
  every branch, the `else` too: one branch that does anything else makes them all the effect's. A gate that saves what
  it found (a temporary scope a trigger saves, a temporary list) is no gate (#2277's review).
- A price's sign (#2277's second review, `value_sign`): read from the value's text, a literal, a script value followed
  through its copies or an inline block, through `add`, `subtract`, `multiply`, `divide`, the clamps `min` and `max`,
  `abs`, an `if` chain's branches, an iteration's sum and a scope block's body; anything else (a variable, an engine
  figure, a parameter) may be either sign, so only a clamp after it makes it a price. A reward in a price's place
  (authority given back, money or Favor received, a branch that lifts a standing cost) is not a price: the
  coordinator's reading of 2026-12-02 of the owner's sentence, theirs to change.
- The state actions' reach is walked twice: with the gates (`bg`) and without them (`be`). What only the first
  reaches decides availability or price alone and is held to the availability rule; what the second reaches is held
  to (b), whatever else also reaches it (a value that is a price in one place and a size in another is a size). A
  state action's own trigger or value (`te_pa_osa_*`) that another system outside the organizations' reach names
  anywhere but in a gate stays under (b), with what it reaches.
- The availability rule: an identity read passes only when its subject (`key = X`, or the block's `target` or
  `this`) is an organization's own people: a `culture` or `religion` link of the scope that names the organization
  the action acts on (ORG_ANCHOR: `scope:te_pa_act_firm`, `scope:te_pa_org_ev_mv`, the row's `var:te_pa_r_firm`), or
  `culture` / `this.culture` / `prev.culture` in an iteration over the country's organizations (one testing
  `te_pa_osa_is_org` or `te_pa_osa_live`). A named people fails here as everywhere (a), and so does a read whose
  subject is anything else: another movement's or country's people (a key that is another's link included,
  `scope:te_pa_state.mass_migration_culture = ...`), a bare saved scope or variable, the current scope's own
  (`pop_acceptance`, a bare `culture` outside an iteration over organizations), an iteration over cultures.
- Where the read is made (#2277's review, `b_scope`): in the government's own scope or a movement's, an existence
  test (`any_*`, and in a script value an iteration, which sums) and the links below one included. The walk goes out
  from the read to the first scope that names one thing wherever it is read: `scope:te_pa_home` (the government), an
  anchor (a movement), or `root`, which is the government only where every top that reaches it is a country's (a
  button of `scope = country`, a decision, a country event, a journal entry, an effect every caller of which is one; an
  on-action of a state, a pop, a character ... by its name, a custom one by its parents'). `owner`, the row's bare
  `var:te_pa_r_firm` and a walk over movements its limit holds to the organizations are relative: the walk goes on past
  them (`owner` inside an iteration over a country's own states, groups or movements is that country again). Never in
  a state, a pop, a character, an interest group, another country, a saved scope, a variable or a named place (`s:`,
  `c:`, `sr:`; an existence test naming one too), and never in an existence test narrowed to one target by a condition
  beside the read other than a count, a share, `is_incorporated` or another read of a people (EXIST_ALLOWED;
  `is_capital`, `this = scope:...`, a variable, a stored list, a call): a read there relates the people to a thing the
  effect may act on, so availability there chooses whom it reaches (a button offered only in the clicked state where
  they live) and a price there is a discount on a target by its people. A read at a definition's own top is judged at
  each of its calls (a scripted effect's anywhere, a trigger's or a value's in the state actions' reach; the calls the
  reach resolved through a parameter or a pattern among them), the walk carried on through the call; one of the state
  actions' own tops no readable call reaches is judged as a top, any other definition fails closed. The action offered
  only for a target where the organization's people live stays forbidden: the coordinator's reading of 2026-12-02 of
  the owner's sentence, theirs to change.
- The anchors and the trusted names (`anchor_flags`, `b_anchor`): `te_pa_act_firm`, `te_pa_org_ev_mv`, `te_pa_org_mv`
  and `te_pa_fv_ai_firm` are saved only from an actor (ANCHOR_SAVE_SCOPES; a walk over movements its limit holds to the
  organizations; a walk over companies) or at the top of a definition every caller of which reaches it so (none that no
  readable call reaches, unless it is one of the organizations' own), anywhere in the mod; `te_pa_row` is never saved
  by script (the GUI passes it); the row's `te_pa_r_firm`, the firms' `te_pa_ih_firm` and the record's own mark
  `te_pa_init` are written by their builders alone (PINNED_VARS, INIT_WRITERS); the row's builders (ROW_WRITERS) are
  never called in a pop's, a state's, a character's, a group's or a country's scope. A name is read unquoted, and one
  built from a parameter as each call makes it. A walk over movements is held to the organizations by one of the
  record's tests (ACTOR_TESTS), `has_variable = te_pa_init`, or a variable the run finds written only in an actor's
  scope or with the record (`actor_marks`: `var:te_pa_org_cw ?= 1`); a mark a sweep puts on every movement is not one.
  A new source is added to the lists on purpose (the test names them).
- A journal entry, a scripted button or a scripted progress bar a state action starts is read whole (#2277's second
  review): its `outcome` blocks, `current_value`, `is_progressing`, its bar's progress and its buttons (followed), all
  but its cosmetic fields (ENTITY_COSMETIC); `scaling_modifiers_while_active` adds its modifiers as
  `modifiers_while_active` does.
- The AI's books (`books_flags`, `b_books`): a variable, list or saved scope that a branch of the AI's own decision
  writes, where the chain's limits read the people, may not be read by a state action where an effect acts: what the
  gate decided may not then choose whom an effect reaches.

What it cannot tell, and fails closed on: an `if` in an effect that is not the AI's decision or a price ladder (any
branch inside an effect is the effect's, whatever it then does); a price handed on through a variable (the store is an
effect's position); a cost type outside COST_TYPES; a price whose sign it cannot read; a gate field the lists do not
name; an event's descriptions (`triggered_desc`), which are text but not a gate; the scope of a file outside the
definitions (an on-action) that fires an event whose gates read the people; a definition reached only through a call
it cannot read. What it trusts, for review: that `scope:te_pa_home` is the government (it is saved in many places,
other countries' on-actions among them); that a `te_pa_osa_*` or `te_pa_ofv_*` effect an AI branch takes acts on the
organization (its own body is held to (b)); that the record's tests and builders mean what their names say; that the
country's mirror of a record (`te_pa_mam_*`) is written only by the record's own script; an on-action's scope from its
name; an AI weight (`ai_chance`) the people size, which may favour or rule out an action for some people (availability
by the owner's decision); and another system's own selection by a helper the organizations' availability also reads
(another system's effect is not a state action; rule (d) allows the organizations' own reads outside one).

**Vanilla's definitions** (#2258): a call of a vanilla scripted effect, trigger or script value is followed into the
snapshot with the same rules, carrying the call's arguments; a vanilla definition whose file the mod replaces (same
path) is not read, and one the mod also defines is read as a further copy. Vanilla's text cannot be changed, so a flag
there names the mod's call site (the mod's definition and line whose call left the mod) and the vanilla name it called.
It **fails closed** on a vanilla name the snapshot cannot resolve: an event the mod does not define (`trigger_event`,
`execute_event_option`, a journal entry's pulse: the snapshot holds no events); a call built from a parameter that
resolves to a name no definition and no engine effect, trigger, iterator or link has (the engine's names from the
committed summaries of its docs, `docs/engine/effects_summary.txt`, `triggers_summary.txt`,
`event_targets_summary.txt`); a call written plainly (`x = yes`, or a block with `$X$`-style arguments) that names
nothing the mod, the snapshot or the engine has, outside the engine's argument keys (CALL_FORM_ARGS) and an event's,
a button's or a journal entry's own fields: a helper a stale snapshot lacks; and an entity an action starts that
nothing defines or that is named through a scope.

**Modifiers** (#2258): for every `add_modifier` and `add_enactment_modifier` (every scope's, timed or not) and every
journal entry's `modifiers_while_active` reached from a state action or the organizations' own doing, the static
modifier's lines (the mod's `common/static_modifiers/`, vanilla's through the snapshot) are read against the modifier
types that act by kind of people (`acts_by_kind`), and so are the modifier blocks of every entity they start; a name
built from a parameter is followed to every name it can be (the arguments of each call, or every static modifier its
literal part can name), and a name that names no static modifier fails closed. `add_culture_acceptance_modifier`,
`add_culture_standard_of_living_modifier`, `add_religion_standard_of_living_modifier` and `add_fervor_target_modifier`
act on a culture or religion by construction and fail there whatever they add. A call from anywhere in the mod that
hands a state action's or a verb's definition the name of a static modifier that acts by kind fails too.

**Law groups**: citizenship, church and state and slavery by hand; every group one of whose laws' `modifier` blocks
holds a type that acts by kind; and every group one of whose laws' script (`on_activate`, `on_deactivate`, every
`on_*`, and the scripted effects they call) acts on people by kind (#2262's review: slavery is found so from
`enslave_discriminated_farm_workers`).

Not caught, and what guards it: a variable, flag or list set by the organizations' script that a system outside the
reach (an on-action, another system's pulse) reads to act by kind, or that a state action iterates after a general
effect filled it by a people's share (the audit follows calls, not data: review, and § 21.19's rule that the deed
stores countries and states, never a people); a script-only modifier type with a neutral name that the mod's script
reads elsewhere to act by kind (review of any new type: `acts_by_kind`'s words, and its note in
`modifier_type_definitions`); an ideology given to a character or a group, a diplomatic action, a building's methods
changed later by the player.

No comment suppresses a flag (the design: `where=None`). A flag the owner has allowed is listed in OWNER_ALLOWED with their
words and the date (the owner, 2026-12-02), and the report prints the list; `--strict` exits 1 on any other flag and
on an entry that lacks a field or matches no live flag. A token scan of `common/`
and `events/` that reads past a stray closing brace as the engine does (an unclosed brace is `mod_structure_audit`'s:
the engine drops the rest of the file); culture and religion keys from `vanilla_parsed/` and the mod's own
`common/cultures` and `common/religions`, discrimination traits and their groups likewise; the laws' groups from
`vanilla_parsed/` and the mod's `common/laws`; the engine's identity triggers, effects and iterators by name (any
outside the mod's `te_` names holding culture, religion, homeland, acceptance, discrimination or heritage).
test_pa_identity_audit.py holds a fixture of each forbidden form and each allowed one, and every evasion its
reviews found (#2277's first review: X01 to X89; its second: Y01 to Y67, and ten builders' uses beside them).
"""
from __future__ import annotations

import bisect
import json
import os
import re
from dataclasses import dataclass, field

from audit_common import AuditResult as _AuditResult
from audit_common import cli_main, write_text

REPO = os.path.dirname(os.path.abspath(__file__))
ROOT_PREFIXES = ("te_pa_org_", "te_pa_osa_", "te_pa_orgv_", "te_pa_ofv_", "te_pa_ma_", "te_pa_gen_org_",
                 "te_pa_gen_ma_")
STATE_PREFIXES = ("te_pa_osa_",)
# The AI government's two state actions outside te_pa_osa_*: its quarter's action and its posture (te_pa_ma_turn's call,
# the counterpart of the page's posture buttons, te_pa_osa_posture_*_sgui).
STATE_NAMES = ("te_pa_org_ai_quarter", "te_pa_org_ai_posture")
VERB_PREFIXES = ("te_pa_orgv_",)
EVENT_PREFIX = "te_pa_org."
DEF_DIRS = {
    "common/scripted_effects": "effect",
    "common/scripted_triggers": "trigger",
    "common/script_values": "value",
    "common/scripted_guis": "sgui",
    # a player's button or decision under one of the prefixes is a state action as a scripted GUI is (#2262's review)
    "common/scripted_buttons": "sgui",
    "common/decisions": "sgui",
    "common/character_interactions": "sgui",
    # a journal entry under one of the prefixes is one of the organizations' definitions
    "common/journal_entries": "je",
}
# The links and argument keys that name a kind of people.
IDENTITY_LINKS = {"culture", "religion", "cultures", "primary_culture", "primary_cultures", "state_religion",
                  "religions"}
IDENTITY_ARGS = {"culture", "religion", "pop_acceptance", "state_cultural_acceptance", "state_religious_acceptance",
                 "acceptance", "has_culture", "has_religion", "is_primary_culture_of", "has_pop_culture",
                 "has_pop_religion", "culture_is_discriminated_in", "religion_is_discriminated_in",
                 "is_culture_discriminated", "is_religion_discriminated", "has_discrimination_trait",
                 "has_discrimination_trait_group"}
ACCEPTANCE_TESTS = ("pop_acceptance", "state_cultural_acceptance", "state_religious_acceptance")
STATE_FORBIDDEN = ("change_pop_culture", "change_pop_religion", "move_pop", "move_partial_pop", "kill_population",
                   "create_mass_migration")
VERB_REMOVALS = ("kill_population", "move_partial_pop", "move_pop", "create_mass_migration")
VERB_ARG_EFFECTS = ("add_radicals", "add_loyalists")
# The engine's effects that change a law (effects.log): each names one law, `law_type:<law>`.
LAW_CHANGES = ("activate_law", "start_enactment", "enact_law", "deactivate_law")
# `copy_laws` copies another country's whole constitution, its citizenship and church-and-state laws among them.
LAW_COPIES = ("copy_laws",)
# The law groups whose laws act by kind of people, by hand: citizenship (each law's `acceptance_modifier` and its
# acceptance by heritage, language and homeland), church and state (acceptance by religion, who may convert) and
# slavery (its laws' `on_activate` enslaves discriminated pops, vanilla's `enslave_discriminated_farm_workers`, and the
# slave trade's premise is whom the law lets be enslaved). Every other group whose laws' `modifier` blocks hold a
# modifier type that acts by kind is added from the data (`law_tables`): on 1.15.3 and the mod, caste hegemony, the
# Edo social system, colonization and the mod's minority rights and language policy.
IDENTITY_LAW_GROUPS = ("lawgroup_citizenship", "lawgroup_church_and_state", "lawgroup_slavery")
STORE_EFFECTS = {"set_variable", "set_local_variable", "set_global_variable", "add_to_variable_list",
                 "add_to_local_variable_list", "add_to_global_variable_list", "add_to_temporary_list"}
SAVE_SCOPE = {"save_scope_as", "save_temporary_scope_as"}
POP_ITER = re.compile(r"^(every|random|ordered|any)_(scope_)?pops?(_in_state|_in_country)?$")
ITER = re.compile(r"^(every|random|ordered|any)_")
PARAM_IDENTITY = re.compile(r"(CULTURE|RELIGION)")
VICTIM_LINE_MAX = 40
ACCEPTED_LINE_MIN = 80
# (a) a culture or religion literal anywhere in a word, a quoted string or a dotted chain included
LITERAL = re.compile(r"(?<![A-Za-z0-9_])(cu|rel):[A-Za-z0-9_]")
# (b) an engine name that reads or acts on a kind of people (the summaries' triggers, effects and iterators)
IDENTITY_NAME = re.compile(r"(?<!agri)(?<!aqua)(?<!horti)(?<!silvi)cultur|religio|homeland|acceptance|discriminat|"
                           r"heritage")
IDENTITY_LINKS_ALL = IDENTITY_LINKS | {"mass_migration_culture"}
# (c) what an organization's verb may never do: change who people are or their standing (`change_poptype` makes
# slaves of them; `add_acceptance` moves one culture's acceptance in a state). The design's deed kills and drives
# abroad (§ 13.3); nothing in it converts, enslaves or re-ranks.
VERB_IDENTITY_CHANGES = ("change_pop_culture", "change_pop_religion", "convert_population", "remove_homeland",
                         "remove_primary_culture", "set_state_religion", "change_poptype", "add_acceptance")
# (c) the acts whose choice of people is read (#2262's review): an act on the scoped pop itself, and an act that takes
# a culture or religion. What chooses them (every limit above the act, an iterator's or an `if`'s) may test standing
# (acceptance, discrimination by status) and, inside the pop iterator, the pop's own identity; never a people.
POP_SCOPE_ACTS = ("move_partial_pop", "move_pop", "change_poptype", "change_pop_culture", "change_pop_religion",
                  "kill_character")
ARG_ACTS = ("kill_population", "add_radicals", "add_loyalists", "create_mass_migration")
# The slot key of § 14 (`te_pa_mai<n>_who`): a culture or religion stored from the movement's own link, which § 13.4
# (d) allows an effect to store, and a verb to read (its people's homeland states).
SLOT_KEY = re.compile(r"^te_pa_mai(?:\d+|\$[A-Za-z0-9_]+\$)_who$")
# The display copies of an organization's people (§ 21.13: a ledger entry copies `[Who]` when written, so a line of a
# disbanded movement still renders; § 21.10: the row shows it): a culture or religion stored for the text alone,
# from the movement's own link or the slot key, wherever the ledger or the row is written (a state action's line
# included). No script may read one (`a_display`): only loc and the GUI do, so a copy never selects anyone.
DISPLAY_KEYS = ("te_pa_l_who", "te_pa_r_who")
DISPLAY_WORD = re.compile(r"(?<![A-Za-z0-9_])te_pa_[lr]_who(?![A-Za-z0-9_])")
# Availability and price (the owner, 2026-12-02: "I think this is fair to allow, I think."): a state action may read
# its own organization's people where that decides only whether it can be taken or what the government pays, never
# whom or what its effect acts on. The positions that decide availability (GATE_*), the price sites (PRICE_*), and the
# AI's own decisions (AI_DECISION_*) are found by `gate_roots`; what they reach and nothing else reaches is held to the
# availability rule (`_own_people_read`) instead of rule (b).
# A scripted GUI's, a button's, a decision's or an interaction's fields that decide whether it shows or can be taken,
# and whether the AI takes it
GATE_FIELDS = {"is_shown", "is_valid", "ai_is_valid", "possible", "potential", "visible", "ai_chance", "ai_will_do",
               "ai_potential"}
# An event's own trigger, and an option's
EVENT_GATES = {"trigger"}
OPTION_GATES = {"trigger", "show_as_unavailable", "ai_chance"}
# A price: a modifier every line of which is one of these (the government's authority, legitimacy, a group's approval:
# what the actions of § 10.5 cost), its multiplier and its term; the Favor a call of te_pa_favor_set moves; the money
# `add_treasury` moves. A modifier with any other line is an effect, and its multiplier the size of one.
COST_TYPES = {"country_authority_cost_add", "country_legitimacy_base_add", "interest_group_approval_add"}
PRICE_MODIFIER_ARGS = {"multiplier", "days", "months", "years"}
PRICE_ARGS = {"te_pa_favor_set": {"BY"}}
PRICE_EFFECTS = {"add_treasury"}
# The AI government's own decision: its effects (`te_pa_org_ai_*`, the AI's half of the state's actions, and the two
# STATE_NAMES) branch on what to do; a branch whose body only takes actions (ACTION_PREFIXES, ACTION_NAMES) and keeps
# its books decides availability, and its limit is a gate. An iterator's limit or order there chooses whom: an effect.
AI_DECISION_PREFIXES = ("te_pa_org_ai_",)
ACTION_PREFIXES = ("te_pa_osa_", "te_pa_ofv_", "te_pa_org_ai_")
ACTION_NAMES = ("te_pa_set_posture",)
BOOKKEEPING = {"set_variable", "remove_variable", "te_pa_drop", "set_suppression", "custom_tooltip", "text"}
# The organization a state action, its event or its row names: the read of its people goes through one of these
# (`scope:te_pa_act_firm.culture`, `scope:te_pa_org_ev_mv.religion`, `scope:te_pa_row.var:te_pa_r_firm.culture`), or
# through `this` / `prev` in an iteration over the country's organizations (a price summed over them).
ORG_ANCHOR = re.compile(r"^(?:scope:(?:te_pa_act_firm|te_pa_org_ev_mv)|(?:scope:te_pa_row\.)?var:te_pa_r_firm)"
                        r"\.(?:culture|religion)$")
ORG_ITER = re.compile(r"^(?:every|any|random|ordered)_political_movement$")
ORG_TESTS = ("te_pa_osa_is_org", "te_pa_osa_live")
# Where a read of the organization's people may be made (#2277's review): in the government's own scope or in a political
# movement's. A read made in a state, a pop, a character, an interest group, another country or a named place relates the
# people to that thing, and the action's effect may act on it: availability there is the choice of whom the effect
# reaches (a button offered only in the states of the people's homeland), and a price there is a discount on a target
# by its people. An existence test (`any_*`) is a statement about the whole country and may hold the read, with the
# links below it (`any_scope_state = { state_region = { is_homeland = ... } }`), unless it names a place or saves what
# it found. A read at a definition's own top is made in its callers' scope and is judged at each call site.
COUNTRY_SCOPES = {"scope:te_pa_home", "root", "ROOT", "owner"}
MOVEMENT_SCOPES = {"scope:te_pa_act_firm", "scope:te_pa_org_ev_mv", "scope:te_pa_org_mv", "scope:te_pa_row",
                   "var:te_pa_r_firm", "scope:te_pa_row.var:te_pa_r_firm"}
# #2277's second review: which of these name one thing wherever they are read (a saved scope: the walk stops there) and
# which are relative to where they are read (`owner` of a foreign state is a foreign country; `root` is a state in a
# button of `scope = state`; the row's bare `var:te_pa_r_firm`, and a walk over a country's organizations, belong to the
# scope around them): a relative step does not stop the walk out from a read, and `root` is the government only where
# every top that reaches it is a country's.
HOME_SCOPES = {"scope:te_pa_home"}
ROOT_SCOPES = {"root", "ROOT"}
RELATIVE_SCOPES = {"owner", "var:te_pa_r_firm"}
ANCHORED_MOVEMENTS = MOVEMENT_SCOPES - {"var:te_pa_r_firm"}
# An existence test may hold a read of the organization's people with these beside it (the read's own links, another
# read of them, a count or share): any other condition can narrow it to one target the effect then acts on (the capital,
# the clicked state through `this = scope:...`, a marked state), which makes it the per-target read it stands in for.
EXIST_ALLOWED = {"count", "percent", "is_incorporated"}
# An on-action's scope, from its name (a custom on-action takes its parent's, `on_actions = { ... }`): one of these words
# makes it a state's, a pop's, a character's ... never a country's.
ONACTION_NOT_COUNTRY = re.compile(r"(?:^|_)(?:state|pop|character|building|province|interest_group|movement|company|"
                                  r"market|army|navy|battle|front|treaty)(?:_|$)")
# a named place or country (a people by its land: `s:STATE_SILESIA`, `c:POL`, a strategic region, a province)
PLACE_LITERAL = re.compile(r"(?<![A-Za-z0-9_])(?:c|s|sr|srs|p|cd):[A-Za-z0-9_]")
# the engine links whose block is not a scope's (`modifier = { trigger = ... }` in an AI weight, a value's `value`)
NOT_SCOPE_LINKS = {"modifier", "target", "type", "name", "parent", "group", "level", "color", "value"}
# a block that saves what it found (a temporary scope in a trigger, a temporary list): never a gate
SAVE_PREFIXES = ("save_", "add_to_")
# Where the anchors are filled (#2277's review). The availability rule takes `scope:te_pa_act_firm`,
# `scope:te_pa_org_ev_mv` and the row's `var:te_pa_r_firm` for the acted-on organization; a save of one of the first two
# is allowed only from an actor (ANCHOR_SAVE_SCOPES: the row's actor, the firms' own variables; an iteration over the
# country's actors, its limit holding it to their records, ACTOR_TESTS; an iteration over companies, which have no
# people), or at the top of a definition every caller of which reaches it so. The row's `te_pa_r_firm` is written by
# the row's own machinery alone (PINNED_VARS).
ANCHOR_NAMES = ("te_pa_act_firm", "te_pa_org_ev_mv")
ANCHOR_SAVE_SCOPES = {"var:te_pa_r_firm", "scope:te_pa_row.var:te_pa_r_firm", "scope:te_pa_act_firm",
                      "scope:te_pa_org_ev_mv", "scope:te_pa_org_mv", "var:te_pa_ih_firm", "scope:te_pa_fv_ai_firm"}
COMPANY_ITER = re.compile(r"^(?:every|any|random|ordered)_company$")
# An iteration over movements walks the mod's actors when its limit holds it to their records: a conjunct that is one of
# the record's own tests (ACTOR_TESTS) or `has_variable = te_pa_init`. Any other `te_pa_` mark is not enough (#2277's second
# review): a mark the mod puts on a movement without a record (§ 14's challenger, `te_pa_mv_slot_chal_n`), one a sweep
# puts on every movement, or a `te_pa_` test that holds for any movement would let a walk over vanilla's movements pass
# for a walk over the organizations. A walk limited by vanilla's own facts alone (a movement's type, its support) is not.
ACTOR_TESTS = ("te_pa_osa_is_org", "te_pa_osa_live", "te_pa_is_ma", "te_pa_gen_org_built")
ACTOR_VARS = ("te_pa_init",)
# The variables the audit run found written only in an actor's scope (`actor_marks`): a walk limited by one of them
# (`var:te_pa_org_cw ?= 1`, which te_pa_org_month sets at a movement's turn) walks the organizations too. Set at the start
# of each run's flags, empty outside one.
_LIVE_ACTOR_VARS: set[str] = set()


def _limit_vars(c: Node) -> str | None:
    """The variable a condition requires a scope to hold, or None: `has_variable = X`, `exists = var:X`, `var:X ?= v`
    (a missing variable fails the comparison)."""
    k = c.key or ""
    if k == "has_variable" and isinstance(c.value, str):
        return c.value
    if k == "exists" and isinstance(c.value, str) and c.value.startswith("var:") and "." not in c.value:
        return c.value[4:]
    if k.startswith("var:") and "." not in k and c.op in ("?=", "=", ">", ">=", "<", "<=", "!=") and \
            isinstance(c.value, str):
        return k[4:]
    return None


def _actor_limit(tests) -> bool:
    """Whether a limit holds an iteration over movements to the mod's actors (ACTOR_TESTS, ACTOR_VARS, or a variable the
    run found written only on them), as one of its own conditions."""
    for c in _conjuncts(tests):
        k = c.key or ""
        if k in ACTOR_TESTS and c.value == "yes":
            return True
        var = _limit_vars(c)
        if var and (var in ACTOR_VARS or var in _LIVE_ACTOR_VARS):
            return True
    return False


ROW_WRITERS = ("te_pa_row_make", "te_pa_row_sync")
# The other scope names the walk trusts (#2277's second review): each is filled only from an actor, as the two anchors
# are (te_pa_org_mv by te_pa_org_month at a movement's turn, te_pa_fv_ai_firm from a walk over companies), or never by
# script at all (te_pa_row, which the GUI passes); and the firms' te_pa_ih_firm, a holder an anchor is saved from, is
# written by its list's own builder alone.
ACTOR_SAVES = ("te_pa_org_mv", "te_pa_fv_ai_firm")
GUI_ONLY_SAVES = ("te_pa_row",)
# The record's own mark, `te_pa_init`, which every walk over the organizations trusts, is written only by the record's
# builders: the record made, a movement attached to its type's record, the record read back from the country's mirror.
# What they write beside it, in the movement's own scope, is the record's too (`actor_marks`).
INIT_WRITERS = ("te_pa_make_record", "te_pa_ma_attach", "te_pa_gen_ma_mirror_read")
PINNED_VARS = {"te_pa_r_firm": ROW_WRITERS, "te_pa_ih_firm": ("te_pa_fv_inv_list_open",), "te_pa_init": INIT_WRITERS}
# The sign a price's line has when the government pays it (a modifier of the opposite sign rewards the action, and is
# not a price: #2277's review leaves whether a reward may be read by people to the owner, and fails it meanwhile).
COST_SIGN = {"country_authority_cost_add": 1, "country_legitimacy_base_add": -1, "interest_group_approval_add": -1}
# te_pa_favor_set's `BY` is a price only while its body uses it for Favor alone (a set or a change of these variables)
FAVOR_SINKS = ("te_pa_fv", "te_pa_favor")
# A journal entry's conditions, which decide when what it runs runs: read with its script where an action starts one
JE_TRIGGERS = {"is_shown_when_inactive", "possible", "complete", "fail", "invalid", "can_deactivate"}
# (c) the tests that take a culture or religion: in a verb, one may compare only with its own movement's people or
# the iterated pop's (a link through culture or religion), never with a bare saved scope or variable, which may hold
# any people at all
CULTURE_ARG_TESTS = {"culture", "religion", "has_culture", "has_religion", "has_pop_culture", "has_pop_religion",
                     "is_homeland", "culture_percent_state", "culture_percent_country", "religion_percent_state",
                     "religion_percent_country", "state_cultural_acceptance", "state_religious_acceptance",
                     "is_state_religion", "has_homeland"}
# Blocks that do not change the scope (a pop iterator's own scope runs through them)
CONTROL_KEYS = {"if", "else_if", "else", "limit", "AND", "OR", "NOT", "NOR", "NAND", "while", "random_list",
                "random", "hidden_effect", "custom_tooltip", "custom_description", "trigger_if", "trigger_else_if",
                "trigger_else", "switch", "effect_tooltip", "show_as_tooltip"}
NEGATING = {"NOT", "OR", "NOR", "NAND"}
PARAM = re.compile(r"\$([A-Za-z0-9_]+)\$")
# Script words that are also a culture's key (the Min Chinese culture is `min`): never a switch's case
SCRIPT_WORDS = {"min", "max", "value", "add", "subtract", "multiply", "divide", "limit", "modifier", "trigger"}
# A name still built from a parameter is followed to every definition it can name when its literal part is this long
# (a bare `$DO$` names everything and is followed only where an argument resolves it).
PATTERN_MIN_LITERAL = 8
REACH_CONTEXTS_MAX = 400000

# --- vanilla's definitions through the snapshot (#2258) ---
# (lookup type in vanilla_parsed's manifest, the audit's kind, the directory its `file` is under)
VANILLA_LOOKUPS = (("Scripted Effects", "effect", "common/scripted_effects"),
                   ("Scripted Triggers", "trigger", "common/scripted_triggers"))
VANILLA_VALUES = ("common/script_values.json", "common/script_values")
# The engine's effects that run an event's script: the id's key in the block, or the bare value.
EVENT_CALLS = {"trigger_event": "id", "execute_event_option": "event"}
ENGINE_SUMMARIES = ("docs/engine/effects_summary.txt", "docs/engine/triggers_summary.txt",
                    "docs/engine/event_targets_summary.txt")
# The keys written as a call (`x = yes`, or a block with `$X$`-style arguments) that are an engine effect's or a script
# value's argument, not a call: every such key in the mod's and vanilla's scripted effects, triggers and values on
# 1.15.3 (#2262's review). Any other call-form key that names no definition and no engine name fails closed: a vanilla
# helper the snapshot lacks (the snapshot is stale: `vanilla_parsed.py build`) cannot be read.
CALL_FORM_ARGS = frozenset({
    "check_range_bounds", "floor", "ceiling", "round", "abs", "trigger", "is_decaying", "popup", "hidden",
    "highlighted_option", "default_option", "primary_demand", "is_draft", "noble", "female", "remove_all", "filter",
    "ig_leader", "is_initiator", "is_agitator", "list_scopes", "show_trigger_per_scope", "update_loyalties",
    "setting", "alternative_limit", "on_created",
})

# --- modifiers (#2258) ---
# The effects that add a static modifier by `name` (every scope's add_modifier: country, state, building, interest
# group, character, institution, journal entry, movement, power bloc; timed by days/months/years or not).
MODIFIER_EFFECTS = ("add_modifier", "add_enactment_modifier")
# Taking one away is the same act the other way (a state action that removes a modifier raising a people's acceptance
# lowers it); a name no static modifier has removes nothing, so a removal never fails closed (old saves' cleanups
# remove retired modifiers).
REMOVE_MODIFIER_EFFECTS = ("remove_modifier", "remove_enactment_modifier")
# The effects that apply a modifier to one culture or religion: by kind whatever the modifier (effects.log: "Other
# than the required culture argument, this effect has the same syntax as add_modifier").
KIND_MODIFIER_EFFECTS = ("add_culture_acceptance_modifier", "add_culture_standard_of_living_modifier",
                         "add_religion_standard_of_living_modifier", "add_fervor_target_modifier")
# A modifier type acts by kind of people when its name holds one of these words (split at `_`):
KIND_TOKENS = frozenset({
    # by culture or religion: the `*_culture_*` and `*_religion_*` families (a culture's or a religion's acceptance,
    # standard of living, movement support; same-religion diplomacy and trade; a bloc forcing a culture or religion)
    "culture", "cultures", "cultural", "religion", "religions", "religious",
    # a people's standing: acceptance by heritage, language, homeland, primary culture, state religion, by status
    "acceptance", "discrimination", "discriminated",
    # changing who people are (`assim`: the mod's colonial empires' script-only `country_colonial_assim_effectiveness_add`,
    # which its script reads to convert a colony's peoples)
    "assimilation", "assim", "conversion",
    # a people's land and heritage (non-homeland mortality, homeland creation and removal)
    "homeland", "homelands", "heritage",
    # the minorities' movements and violence against them; imposing a bloc's citizenship law
    "minority", "minorities", "citizenship",
    # hereditary castes (lawgroup_caste_hegemony's strata, by birth)
    "caste", "brahmins", "kshatriyas", "vaishyas", "shudras", "dalit",
})
# ... or one of the acceptance statuses (wages, votes, birth rate, radicalism, jobs by status; `full_acceptance` and
# `cultural_erasure` are caught by their words above) ...
KIND_STATUSES = ("violent_hostility", "open_prejudice", "second_rate_citizen")
# ... or begins with the Edo hereditary strata's or a culture's fervor (the national awakening of one culture) ...
KIND_PREFIXES = ("country_strata_", "country_fervor_target_")
# ... or is one culture's or religion's standard of living (`state_<culture or religion>_standard_of_living_add`),
# or support for one people's movement: a nationalist one, a pan-national one (`movement_german_national`: the German
# cultures' pops), a slave revolt (one an enslaved culture) ...
KIND_SOL = re.compile(r"^state_(.+)_standard_of_living_add$")
KIND_NATIONALIST = re.compile(r"pop_support_movement_(?:.+_national(?:ist)?|slave_revolt)_")
# ... or acts on the enslaved as people (their deaths, births, living standard, political voice, confinement): the
# slavery laws enslave by acceptance (`enslave_discriminated_farm_workers`), so they are a standing as the acceptance
# statuses are. Their employment and investment are economic and stay general (#2262's review; a judgment).
KIND_SLAVES = re.compile(r"(?:^|_)slaves_(?:mortality|fertility|standard_of_living|expected_sol|pol_str|voting_power|"
                         r"internal_migration|mass_migration)")
# A law's enactment chance or speed acts by kind exactly when the law does (its group, `law_tables`), whatever words
# its name holds (`law_ministry_of_culture`'s does not; `law_multicultural`'s does).
KIND_ENACTMENT = re.compile(r"^country_enactment_(?:success_chance|speed)_(law_.+)_(?:add|mult)$")
# General although their names hold one of the words: none acts on a people.
GENERAL_PREFIXES = (
    "power_bloc_invite_acceptance_",  # a country's acceptance of an invitation to a power bloc: diplomacy
    "country_institution_",           # an institution's cost and investment ceiling (its own effects are its own)
)
GENERAL_TYPES = frozenset({
    # the mod's Cultural Hegemony: a country's soft power abroad, no people singled out
    "country_cultural_hegemony_art_mult", "country_cultural_program_max_funding_add", "country_cultural_pull_add",
    "country_cultural_pull_mult", "country_gm_monument_cultural_pull_mult",
    "country_rlit_cultural_prestige_add",  # prestige from a country's literature
    # the mod's subjugation channels: a country's leverage over a subject country, by channel
    "country_subjugation_cultural_strength_add", "country_subjugation_religious_strength_add",
    "country_te_budget_expense_culture_add",  # a budget line
    "state_war_support_monthly_add_religion",  # war support from the Devout's clout, paid by every state
    # the mod's culture merge speed: every running merge of the country at once, none chosen. Left general on the
    # owner's ruling of 2026-11-07 as the memory notes paraphrase it (merging into a shared identity is not targeting;
    # no quote is on file, #2262's review). Marking it would also mark the education law group (Public Schools +10%).
    "country_culture_merge_speed_mult",
})
# Not a line of the modifier: its icon and the engine's display keys.
MODIFIER_NON_LINES = {"icon", "name", "desc", "hidden", "decaying"}

# --- entities an action starts (#2262's review) ---
# The effects that start another entity with script or modifiers of its own: (its directory under common/ and its
# table in vanilla_parsed/common, the block key that names it, or None for the bare value). What the entity runs
# (`immediate`, `effect`, every `on_*` block, a journal entry's `modifiers_while_active`) is read as a definition the
# action reaches, under the action's rules (a journal entry's conditions too, JE_TRIGGERS: they decide when what it
# runs runs, #2277's review); its modifier blocks (every block whose key holds `modifier`, and a
# building's production methods') are read as an added modifier's lines. An entity named through a scope or a
# variable, or one neither the mod nor the snapshot defines, fails closed (`v_unresolved`).
ENTITY_STARTS = {
    "add_journal_entry": ("journal_entries", "type"),
    "add_contextless_journal_entry": ("journal_entries", None),
    "add_decree": ("decrees", None),
    "replace_decree": ("decrees", "to"),
    "add_trait": ("character_traits", None),
    "add_amendment": ("amendments", "type"),
    "set_ig_trait": ("interest_group_traits", None),
    "add_state_trait": ("state_traits", None),
    "create_building": ("buildings", "building"),
    "activate_production_method": ("production_methods", "production_method"),
    "set_institution_investment_level": ("institutions", "institution"),
    "change_institution_investment_level": ("institutions", "institution"),
}
# the snapshot's table for each entity directory, where it has one
ENTITY_VANILLA = {"journal_entries": "journal_entries.json", "decrees": "decrees.json",
                  "character_traits": "character_traits.json", "amendments": "amendments.json",
                  "interest_group_traits": "interest_group_traits.json", "buildings": "buildings.json",
                  "production_methods": "pms.json", "institutions": "institutions.json",
                  "scripted_buttons": "scripted_buttons.json", "scripted_progress_bars": "scripted_progress_bars.json"}
ENTITY_SCRIPT = re.compile(r"^(?:immediate|effect|on_[a-z_]+|modifiers_while_active)$")
# A journal entry, a scripted button and a scripted progress bar an action starts are read whole (#2277's second review):
# since vanilla 1.15 a journal entry's ends are its `outcome` blocks (`trigger`, `effect`, `effect_all_involved`), and
# what decides them is its `current_value`, `goal_add_value`, `is_progressing`, its bar's progress and its buttons
# (`scripted_button`, `scripted_progress_bar`, each followed). Only these cosmetic fields are left out.
WHOLE_ENTITIES = ("journal_entries", "scripted_buttons", "scripted_progress_bars")
ENTITY_COSMETIC = {"icon", "group", "name", "desc", "short_desc", "second_desc", "status_desc", "progress_desc",
                   "activation_description", "how_tutorial", "why_tutorial", "map_color", "map_color_second",
                   "map_tooltip", "widget", "highlight", "progress_texture", "glow_texture", "glow_line_texture",
                   "background_texture", "left_icon", "right_icon", "marker", "tags"}
# a journal entry's fields that name another entity it runs
ENTITY_LINKS = {"scripted_button": "scripted_buttons", "scripted_progress_bar": "scripted_progress_bars"}

_TOKEN_RE = re.compile(r'"[^"\n]*"|[{}]|\?=|[<>!=]=?|[^\s{}<>!=?"]+')
_OPS = {"=", "?=", "<", ">", "<=", ">=", "!="}


@dataclass
class Node:
    key: str | None
    op: str | None
    value: object  # str or list[Node]
    line: int


@dataclass
class Flag:
    file: str
    line: int
    rule: str  # a, b or c and its form; v_ for a vanilla name, m_ for a modifier, that cannot be read
    definition: str
    message: str
    exemption: dict | None = None


# The flags the owner has allowed (the owner, 2026-12-02: "The false positives aren't terrible if we can mark them as
# reviewed, so rare over-firing is not a problem, but if it is tuned to what we have but over fires on many new cases,
# we'll start ignoring it by habit, and then it is no longer useful."). No comment in a script file suppresses a flag:
# a marker beside the code is the easiest thing to add by habit. An allowed flag is listed here instead, one place the
# report prints in full. Each entry is a dict of OWNER_ALLOWED_FIELDS: the flag's definition (or entity, `<type>:<name>`),
# its rule's code, its file, a phrase of its message (`says`, so a new flag of the same rule in the same definition is
# not let through with it), the reason in a sentence, the date (YYYY-MM-DD) and the owner's words that allowed it,
# quoted. A listed flag is reported as reviewed and does not fail `--strict`; an entry without each field, without a
# quoted sentence of the owner's and a date, or that matches no live flag, fails it (`Stale`), so no exemption lingers.
# test_pa_identity_audit.py names the entries too (EXPECTED_OWNER_ALLOWED), so one is added on purpose, in both places.
OWNER_ALLOWED: tuple[dict, ...] = ()
OWNER_ALLOWED_FIELDS = ("definition", "rule", "file", "says", "reason", "date", "owner")
_QUOTED = re.compile(r'["\u201c][^"\u201d]{12,}["\u201d]')
_DATE = re.compile(r"^20\d\d-[01]\d-[0-3]\d$")


@dataclass
class Stale:
    """A OWNER_ALLOWED entry that fails: it matches no live flag, or lacks a field, a date or the owner's words."""
    file: str
    line: int
    tag: str


def reviewed_problems(entry: dict) -> list[str]:
    """What is wrong with one OWNER_ALLOWED entry; empty when it is whole."""
    out = [f"no `{k}`" for k in OWNER_ALLOWED_FIELDS if not isinstance(entry.get(k), str) or not entry[k].strip()]
    out += [f"an unknown field `{k}`" for k in entry if k not in OWNER_ALLOWED_FIELDS]
    if isinstance(entry.get("date"), str) and entry["date"].strip() and not _DATE.match(entry["date"]):
        out.append("`date` is not YYYY-MM-DD")
    if isinstance(entry.get("owner"), str) and entry["owner"].strip() and not _QUOTED.search(entry["owner"]):
        out.append("`owner` quotes no sentence of the owner's")
    return out


def apply_reviewed(flags: list[Flag], entries) -> list[Stale]:
    """Mark each flag a whole entry allows (its definition, rule and file, its message holding `says`) as reviewed;
    return the entries that fail."""
    stale = []
    for entry in entries:
        who = f"{entry.get('definition', '?')} [{entry.get('rule', '?')}]"
        problems = reviewed_problems(entry)
        if problems:
            stale.append(Stale(str(entry.get("file", "?")), 0, f"{who}: " + "; ".join(problems)))
            continue
        hits = [f for f in flags if (f.definition, f.rule, f.file) == (entry["definition"], entry["rule"],
                                                                         entry["file"]) and entry["says"] in f.message]
        if not hits:
            stale.append(Stale(entry["file"], 0, f"{who}: matches no flag (remove the entry)"))
        for f in hits:
            f.exemption = {"date": entry["date"], "rationale": entry["reason"], "owner": entry["owner"]}
    return stale


@dataclass(frozen=True)
class Site:
    """Where a chain of calls leaves the mod for vanilla: the mod's definition, its file and line, and the vanilla name
    it calls. A flag in vanilla's text is put here, since vanilla's text cannot be changed."""
    definition: str
    file: str
    line: int
    callee: str


@dataclass
class AuditResult(_AuditResult):
    flags: list[Flag] = field(default_factory=list)
    definitions_read: int = 0
    roots: int = 0
    vanilla_read: int = 0
    modifiers_read: int = 0
    entities_read: int = 0
    # definitions a state action reaches for its availability or price alone, read under that rule
    gates_read: int = 0
    law_groups: dict = field(default_factory=dict)
    # a flag is reviewed only by an entry of OWNER_ALLOWED (`apply_reviewed`), never by a comment in script


def _tokens(text: str) -> list[tuple[str, int]]:
    out = []
    for n, raw in enumerate(text.splitlines(), 1):
        content = re.sub(r'"[^"\n]*"', lambda m: m.group(0).replace("#", "\0"), raw)
        idx = content.find("#")
        if idx >= 0:
            content = content[:idx]
        content = content.replace("\0", "#")
        out.extend((tok, n) for tok in _TOKEN_RE.findall(content))
    return out


def parse(text: str) -> list[Node]:
    """The file's top-level nodes. A stray closing brace at the top level is passed over, as the engine reads past it,
    so no definition after one is hidden from the audit."""
    toks = _tokens(text.lstrip("﻿"))
    pos = 0

    def block() -> list[Node]:
        nonlocal pos
        nodes: list[Node] = []
        while pos < len(toks):
            tok, line = toks[pos]
            if tok == "}":
                pos += 1
                return nodes
            if tok == "{":
                pos += 1
                nodes.append(Node(None, None, block(), line))
                continue
            if pos + 1 < len(toks) and toks[pos + 1][0] in _OPS:
                op = toks[pos + 1][0]
                pos += 2
                if pos < len(toks) and toks[pos][0] == "{":
                    pos += 1
                    nodes.append(Node(tok, op, block(), line))
                elif pos < len(toks):
                    nodes.append(Node(tok, op, toks[pos][0], line))
                    pos += 1
                continue
            nodes.append(Node(None, None, tok, line))
            pos += 1
        return nodes

    top: list[Node] = []
    while pos < len(toks):
        top.extend(block())
    return top


def walk(nodes, ancestors=()):
    """Every node under `nodes`, with the chain of blocks above it."""
    for n in nodes:
        yield n, ancestors
        if isinstance(n.value, list):
            yield from walk(n.value, ancestors + (n,))


def walk_skip(nodes, skip: set, ancestors=()):
    """`walk` without the nodes whose ids are in `skip`, or what they hold."""
    for n in nodes:
        if id(n) in skip:
            continue
        yield n, ancestors
        if isinstance(n.value, list):
            yield from walk_skip(n.value, skip, ancestors + (n,))


def _words(nodes) -> set[str]:
    out = set()
    for n, _ in walk(nodes):
        if n.key:
            out.add(n.key)
        if isinstance(n.value, str):
            out.add(n.value)
    return out


def _keys_from_json(path: str) -> set[str]:
    try:
        with open(path, encoding="utf-8") as fh:
            return set(json.load(fh))
    except (OSError, ValueError):
        return set()


def _top_keys(mod_path: str, sub: str) -> dict[str, list[Node]]:
    out = {}
    root = os.path.join(mod_path, sub)
    if not os.path.isdir(root):
        return out
    for base, _dirs, files in os.walk(root):
        for fname in sorted(files):
            if fname.endswith(".txt"):
                with open(os.path.join(base, fname), encoding="utf-8-sig", errors="replace") as fh:
                    for n in parse(fh.read()):
                        if n.key and isinstance(n.value, list):
                            out[n.key] = n.value
    return out


def _top_nodes(mod_path: str, sub: str, with_files: bool = False) -> list:
    """Every top-level block of every file under `sub`, its name with any `INJECT:`/`REPLACE:` prefix removed, each
    copy kept; with `with_files`, each as (its file relative to the mod, the node)."""
    out: list = []
    root = os.path.join(mod_path, sub)
    if not os.path.isdir(root):
        return out
    for base, dirs, files in os.walk(root):
        dirs.sort()
        for fname in sorted(files):
            if fname.endswith(".txt"):
                path = os.path.join(base, fname)
                with open(path, encoding="utf-8-sig", errors="replace") as fh:
                    for n in parse(fh.read()):
                        if n.key and isinstance(n.value, list):
                            node = Node(MERGE_PREFIX.sub("", n.key), n.op, n.value, n.line)
                            out.append((os.path.relpath(path, mod_path), node) if with_files else node)
    return out


def identity_keys(mod_path: str, vanilla_dir: str) -> set[str]:
    """The names of a kind of people: every culture and religion, and every discrimination trait and trait group (a
    heritage, a language, a tradition, `heritage_group_east_asian`: a named people as surely as a culture's key)."""
    keys = _keys_from_json(os.path.join(vanilla_dir, "common", "cultures.json"))
    keys |= _keys_from_json(os.path.join(vanilla_dir, "common", "religions.json"))
    keys |= set(_top_keys(mod_path, "common/cultures")) | set(_top_keys(mod_path, "common/religions"))
    try:
        with open(os.path.join(vanilla_dir, "common", "discrimination_traits.json"), encoding="utf-8") as fh:
            for name, body in json.load(fh).items():
                keys.add(name)
                val = body[1] if isinstance(body, list) and len(body) == 2 else body
                group = val.get("trait_group") if isinstance(val, dict) else None
                if isinstance(group, list) and len(group) == 2 and isinstance(group[1], str):
                    keys.add(group[1])
    except (OSError, ValueError):
        pass
    for node in _top_nodes(mod_path, "common/discrimination_traits"):
        keys.add(node.key)
        keys |= {c.value for c in node.value if c.key == "trait_group" and isinstance(c.value, str)}
    keys |= {n.key for n in _top_nodes(mod_path, "common/discrimination_trait_groups")}
    return keys


def acts_by_kind(name: str, keys: set[str], laws: set[str] = frozenset()) -> str | None:
    """Why a modifier type acts by kind of people (a word, a status, a family), or None when it is general. `keys` are
    the culture and religion keys, `laws` the laws of the groups that act by kind (`law_tables`)."""
    m = KIND_ENACTMENT.match(name)
    if m:
        return f"the enactment of {m.group(1)}" if m.group(1) in laws else None
    if name in GENERAL_TYPES or name.startswith(GENERAL_PREFIXES):
        return None
    hit = sorted(set(name.split("_")) & KIND_TOKENS)
    if hit:
        return hit[0]
    for status in KIND_STATUSES:
        if status in name:
            return status
    for prefix in KIND_PREFIXES:
        if name.startswith(prefix):
            return prefix.rstrip("_")
    m = KIND_SOL.match(name)
    if m and m.group(1) in keys:
        return f"the standard of living of {m.group(1)}"
    if KIND_NATIONALIST.search(name):
        return "a people's movement"
    if KIND_SLAVES.search(name):
        return "the enslaved"
    return None


def _modifier_lines(nodes) -> list[str]:
    return [n.key for n in nodes if n.key and n.key not in MODIFIER_NON_LINES]


# The acts a law's script does by kind of people whatever selects them (a culture's acceptance or standard of living,
# a conversion, a homeland or primary culture removed, a mass migration of a culture)
LAW_KIND_ACTS = KIND_MODIFIER_EFFECTS + ("add_acceptance", "change_pop_culture", "change_pop_religion",
                                         "convert_population", "remove_homeland", "remove_primary_culture",
                                         "create_mass_migration")


def _script_act_by_kind(nodes, defs: dict, callable_names: set, cache: dict, depth: int = 0) -> str | None:
    """The first act on people by kind in a law's script and what it calls (a mod or vanilla scripted effect, followed
    with its own calls): an act LAW_KIND_ACTS names, an act on pops (POP_SCOPE_ACTS, ARG_ACTS) with a culture or
    religion argument or chosen by a limit that tests a kind or standing (slavery's `enslave_discriminated_farm_workers`:
    `change_poptype` on pops below an acceptance, not of a primary culture). A read of the country's own culture for a
    name or a flavor (a monarchy's titles) is not an act. None when there is none."""
    for n, anc in walk(nodes):
        k = n.key or ""
        if k in LAW_KIND_ACTS:
            return f"`{k}`"
        if k in POP_SCOPE_ACTS or k.startswith(ARG_ACTS):
            if isinstance(n.value, list) and any(c.key in ("culture", "religion") for c in n.value):
                return f"`{k}` with a culture or religion"
            for lim, _i in _limits_above(anc):
                for n2, _a in walk(lim.value):
                    if _identity_test(n2.key, standing=True) or (n2.key in callable_names and depth < 6):
                        return f"`{k}` on pops chosen by `{n2.key}`"
        if depth < 6:
            for w in (n.key, n.value if isinstance(n.value, str) else None):
                if w in callable_names:
                    if w not in cache:
                        cache[w] = None
                        for c in [w, *_copies(defs, w)]:
                            body = defs[c][2].value
                            found = _script_act_by_kind(body if isinstance(body, list) else [], defs, callable_names,
                                                        cache, depth + 1)
                            if found:
                                cache[w] = f"{w}: {found}"
                                break
                    if cache[w]:
                        return cache[w]
    return None


def law_tables(mod_path: str, vanilla_dir: str, keys: set[str], defs: dict | None = None,
               group_out: dict | None = None) -> tuple[set[str], dict[str, str]]:
    """(the laws of every group that acts by kind, {group: why}): the hand list's groups, every group one of whose
    laws' `modifier` block holds a modifier type that acts by kind, and every group one of whose laws' script (its
    `on_activate`, `on_deactivate` and every other `on_*` block, and the scripted effects they call, the mod's and
    vanilla's: `defs`, loaded when not given) acts on people by kind (`_script_act_by_kind`). Vanilla's laws and the
    mod's, an `INJECT:` into a vanilla law included."""
    group_of: dict[str, str] = {}
    lines_of: dict[str, list[str]] = {}
    script_of: dict[str, list[Node]] = {}
    try:
        import vanilla_parsed
        with open(os.path.join(vanilla_dir, "common", "laws.json"), encoding="utf-8") as fh:
            raw = vanilla_parsed.decode(json.load(fh))
    except (OSError, ValueError, ImportError):
        raw = {}
    for name, body in raw.items():
        val = body[1] if isinstance(body, tuple) else body
        if not isinstance(val, dict):
            continue
        node = Node(name, "=", _vnodes(val), 0)
        for c in node.value:
            if c.key == "group" and isinstance(c.value, str):
                group_of[name] = c.value
            if c.key == "modifier" and isinstance(c.value, list):
                lines_of.setdefault(name, []).extend(_modifier_lines(c.value))
            if c.key and c.key.startswith("on_") and isinstance(c.value, list):
                script_of.setdefault(name, []).append(c)
    for node in _top_nodes(mod_path, "common/laws"):
        for c in node.value:
            if c.key == "group" and isinstance(c.value, str):
                group_of[node.key] = c.value
            if c.key == "modifier" and isinstance(c.value, list):
                lines_of.setdefault(node.key, []).extend(_modifier_lines(c.value))
            if c.key and c.key.startswith("on_") and isinstance(c.value, list):
                script_of.setdefault(node.key, []).append(c)
    groups = {g: "by hand" for g in IDENTITY_LAW_GROUPS}
    for law, lines in sorted(lines_of.items()):
        group = group_of.get(law)
        if not group or group in groups:
            continue
        kinds = [ln for ln in lines if acts_by_kind(ln, keys)]
        if kinds:
            groups[group] = f"{law}: {kinds[0]}"
    if script_of:
        if defs is None:
            defs = load_definitions(mod_path)
            merge_vanilla(defs, mod_path, vanilla_dir)
        callable_names = {n for n, (k, _f, _d) in defs.items() if k in ("effect", "trigger")}
        cache: dict = {}
        for law, blocks in sorted(script_of.items()):
            group = group_of.get(law)
            if not group or group in groups:
                continue
            for blk in blocks:
                found = _script_act_by_kind(blk.value, defs, callable_names, cache)
                if found:
                    groups[group] = f"{law} {blk.key}: {found}"
                    break
    laws = {law for law, g in group_of.items() if g in groups}
    if group_out is not None:
        group_out.update(group_of)
    return laws, groups


MERGE_PREFIX = re.compile(r"^(?:TRY_)?(?:INJECT|REPLACE)(?:_OR_CREATE)?:")


def load_definitions(mod_path: str) -> dict[str, tuple[str, str, Node]]:
    """name -> (kind, file, node) for the mod's scripted effects, triggers, values, scripted GUIs and events. A name
    defined more than once (a second copy, or an `INJECT:`/`REPLACE:` of it) keeps each further copy as `name#2`,
    `name#3`, ..., which the reach visits with the name and the checks read, so no copy goes unread whichever one the
    engine keeps."""
    defs: dict[str, tuple[str, str, Node]] = {}
    for sub, kind in list(DEF_DIRS.items()) + [("events", "event")]:
        root = os.path.join(mod_path, sub)
        if not os.path.isdir(root):
            continue
        for base, dirs, files in os.walk(root):
            dirs.sort()
            for fname in sorted(files):
                if not fname.endswith(".txt"):
                    continue
                path = os.path.join(base, fname)
                rel = os.path.relpath(path, mod_path)
                with open(path, encoding="utf-8-sig", errors="replace") as fh:
                    for n in parse(fh.read()):
                        if n.key and (isinstance(n.value, list) or kind == "value") and n.key != "namespace":
                            name = MERGE_PREFIX.sub("", n.key)
                            key, k = name, 1
                            while key in defs:
                                k += 1
                                key = f"{name}#{k}"
                            defs[key] = (kind, rel, n)
    return defs


# --- vanilla through the snapshot -------------------------------------------------------------------------------------

def _vnodes(value) -> list[Node] | str:
    """A snapshot value (vanilla_parsed's decoded parse: `(op, value)` tuples, a repeated key's list of them, a list of
    bare items or blocks) as the audit's nodes. The snapshot keeps no line numbers: every node's line is 0."""
    if isinstance(value, dict):
        out: list[Node] = []
        for k, v in value.items():
            if isinstance(v, tuple):
                out.append(Node(k, v[0], _vnodes(v[1]), 0))
            elif isinstance(v, list) and v and all(isinstance(x, tuple) for x in v):
                out.extend(Node(k, x[0], _vnodes(x[1]), 0) for x in v)
            else:
                out.append(Node(k, "=", _vnodes(v), 0))
        return out
    if isinstance(value, list):
        out = []
        for x in value:
            if isinstance(x, dict) and len(x) == 1:
                out.extend(_vnodes(x))  # a keyed entry of a mixed list, as written
            elif isinstance(x, (dict, list)):
                out.append(Node(None, None, _vnodes(x), 0))
            else:
                out.append(Node(None, None, str(x), 0))
        return out
    return str(value)


def _stamp(paths) -> tuple:
    out = []
    for p in paths:
        try:
            st = os.stat(p)
            out.append((p, st.st_mtime_ns, st.st_size))
        except OSError:
            out.append((p, None, None))
    return tuple(out)


_VANILLA_CACHE: dict = {}


def load_vanilla_definitions(vanilla_dir: str) -> list[tuple[str, str, str, Node]]:
    """[(name, kind, file, node)] for vanilla's scripted effects, scripted triggers and script values, from the
    snapshot; `file` is the definition's path under the game's root (`common/scripted_effects/<file>`), or the
    directory for a script value (the snapshot keeps no file for one). Cached by the snapshot files' stamps."""
    import vanilla_parsed

    manifest = vanilla_parsed.read_manifest(vanilla_dir) or {}
    files = [os.path.join(vanilla_dir, info["file"]) for info in (manifest.get("lookup_types") or {}).values()]
    files.append(os.path.join(vanilla_dir, VANILLA_VALUES[0]))
    key = (os.path.abspath(vanilla_dir), _stamp(files))
    if key in _VANILLA_CACHE:
        return _VANILLA_CACHE[key]
    out: list[tuple[str, str, str, Node]] = []
    for etype, kind, sub in VANILLA_LOOKUPS:
        for name, entry in (vanilla_parsed.load_lookup(etype, vanilla_dir, manifest=manifest) or {}).items():
            body = entry["body"]
            op, val = body if isinstance(body, tuple) else ("=", body)
            out.append((name, kind, f"{sub}/{entry['file']}", Node(name, op, _vnodes(val), 0)))
    try:
        with open(os.path.join(vanilla_dir, VANILLA_VALUES[0]), encoding="utf-8") as fh:
            values = vanilla_parsed.decode(json.load(fh))
    except (OSError, ValueError):
        values = {}
    for name, body in values.items():
        op, val = body if isinstance(body, tuple) else ("=", body)
        node = Node(name, op, _vnodes(val), 0)
        out.append((name, "value", VANILLA_VALUES[1], node))
    _VANILLA_CACHE.clear()
    _VANILLA_CACHE[key] = out
    return out


def merge_vanilla(defs: dict, mod_path: str, vanilla_dir: str) -> set[str]:
    """Add vanilla's definitions to `defs` (a name the mod also defines as a further copy, `name#k`), leaving out those
    of a file the mod replaces (the same path under the mod). Returns the keys added."""
    added: set[str] = set()
    for name, kind, rel, node in load_vanilla_definitions(vanilla_dir):
        if rel.endswith(".txt") and os.path.exists(os.path.join(mod_path, rel)):
            continue
        key, k = name, 1
        while key in defs:
            k += 1
            key = f"{name}#{k}"
        defs[key] = (kind, "vanilla:" + rel, node)
        added.add(key)
    return added


_ENGINE_CACHE: dict = {}


def engine_names(repo: str = REPO) -> set[str]:
    """The engine's effects, triggers, iterators and links, from the committed summaries of its docs."""
    paths = [os.path.join(repo, p) for p in ENGINE_SUMMARIES]
    key = _stamp(paths)
    if key not in _ENGINE_CACHE:
        names: set[str] = set()
        for p in paths:
            try:
                with open(p, encoding="utf-8") as fh:
                    for line in fh:
                        parts = line.split("|")
                        if len(parts) > 2 and not line.startswith("#"):
                            names.add(parts[1].strip())
            except OSError:
                pass
        _ENGINE_CACHE.clear()
        _ENGINE_CACHE[key] = names
    return _ENGINE_CACHE[key]


_LINK_CACHE: dict = {}


def scope_links(repo: str = REPO) -> set[str]:
    """The engine's links from one scope to another (`capital`, `state_region`, `ruler`, `leader`, ...: a link whose
    target is a scope, not a value), from the committed summary of its docs, less NOT_SCOPE_LINKS."""
    path = os.path.join(repo, ENGINE_SUMMARIES[2])
    key = _stamp([path])
    if key not in _LINK_CACHE:
        names: set[str] = set()
        try:
            with open(path, encoding="utf-8") as fh:
                for line in fh:
                    parts = line.split("|")
                    if len(parts) > 3 and parts[0] and not line.startswith("#") and parts[2].strip() and \
                            not parts[2].startswith("value") and parts[2].strip() != "flag":
                        names.add(parts[1].strip())
        except OSError:
            pass
        _LINK_CACHE.clear()
        _LINK_CACHE[key] = (names | {"prev", "PREV", "from"}) - NOT_SCOPE_LINKS
    return _LINK_CACHE[key]


# --- static modifiers ---------------------------------------------------------------------------------------------------

_STATIC_CACHE: dict = {}


def load_static_modifiers(mod_path: str, vanilla_dir: str) -> dict[str, list[tuple[str, list[str]]]]:
    """name -> [(source, the modifier's lines)] for every copy of a static modifier: the mod's
    `common/static_modifiers/` (an `INJECT:`/`REPLACE:` a copy of its own) and vanilla's through the snapshot."""
    out: dict[str, list[tuple[str, list[str]]]] = {}
    for node in _top_nodes(mod_path, "common/static_modifiers"):
        out.setdefault(node.key, []).append(("common/static_modifiers", _modifier_lines(node.value)))
    path = os.path.join(vanilla_dir, "common", "modifiers.json")
    key = _stamp([path])
    if key not in _STATIC_CACHE:
        try:
            with open(path, encoding="utf-8") as fh:
                raw = json.load(fh)
        except (OSError, ValueError):
            raw = {}
        table = {}
        for name, body in raw.items():
            val = body[1] if isinstance(body, list) and len(body) == 2 else body
            if isinstance(val, dict):
                table[name] = [k for k in val if k not in MODIFIER_NON_LINES]
        _STATIC_CACHE.clear()
        _STATIC_CACHE[key] = table
    for name, lines in _STATIC_CACHE[key].items():
        out.setdefault(name, []).append(("vanilla:common/static_modifiers", lines))
    return out


def _signed_cost(line: str, value) -> bool:
    """Whether a modifier's line is a cost to the government: a COST_TYPES line of COST_SIGN's sign (a plain number)."""
    if line not in COST_SIGN or not isinstance(value, str):
        return False
    try:
        return float(value) * COST_SIGN[line] > 0
    except ValueError:
        return False


def cost_modifiers(mod_path: str, vanilla_dir: str) -> set[str]:
    """The static modifiers that are a price: every line of every copy (the mod's, and vanilla's through the snapshot)
    one of COST_TYPES, of the sign the government pays (COST_SIGN). A modifier with any other line, or a line of the
    other sign (a reward: authority given back, legitimacy or approval gained), is not."""
    copies: dict[str, list[bool]] = {}
    for node in _top_nodes(mod_path, "common/static_modifiers"):
        lines = [c for c in node.value if c.key and c.key not in MODIFIER_NON_LINES]
        copies.setdefault(node.key, []).append(bool(lines) and all(_signed_cost(c.key, c.value) for c in lines))
    try:
        with open(os.path.join(vanilla_dir, "common", "modifiers.json"), encoding="utf-8") as fh:
            raw = json.load(fh)
    except (OSError, ValueError):
        raw = {}
    for name, body in raw.items():
        val = body[1] if isinstance(body, list) and len(body) == 2 else body
        if isinstance(val, dict):
            lines = [(k, v[1] if isinstance(v, list) and len(v) == 2 else v) for k, v in val.items()
                     if k not in MODIFIER_NON_LINES]
            copies.setdefault(name, []).append(bool(lines) and all(_signed_cost(k, v) for k, v in lines))
    return {name for name, oks in copies.items() if oks and all(oks)}


_ENTITY_CACHE: dict = {}


def _modifier_block_lines(nodes) -> list[str]:
    """Every line of a modifier block, nested blocks' included (a building's `workforce_scaled`, `level_scaled`)."""
    return [n.key for n, _anc in walk(nodes) if n.key and not isinstance(n.value, list)
            and n.key not in MODIFIER_NON_LINES]


class EntityTable:
    """The entities an action can start (ENTITY_STARTS), read on demand: the mod's own under `common/<dir>/` and
    vanilla's through the snapshot. `ensure` adds an entity a reach meets to the definitions as `<dir>:<name>` (each
    further copy `#k`): its script blocks as the definition's body, its modifier blocks' lines in `lines`."""

    def __init__(self, mod_path: str, vanilla_dir: str, defs: dict, vanilla: set):
        self.mod_path, self.vanilla_dir, self.defs, self.vanilla = mod_path, vanilla_dir, defs, vanilla
        self.tables: dict[str, dict[str, list[tuple[str, Node]]]] = {}
        self.lines: dict[str, list[str]] = {}
        self.read: set[str] = set()
        self.pm_groups: dict[str, list[str]] | None = None
        # entity key -> {(the mod's definition that starts it, its file, its line)}
        self.started_by: dict[str, set] = {}

    def _table(self, etype: str) -> dict[str, list[tuple[str, Node]]]:
        if etype in self.tables:
            return self.tables[etype]
        out: dict[str, list[tuple[str, Node]]] = {}
        for rel, node in _top_nodes(self.mod_path, f"common/{etype}", with_files=True):
            out.setdefault(node.key, []).append((rel, node))
        vfile = ENTITY_VANILLA.get(etype)
        if vfile:
            path = os.path.join(self.vanilla_dir, "common", vfile)
            key = (path, _stamp([path]))
            if key not in _ENTITY_CACHE:
                import vanilla_parsed
                try:
                    with open(path, encoding="utf-8") as fh:
                        raw = vanilla_parsed.decode(json.load(fh))
                except (OSError, ValueError):
                    raw = {}
                table = {}
                for name, body in raw.items():
                    op, val = body if isinstance(body, tuple) else ("=", body)
                    table[name] = Node(name, op, _vnodes(val), 0)
                _ENTITY_CACHE[key] = table
            for name, node in _ENTITY_CACHE[key].items():
                out.setdefault(name, []).append((f"vanilla:common/{etype}", node))
        self.tables[etype] = out
        return out

    def ensure(self, etype: str, name: str) -> str | None:
        """The definitions' key of the entity, added on first sight; None when nothing defines it."""
        key = f"{etype}:{name}"
        if key in self.defs:
            return key
        copies = self._table(etype).get(name)
        if not copies:
            return None
        for k, (rel, node) in enumerate(copies, 1):
            ck = key if k == 1 else f"{key}#{k}"
            body = node.value if isinstance(node.value, list) else []
            if etype in WHOLE_ENTITIES:
                script = [c for c in body if c.key and c.key not in ENTITY_COSMETIC]
            else:
                script = [c for c in body if c.key and ENTITY_SCRIPT.match(c.key)]
            lines = [ln for c in body if c.key and "modifier" in c.key and c.key not in (
                "modifiers_while_active", "scaling_modifiers_while_active")
                and isinstance(c.value, list) for ln in _modifier_block_lines(c.value)]
            if etype == "buildings":
                lines += self._building_pm_lines(body)
            self.defs[ck] = ("entity", rel, Node(key, "=", script, node.line))
            self.lines[ck] = lines
            if rel.startswith("vanilla:"):
                self.vanilla.add(ck)
        self.read.add(key)
        return key

    def _building_pm_lines(self, body) -> list[str]:
        """Every line of every production method a building's groups hold (any of them can be the one in use)."""
        out = []
        pm_groups = self._pm_groups()
        for c in body:
            if c.key == "production_method_groups" and isinstance(c.value, list):
                for g in c.value:
                    gname = g.value if isinstance(g.value, str) else None
                    for pm in pm_groups.get(gname, ()):
                        for _rel, node in self._table("production_methods").get(pm, ()):
                            for blk in node.value if isinstance(node.value, list) else []:
                                if blk.key and "modifier" in blk.key and isinstance(blk.value, list):
                                    out += _modifier_block_lines(blk.value)
        return out

    def _pm_groups(self) -> dict[str, list[str]]:
        if self.pm_groups is not None:
            return self.pm_groups
        out: dict[str, list[str]] = {}
        path = os.path.join(self.vanilla_dir, "common", "pm_groups.json")
        try:
            import vanilla_parsed
            with open(path, encoding="utf-8") as fh:
                raw = vanilla_parsed.decode(json.load(fh))
        except (OSError, ValueError):
            raw = {}
        for name, body in raw.items():
            node = Node(name, "=", _vnodes(body[1] if isinstance(body, tuple) else body), 0)
            for c in node.value if isinstance(node.value, list) else []:
                if c.key == "production_methods" and isinstance(c.value, list):
                    out.setdefault(name, []).extend(x.value for x in c.value if isinstance(x.value, str))
        for node in _top_nodes(self.mod_path, "common/production_method_groups"):
            for c in node.value:
                if c.key == "production_methods" and isinstance(c.value, list):
                    out.setdefault(node.key, []).extend(x.value for x in c.value if isinstance(x.value, str))
        self.pm_groups = out
        return out


def _entity_names(n: Node, argd: dict) -> list[str | None]:
    """The names of the entities an ENTITY_STARTS effect starts; None for one named through a scope or a variable."""
    etype, arg = ENTITY_STARTS[n.key]
    if arg is None:
        raw = [n.value] if isinstance(n.value, str) else [c.value for c in n.value if c.key in ("type", "name")
                                                          and isinstance(c.value, str)]
    else:
        raw = [c.value for c in n.value if c.key == arg and isinstance(c.value, str)] if isinstance(n.value, list) \
            else []
    out: list[str | None] = []
    for w in raw:
        w = _subst(w.strip('"'), argd)
        if "$" in w:
            continue  # still a parameter: what names it is read where an argument gives it
        if w.startswith(("scope:", "var:", "global_var:", "local_var:")) or "." in w:
            out.append(None)
            continue
        out.append(re.sub(r"^[a-z_]+:", "", w))
    return out


def _copies(defs, name: str):
    k = 2
    while f"{name}#{k}" in defs:
        yield f"{name}#{k}"
        k += 1


def _is_root(name: str, kind: str) -> bool:
    name = name.split("#")[0]
    if kind == "event":
        return name.startswith(EVENT_PREFIX)
    return name.startswith(ROOT_PREFIXES)


def _is_state_root(name: str, kind: str) -> bool:
    name = name.split("#")[0]
    if kind == "event":
        return name.startswith(EVENT_PREFIX)
    # A scripted GUI is a player's button: every one among the organizations' is a state action, whatever its prefix.
    if kind == "sgui" and name.startswith(ROOT_PREFIXES):
        return True
    return name.startswith(STATE_PREFIXES) or name in STATE_NAMES


def _subst(word: str, args: dict) -> str:
    return PARAM.sub(lambda m: args.get(m.group(1), m.group(0)), word) if "$" in word else word


def _pattern(word: str):
    """A regex for the names a word still built from a parameter can name, or None when its literal part is too short
    to say (a bare `$DO$`)."""
    literal = PARAM.sub("", word)
    if len(literal) < PATTERN_MIN_LITERAL or word.startswith("$"):
        return None
    parts = PARAM.split(word)
    rx = "".join(re.escape(p) if i % 2 == 0 else "[A-Za-z0-9_]+" for i, p in enumerate(parts))
    return re.compile(rf"^{rx}$")


def _matching(word: str, sorted_names: list[str], rx) -> list[str]:
    """The names `rx` matches, searched only among those that start with the word's literal head."""
    head = word.split("$", 1)[0]
    lo = bisect.bisect_left(sorted_names, head)
    out = []
    for name in sorted_names[lo:]:
        if not name.startswith(head):
            break
        if rx.match(name):
            out.append(name)
    return out


@dataclass
class Reach:
    """What a set of roots reaches: `names` every definition (the mod's and vanilla's keys), `contexts` each
    (definition, its arguments, the site where its chain left the mod or None), `unresolved` the vanilla names the
    walk could not follow, as (where, message) with `where` (definition, file, line)."""
    names: set = field(default_factory=set)
    contexts: set = field(default_factory=set)
    unresolved: list = field(default_factory=list)
    # the calls the mod's text does not spell (#2277's second review): (callee or event id, the calling definition, its
    # kind, the call's ancestors, the call's node) for a name or an event id built from a parameter, which the reach
    # resolved through a call's arguments or a pattern; and where each entity was started, the same way
    dyn: list = field(default_factory=list)
    entity_sites: dict = field(default_factory=dict)
    seen_sites: set = field(default_factory=set)

    def add_dyn(self, callee: str, caller: str, kind: str, anc, node) -> None:
        key = (callee, caller, id(node))
        if key not in self.seen_sites:
            self.seen_sites.add(key)
            self.dyn.append((callee, caller, kind, anc, node))


def _event_ids(n: Node) -> list[str]:
    if n.key in ("random_events", "events") and isinstance(n.value, list):
        # a pulse's events (a journal entry's `on_monthly_pulse`): `<weight> = <id>`, or bare ids
        return [c.value for c in n.value if isinstance(c.value, str) and "." in c.value
                and not c.value.replace(".", "").isdigit()]
    arg = EVENT_CALLS.get(n.key or "")
    if arg is None:
        return []
    if isinstance(n.value, str):
        return [n.value]
    return [c.value for c in n.value if c.key == arg and isinstance(c.value, str)]


def reach(defs, roots, *, vanilla: set[str] = frozenset(), patterns: dict | None = None,
          engine: set[str] | None = None, seeds=(), into: Reach | None = None,
          entities: EntityTable | None = None, gates=None) -> Reach:
    """Every definition the roots reach. A call is followed with its arguments put in for the callee's `$X$` names
    (so a dispatch through a parameter, `$DO$ = { ... }`, reaches what it names); an event an effect fires is followed;
    a name still built from a parameter no argument resolves is followed to every definition it can name. A call into
    vanilla (a key in `vanilla`) carries the site where it left the mod down its chain. An event the mod does not
    define, and a call built from a parameter that resolves to no definition and no engine name (`engine`), cannot be
    followed: each is returned in `unresolved`. `seeds` are further (definition, arguments) to start from (a call
    from outside the reach, with its arguments), walked on into `into` where given. With `entities`, an entity an
    effect starts (ENTITY_STARTS: a journal entry, a decree, a trait, ...) is followed as a definition, and one that
    cannot be read is returned in `unresolved`. With `gates` (`gate_roots` bound to the run's tables), what decides
    only availability or price is left out (the effects' reach of the state's actions): each gate's block, and a price
    handed to the cost machinery (PRICE_ARGS) as an argument."""
    callable_names = {n for n, (k, _f, _d) in defs.items() if k in ("effect", "trigger", "value", "event")}
    sorted_callable = sorted(callable_names)
    events = {n.split("#")[0] for n, (k, _f, _d) in defs.items() if k == "event"}
    patterns = {} if patterns is None else patterns
    out = into if into is not None else Reach()
    todo = [(r, (), None) for r in roots] + [(c, args, None) for name, args in seeds
                                            for c in [name, *_copies(defs, name)]]
    seen_unresolved: set = set(out.unresolved)

    def follow(target: str, call_args, cur: str, rel: str, line: int, site):
        for c in [target, *_copies(defs, target)]:
            # a mod's definition is read at its own lines, whoever calls it; a vanilla one carries the site where
            # its chain left the mod
            s = None if c not in vanilla else (site or Site(cur.split("#")[0], rel, line, target))
            if (c, call_args, s) not in out.contexts:
                todo.append((c, call_args, s))

    def unresolved(cur: str, rel: str, line: int, site, msg: str):
        where = (site.definition, site.file, site.line) if site else (cur, rel, line)
        if site:
            msg = f"through vanilla `{site.callee}`" + (f" (in `{cur.split('#')[0]}`)" if cur.split("#")[0] !=
                                                        site.callee else "") + f": {msg}"
        if (where, msg) not in seen_unresolved:
            seen_unresolved.add((where, msg))
            out.unresolved.append((where, msg))

    while todo and len(out.contexts) < REACH_CONTEXTS_MAX:
        name, args, site = todo.pop()
        if (name, args, site) in out.contexts or name not in defs:
            continue
        out.contexts.add((name, args, site))
        out.names.add(name)
        argd = dict(args)
        _kind, rel, node = defs[name]
        body = node.value
        nodes = body if isinstance(body, list) else [Node("value", "=", body, node.line)]
        skip = gates(name, _kind, nodes, argd) if gates is not None and isinstance(body, list) else set()
        for n, _anc in walk_skip(nodes, skip):
            # an event's, a button's, a journal entry's or a started entity's own fields (`hidden = yes`,
            # `can_revolution_inherit = yes`, `complete = { NOT = { ... } }`) are not calls; what their blocks hold is
            field = not _anc and _kind in ("event", "sgui", "je", "entity")
            for ev in _event_ids(n):
                ev2 = _subst(ev, argd)
                if "$" not in ev2 and ev2 not in events:
                    unresolved(name, rel, n.line, site,
                               f"fires `{ev2}`, an event the mod does not define: the snapshot holds no events, so "
                               "what it does cannot be read")
                elif ev2 != ev and "$" not in ev2:
                    out.add_dyn(ev2, name, _kind, _anc, n)
            if entities is not None and (n.key in ENTITY_STARTS or (
                    _kind == "entity" and not _anc and n.key in ENTITY_LINKS and isinstance(n.value, str))):
                if n.key in ENTITY_STARTS:
                    etype = ENTITY_STARTS[n.key][0]
                    ents = _entity_names(n, argd)
                else:
                    # a journal entry's button or progress bar: started with it, in its scope
                    etype = ENTITY_LINKS[n.key]
                    ents = [_subst(n.value, argd)]
                for ent in ents:
                    ekey = entities.ensure(etype, ent) if ent else None
                    if ekey is None:
                        what = f"`{ent}`, which neither the mod nor the snapshot defines" if ent else \
                            "one named through a scope or a variable"
                        unresolved(name, rel, n.line, site,
                                   f"`{n.key}` starts {what} ({etype}), so what it runs and adds cannot be read")
                    else:
                        if site is None:
                            entities.started_by.setdefault(ekey, set()).add((name, rel, n.line))
                            if (ekey, name, id(n)) not in out.seen_sites:
                                out.seen_sites.add((ekey, name, id(n)))
                                out.entity_sites.setdefault(ekey, []).append((name, _kind, _anc, n))
                        follow(ekey, (), name, rel, n.line, site)
            for w, is_key in ((n.key, True), (n.value if isinstance(n.value, str) else None, False)):
                if not w:
                    continue
                w2 = _subst(w, argd)
                if "$" not in w2:
                    if w2 in callable_names:
                        if w2 != w:
                            out.add_dyn(w2, name, _kind, _anc, n)
                        call_args = ()
                        if is_key and isinstance(n.value, list):
                            # a price argument the gates left out (te_pa_favor_set's BY in the organization's own
                            # scope) is blanked, so the callee's body does not carry it on
                            priced = {c.key for c in n.value if id(c) in skip}
                            call_args = tuple(sorted((c.key, "0" if c.key in priced else _subst(c.value, argd))
                                                     for c in n.value if c.key and isinstance(c.value, str)))
                        follow(w2, call_args, name, rel, n.line, site)
                    elif (engine is not None and "$" in w and is_key and w2 not in engine
                          and w2 not in CONTROL_KEYS and not w2.isupper() and not re.search(r"[:.@]", w2)
                          and not w2.lstrip("-").replace(".", "").isdigit()
                          and (isinstance(n.value, list) or n.value in ("yes", "no"))):
                        unresolved(name, rel, n.line, site,
                                   f"calls `{w2}` (`{w}` with its arguments), which no definition of the mod or "
                                   "vanilla and no engine effect, trigger, iterator or link has")
                    elif (engine is not None and is_key and not field and w2 not in engine
                          and w2 not in CALL_FORM_ARGS and w2 not in CONTROL_KEYS and not w2.isupper()
                          and not re.search(r"[:.@]", w2) and not w2.lstrip("-").replace(".", "").isdigit()
                          # a call's `$X$` argument, never a trigger's AND, OR or NOT (`show_as_unavailable = {
                          # NOT = { ... } }` is an engine field, not a call)
                          and (n.value in ("yes", "no") or (isinstance(n.value, list) and any(
                              c.key and c.key.isupper() and c.key not in CONTROL_KEYS for c in n.value)))):
                        unresolved(name, rel, n.line, site,
                                   f"calls `{w2}`, which no definition of the mod or vanilla (the snapshot) and no "
                                   "engine effect, trigger, iterator or link has: a vanilla helper the snapshot "
                                   "lacks cannot be read (rebuild it: `vanilla_parsed.py build`); an engine "
                                   "argument written as a call belongs in `CALL_FORM_ARGS`")
                    continue
                if w2 not in patterns:
                    rx = _pattern(w2)
                    patterns[w2] = _matching(w2, sorted_callable, rx) if rx else []
                for c in patterns[w2]:
                    out.add_dyn(c.split("#")[0], name, _kind, _anc, n)
                    follow(c, (), name, rel, n.line, site)
    return out


def _value_text(n: Node) -> list[str]:
    if isinstance(n.value, str):
        return [n.value]
    return [c.value for c in n.value if isinstance(c.value, str) and c.key in ("value", "target", None)]


def _has_identity_link(word: str) -> bool:
    word = _unquote(word)
    return any(seg.split(":")[-1] in IDENTITY_LINKS_ALL for seg in word.split("."))


def _limit_of(n: Node) -> list[Node]:
    if isinstance(n.value, list):
        for c in n.value:
            if c.key == "limit" and isinstance(c.value, list):
                return c.value
    return []


def _conjuncts(nodes):
    """A limit's own conditions: its direct children and what an AND holds, never under a NOT, OR, NOR or NAND (an
    acceptance test there does not select by acceptance)."""
    for c in nodes:
        if c.key == "AND" and isinstance(c.value, list):
            yield from _conjuncts(c.value)
        elif c.key not in NEGATING:
            yield c


def _acceptance_iter(ancestors, below_victim_only: bool):
    """The nearest ancestor pop iterator whose limit tests acceptance against the organizations' named lines as one of
    its own conditions; None when there is none."""
    for a in reversed(ancestors):
        if not (a.key and POP_ITER.match(a.key)):
            continue
        for c in _conjuncts(_limit_of(a)):
            if c.key in ACCEPTANCE_TESTS and isinstance(c.value, str):
                if below_victim_only:
                    if c.value == "te_pa_org_victim_line" and c.op in ("<", "<="):
                        return a
                elif c.value in ("te_pa_org_victim_line", "te_pa_org_accepted_line"):
                    return a
        return None
    return None


def _own_identity(ancestors, it: Node, value: str) -> bool:
    """Whether an identity argument is the iterated pop's own: `culture` / `this.culture` in the pop's own scope,
    `prev.culture` one scope below it, or `scope:<s>.culture` for a scope saved on the pop itself."""
    if not isinstance(value, str) or it not in ancestors:
        return False
    below = ancestors[ancestors.index(it) + 1:]
    # a block that changes no scope: a control block, a weighted branch, a `switch`'s case
    parents = (it,) + tuple(below[:-1])
    depth = sum(1 for p, a in zip(parents, below) if a.key not in CONTROL_KEYS and not (a.key or "").isdigit()
                and p.key != "switch")
    link = value.split(".")[-1]
    if link not in ("culture", "religion"):
        return False
    head = value[: -len(link)].rstrip(".")
    if head in ("", "this") and depth == 0:
        return True
    if head == "prev" and depth == 1:
        return True
    if head.startswith("scope:") and "." not in head:
        saved = head.removeprefix("scope:")
        return any(c.key in SAVE_SCOPE and c.value == saved for c in it.value if isinstance(c, Node)) or any(
            c.key in CONTROL_KEYS and isinstance(c.value, list)
            and any(x.key in SAVE_SCOPE and x.value == saved for x, _ in walk(c.value)) for c in it.value)
    return False


def _identity_test(key: str | None, standing: bool = False) -> bool:
    """Whether a key tests or reads a kind of people (a culture, a religion, a trait, a homeland, a scope through one
    of their links). Acceptance and discrimination by status are standing, not a kind (an organization's verb may
    select by them), unless `standing`."""
    if not key or key.startswith("te_") or key.isupper() or key in CONTROL_KEYS:
        return False
    if not standing and ("acceptance" in key or "discriminated" in key):
        return False
    return key in IDENTITY_ARGS or key in CULTURE_ARG_TESTS or bool(IDENTITY_NAME.search(key))


def _limits_above(anc) -> list[tuple[Node, int]]:
    """The limits that choose what a node acts on, each with its holder's index in `anc`: every ancestor iterator's
    and `if`'s / `else_if`'s own limit, and for an `else` or `else_if` the limits of the `if` and `else_if` before it
    (it runs where they failed)."""
    out = []
    for i, a in enumerate(anc):
        if not isinstance(a.value, list):
            continue
        if a.key and (ITER.match(a.key) or a.key in ("if", "else_if")):
            out += [(c, i) for c in a.value if c.key == "limit" and isinstance(c.value, list)]
        if a.key and a.key.isdigit() and i > 0 and anc[i - 1].key == "random_list":
            # a weighted branch runs only where its own `trigger` holds
            out += [(c, i) for c in a.value if c.key == "trigger" and isinstance(c.value, list)]
        if a.key == "switch":
            # `switch = { trigger = religion ... }`: each case is chosen by what `trigger` names
            out += [(Node("limit", "=", [Node(c.value, "=", "<each case>", c.line)], c.line), i) for c in a.value
                    if c.key == "trigger" and isinstance(c.value, str)]
        if a.key in ("else", "else_if") and i > 0 and isinstance(anc[i - 1].value, list):
            sibs = anc[i - 1].value
            idx = next((j for j, x in enumerate(sibs) if x is a), 0)
            for j in range(idx - 1, -1, -1):
                if sibs[j].key not in ("if", "else_if"):
                    break
                out += [(c, i) for c in sibs[j].value if c.key == "limit" and isinstance(c.value, list)]
                if sibs[j].key == "if":
                    break
    return out


def _pop_own_like(v, pop_saved: set) -> bool:
    """A value that can only be a pop's own identity where a scripted trigger reads it: its `culture` or `religion`
    link, through `this`, `prev` or a scope saved on a pop."""
    if not isinstance(v, str):
        return False
    link = v.split(".")[-1]
    if link not in ("culture", "religion"):
        return False
    head = v[: -len(link)].rstrip(".")
    return head in ("", "this", "prev") or (head.startswith("scope:") and "." not in head
                                            and head.removeprefix("scope:") in pop_saved)


def _trigger_people(name: str, ctx: dict, depth: int = 0) -> str | None:
    """The first test of a people (not the pop's own) in a scripted trigger and what it calls, or None."""
    cache = ctx.setdefault("trigger_cache", {})
    if name in cache:
        return cache[name]
    cache[name] = None  # a cycle reads as clean; the first visit decides
    defs, found = ctx["defs"], None
    for c in [name, *_copies(defs, name)]:
        body = defs[c][2].value if isinstance(defs[c][2].value, list) else []
        for n, _anc in walk(body):
            if n.key in ctx["triggers"] and depth < 8:
                inner = _trigger_people(n.key, ctx, depth + 1)
                if inner:
                    found = f"{n.key}: {inner}"
                    break
            if not _identity_test(n.key):
                continue
            vals = [n.value] if isinstance(n.value, str) else [x.value for x in n.value if x.key == "this"]
            if not (vals and len(vals) == (1 if isinstance(n.value, str) else len(n.value))
                    and all(_pop_own_like(v, ctx["pop_saved"]) for v in vals)):
                found = f"`{n.key} = {n.value if isinstance(n.value, str) else '{ ... }'}`"
                break
        if found:
            break
    cache[name] = found
    return found


def _people_chosen(anc, ctx: dict | None) -> list[str]:
    """The tests of a people among the limits that choose what an act acts on. Inside the pop iterator, a test of the
    iterated pop's own identity is its own (the deed's pairs, its destination by the pop's culture); any other test
    of a culture, religion, trait or homeland, in the act's own limits or in a scripted trigger they call, chooses a
    people. Standing (acceptance, discrimination) is not a people."""
    out = []
    pop_i = max((i for i, a in enumerate(anc) if a.key and POP_ITER.match(a.key)), default=None)
    it = anc[pop_i] if pop_i is not None else None
    triggers = ctx["triggers"] if ctx else set()
    for lim, i in _limits_above(anc):
        base = anc[: i + 1] + (lim,)
        for n2, anc2 in walk(lim.value):
            if n2.key in triggers:
                bad = _trigger_people(n2.key, ctx)
                if bad:
                    out.append(f"`{n2.key}`, which tests {bad}")
                continue
            if not _identity_test(n2.key):
                continue
            full = base + anc2
            vals = [n2.value] if isinstance(n2.value, str) else [x.value for x in n2.value if x.key == "this"]
            whole = isinstance(n2.value, str) or (vals and len(vals) == len(n2.value))
            if it is not None and i >= pop_i and whole and all(_own_identity(full, it, v) for v in vals):
                continue
            out.append(f"`{n2.key} = {n2.value if isinstance(n2.value, str) else '{ ... }'}`")
    return out


def _slot_store(n: Node, pop_saved: set) -> bool:
    """Whether a store is § 14's slot key: `te_pa_mai<n>_who` set from a scope's own `culture` or `religion` link
    (the movement's), not from a pop's (§ 13.4 (d): an effect may store the slot key)."""
    if not isinstance(n.value, list):
        return False
    names = [c.value for c in n.value if c.key == "name" and isinstance(c.value, str)]
    if not names or not all(SLOT_KEY.match(x) for x in names):
        return False
    for v in _value_text(n):
        link = v.split(".")[-1]
        head = v[: -len(link)].rstrip(".")
        if link not in ("culture", "religion") or not head or head.removeprefix("scope:") in pop_saved:
            return False
    return True


def _display_store(n: Node | None) -> bool:
    """Whether a store is a display copy (DISPLAY_KEYS): a culture or religion kept for a ledger line's or a row's
    text, which no script reads (`display_reads`)."""
    if n is None or n.key not in STORE_EFFECTS or not isinstance(n.value, list):
        return False
    names = [c.value for c in n.value if c.key == "name" and isinstance(c.value, str)]
    return bool(names) and all(x in DISPLAY_KEYS for x in names)


def _law_of(value) -> str | None:
    """The law an effect names (`law_type:<law>`), or None when it names one only through a scope or a variable."""
    if not isinstance(value, str):
        return None
    if value.startswith("law_type:"):
        return value.removeprefix("law_type:")
    if re.fullmatch(r"law_[A-Za-z0-9_]+", value):
        return value
    return None


def _cost_modifier(name: str | None, costs) -> bool:
    """Whether a static modifier is a price: one of `cost_modifiers` (every line a cost of the government's, of the sign
    it pays)."""
    return bool(name) and name in costs


# --- the sign of a price (#2277's second review) ---------------------------------------------------------------------
# A price is what the government pays: a cost modifier's multiplier at 0 or more, money and Favor at 0 or less. Its sign
# is read from the value's text: a literal, a script value (the mod's or vanilla's, followed), or an inline block, with
# `add`, `subtract`, `multiply`, `divide`, `min` and `max` (sequential clamps), `abs`, the rounding operators and the
# branches of an `if` chain or an iteration. Anything else (a variable, an engine figure, a parameter) may be either sign,
# so a value that holds one is a price only when a clamp (`min = 0`, `max = 0`) fixes its sign after it: the audit fails
# closed on what it cannot read, and a reward in a price's place (authority given back, money or Favor received) stays
# forbidden (the coordinator's reading of 2026-12-02 of the owner's "what it costs").
_ALL_SIGNS = frozenset({"-", "0", "+"})
_NONNEG = frozenset({"0", "+"})
_NONPOS = frozenset({"-", "0"})


def _sign_of_number(word: str) -> frozenset | None:
    try:
        f = float(word)
    except ValueError:
        return None
    return frozenset({"+" if f > 0 else "-" if f < 0 else "0"})


def _sign_add(a: frozenset, b: frozenset) -> frozenset:
    out = set()
    for x in a:
        for y in b:
            if x == "0":
                out.add(y)
            elif y == "0" or x == y:
                out.add(x)
            else:
                out |= _ALL_SIGNS
    return frozenset(out)


def _sign_mul(a: frozenset, b: frozenset) -> frozenset:
    out = set()
    for x in a:
        for y in b:
            out.add("0" if "0" in (x, y) else "+" if x == y else "-")
    return frozenset(out)


def _sign_neg(a: frozenset) -> frozenset:
    return frozenset({"-": "+", "+": "-", "0": "0"}[x] for x in a)


def value_sign(value, defs: dict, cache: dict, depth: int = 0) -> frozenset:
    """The signs a value can take (a subset of {"-", "0", "+"}): a literal, a script value followed through its copies, an
    inline block; everything the audit cannot read may be either sign."""
    if isinstance(value, list):
        return _block_sign(value, defs, cache, depth)
    if not isinstance(value, str):
        return _ALL_SIGNS
    word = value.strip('"')
    lit = _sign_of_number(word)
    if lit is not None:
        return lit
    if depth > 12 or "$" in word or word not in defs or defs[word][0] != "value":
        return _ALL_SIGNS
    if word in cache:
        return cache[word] if cache[word] is not None else _ALL_SIGNS
    cache[word] = None  # a cycle reads as either sign
    out: frozenset = frozenset()
    for c in [word, *_copies(defs, word)]:
        body = defs[c][2].value
        out |= value_sign(body, defs, cache, depth + 1)
    cache[word] = out or _ALL_SIGNS
    return cache[word]


def _block_sign(nodes, defs: dict, cache: dict, depth: int, start: frozenset = frozenset({"0"})) -> frozenset:
    s = start
    chain: list = []

    def close_chain(s: frozenset) -> frozenset:
        if not chain:
            return s
        outs = [_block_sign([c for c in m.value if c.key != "limit"], defs, cache, depth, s) for m in chain
                if isinstance(m.value, list)]
        if chain[-1].key != "else":
            outs.append(s)
        return frozenset().union(*outs)

    for c in [*nodes, None]:
        if c is not None and c.key in ("else_if", "else") and chain:
            chain.append(c)
            continue
        s = close_chain(s)
        chain = []
        if c is None:
            break
        k = c.key or ""
        if k == "if":
            chain = [c]
        elif k == "value":
            s = value_sign(c.value, defs, cache, depth + 1)
        elif k == "add":
            s = _sign_add(s, value_sign(c.value, defs, cache, depth + 1))
        elif k == "subtract":
            s = _sign_add(s, _sign_neg(value_sign(c.value, defs, cache, depth + 1)))
        elif k in ("multiply", "divide"):
            s = _sign_mul(s, value_sign(c.value, defs, cache, depth + 1))
        elif k == "min":
            # a floor: the running value is at least this
            floor = value_sign(c.value, defs, cache, depth + 1)
            s = _NONNEG - ({"0"} if floor == {"+"} else set()) if floor <= _NONNEG else s | floor
        elif k == "max":
            # a ceiling: the running value is at most this
            cap = value_sign(c.value, defs, cache, depth + 1)
            s = _NONPOS - ({"0"} if cap == {"-"} else set()) if cap <= _NONPOS else s | cap
        elif k == "abs" and c.value == "yes":
            s = frozenset("+" if x == "-" else x for x in s)
        elif k in ("round", "floor", "ceiling", "limit", "desc", "format", "save_temporary_value_as") or \
                k.startswith("save_"):
            continue
        elif ITER.match(k) and isinstance(c.value, list):
            body = [x for x in c.value if x.key not in ("limit", "order_by", "max", "min", "position",
                                                        "check_range_bounds", "variable", "list")]
            for _ in range(2):
                s = s | _block_sign(body, defs, cache, depth, s)
        elif isinstance(c.value, list) and k not in CONTROL_KEYS:
            # a scope change (`scope:te_pa_home = { ... }`, `owner = { ... }`): its body goes on with the same value,
            # if the scope is there
            s = s | _block_sign([x for x in c.value if x.key != "limit"], defs, cache, depth, s)
        else:
            return _ALL_SIGNS
    return s


def _price_sign_ok(value, want: frozenset, defs: dict, cache: dict, argd: dict) -> bool:
    """Whether a price's value has the sign the government pays (`want`): a missing multiplier is 1."""
    if value is None:
        return True
    if isinstance(value, str):
        value = _subst(value, argd)
    return value_sign(value, defs, cache) <= want


def _multiplier_ok(n: Node, defs: dict, cache: dict, argd: dict) -> bool:
    """Whether a cost modifier's effect charges the government: its multiplier at 0 or more."""
    mult = next((c.value for c in (n.value if isinstance(n.value, list) else []) if c.key == "multiplier"), None)
    return _price_sign_ok(mult, _NONNEG, defs, cache, argd)


def _holds_save(n: Node) -> bool:
    """Whether a block saves what it finds (a temporary scope a trigger saves, a temporary list): a selection, never a
    gate or an existence test."""
    return isinstance(n.value, list) and any((x.key or "").startswith(SAVE_PREFIXES) for x, _a in walk(n.value))


def _scope_step(node: Node, links, value_ctx: bool = False) -> str | None:
    """What a block does to the scope: None (nothing: a control block, a gate field, an effect's, a trigger's or a
    value's own block), "country" (`scope:te_pa_home`, the government wherever it is read), "root" (the top's own scope,
    the government only where that top is a country's), "movement" (an organization's saved anchor), "rel" (a step
    relative to the scope around it, which the walk goes on past: `owner`, the row's bare `var:te_pa_r_firm`, a walk over
    movements its limit holds to the mod's actors, ACTOR_TESTS), "any" (an existence test; in a script value, an
    iteration too, which sums over what it walks), or "other" (a saved scope, a variable, a named object, an iteration
    in an effect, an iteration over movements that are not the mod's actors, a link to a state, a character, a
    group ...)."""
    key = node.key
    if not key or key in CONTROL_KEYS or key.isdigit() or key in ("this", "THIS"):
        return None
    if key in HOME_SCOPES:
        return "country"
    if key in ROOT_SCOPES:
        return "root"
    if key in RELATIVE_SCOPES:
        return "rel"
    if key in ANCHORED_MOVEMENTS or ORG_ANCHOR.match(key):
        return "movement"
    if ORG_ITER.match(key):
        tests = _limit_of(node) or (node.value if key.startswith("any_") and isinstance(node.value, list) else [])
        if _actor_limit(tests):
            return "rel"
    if key.startswith("any_") or (value_ctx and ITER.match(key)):
        return "any"
    if ITER.match(key) or ":" in key or "." in key or key in links:
        return "other"
    return None


# the blocks of a value: an iteration under one of these sums what it walks (`multiplier = { value = 0 every_... }`)
VALUE_KEYS = {"value", "multiplier", "add", "subtract", "multiply", "divide", "min", "max", "BY"}


def _chain(anc, links, value_ctx: bool = False, node: Node | None = None) -> tuple[list, str]:
    """Walk out from a node (`node`, the read or the call) through its ancestors (`anc`, innermost last): the scope
    changes met, innermost first, as (block, step, the path from it in to the node), up to the first that names one
    thing wherever it is read (the government's `scope:te_pa_home`, `root`, an organization's anchor); and what stopped
    the walk: "country", "root", "movement", or "top" (the definition's own scope). A relative step ("rel") is passed
    and kept. In a script value (`value_ctx`), or under a value's block, an iteration sums and is read as an existence
    test."""
    out: list = []
    value_ctx = value_ctx or any(a.key in VALUE_KEYS for a in anc)
    path = list(anc) + ([node] if node is not None else [])
    for i in range(len(anc) - 1, -1, -1):
        a = anc[i]
        step = _scope_step(a, links, value_ctx)
        if step is None:
            continue
        if step in ("country", "movement", "root"):
            return out, step
        out.append((a, step, path[i + 1:]))
    return out, "top"


def _exist_ok(c: Node, links) -> bool:
    """Whether a condition beside a read inside an existence test leaves it a statement about the whole country: a
    count or share (EXIST_ALLOWED), another read of a kind of people (itself held to the rule), a value's arithmetic in a
    script value's sum, or a link or a logic block that holds only these."""
    k = c.key or ""
    if k in EXIST_ALLOWED or k in VALUE_KEYS:
        return True
    if k in IDENTITY_ARGS or (IDENTITY_NAME.search(k) and not k.startswith("te_")):
        return True
    if isinstance(c.value, list) and (k in ("AND", "OR", "NOT", "NOR", "NAND", "if", "else_if", "else", "limit")
                                      or (k in links and ":" not in k and "." not in k)):
        return all(_exist_ok(x, links) for x in c.value)
    return False


def _existence_narrowed(a: Node, path: list, links) -> str | None:
    """A condition inside an existence test, off the path to the read, that can narrow it to one target (`is_capital`,
    `this = scope:...`, a variable, a modifier, a stored list, a call), or None (#2277's second review)."""
    on_path = {id(x) for x in path}
    inner = {id(x) for x in path[:-1]}

    def visit(nodes) -> str | None:
        for c in nodes:
            if id(c) in on_path:
                if id(c) in inner and isinstance(c.value, list):
                    found = visit(c.value)
                    if found:
                        return found
                continue
            if not _exist_ok(c, links):
                return c.key or (c.value if isinstance(c.value, str) else "?")
        return None

    if a.key and a.key.endswith(("_in_list", "_in_global_list")):
        return "a stored list"
    return visit(a.value) if isinstance(a.value, list) else None


# an iteration over a country's own states, groups, movements, characters, buildings or companies: `owner` inside it is
# that country again
OWN_CHILD_ITER = re.compile(r"^(?:every|any|random|ordered)_(?:scope_state|interest_group|political_movement|"
                            r"scope_character|scope_building|company)$")


def _chain_problem(chain, links=frozenset()) -> str | None:
    """What in a chain of scope changes (innermost first) makes a read there a read about something an effect may act
    on, or None: a saved scope, a variable, a named place or country, an iteration (`every_`, `random_`, `ordered_`),
    a link no existence test holds, or an existence test that names a place, saves what it found, or holds a condition
    that can narrow it to one target. A relative step is judged by what is around it."""
    after_owner = False
    for i, (a, step, path) in enumerate(chain):
        if step == "rel":
            after_owner = a.key == "owner"
            continue
        if after_owner and OWN_CHILD_ITER.match(a.key or ""):
            # `owner` of one of a country's own states, groups, movements ...: that country again
            after_owner = False
            continue
        after_owner = False
        if step == "any":
            if any(PLACE_LITERAL.search(w) for w in (_words(a.value) if isinstance(a.value, list) else ())):
                return f"`{a.key}` over a named place or country"
            if _holds_save(a):
                return f"`{a.key}`, which saves what it found"
            narrowed = _existence_narrowed(a, path, links)
            if narrowed:
                return f"`{a.key}` narrowed by `{narrowed}` to what an effect may act on"
            continue
        key = a.key or ""
        if PLACE_LITERAL.search(key):
            return f"`{key}`, a named place or country"
        if ":" not in key and "." not in key and not ITER.match(key) and any(s == "any" for _x, s, _p in chain[i + 1:]):
            continue
        return f"`{key}`"
    return None


def _sgui_country(name: str, defs: dict) -> bool:
    """Whether a button's, a decision's or an interaction's own scope is the government: a scripted GUI or button of
    `scope = country`, or a decision."""
    _kind, rel, node = defs[name]
    scope = next((c.value for c in (node.value if isinstance(node.value, list) else []) if c.key == "scope"), None)
    return scope == "country" or (scope is None and rel.replace("\\", "/").startswith("common/decisions"))


def _event_type(nodes) -> str | None:
    """An event's type, or "conflicting types" where it says more than one."""
    types = {n.value for n in nodes if n.key == "type"}
    return next(iter(types)) if len(types) == 1 else ("conflicting types" if types else None)


def _event_country(nodes) -> bool:
    """Whether an event is a country event: every `type` it holds is `country_event` (an event that also says another
    type is read as that one, whichever the engine keeps)."""
    types = [n.value for n in nodes if n.key == "type"]
    return bool(types) and all(t == "country_event" for t in types)


def _onaction_problem(canc, ctx: dict) -> str | None:
    """Where an on-action (a file outside the definitions) runs what it calls: a state's, a pop's, a character's ...
    by its name, a custom on-action by its parents' (`on_actions = { ... }`); None for a country's or one the audit
    cannot name."""
    top = canc[0].key if canc and canc[0].key else None
    if not top:
        return None
    names, todo = set(), [top]
    while todo:
        x = todo.pop()
        if x in names or len(names) > 50:
            continue
        names.add(x)
        todo.extend(ctx.get("onaction_parents", {}).get(x, ()))
    bad = sorted(x for x in names if ONACTION_NOT_COUNTRY.search(x))
    return f"the on-action `{top}`" + (f" (run from `{bad[0]}`)" if bad[0] != top else "") + ", not a country's" \
        if bad else None


def _sites(base: str, kind: str, ctx: dict) -> list:
    """The places a definition is called: the mod's text and the calls the reach resolved (a name built from a
    parameter). A scripted effect's at every caller, wherever it is (what it does runs there); a trigger's or a value's
    in the state actions' reach (another system's read is that system's business, rule (d))."""
    sites = ctx["callers"].get(base, [])
    if kind in ("trigger", "value"):
        sites = [s for s in sites if s[0] is not None and s[0] in ctx["b_names"]]
    return sites


def _root_problem(name: str | None, kind: str, ctx: dict, canc=(), depth: int = 0, seen: frozenset = frozenset()) -> \
        str | None:
    """Whether `root` in `name` can be other than a country: a button of `scope = state` or `character`, an event of
    another type, an entity started in a state, a character or a building, an on-action of a state, a pop, ... (each
    top that reaches it, through every call); None where every top is a country's or cannot be named."""
    if name is None:
        return _onaction_problem(canc, ctx)
    base = name.split("#")[0]
    defs = ctx["defs"]
    if kind == "sgui":
        return None if _sgui_country(name, defs) else f"`root` of `{base}`, whose own scope is not a country"
    if kind == "event":
        node = defs[name][2]
        return None if _event_country(node.value if isinstance(node.value, list) else []) else \
            f"`root` of `{base}`, not a country event"
    if kind == "je" or (kind == "entity" and base.split(":")[0] in WHOLE_ENTITIES):
        return None
    if kind == "entity":
        return f"`root` of `{base}`, an entity not a country's"
    if base in seen or depth > 8:
        return None
    for caller, ckind, cnc, _cnode in ctx["callers"].get(base, []):
        found = _root_problem(caller, ckind, ctx, cnc, depth + 1, seen | {base})
        if found:
            return found
    return None


def _top_problem(name: str, kind: str, chain: list, ctx: dict, depth: int = 0, seen: frozenset = frozenset()) -> \
        str | None:
    """A chain that reached the top of `name`, judged in the definition's own scope: a button's or a decision's of
    `scope = country`, a journal entry's (at each place that starts it) and a country event's (at each place that fires
    it) are the government's; a scripted effect's is its callers', anywhere; a trigger's or a value's its callers' in
    the state actions' reach; the chain carried on through each call site, the ones the reach resolved through a
    parameter included (#2277's second review). A definition no call the audit reads reaches is judged as a top if it
    is one of the state actions' own (`te_pa_osa_`, `te_pa_org.` ...): what the reach starts from; any other fails
    closed."""
    base = name.split("#")[0]
    links = ctx["links"]
    if kind == "sgui":
        return _chain_problem(chain, links) if _sgui_country(name, ctx["defs"]) else \
            f"`{base}`'s own scope, not a country"
    if kind in ("je", "entity"):
        sites = ctx["entity_sites"].get(base if kind == "entity" else f"journal_entries:{base}", [])
        if not sites:
            return _chain_problem(chain, links)
    elif kind == "event":
        etype = ctx["event_type"].get(base)
        if etype != "country_event":
            return f"a {etype or 'untyped event'}'s own scope"
        sites = ctx["event_sites"].get(base, [])
    else:
        sites = _sites(base, kind, ctx)
    if not sites and kind not in ("je", "entity"):
        if base in ctx["state_roots"]:
            return _chain_problem(chain, links)
        return _chain_problem(chain, links) or \
            f"`{base}`, reached through a call the audit cannot read (a name or an id built from a parameter)"
    if base in seen:
        return _chain_problem(chain, links)
    if depth > 8:
        return f"a chain of calls from `{base}` too deep to read"
    for caller, ckind, canc, cnode in sites:
        more, stop = _chain(canc, links, ckind == "value", cnode)
        full = chain + more
        if stop in ("country", "movement"):
            found = _chain_problem(full, links)
        elif stop == "root":
            found = _chain_problem(full, links) or _root_problem(caller, ckind, ctx, canc)
        elif caller is None:
            # an on-action: an event it fires is read as before (its scope fails closed); an effect it calls runs in
            # the on-action's own scope
            found = _chain_problem(full, links) or (
                "a file outside the definitions (an on-action), whose scope cannot be read" if kind == "event"
                else _onaction_problem(canc, ctx))
        else:
            found = _top_problem(caller, ckind, full, ctx, depth + 1, seen | {base})
        if found:
            return found if caller is None or " from `" in found else f"{found} from `{caller.split('#')[0]}`"
    return None


def read_scope_problem(name: str, kind: str, anc, ctx: dict | None, node: Node | None = None) -> str | None:
    """Where a read of the organization's people that decides availability or price is made, when that is not the
    government's own scope or a movement's (None when it is)."""
    if not ctx or "callers" not in ctx:
        return None
    chain, stop = _chain(anc, ctx["links"], kind == "value", node)
    if stop == "top":
        return _top_problem(name, kind, chain, ctx)
    found = _chain_problem(chain, ctx["links"])
    if not found and stop == "root":
        found = _root_problem(name, kind, ctx)
    return found


REMOVAL_HELPER = "remove_modifier_if_exists_effect"


def _pure_removal(defs: dict | None, name: str) -> bool:
    """Whether every copy of a removal helper only removes its `$MODIFIER$` (an `if` on `has_modifier`)."""
    if not defs or name not in defs:
        return False
    for c in [name, *_copies(defs, name)]:
        body = defs[c][2].value if isinstance(defs[c][2].value, list) else []
        if not body or any(x.key not in ("if", "limit", "has_modifier", "remove_modifier") for x, _a in walk(body)):
            return False
    return True


def _price_only(n: Node, costs, argd: dict, defs: dict | None = None, cache: dict | None = None) -> bool:
    """Whether a block's statements only charge a price: a cost modifier added (its multiplier read as 0 or more) or
    removed, wrapped in a tooltip, a hidden effect or the government's own scope (`scope:te_pa_home`), or a further
    branch of the same (a ladder of literal multipliers by a price's size, the form a timed modifier needs:
    te_pa_sa_backers_apply's). A branch may remove only what it also
    adds (a refresh): one that takes away a standing cost (Emergency Measures' authority) for some people pays them a
    reward (#2277's second review)."""
    adds: set = set()
    removes: set = set()
    if not _price_body(n, costs, argd, defs, {} if cache is None else cache, adds, removes):
        return False
    return removes <= adds


def _price_body(n: Node, costs, argd: dict, defs, cache: dict, adds: set, removes: set) -> bool:
    for c in n.value if isinstance(n.value, list) else []:
        if c.key == "limit":
            continue
        if c.key in MODIFIER_EFFECTS + REMOVE_MODIFIER_EFFECTS or c.key == REMOVAL_HELPER:
            names = [c.value] if isinstance(c.value, str) else [x.value for x in c.value
                                                                 if x.key in ("name", "MODIFIER")]
            names = [_subst(x, argd) for x in names]
            if not names or not all(_cost_modifier(x, costs) for x in names):
                return False
            if c.key in MODIFIER_EFFECTS:
                if not _multiplier_ok(c, defs or {}, cache, argd):
                    return False
                adds.update(names)
            else:
                if c.key == REMOVAL_HELPER and not _pure_removal(defs, REMOVAL_HELPER):
                    return False
                removes.update(names)
        elif c.key in ("if", "else_if", "else", "hidden_effect", "custom_tooltip", *HOME_SCOPES) and \
                isinstance(c.value, list):
            # a branch, or the government's own scope where the cost lands (`scope:te_pa_home = { add_modifier ... }`)
            if not _price_body(c, costs, argd, defs, cache, adds, removes):
                return False
        elif c.key not in ("text", "custom_tooltip"):
            return False
    return True


def _action_only(n: Node, defs: dict, seen: frozenset = frozenset()) -> bool:
    """Whether an AI branch's body only takes actions and keeps its books (BOOKKEEPING, saved scopes), in any scope it
    moves to: a state action (`te_pa_osa_*`, `te_pa_ofv_*`, ACTION_NAMES), or another of the AI's own decisions
    (`te_pa_org_ai_*`) whose body does only that in turn (#2277's review: a helper of the AI's name that does anything
    else is not an action)."""
    for c in n.value if isinstance(n.value, list) else []:
        k = c.key or ""
        if k == "limit" or k in SAVE_SCOPE:
            continue
        if k in BOOKKEEPING:
            if any(_has_identity_link(w) for w in _value_text(c)):
                return False
            continue
        if k in defs and defs[k][0] == "effect" and (k.startswith(ACTION_PREFIXES) or k in ACTION_NAMES):
            if k.startswith(AI_DECISION_PREFIXES) and k not in seen:
                if not all(_action_only(defs[x][2], defs, seen | {k}) for x in [k, *_copies(defs, k)]):
                    return False
            continue
        if isinstance(c.value, list) and (k in ("if", "else_if", "else", "hidden_effect") or k.startswith(
                ("scope:", "var:")) or k in ("root", "owner", "prev", "this")):
            if not _action_only(c, defs, seen):
                return False
            continue
        return False
    return True


def _favor_sink_ok(defs: dict, callee: str, arg: str) -> bool:
    """Whether every copy of a price's callee (te_pa_favor_set) uses the price's argument (`$BY$`) for Favor alone: as a
    value inside a set or a change of a FAVOR_SINKS variable, so that leaving it out of the effects' walk leaves out no
    size."""
    word = f"${arg}$"
    for c in [callee, *_copies(defs, callee)] if callee in defs else []:
        body = defs[c][2].value if isinstance(defs[c][2].value, list) else []
        for n, anc in walk(body):
            if word not in (n.key or "") and not (isinstance(n.value, str) and word in n.value):
                continue
            store = next((a for a in reversed(anc) if a.key in STORE_EFFECTS | {"change_variable"}), None)
            names = [x.value for x in store.value if x.key == "name" and isinstance(x.value, str)] if store else []
            if not names or not all(x.startswith(FAVOR_SINKS) for x in names) or n.key == "name":
                return False
    return True


def gate_roots(name: str, kind: str, nodes, argd: dict, costs, defs: dict, links=frozenset(),
               price_args=None, sign_cache: dict | None = None) -> set[int]:
    """The ids of the nodes of one definition that decide only availability or price: a button's, a decision's or an
    interaction's GATE_FIELDS; a country event's trigger and an option's OPTION_GATES; a price (a cost modifier's
    multiplier and term, `price_args`' arguments in the organization's own scope, PRICE_EFFECTS in the government's,
    the limits of a ladder every branch of which, `else` included, only charges a price); and in the AI's own decision
    (AI_DECISION_PREFIXES, STATE_NAMES) the limits of an `if` / `else_if` / `else` chain every branch of which only
    takes actions. A block that saves what it finds (a temporary scope or list) is never a gate (#2277's review)."""
    price_args = PRICE_ARGS if price_args is None else price_args
    cache = {} if sign_cache is None else sign_cache
    out: set[int] = set()
    base = name.split("#")[0]
    if kind == "sgui":
        out |= {id(n) for n in nodes if n.key in GATE_FIELDS and not _holds_save(n)}
    if kind == "event" and _event_country(nodes):
        # a country event's: its root is the government (`_top_problem` reads where it is fired)
        for n in nodes:
            if n.key in EVENT_GATES and not _holds_save(n):
                out.add(id(n))
            elif n.key == "option" and isinstance(n.value, list):
                out |= {id(c) for c in n.value if c.key in OPTION_GATES and not _holds_save(c)}
    ai = base.startswith(AI_DECISION_PREFIXES) or base in STATE_NAMES

    def chains(block) -> None:
        # an `if` and the `else_if`s and `else` after it are one choice: the limits decide every branch, so they are a
        # gate only when every branch charges a price alone or, in the AI's decision, takes actions alone (an `if`
        # that charges a price with an `else` that radicalizes branches the effect on the people), and no limit
        # saves what it found
        chain: list = []
        for c in [*block, None]:
            if c is not None and c.key in ("else_if", "else") and chain:
                chain.append(c)
                continue
            limits = [x for m in chain for x in m.value if x.key == "limit"] if chain else []
            if chain and not any(_holds_save(x) for x in limits) and all(
                    isinstance(m.value, list) and (_price_only(m, costs, argd, defs, cache)
                                                   or (ai and _action_only(m, defs)))
                    for m in chain):
                out.update(id(x) for x in limits)
            chain = [c] if c is not None and c.key == "if" else []

    chains(nodes)
    for n, anc in walk_skip(nodes, out):
        if not isinstance(n.value, list) and n.key not in PRICE_EFFECTS:
            continue
        if isinstance(n.value, list):
            chains(n.value)
        if n.key in MODIFIER_EFFECTS and isinstance(n.value, list):
            names = [_subst(c.value, argd) for c in n.value if c.key == "name" and isinstance(c.value, str)]
            if names and all(_cost_modifier(x, costs) for x in names) and _multiplier_ok(n, defs, cache, argd):
                out |= {id(c) for c in n.value if c.key in PRICE_MODIFIER_ARGS}
        elif _subst(n.key or "", argd) in price_args and isinstance(n.value, list):
            # the Favor the acted-on organization is charged: its own scope (the action's top, or an anchor), never an
            # iteration or another actor's (#2277's review)
            holder = next((a for a in reversed(anc) if _scope_step(a, links)), None)
            if kind not in ("sgui", "event") and (holder is None or holder.key in MOVEMENT_SCOPES):
                # Favor the government spends (0 or less): Favor it gains is a reward (#2277's second review)
                out |= {id(c) for c in n.value if c.key in price_args[_subst(n.key, argd)]
                        and _price_sign_ok(c.value, _NONPOS, defs, cache, argd)}
        elif n.key in PRICE_EFFECTS:
            # the government's own money: in its scope (`scope:te_pa_home`, `root`, a button's or an event's own),
            # never another country's or a scope the audit cannot name (#2277's review)
            more, stop = _chain(anc, links)
            top_country = (kind == "sgui" and _sgui_country(name, defs)) or (kind == "event" and _event_country(nodes))
            if not more and (stop == "country" or (stop == "top" and top_country)) and \
                    _price_sign_ok(n.value, _NONPOS, defs, cache, argd):
                # money the government pays (0 or less): money it receives is a reward (#2277's second review)
                out.add(id(n))
    return out


def outside_uses(defs, vanilla: set[str], others, candidates: set[str], inside: set[str], gates) -> set[str]:
    """The `candidates` (a state action's own triggers and values that its buttons, events and effects reach for
    availability or price alone) that a definition outside the organizations' reach (`inside`), or a file outside the
    definitions (an on-action), names anywhere but in what decides availability or price (`gates`): another system's
    effect that reads the same value as a size or a selection. The customizable localization, which picks text, is not
    one."""
    out: set[str] = set()
    if not candidates:
        return out
    items = [(name, kind, node.value) for name, (kind, _rel, node) in defs.items()
             if name not in vanilla and name not in inside and isinstance(node.value, list)]
    items += [(None, None, [top]) for rel, tops in others
              if not rel.replace("\\", "/").startswith("common/customizable_localization") for top in tops]
    for name, kind, body in items:
        skip = gates(name, kind, body, {}) if name else set()
        for n, _anc in walk_skip(body, skip):
            for w in (n.key, n.value if isinstance(n.value, str) else None):
                if w in candidates:
                    out.add(w)
    return out


def _org_people(value: str, anc) -> bool:
    """Whether a value is an organization's own people: a culture or religion link of ORG_ANCHOR's scopes (the
    organization the action acts on), or `culture` / `this.culture` / `prev.culture` (one scope below) in an iteration
    over the country's organizations (its limit, or an `any_`'s own body, testing te_pa_osa_is_org or
    te_pa_osa_live): each organization's own people in turn, never a movement that is not one."""
    if not isinstance(value, str):
        return False
    if ORG_ANCHOR.match(value):
        return True
    for a in reversed(anc):
        if a.key and ORG_ITER.match(a.key):
            # an effect's or a value's iterator tests in its `limit`; a trigger's `any_` in its own body
            tests = _limit_of(a) or (a.value if a.key.startswith("any_") and isinstance(a.value, list) else [])
            if any(c.key in ORG_TESTS and c.value == "yes" for c in _conjuncts(tests)):
                return _own_identity(anc, a, value)
            return False
    return False


def _own_people_read(n: Node, anc) -> bool:
    """Whether an identity read tests the acting organization's own people (§ 13.4 (b), availability and price): its
    subject (`key = X`, or a block's `target`, `this` or bare value) is each `_org_people`. A read with no such
    subject (`pop_acceptance < 40`, an iterator over cultures, a scope moved into a culture) cannot be told to be the
    organization's, and fails."""
    subjects = [n.value] if isinstance(n.value, str) else [c.value for c in n.value
                                                           if c.key in ("target", "this", None)
                                                           and isinstance(c.value, str)]
    return bool(subjects) and all(_org_people(v, anc) for v in subjects)


def check_definition(name: str, kind: str, rel: str, node: Node, keys: set[str], laws: set[str], *,
                     state: bool, verb: bool, ctx: dict | None = None, gate: bool = False) -> list[Flag]:
    """The flags of one definition. `state`: reached from a state action's effect, rule (b), its gates
    (`ctx["gates"]`, gate_roots) held to the availability rule; `gate`: reached from a state action's availability or
    price alone, the availability rule throughout; `verb`: the organizations' own doing (a verb, and every other of
    their effects but a state action's: their turn, a stage's change, the deed's verdict), rule (c). `ctx` holds the
    definitions (`defs`), the scripted triggers' names (`triggers`) and the scopes saved on a pop (`pop_saved`), for
    the reading of what chooses an act's people."""
    flags: list[Flag] = []
    pop_saved = ctx["pop_saved"] if ctx else set()
    gate_ids = ctx["gates"](name, kind, node.value, {}) if state and ctx and ctx.get("gates") else set()
    who = "a verb or another of the organizations' effects"

    def flag(n: Node, rule: str, msg: str):
        flags.append(Flag(rel, n.line, rule, name, msg))

    for n, anc in walk(node.value):
        words = [w for w in (n.key, n.value if isinstance(n.value, str) else None) if w]
        # (a) named identities
        for w in words:
            if LITERAL.search(w):
                flag(n, "a_literal", f"a named culture or religion, `{w}`")
            if "$" in w and PARAM_IDENTITY.search(w):
                flag(n, "a_param", f"a culture or religion parameter, `{w}`")
        if n.key and n.key.isupper() and PARAM_IDENTITY.search(n.key):
            flag(n, "a_param", f"a culture or religion passed as a parameter, `{n.key}`")
        if isinstance(n.value, str) and n.value in keys:
            flag(n, "a_key", f"a culture, religion or discrimination trait key as a value, `{n.key} = {n.value}`")
        if n.key in keys and isinstance(n.value, list) and n.key not in SCRIPT_WORDS:
            flag(n, "a_key", f"a culture, religion or discrimination trait key as a block's key (a switch's case), "
                             f"`{n.key}`")
        # (a) a people named through a country: `is_primary_culture_of = c:JAP`, `religion = c:JAP.religion`
        for w in words:
            if w.startswith("c:") and (_has_identity_link(w) or (w == n.value and _identity_test(n.key, True))):
                flag(n, "a_country", f"a people named through a country, `{n.key} = {n.value}`" if w == n.value
                     else f"a people named through a country, `{w}`")
        in_pop = any(a.key and POP_ITER.match(a.key) for a in anc)
        if n.key in STORE_EFFECTS and not in_pop:
            if any(_has_identity_link(w) for w in _value_text(n)) and not _slot_store(n, pop_saved) \
                    and not _display_store(n):
                flag(n, "a_stored", f"a culture or religion stored with `{n.key}` (only the slot key "
                                    "`te_pa_mai<n>_who`, from the movement's own `culture` or `religion`, and a "
                                    "display copy for a ledger line's or a row's text, `te_pa_l_who` or "
                                    "`te_pa_r_who`, which no script reads, may be)")
        if n.key in SAVE_SCOPE and not in_pop and anc:
            holder = anc[-1].key or ""
            if holder in IDENTITY_LINKS or _has_identity_link(holder) or "culture" in holder or "religion" in holder \
                    or LITERAL.search(holder):
                flag(n, "a_stored", f"a culture or religion saved as a scope inside `{holder}`")
        # (b) a state action: no reading of or argument by a kind of people at all, but where it decides only
        # availability or price, a read of its own organization's people (the owner, 2026-12-02)
        if state or gate:
            gated = gate or id(n) in gate_ids or any(id(a) in gate_ids for a in anc)
            reads = n.key in IDENTITY_ARGS or (n.key and IDENTITY_NAME.search(n.key) and not n.key.startswith("te_"))
            where = ("in what decides a state action's availability or price, which may read only its own "
                     "organization's people (`scope:te_pa_act_firm.culture`, `scope:te_pa_org_ev_mv.religion`, "
                     "`scope:te_pa_row.var:te_pa_r_firm.culture`) as a trigger's argument") if gated else \
                "in a state action"
            parent_read = bool(anc) and (anc[-1].key in IDENTITY_ARGS or bool(
                anc[-1].key and IDENTITY_NAME.search(anc[-1].key) and not anc[-1].key.startswith("te_")))
            own_read = False
            if reads:
                if not (gated and _own_people_read(n, anc)):
                    flag(n, "b_arg", f"a culture, religion, homeland or acceptance reading {where}, `{n.key}`")
                elif re.search(r"[:.]", n.key) and _has_identity_link(n.key) and not _org_people(n.key, anc):
                    # `scope:te_pa_state.mass_migration_culture = scope:te_pa_act_firm.culture`: another's people
                    # tested against its organization's (#2277's review)
                    flag(n, "b_arg", f"another's people compared with its organization's {where}, `{n.key}`")
                else:
                    own_read = True
            elif isinstance(n.value, str) and _has_identity_link(n.value) and not (
                    n.key == "value" and anc and _display_store(anc[-1])) and not (
                    gated and (parent_read or _org_people(n.value, anc))):
                # (a display copy is kept for the text, wherever the ledger or the row is written; in a gate, the
                # read that holds this value decides)
                flag(n, "b_arg", f"a value read through a culture or religion link {where}, "
                                 f"`{n.key} = {n.value}`")
            elif gated and not parent_read and isinstance(n.value, str) and _org_people(n.value, anc):
                own_read = True
            if own_read:
                # where the read is made: the government's scope or a movement's, never a target's (#2277's review)
                made = read_scope_problem(name, kind, anc, ctx, n)
                if made:
                    flag(n, "b_scope", f"its organization's people read in {made}, `{n.key}`: availability and price "
                                       "may read them in the government's own scope or the organization's (an "
                                       "existence test over the country's states included), never in a state, a pop, "
                                       "a character, a group, another country or a named place the action may act "
                                       "on, where the read picks whom it reaches")
            if state and n.key and n.key.startswith(STATE_FORBIDDEN):
                flag(n, "b_effect", f"`{n.key}` in a state action: it acts on a kind of people, not the organization")
        # a law changed: (b) in a state action, (c) by the organizations' own script (nothing in the design changes a
        # law from an organization's effect; one of a group that acts by kind would be the same act)
        if (state or verb) and n.key in LAW_CHANGES:
            code, by = ("b_law", "a state action") if state else ("c_law", who)
            law = _law_of(n.value)
            if law is None:
                flag(n, code, f"`{n.key}` in {by} names a law the audit cannot read "
                              f"(`{n.value if isinstance(n.value, str) else '{ ... }'}`)")
            elif law in laws:
                why = (ctx or {}).get("law_why", {}).get(law)
                flag(n, code, f"{by} changes `{law}`, a law of a group that acts by kind of people"
                              + (f" ({why})" if why else ""))
        if (state or verb) and n.key in LAW_COPIES:
            flag(n, "b_law" if state else "c_law", f"`{n.key}` in {'a state action' if state else who}: it copies "
                 "another country's laws, its citizenship and church-and-state laws among them")
        # (c) an identity argument to an effect on pops: in a verb, and in any other effect the organizations' script
        # reaches (§ 13.4 (d) allows a read of identity in a trigger or a value; an effect stores only the slot key);
        # a state action's is (b)'s
        if not state and n.key and n.key.startswith(VERB_ARG_EFFECTS + VERB_REMOVALS) and isinstance(n.value, list):
            it = _acceptance_iter(anc, below_victim_only=False)
            for c in [c for c in n.value if c.key in ("culture", "religion")]:
                if not (it is not None and _own_identity(anc, it, c.value)):
                    flag(c, "c_arg", f"`{n.key}` with an identity argument outside an iterator over pops by "
                                     "acceptance against te_pa_org_victim_line or te_pa_org_accepted_line, or "
                                     "not the iterated pop's own")
        # (c) the organizations' own doing: a verb, and every other of their effects but a state action's
        if verb:
            if n.key and n.key.startswith(VERB_REMOVALS) and _acceptance_iter(anc, below_victim_only=True) is None:
                flag(n, "c_removal", f"`{n.key}` in {who} outside an iterator over pops below "
                                     "te_pa_org_victim_line")
            elif n.key == "create_mass_migration":
                flag(n, "c_removal", f"`{n.key}` in {who}: it moves a whole culture whatever its religion and "
                                     "standing, so its people are not chosen by standing (the organizations design "
                                     "§ 13.3: the deed's flight is `move_partial_pop` of each pop)")
            if n.key in CULTURE_ARG_TESTS:
                for v in _value_text(n):
                    var = re.search(r"(?:^|\.)(?:global_|local_)?var:([A-Za-z0-9_$]+)", v)
                    if (var and not SLOT_KEY.match(var.group(1))) or \
                            (not var and v.startswith("scope:") and "." not in v):
                        flag(n, "c_select", f"`{n.key} = {v}` in {who}: it selects by a people held in a saved "
                                            "scope or a variable, not its own movement's (its slot key) or the "
                                            "iterated pop's")
            if n.key in VERB_IDENTITY_CHANGES:
                flag(n, "c_change", f"`{n.key}` in {who}: an organization does not change who people are or "
                                    "their standing")
            # what chooses the people an act on pops reaches: standing only (§ 13.3, condition 2)
            acts = isinstance(n.value, (list, str)) and n.key and (
                n.key in POP_SCOPE_ACTS or (n.key.startswith(ARG_ACTS) and isinstance(n.value, list)
                                            and any(c.key in ("culture", "religion") for c in n.value)))
            if acts:
                for test in _people_chosen(anc, ctx):
                    flag(n, "c_select", f"`{n.key}` in {who} chooses whom it acts on by a people, {test} in a "
                                        "limit above it: an organization's verb may select by acceptance status "
                                        "only (inside the pop iterator, the pop's own culture and religion)")
    return flags


def display_reads(defs, vanilla: set[str], others) -> list[Flag]:
    """(a) A display copy (DISPLAY_KEYS) read by script anywhere in the mod: `var:te_pa_l_who`, or the name handed
    to a helper that reads `var:$X$` with it. Storing, testing that it is set and removing it are not reads; the
    customizable localization, which writes the text, may read it."""
    out: list[Flag] = []
    items = [(name.split("#")[0], rel, node.value) for name, (kind, rel, node) in defs.items()
             if name not in vanilla and kind != "entity" and isinstance(node.value, list)]
    items += [(top.key or rel, rel, [top]) for rel, nodes in others
              if not rel.replace("\\", "/").startswith("common/customizable_localization") for top in nodes]
    for name, rel, body in items:
        for n, anc in walk(body):
            for w in (n.key, n.value if isinstance(n.value, str) else None):
                if not w or not DISPLAY_WORD.search(w):
                    continue
                if (n.key == "name" and anc and anc[-1].key in STORE_EFFECTS) or \
                        n.key in ("remove_variable", "has_variable"):
                    continue
                if w == n.value and n.key and n.key.isupper() and anc and anc[-1].key in defs:
                    callee = defs[anc[-1].key][2].value
                    if not any(f"var:${n.key}$" in x for x in _words(callee if isinstance(callee, list) else [])):
                        continue
                out.append(Flag(rel, n.line, "a_display", name,
                                f"`{n.key} = {n.value if isinstance(n.value, str) else '{ ... }'}` reads a display "
                                "copy of a people (`te_pa_l_who`, `te_pa_r_who`): it is kept for the text alone, "
                                "and only loc and the GUI may read it"))
    return out


def _modifier_calls(node: Node) -> list[tuple[Node, str | None]]:
    """Each modifier the definition adds or removes: (the effect's node, the modifier's name as written, or None where
    the effect names none)."""
    out = []
    body = node.value if isinstance(node.value, list) else []
    for n, _anc in walk(body):
        if n.key == "modifiers_while_active" and isinstance(n.value, list):
            # a journal entry's: each bare name a static modifier it adds while it runs
            out.extend((n, c.value) for c in n.value if c.key is None and isinstance(c.value, str))
        elif n.key == "scaling_modifiers_while_active" and isinstance(n.value, list):
            # vanilla 1.15's declared modifiers: `modifier = <name>` at the strength its `value` reads (#2277's second
            # review)
            out.extend((n, c.value) for c in n.value if c.key == "modifier" and isinstance(c.value, str))
        elif n.key in MODIFIER_EFFECTS or n.key in KIND_MODIFIER_EFFECTS or n.key in REMOVE_MODIFIER_EFFECTS:
            if isinstance(n.value, str):
                out.append((n, n.value))
            else:
                names = [c.value for c in n.value if c.key == "name" and isinstance(c.value, str)]
                if names:
                    out.extend((n, v) for v in names)
                else:
                    out.append((n, None))
    return out


def check_modifiers(defs, runs: dict, vanilla: set[str], statics: dict, keys: set[str], laws: set[str],
                    entity_lines: dict | None = None, started_by: dict | None = None) -> tuple[list[Flag], set[str]]:
    """(b) and (c): every modifier a state action or the organizations' own script (a verb, and every other of their
    effects but a state action's) adds or removes, read line by line, and the modifier blocks of every entity they
    start (`entity_lines`: EntityTable.lines; `started_by`: EntityTable.started_by, where a flag is put). `runs` maps "b" (the state actions' reach) and "c" (the rest) to their
    `Reach`. Returns the flags and the static modifiers read."""
    flags: list[Flag] = []
    read: set[str] = set()
    sorted_statics = sorted(statics)
    calls_cache: dict = {}
    entity_lines = entity_lines or {}
    for rule, run in runs.items():
        who = "a state action" if rule == "b" else "a verb or another of the organizations' effects"
        # an entity an action starts: its modifier blocks, at the action's call (or the mod's site of a vanilla
        # chain)
        for name, _args, site in sorted(run.contexts, key=lambda c: (c[0], c[1], str(c[2]))):
            hits = [(ln, why) for ln in dict.fromkeys(entity_lines.get(name, ())) if (why := acts_by_kind(ln, keys,
                                                                                                       laws))]
            if hits:
                ent = name.split("#")[0]
                shown = ", ".join(f"`{ln}` ({why})" for ln, why in hits[:3]) + \
                    (f" and {len(hits) - 3} more" if len(hits) > 3 else "")
                msg = f"`{ent.split(':', 1)[1]}` ({defs[name][1]}), which {who} starts: its modifier lines act by " \
                      f"kind of people: {shown}"
                code = f"{rule}_modifier"
                if site:
                    via = "" if site.callee == ent else f"through vanilla `{site.callee}`: "
                    flags.append(Flag(site.file, site.line, code, site.definition, via + msg))
                    continue
                starts = [s for s in (started_by or {}).get(ent, ()) if s[0] in run.names] or \
                    [(ent, defs[name][1], defs[name][2].line)]
                for starter, srel, sline in starts:
                    flags.append(Flag(srel, sline, code, starter.split("#")[0], msg))
        # the parameters some context of a definition gives a name without a parameter in it
        bound: dict[str, set[str]] = {}
        for name, args, _site in run.contexts:
            bound.setdefault(name, set()).update(k for k, v in args if "$" not in v)
        for name, args, site in sorted(run.contexts, key=lambda c: (c[0], c[1], str(c[2]))):
            if name not in calls_cache:
                calls_cache[name] = _modifier_calls(defs[name][2])
            if not calls_cache[name]:
                continue
            _kind, rel, _node = defs[name]
            argd = dict(args)
            base = name.split("#")[0]

            def put(n: Node, msg: str, form: str):
                # b_modifier / c_modifier: a line by kind; m_unresolved: a name the audit cannot read
                code = f"{rule}_modifier" if form == "modifier" else "m_unresolved"
                if site:
                    within = f" (in `{base}`)" if base != site.callee else ""
                    flags.append(Flag(site.file, site.line, code, site.definition,
                                      f"through vanilla `{site.callee}`{within}: {msg}"))
                else:
                    flags.append(Flag(rel, n.line, code, base, msg))

            for n, written in calls_cache[name]:
                if n.key in KIND_MODIFIER_EFFECTS:
                    put(n, f"`{n.key}` in {who}: it applies a modifier to one culture or religion", "modifier")
                if written is None:
                    continue
                # a removal is read the same way, but a name it cannot read removes nothing: it never fails closed
                removal = n.key in REMOVE_MODIFIER_EFFECTS
                word = _subst(written, argd)
                if "$" not in word:
                    candidates = [word] if word in statics else []
                    if not candidates:
                        if not removal:
                            put(n, f"`{n.key}` of `{word}` in {who}: no static modifier of the mod or vanilla has "
                                   "that name, so what it does cannot be read", "unresolved")
                        continue
                else:
                    if set(PARAM.findall(word)) & bound.get(name, set()):
                        # this context leaves the name open, and another context of the same definition gives it:
                        # that context reads it
                        continue
                    literal = PARAM.sub("", word)
                    if not literal:
                        if not removal:
                            put(n, f"`{n.key}` of `{word}` in {who}: a name built from a parameter alone, which no "
                                   "caller the audit reads gives, could be any modifier", "unresolved")
                        continue
                    parts = PARAM.split(word)
                    rx = re.compile("^" + "".join(re.escape(p) if i % 2 == 0 else "[A-Za-z0-9_]+"
                                                  for i, p in enumerate(parts)) + "$")
                    candidates = _matching(word, sorted_statics, rx)
                    if not candidates:
                        if not removal:
                            put(n, f"`{n.key}` of `{word}` in {who}: the name can be no static modifier of the mod "
                                   "or vanilla, so what it does cannot be read", "unresolved")
                        continue
                for mod_name in candidates:
                    read.add(mod_name)
                    for source, lines in statics[mod_name]:
                        for line in lines:
                            why = acts_by_kind(line, keys, laws)
                            if why:
                                shown = mod_name if mod_name == word else f"{mod_name}` (`{word}`"
                                put(n, f"`{n.key}` of `{shown}` in {who} ({source}): its line `{line}` acts by kind "
                                       f"of people ({why})", "modifier")
    return flags, read


def other_files(mod_path: str) -> list[tuple[str, list[Node]]]:
    """[(file, its top-level nodes)] for every file under `common/` and `events/` outside the definitions' directories
    that names one of the organizations' definitions (`te_pa_`): the on-actions, journal entries, buttons and the
    rest, where a call of one of them can sit."""
    out = []
    read_dirs = tuple(os.path.join(mod_path, d) for d in list(DEF_DIRS) + ["events"])
    for sub in ("common", "events"):
        for base, dirs, names in os.walk(os.path.join(mod_path, sub)):
            dirs.sort()
            if base.startswith(read_dirs):
                continue
            for fname in sorted(names):
                if not fname.endswith(".txt"):
                    continue
                path = os.path.join(base, fname)
                with open(path, encoding="utf-8-sig", errors="replace") as fh:
                    text = fh.read()
                if "te_pa_" in text:
                    out.append((os.path.relpath(path, mod_path), parse(text)))
    return out


def call_index(defs, vanilla: set[str], others) -> list[tuple[str, tuple, str | None]]:
    """[(callee, its arguments, the calling definition or None for a file outside the definitions)] for every call
    with arguments of one of the mod's definitions, anywhere in the mod (`others`: `other_files`)."""
    callable_names = {n for n, (k, _f, _d) in defs.items() if k in ("effect", "trigger", "value") and n not in vanilla}
    out = []

    def scan(tops, caller):
        for top in tops:
            for n, _anc in walk(top.value if isinstance(top.value, list) else []):
                if n.key in callable_names and isinstance(n.value, list):
                    args = tuple(sorted((c.key, c.value) for c in n.value if c.key and isinstance(c.value, str)))
                    if args:
                        out.append((n.key, args, caller))

    for key, (_kind, _rel, node) in defs.items():
        if key not in vanilla:
            scan([node], key)
    for _rel, tops in others:
        scan(tops, None)
    return out


def outside_calls(index, roots: set[str], names: set[str]) -> set:
    """{(definition, its arguments)} for every call with arguments of one of a reach's `roots` from a mod definition
    outside what it reached (`names`) or from a file outside the definitions: what the reach walks on from, so a name
    handed in from outside (an on-action's to a state action, `te_pa_osa_*`, or a general effect's to one) is followed
    as one handed in from inside is. Only a root's calls: a helper the roots reach is called from elsewhere on that
    caller's own business (a general effect's call of a dispatcher a state action also uses is not a state action, and
    the firms' calls of a shared helper are not the organizations')."""
    return {(callee, args) for callee, args, caller in index if callee in roots and caller not in names}


def check_calls(defs, reached: set[str], keys: set[str], mod_path: str, *, vanilla: set[str] = frozenset(),
                others=None) -> list[Flag]:
    """(a) at every call of one of the organizations' definitions, wherever it is in the mod (an event, a journal
    entry, an on-action, a button the audit does not otherwise read): an argument that is a culture or religion
    literal, key or link."""
    flags: list[Flag] = []

    def scan(rel: str, tops) -> None:
        for top in tops:
            # the definition's own body, not the definition: a call sits inside one
            for n, _anc in walk(top.value if isinstance(top.value, list) else []):
                if n.key in reached and isinstance(n.value, list):
                    for c in n.value:
                        v = c.value if isinstance(c.value, str) else None
                        if v and (LITERAL.search(v) or v in keys or _has_identity_link(v)):
                            flags.append(Flag(rel, c.line, "a_call", top.key or "",
                                              f"a call of `{n.key}` hands it a culture or religion, `{c.key} = {v}`"))

    for key, (_kind, rel, node) in defs.items():
        if key not in vanilla:
            scan(rel, [node])
    for rel, tops in other_files(mod_path) if others is None else others:
        scan(rel, tops)
    return flags


def _number(node: Node) -> float | None:
    """A line's figure when it is a plain number (`N`, or a block holding `value = N` and nothing else); None when it
    is computed, since its bound cannot then be read."""
    kids = node.value if isinstance(node.value, list) else []
    if len(kids) == 1 and kids[0].key == "value" and isinstance(kids[0].value, str):
        try:
            return float(kids[0].value)
        except ValueError:
            return None
    return None


def _through(site: Site, name: str, vrel: str, flag: Flag) -> Flag:
    """A flag found in vanilla's text, put at the mod's call site."""
    base = name.split("#")[0]
    within = f", in `{base}`" if base != site.callee else ""
    return Flag(site.file, site.line, flag.rule, site.definition,
                f"through vanilla `{site.callee}` ({vrel.removeprefix('vanilla:')}{within}): {flag.message}")


def _pop_saved(defs: dict, names) -> set[str]:
    """The scopes saved on a pop (`save_scope_as` in a pop iterator, directly or through its control blocks) in the
    definitions `names`: a `scope:<s>.culture` of one of them is a pop's own identity."""
    out: set[str] = set()
    for name in names:
        body = defs[name][2].value
        for n, anc in walk(body if isinstance(body, list) else []):
            if n.key in SAVE_SCOPE and isinstance(n.value, str):
                holder = next((a for a in reversed(anc) if a.key not in CONTROL_KEYS), None)
                if holder is not None and holder.key and POP_ITER.match(holder.key):
                    out.add(n.value)
    return out


def call_sites(defs, vanilla: set[str], others, runs=()) -> tuple[dict, dict, dict]:
    """({callee: [(caller, its kind, the call's ancestors, the call's node)]}, {event id: [(the firing definition, its
    kind, the firing's ancestors, its node)]}, {entity: [(the starting definition, ...)]}) for every call of a scripted
    effect, trigger or value (the mod's or vanilla's) and every event fired, in the mod's definitions (the entities an
    action starts among them) and in the files outside them (caller None, the file's top block the first ancestor, so
    an on-action's name says its scope); and every call, event and entity start the reaches (`runs`) resolved through a
    parameter (#2277's second review)."""
    names = {n.split("#")[0] for n, (k, _f, _d) in defs.items() if k in ("effect", "trigger", "value")}
    callers: dict = {}
    sites: dict = {}
    starts: dict = {}

    def scan(caller, kind, body, base=()):
        for n, anc in walk(body, base):
            for w in (n.key, n.value if isinstance(n.value, str) else None):
                if w in names:
                    callers.setdefault(w, []).append((caller, kind, anc, n))
            for ev in _event_ids(n):
                sites.setdefault(ev, []).append((caller, kind, anc, n))

    for key, (kind, _rel, node) in defs.items():
        if key not in vanilla and isinstance(node.value, list):
            scan(key, kind, node.value)
    for _rel, tops in others:
        for top in tops:
            scan(None, "other", top.value if isinstance(top.value, list) else [], (top,))
    seen: set = set()
    for run in runs:
        for callee, caller, kind, anc, n in run.dyn:
            if (callee, caller, id(n)) not in seen:
                seen.add((callee, caller, id(n)))
                (sites if "." in callee and callee not in names else callers).setdefault(callee, []).append(
                    (caller, kind, anc, n))
        for ent, entries in run.entity_sites.items():
            for caller, kind, anc, n in entries:
                if (ent, caller, id(n)) not in seen:
                    seen.add((ent, caller, id(n)))
                    starts.setdefault(ent.split("#")[0], []).append((caller, kind, anc, n))
    return callers, sites, starts


def onaction_parents(others) -> dict[str, set[str]]:
    """{custom on-action: the on-actions that run it (`on_actions = { ... }`)}, so a custom one's scope is its
    parent's."""
    out: dict[str, set[str]] = {}
    for rel, tops in others:
        if not rel.replace("\\", "/").startswith("common/on_actions"):
            continue
        for top in tops:
            for c in top.value if isinstance(top.value, list) else []:
                if c.key in ("on_actions", "random_on_actions") and isinstance(c.value, list):
                    for x in c.value:
                        if isinstance(x.value, str) and not x.value.isdigit():
                            out.setdefault(x.value, set()).add(top.key)
    return out


def _unquote(word):
    """A quoted name without its quotes (`save_scope_as = "te_pa_act_firm"`), the engine reading both alike."""
    return word[1:-1] if isinstance(word, str) and len(word) > 1 and word[0] == word[-1] == '"' else word


def _names_of(word, name: str | None, index_by: dict) -> list[str]:
    """The names a written name can be: itself, unquoted; built from a parameter, each that a call of its definition
    gives (`call_index`); none where no call resolves it."""
    word = _unquote(word)
    if not isinstance(word, str):
        return []
    if "$" not in word:
        return [word]
    out = []
    for args, _caller in index_by.get((name or "").split("#")[0], ()):
        w = _subst(word, dict(args))
        if "$" not in w:
            out.append(_unquote(w))
    return out


def _actor_holder(anc, links) -> tuple[str, str | None]:
    """("ok" | "bad" | "top", why): the innermost scope change above a node, judged as an actor's (an anchor, the row's
    organization, a firm, a walk over movements its limit holds to the organizations) or not."""
    for a in reversed(anc):
        key = a.key or ""
        if key in ANCHOR_SAVE_SCOPES or COMPANY_ITER.match(key):
            return "ok", None
        if ORG_ITER.match(key):
            tests = _limit_of(a) or (a.value if key.startswith("any_") and isinstance(a.value, list) else [])
            if _actor_limit(tests):
                return "ok", None
            return "bad", f"`{key}`, over movements its limit does not hold to the country's organizations"
        if _scope_step(a, links) is not None:
            return "bad", f"`{key}`"
    return "top", None


def _actor_top(name: str | None, kind: str, callers: dict, links, depth: int = 0, seen: frozenset = frozenset()) -> \
        str | None:
    """Why the top of `name` is not an actor's scope (None when every call of it is made in one): a button, an event, a
    journal entry are the government's; a definition no call the audit reads reaches is trusted only if it is one of
    the organizations' own (`_is_root`)."""
    if name is None:
        return "a file outside the definitions (an on-action)"
    base = name.split("#")[0]
    if kind in ("sgui", "event", "je", "entity"):
        return f"the government's own scope (`{base}`)"
    if base in seen:
        return None
    if depth > 8:
        return f"a chain of calls from `{base}` too deep to read"
    sites = callers.get(base, ())
    if not sites:
        return None if _is_root(base, kind) else \
            f"the top of `{base}`, which no call the audit reads reaches (a name built from a parameter?)"
    for caller, ckind, canc2, _n in sites:
        state, why = _actor_holder(canc2, links)
        if state == "top":
            why = _actor_top(caller, ckind, callers, links, depth + 1, seen | {base})
        elif state == "ok":
            why = None
        if why:
            return why if " from `" in why or caller is None else f"{why} from `{caller.split('#')[0]}`"
    return None


def actor_marks(defs, vanilla: set[str], others, callers: dict, links) -> set[str]:
    """The variables a walk over movements may be limited by to walk the organizations (#2277's second review): each
    named in such a limit and written (`set_variable`, `change_variable`) only in an actor's scope, judged with the
    marks found so far (a least fixed point from ACTOR_VARS, so no mark vouches for itself), or with the record itself
    (at the top of one of INIT_WRITERS, as the mirror restores the uprising's `te_pa_org_cw`). A mark a sweep puts on
    every movement, or one written on a movement without a record (§ 14's challenger), is not one."""
    items = [(name, kind, node.value) for name, (kind, _rel, node) in defs.items()
             if name not in vanilla and isinstance(node.value, list)]
    items += [(None, "other", [t]) for _rel, tops in others for t in tops]
    cands: set[str] = set()
    writes: dict[str, list] = {}
    for name, kind, body in items:
        for n, anc in walk(body):
            key = n.key or ""
            if ORG_ITER.match(key):
                tests = _limit_of(n) or (n.value if key.startswith("any_") and isinstance(n.value, list) else [])
                cands |= {v for c in _conjuncts(tests) if (v := _limit_vars(c))}
            if key in ("set_variable", "change_variable"):
                var = n.value if isinstance(n.value, str) else next(
                    (c.value for c in n.value if c.key == "name" and isinstance(c.value, str)), None)
                if var:
                    writes.setdefault(_unquote(var), []).append((name, kind, anc))
    cands = {v for v in cands if v not in ACTOR_VARS and "$" not in v and v in writes}
    live: set[str] = set()
    try:
        while True:
            _LIVE_ACTOR_VARS.clear()
            _LIVE_ACTOR_VARS.update(live)
            found = set()
            for v in sorted(cands - live):
                ok = True
                for name, kind, anc in writes[v]:
                    state, _why = _actor_holder(anc, links)
                    if state == "top" and (name or "").split("#")[0] in INIT_WRITERS:
                        continue  # written with the record, in the movement's own scope
                    if state == "bad" or (state == "top" and _actor_top(name, kind, callers, links)):
                        ok = False
                        break
                if ok:
                    found.add(v)
            if not found:
                return live
            live |= found
    finally:
        _LIVE_ACTOR_VARS.clear()


# the iterations and links that reach a pop, a state, a character, a group, a country or a building (an actor's row is
# made and synced only in an actor's scope)
NOT_ACTOR_ITER = re.compile(r"^(?:every|any|random|ordered)_(?!company$|political_movement$|in_list$|in_global_list$)")


def anchor_flags(defs, vanilla: set[str], others, callers: dict, links, index=()) -> list[Flag]:
    """(b) the scope names the availability rule trusts, filled only from the acted-on organization (#2277's reviews):
    a save of `te_pa_act_firm`, `te_pa_org_ev_mv`, `te_pa_org_mv` or `te_pa_fv_ai_firm` anywhere in the mod made in an
    actor's scope (ANCHOR_SAVE_SCOPES, an iteration over the country's organizations testing ACTOR_TESTS, an iteration
    over companies) or at the top of a definition every caller of which reaches it so (a definition no call the audit
    reads reaches fails closed); `te_pa_row`, which the GUI passes, never saved by script; the row's `te_pa_r_firm` and
    the firms' `te_pa_ih_firm` written only by their own builders (PINNED_VARS); and those builders, the row's
    (ROW_WRITERS), never called in a pop's, a state's, a character's, a group's or a country's scope. A name is read
    unquoted, and one built from a parameter as each call of its definition makes it (`call_index`)."""
    out: list[Flag] = []
    index_by: dict = {}
    for callee, args, caller in index:
        index_by.setdefault(callee, []).append((args, caller))
    checked = set(ANCHOR_NAMES) | set(ACTOR_SAVES)

    def holder(anc):
        return _actor_holder(anc, links)

    def top(name, kind, depth, seen, canc=()):
        return _actor_top(name, kind, callers, links, depth, seen)

    def row_writer_problem(anc, name, kind, depth=0, seen=frozenset()) -> str | None:
        for a in reversed(anc):
            key = a.key or ""
            if key in ANCHOR_SAVE_SCOPES or COMPANY_ITER.match(key) or ORG_ITER.match(key) or key == "var:te_pa_row" \
                    or key.startswith(("scope:", "var:")):
                return None
            if NOT_ACTOR_ITER.match(key) or key in links or key in HOME_SCOPES | ROOT_SCOPES:
                return f"`{key}`"
        if name is None or depth > 6 or name.split("#")[0] in seen:
            return None
        if kind in ("sgui", "event", "je", "entity"):
            return f"the government's own scope (`{name.split('#')[0]}`)"
        for caller, ckind, canc2, _n in callers.get(name.split("#")[0], ()):
            found = row_writer_problem(canc2, caller, ckind, depth + 1, seen | {name.split("#")[0]})
            if found:
                return found
        return None

    items = [(name, kind, rel, node.value) for name, (kind, rel, node) in defs.items()
             if name not in vanilla and isinstance(node.value, list)]
    items += [(None, "other", rel, [t]) for rel, tops in others for t in tops]
    for name, kind, rel, body in items:
        who = (name or rel).split("#")[0]
        for n, anc in walk(body):
            if n.key in STORE_EFFECTS | {"change_variable"}:
                written = [n.value] if isinstance(n.value, str) else [c.value for c in n.value if c.key == "name"]
                for word in written:
                    for var in _names_of(word, name, index_by):
                        writers = PINNED_VARS.get(var)
                        if writers is not None and (name or "").split("#")[0] not in writers:
                            what = ("the record's own mark, which every walk over the organizations trusts"
                                    if var == "te_pa_init" else
                                    "the acted-on organization or the actor an anchor is saved from")
                            out.append(Flag(rel, n.line, "b_anchor", who,
                                            f"`{n.key}` of `{var}` outside its own builder ({', '.join(writers)}): the "
                                            f"availability rule reads it as {what}"))
            if n.key in ROW_WRITERS and n.value == "yes":
                why = row_writer_problem(anc, name, kind)
                if why:
                    out.append(Flag(rel, n.line, "b_anchor", who,
                                    f"`{n.key}` called in {why}: the row it makes or syncs takes the scope it is "
                                    "called in as its actor (`var:te_pa_r_firm`), which the availability rule reads "
                                    "as the acted-on organization"))
            if n.key not in SAVE_SCOPE:
                continue
            for saved in _names_of(n.value, name, index_by):
                if saved in GUI_ONLY_SAVES:
                    out.append(Flag(rel, n.line, "b_anchor", who,
                                    f"`{n.key} = {saved}`: the GUI passes the row (`scope:{saved}`), which the "
                                    "availability rule reads as the acted-on organization's; no script saves it"))
                    continue
                if saved not in checked:
                    continue
                state, why = holder(anc)
                if state == "top":
                    why = top(name, kind, 0, frozenset())
                elif state == "ok":
                    why = None
                if why:
                    out.append(Flag(rel, n.line, "b_anchor", who,
                                    f"`{n.key} = {saved}` in {why}: the availability rule reads `scope:{saved}` as an "
                                    "organization or an actor, so it is saved only from an actor (the row's "
                                    "`var:te_pa_r_firm`, an iteration over movements its limit holds to the "
                                    "organizations (`te_pa_osa_live`, `te_pa_is_ma`, `has_variable = te_pa_init`), a "
                                    "firm) or at the top of a definition every caller of which reaches it so"))
    return out


def _reads_people(name: str, defs: dict, cache: dict, depth: int = 0) -> bool:
    """Whether a scripted trigger or value, or what it calls, reads a kind of people."""
    if name in cache:
        return cache[name]
    cache[name] = False
    for c in [name, *_copies(defs, name)]:
        body = defs[c][2].value
        if _block_reads_people(body if isinstance(body, list) else [Node("value", "=", body, 0)], defs, cache,
                               depth + 1):
            cache[name] = True
            break
    return cache[name]


def _block_reads_people(nodes, defs: dict, cache: dict, depth: int = 0) -> bool:
    for n, _a in walk(nodes):
        k = n.key or ""
        if k in IDENTITY_ARGS or (IDENTITY_NAME.search(k) and not k.startswith("te_")) or (
                isinstance(n.value, str) and _has_identity_link(n.value)):
            return True
        for w in (n.key, n.value if isinstance(n.value, str) else None):
            if w and w in defs and defs[w][0] in ("trigger", "value") and depth < 8 and \
                    _reads_people(w, defs, cache, depth):
                return True
    return False


def _book_names(nodes) -> set[str]:
    """The variables, lists and saved scopes a branch writes (its books)."""
    out = set()
    for n, _a in walk(nodes):
        if n.key in STORE_EFFECTS | {"change_variable"}:
            if isinstance(n.value, str):
                out.add(_unquote(n.value))
            else:
                out |= {_unquote(c.value) for c in n.value if c.key == "name" and isinstance(c.value, str)}
        elif n.key in SAVE_SCOPE and isinstance(n.value, str):
            out.add(_unquote(n.value))
    return out


def books_flags(defs, vanilla: set[str], b_names: set, state_effect: set, gates) -> list[Flag]:
    """(b) the AI's books (#2277's second review): a variable, a list or a saved scope that a branch of the AI's own
    decision writes, where the chain's limits read the organization's people (so the branch was chosen by them), read by
    a state action anywhere but in what decides availability or price: what the gate decided then decides what an
    effect acts on (a mark set "as bookkeeping" and a later `if` on it, a state stored and later acted on)."""
    tainted: dict[str, tuple] = {}
    cache: dict = {}
    for name in sorted(b_names):
        if name in vanilla or name not in defs:
            continue
        kind, rel, node = defs[name]
        base = name.split("#")[0]
        if kind != "effect" or not (base.startswith(AI_DECISION_PREFIXES) or base in STATE_NAMES) or \
                not isinstance(node.value, list):
            continue
        gate_ids = gates(name, kind, node.value, {})
        for blk, _anc in [(Node(None, None, node.value, 0), ())] + [(n, a) for n, a in walk(node.value)
                                                                     if isinstance(n.value, list)]:
            chain: list = []
            for c in [*blk.value, None]:
                if c is not None and c.key in ("else_if", "else") and chain:
                    chain.append(c)
                    continue
                limits = [x for m in chain for x in m.value if x.key == "limit"]
                if chain and limits and all(id(x) in gate_ids for x in limits) and any(
                        _block_reads_people(x.value, defs, cache) for x in limits):
                    for m in chain:
                        for b in _book_names([x for x in m.value if x.key != "limit"]):
                            tainted.setdefault(b, (base, rel, m.line))
                chain = [c] if c is not None and c.key == "if" else []
    if not tainted:
        return []
    out: list[Flag] = []
    readers = ("has_variable", "variable", "remove_variable")
    for name in sorted(state_effect):
        if name in vanilla or name not in defs:
            continue
        kind, rel, node = defs[name]
        if not isinstance(node.value, list):
            continue
        skip = gates(name, kind, node.value, {})
        for n, anc in walk_skip(node.value, skip):
            if n.key in STORE_EFFECTS | SAVE_SCOPE | {"change_variable", "remove_variable"} or \
                    any(a.key in STORE_EFFECTS | {"change_variable"} for a in anc[-1:]):
                continue
            words = []
            if n.key in readers and isinstance(n.value, str):
                words.append(n.value)
            for w in (n.key, n.value if isinstance(n.value, str) else None):
                for seg in (w or "").split("."):
                    if seg.startswith(("var:", "scope:", "local_var:", "global_var:")):
                        words.append(seg.split(":", 1)[1])
            for w in words:
                if w in tainted:
                    who, wrel, wline = tainted[w]
                    out.append(Flag(rel, n.line, "b_books", name.split("#")[0],
                                    f"`{w}`, which the AI's decision `{who}` ({wrel}:{wline}) writes in a branch its "
                                    "people decide, read here where an effect acts: what availability decided may not "
                                    "then choose whom an effect reaches"))
    return out


def audit(mod_state=None, mod_path: str | None = None, vanilla_dir: str | None = None,
          reviewed: tuple[dict, ...] | None = None) -> AuditResult:
    """The flags of the organizations' script under `mod_path`, those OWNER_ALLOWED allows (or `reviewed`, for a test)
    marked, and the entries that fail in `stale`."""
    _LIVE_ACTOR_VARS.clear()  # a run that raised leaves none behind
    if mod_path is None:
        from path_constants import mod_path as _default
        mod_path = _default
    if vanilla_dir is None:
        vanilla_dir = os.path.join(REPO, "vanilla_parsed")
    defs = load_definitions(mod_path)
    vanilla = merge_vanilla(defs, mod_path, vanilla_dir)
    keys = identity_keys(mod_path, vanilla_dir)
    group_of: dict = {}
    laws, law_groups = law_tables(mod_path, vanilla_dir, keys, defs, group_out=group_of)
    statics = load_static_modifiers(mod_path, vanilla_dir)
    engine = engine_names()
    entities = EntityTable(mod_path, vanilla_dir, defs, vanilla)
    roots = [n for n, (k, _f, _d) in defs.items() if n not in vanilla and _is_root(n, k)]
    state_roots = [n for n, (k, _f, _d) in defs.items() if n not in vanilla and _is_state_root(n, k)]
    verb_roots = [n for n, (k, _f, _d) in defs.items()
                  if n not in vanilla and k != "event" and n.startswith(VERB_PREFIXES)]
    patterns: dict = {}
    runs = {}
    others = other_files(mod_path)
    index = call_index(defs, vanilla, others)
    costs = cost_modifiers(mod_path, vanilla_dir)
    links = scope_links()
    # a price argument is left out of the effects' walk only while its callee uses it for that price alone
    price_args = {callee: args for callee, args in PRICE_ARGS.items()
                  if all(_favor_sink_ok(defs, callee, a) for a in args)}

    sign_cache: dict = {}

    def gates(name, kind, nodes, argd):
        return gate_roots(name, kind, nodes, argd, costs, defs, links, price_args, sign_cache)

    # "b": everything a state action reaches, its own scripted triggers and values among the roots; "bg": what its
    # buttons, events and effects reach, in any position; "be": the same with their availability and price left out.
    # A definition in "bg" but not "be" decides availability or price alone; a state action's own trigger or value
    # that no button, event or effect reaches (one another system reads) stays a state action's, under rule (b).
    effect_roots = [n for n in state_roots if defs[n][0] not in ("trigger", "value")]
    for label, rs, gate_fn in (("all", roots, None), ("b", state_roots, None), ("bg", effect_roots, None),
                               ("be", effect_roots, gates), ("c", verb_roots, None)):
        run = runs[label] = reach(defs, rs, vanilla=vanilla, patterns=patterns, engine=engine, entities=entities,
                                  gates=gate_fn)
        # a root event, scripted GUI, button, decision or journal entry is read even when nothing calls it
        for r in rs:
            if defs[r][0] in ("event", "sgui", "je"):
                run.names.add(r)
                run.contexts.add((r, (), None))
        # walk on from every call of one of its roots made from outside it, with that call's arguments
        done: set = set()
        root_set = {r.split("#")[0] for r in rs}
        for _round in range(4):
            seeds = outside_calls(index, root_set, run.names) - done
            if not seeds:
                break
            done |= seeds
            reach(defs, (), vanilla=vanilla, patterns=patterns, engine=engine, seeds=seeds, into=run,
                  entities=entities, gates=gate_fn)
    reached = {n for n in runs["all"].names if n not in vanilla}
    state_reached = {n for n in runs["b"].names if n not in vanilla}
    # reached by a state action's availability or price alone: the availability rule (the owner, 2026-12-02). A state
    # action's own trigger or value (`te_pa_osa_*`, a root by its name before this rule) that another system names as
    # a size or a selection stays under rule (b), with all it reaches (the price's side door); a definition of another
    # prefix another system reads is that system's, as it was
    inside = reached | state_reached | {n for n in runs["c"].names if n not in vanilla}
    gate_only = {n for n in runs["bg"].names - runs["be"].names if n not in vanilla}
    own_roots = {r.split("#")[0] for r in state_roots if defs[r][0] in ("trigger", "value")}
    used = outside_uses(defs, vanilla, others, {n.split("#")[0] for n in gate_only} & own_roots, inside, gates)
    if used:
        reach(defs, sorted(c for u in used for c in [u, *_copies(defs, u)]), vanilla=vanilla, patterns=patterns,
              engine=engine, into=runs["be"], entities=entities, gates=gates)
        gate_only = {n for n in runs["bg"].names - runs["be"].names if n not in vanilla}
    state_effect = state_reached - gate_only
    verb_reached = {n for n in runs["c"].names if n not in vanilla}
    # (c) binds the organizations' own doing: a verb, and every other of their effects a state action does not reach
    # (their turn, a stage's change, the deed's verdict), #2262's review
    own = verb_reached | (reached - state_reached)
    callers, event_sites, entity_sites = call_sites(defs, vanilla, others, runs.values())
    # the movement marks that hold a walk to the organizations, read by every judgment of an actor's scope below
    _LIVE_ACTOR_VARS.update(actor_marks(defs, vanilla, others, callers, links))
    ctx = {"defs": defs, "triggers": {n for n, (k, _f, _d) in defs.items() if k == "trigger"},
           "law_why": {law: f"{group_of[law]}, {law_groups[group_of[law]]}" for law in laws},
           "pop_saved": _pop_saved(defs, runs["all"].names | runs["b"].names | runs["c"].names), "gates": gates,
           "links": links, "callers": callers, "event_sites": event_sites, "b_names": runs["b"].names,
           "entity_sites": entity_sites, "onaction_parents": onaction_parents(others),
           "state_roots": {r.split("#")[0] for r in state_roots}, "sign_cache": sign_cache,
           "event_type": {n.split("#")[0]: _event_type(node.value)
                          for n, (k, _f, node) in defs.items() if k == "event" and isinstance(node.value, list)}}
    result = AuditResult(roots=len(roots), law_groups=law_groups, gates_read=len(gate_only))
    for name in sorted(reached | state_reached | verb_reached):
        kind, rel, node = defs[name]
        result.definitions_read += 1
        if not isinstance(node.value, list):
            node = Node(node.key, node.op, [Node("value", "=", node.value, node.line)], node.line)
        found = check_definition(name, kind, rel, node, keys, laws, state=name in state_effect,
                                 verb=name in own, ctx=ctx, gate=name in gate_only)
        if kind == "entity":
            # an entity's flag names the action that started it
            starts = sorted(entities.started_by.get(name.split("#")[0], ()))
            said = "; ".join(f"`{d.split('#')[0]}`, {r}:{ln}" for d, r, ln in starts[:3])
            for f in found:
                f.message += f" (in `{name.split(':', 1)[1]}`, started by {said or 'the organizations'})"
        result.flags.extend(found)
    # vanilla's definitions: the same rules, each flag at the mod's call site
    pairs: dict = {}
    for label, run in runs.items():
        for name, _args, site in run.contexts:
            if name in vanilla and site is not None:
                pairs.setdefault((name, site), set()).add(label)
    result.vanilla_read = len({name for name, _site in pairs})
    checked: dict = {}
    for (name, site), labels in sorted(pairs.items(), key=lambda p: (p[0][0], str(p[0][1]))):
        gate = "bg" in labels and "be" not in labels
        state, verb = "b" in labels and not gate, "c" in labels or labels == {"all"}
        if (name, state, verb, gate) not in checked:
            kind, vrel, node = defs[name]
            if not isinstance(node.value, list):
                node = Node(node.key, node.op, [Node("value", "=", node.value, node.line)], node.line)
            checked[(name, state, verb, gate)] = check_definition(name, kind, vrel, node, keys, laws, state=state,
                                                                  verb=verb, ctx=ctx, gate=gate)
        for f in checked[(name, state, verb, gate)]:
            result.flags.append(_through(site, name, defs[name][1], f))
    # what cannot be followed into vanilla fails closed
    for run in runs.values():
        for (definition, rel, line), msg in run.unresolved:
            result.flags.append(Flag(rel, line, "v_unresolved", definition.split("#")[0], msg))
    # (b) and (c): what every modifier a state action or the organizations' own script adds does, and what the
    # entities they start add
    general = Reach(names=runs["c"].names | (runs["all"].names - runs["b"].names),
                    contexts=runs["c"].contexts | {c for c in runs["all"].contexts if c[0] not in runs["b"].names})
    mod_flags, read = check_modifiers(defs, {"b": runs["b"], "c": general}, vanilla, statics, keys, laws,
                                      entity_lines=entities.lines, started_by=entities.started_by)
    result.flags.extend(mod_flags)
    result.modifiers_read = len(read)
    result.entities_read = len(entities.read)
    # (c) the lines' sizes, wherever they are defined
    for line_name, bound, worse in (("te_pa_org_victim_line", VICTIM_LINE_MAX, "above"),
                                    ("te_pa_org_accepted_line", ACCEPTED_LINE_MIN, "below")):
        copies = [n for n in [line_name, *_copies(defs, line_name)] if n not in vanilla] if line_name in defs else []
        for name in copies:
            kind, rel, node = defs[name]
            v = node.value if isinstance(node.value, str) else None
            figure = _number(node) if v is None else None
            try:
                figure = float(v) if v is not None else figure
            except ValueError:
                figure = None
            if figure is None:
                result.flags.append(Flag(rel, node.line, "c_line", name,
                                         f"`{line_name}` is not a plain number, so its bound cannot be read"))
            elif (worse == "above" and figure > bound) or (worse == "below" and figure < bound):
                result.flags.append(Flag(rel, node.line, "c_line", name,
                                         f"`{line_name}` is {figure:g}, {worse} {bound}"))
    # (a) a display copy of a people read by script, anywhere in the mod
    result.flags.extend(display_reads(defs, vanilla, others))
    # (b) the anchors the availability rule trusts, and the price arguments it leaves out of the effects' walk
    result.flags.extend(anchor_flags(defs, vanilla, others, callers, links, index))
    # (b) what the AI's decision writes in a branch its people chose, read where an effect acts
    result.flags.extend(books_flags(defs, vanilla, runs["b"].names, state_effect, gates))
    for callee, args in PRICE_ARGS.items():
        if callee in defs and callee not in price_args:
            _kind, rel, node = defs[callee]
            result.flags.append(Flag(rel, node.line, "b_price", callee,
                                     f"`{callee}` uses its price argument ({', '.join(sorted(args))}) for more than "
                                     f"Favor (a set or a change of a {' or '.join(FAVOR_SINKS)} variable): the "
                                     "availability rule reads it as a price, so it may not also be a size"))
    # (a) every call of one of the organizations' own definitions, wherever it is
    result.flags.extend(check_calls(defs, {r for r in roots if defs[r][0] != "event"}, keys, mod_path,
                                    vanilla=vanilla, others=others))
    # a flag in an entity of the mod names the action that started it
    for f in result.flags:
        starts = sorted(entities.started_by.get(f.definition, ())) if ":" in f.definition else []
        if starts and "started by" not in f.message:
            said = "; ".join(f"`{d.split('#')[0]}`, {r}:{ln}" for d, r, ln in starts[:3])
            f.message += f" (in `{f.definition.split(':', 1)[1]}`, started by {said})"
    unique = {(f.file, f.line, f.rule, f.definition, f.message): f for f in result.flags}
    result.flags = sorted(unique.values(), key=lambda f: (f.file, f.line, f.rule, f.message))
    result.stale = apply_reviewed(result.flags, OWNER_ALLOWED if reviewed is None else reviewed)
    _LIVE_ACTOR_VARS.clear()
    return result


def kind_modifier_types(mod_path: str, vanilla_dir: str, repo: str = REPO, defs: dict | None = None) -> \
        dict[str, str]:
    """{modifier type: why} for every modifier type the engine, vanilla or the mod defines that acts by kind of people
    (the engine's from the committed summary of its docs' `modifiers.log`, vanilla's `common/modifier_type_definitions`
    through the snapshot, the mod's own)."""
    names: set[str] = set()
    try:
        with open(os.path.join(repo, "docs", "engine", "modifiers_summary.txt"), encoding="utf-8") as fh:
            names |= {line.split("|")[1] for line in fh if line.count("|") >= 2 and not line.startswith("#")}
    except OSError:
        pass
    names |= _keys_from_json(os.path.join(vanilla_dir, "common", "modifier_types.json"))
    names |= {n.key for n in _top_nodes(mod_path, "common/modifier_type_definitions")}
    keys = identity_keys(mod_path, vanilla_dir)
    laws, _groups = law_tables(mod_path, vanilla_dir, keys, defs)
    out = {}
    for name in sorted(names):
        why = acts_by_kind(name, keys, laws)
        if why:
            out[name] = why
    return out


def render(result: AuditResult) -> str:
    head = ("pa_identity_audit: Organizations' verbs may select by acceptance status; nothing may select by a named "
            "culture or religion.")
    coverage = (f"{result.definitions_read} definitions read from {result.roots} roots, {result.vanilla_read} of "
                f"vanilla's, {result.modifiers_read} static modifiers, {result.entities_read} entities started, "
                f"{result.gates_read} read as a state action's availability or price alone")
    if not result.flags and not result.stale:
        return f"{head} No flag ({coverage})."
    lines = [f"{head} {len(result.unreviewed)} flag(s), {len(result.exemptions)} reviewed ({coverage}); no comment "
             "suppresses one: an allowed flag is listed in the module's OWNER_ALLOWED with the owner's words:"]
    for f in result.unreviewed:
        lines.append(f"  {f.file}:{f.line}: [{f.rule}] {f.definition}: {f.message}")
    for f in result.exemptions:
        lines.append(f"  reviewed {f.exemption['date']}: {f.file}:{f.line}: [{f.rule}] {f.definition}: {f.message}")
    for t in result.stale:
        lines.append(f"  OWNER_ALLOWED entry fails: {t.tag}")
    return "\n".join(lines)


def render_report(result: AuditResult, reviewed: tuple[dict, ...] | None = None) -> str:
    entries = OWNER_ALLOWED if reviewed is None else reviewed
    out = ["# The organizations' identity bar (pa_identity_audit)", "",
           "Generated by `pa_identity_audit.py` on every reload; do not edit by hand. Organizations' verbs may select "
           "by acceptance status; nothing may select by a named culture or religion (the organizations design "
           "§ 13.4). No comment suppresses a flag: a flag the owner has allowed is listed in the module's `OWNER_ALLOWED`, "
           "with the owner's words, and printed below.", "", "## Flags", ""]
    if not result.unreviewed:
        out += ["_None._", ""]
    for f in result.unreviewed:
        out.append(f"- `{f.file}` — `{f.definition}` — [{f.rule}] {f.message}")
    out += ["", "## Reviewed: the owner's allowances (`OWNER_ALLOWED`)", ""]
    if not entries:
        out += ["_None._", ""]
    for e in entries:
        out.append(f"- `{e.get('file')}` — `{e.get('definition')}` — [{e.get('rule')}] \"{e.get('says')}\": "
                   f"{e.get('reason')} **{e.get('date')}**, the owner: {e.get('owner')}")
    if result.stale:
        out += ["", "### Entries that fail", ""]
        out += [f"- {t.tag}" for t in result.stale]
    out += ["", "## Coverage", "", f"- roots: {result.roots}", f"- definitions read: {result.definitions_read}",
            f"- vanilla definitions reached: {result.vanilla_read}",
            f"- static modifiers read (added by a state action or the organizations' own script): "
            f"{result.modifiers_read}",
            f"- entities started (a journal entry, a decree, a trait, ...): {result.entities_read}",
            f"- definitions a state action reaches for its availability or price alone (an organization's own people "
            f"may be read there): {result.gates_read}",
            f"- flags: {len(result.unreviewed)}", f"- reviewed: {len(result.exemptions)}", "",
            "## Law groups that act by kind of people", ""]
    for group, why in sorted(result.law_groups.items()):
        out.append(f"- `{group}`: {why}")
    out.append("")
    return "\n".join(out)


def regenerate(mod_state=None) -> dict:
    """POST_LOAD_AUDITS hook: run the audit and write the report."""
    from path_constants import mod_path
    result = audit(mod_state, mod_path=mod_path)
    write_text(os.path.join(mod_path, "docs", "engine", "pa_identity_report.md"), render_report(result))
    out = {"roots": result.roots, "definitions_read": result.definitions_read, "vanilla_read": result.vanilla_read,
           "modifiers_read": result.modifiers_read, "entities_read": result.entities_read,
           "gates_read": result.gates_read,
           "total_flags": len(result.flags), "unreviewed": len(result.unreviewed),
           "exempted": len(result.exemptions)}
    if result.stale:
        out["stale_tags"] = len(result.stale)
    return out


def main(argv: list[str] | None = None) -> int:
    """Print the flags; `--strict` exits 1 on any."""
    from path_constants import mod_path
    return cli_main(lambda args: audit(mod_path=mod_path), lambda result, args: render(result),
                    argv=argv, description=__doc__.splitlines()[0],
                    strict_help="CI mode: exit 1 on any flag OWNER_ALLOWED does not list, or on an entry of it "
                                "that fails (no comment suppresses one).")


if __name__ == "__main__":
    raise SystemExit(main())
