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
    of any prefix above, `te_pa_org_ai_quarter`, `te_pa_org_ai_posture`, the government's answer to a petition
    (`te_pa_org_pt_grant`, `_refuse`, `_stand`, `_default`, `_ai_answer`, `_ai_lean`: STATE_NAMES), the
    organizations' events, and what they reach): any culture, religion, homeland or acceptance reading or argument at all (every engine trigger, effect and
    iterator whose name holds one, and every value read through a culture or religion link: no selecting states by
    their people's share or homeland either); `change_pop_culture`, `change_pop_religion`, `move_pop`,
    `move_partial_pop`, `kill_population*` or `create_mass_migration`; a change of a law of a group that acts by kind
    of people (`copy_laws` included; a law named from a parameter is read with each call's arguments, and one the
    audit cannot read, still built from a parameter or defined by no file, fails); or a modifier that acts by kind of people,
    added, removed or carried by an entity it starts (below). A read of the action's own organization's people
    that decides only its availability or price fails here too: the owner allowed it (below), and the reviewed list
    holds that, not a rule;
(c) in the organizations' own doing: a verb (the `te_pa_orgv_*` effects and what they reach) and every other of
    their effects a state action does not reach (their turn, a stage's change, the deed's verdict, a journal entry of
    theirs; #2262's review): an identity argument to `add_radicals*`, `add_loyalists*`, `kill_population*`,
    `move_partial_pop` or `create_mass_migration` that is not the iterated pop's own (`culture` / `this.culture` in
    the pop's own scope, `prev.culture` one scope below it, or `scope:<s>.culture` for a scope saved on the pop), or
    outside a pop iterator whose limit tests `pop_acceptance` (or `state_cultural_acceptance` /
    `state_religious_acceptance`) against `te_pa_org_victim_line` or `te_pa_org_accepted_line` as one of its own
    conditions (never under a NOT, OR or NOR); a test of culture or religion against a bare saved scope or a variable
    (any people at all; its own movement's, `scope:te_pa_org_mv.culture`, its slot key and the pop's are fine);
    **a culture or religion read that is not its own movement's** (`c_people`, #2287: below);
    **what chooses the people an act reaches** (a move, a kill, a change of a pop's type or identity,
    `kill_character`, and every act that takes a culture or religion): every limit above the act (an iterator's, an
    `if`'s, the failed `if`s before an `else`, and a scripted trigger they call) may test standing and, inside the pop
    iterator, the pop's own culture and religion, never a people (the movement's own, the state religion, a homeland,
    a trait: § 13.3's condition 2, the victims derived from standing); `kill_population*`, `move_partial_pop` or
    `move_pop` anywhere but inside such an iterator below `te_pa_org_victim_line` (a removal's victims chosen by
    standing alone whatever its arguments, #2287), and `create_mass_migration`
    anywhere (it moves a culture whatever its religion and standing, § 13.3); a change of who people are or their
    standing (`change_pop_culture`, `change_pop_religion`, `convert_population`, `remove_homeland`,
    `remove_primary_culture`, `set_state_religion`, `change_poptype`, `add_acceptance`); a law of a group that acts by
    kind; a modifier that acts by kind of people (a verb's allowed selection is the iterator by acceptance, never a
    modifier by kind); a `te_pa_org_victim_line` above 40, a `te_pa_org_accepted_line` below 80, or either line not a
    plain number (each copy of it, where it is defined twice).

(e) in a state action and in the organizations' own doing alike (#2294): **harm chosen by enslavement**. The enslaved
    are a people here (a modifier on slaves acts by kind, KIND_SLAVES), so an act that harms the pops a test of
    enslavement selects fails as one aimed at a named people would: a removal or a move, radicals, a change of the
    pops' culture or religion, a wealth, literacy or qualification cut (ENSLAVED_HARM, ENSLAVED_SIGNED), below a limit
    in which `is_pop_type = slaves` holds (an iterator's, an `if`'s, a scripted trigger they call, or the `else` of an
    `if` that tests for the free) or with `pop_type = slaves` as its own argument. What frees or helps them passes
    (the slave revolt's and abolition's own doings): `change_poptype` (in a state action; an organization's own is
    (c)'s, which changes no pop's type), `liberate_slaves`, loyalists, radicals taken away, wealth given. So does an act on the free (`NOT = { is_pop_type = slaves }`: the flight leaves slaves where
    they are) and one chosen by whether a state holds slaves at all (`any_scope_pop`). Radicals by a script value are
    read as added, loyalists and wealth by one as given; every `set_pop_*` fails (a `set_` is not read as a raise).
    Not caught: a cut written as a script value's negative figure, and harm done to the selected pops by a detour
    the limit does not sit above (a list filled from them and walked later: the audit follows calls, not data).

(d) A read of identity in a trigger or a value (the organization's own movement's homeland, its people's acceptance)
is allowed outside a state action, and a verb may choose a state by its own movement's homeland (Disobedience,
Parallel Administration): only the forms above fail.

**"Its own movement", checked** (#2287; narrowed by its review to a list of forms). In (c) and (d) a culture or
religion read (a value through a `culture` or `religion` link, a block entered through one, a test that reads a people
with no link, an iteration over peoples, in any limit, `if`, value, list or argument) is the organization's own only in
these forms (the comment above COMPARE_KEYS):
- the acting organization's two names (ACTING_NAMES: `te_pa_org_mv`, `te_pa_orgv_mv`): as a test's value anywhere but
  inside a pop iteration that chooses (an `any_` pop test only asks whether its people are there) or a definition one
  calls; or a block of tests that changes no scope;
- its voice's (VOICE_NAMES: `te_pa_exec_now`): a block of VOICE_TESTS only;
- a definition's own scope where every call of it is an actor's (`_actor_top`; a verb nothing calls is its
  organization's, any other definition nothing calls fails closed), and a walked organization's in its walk's own
  condition: only compared, with `this`, `culture` or `religion`, with the slot key (§ 14's attach) or the iterated
  pop's own (D6); a walk's test at a definition's own level fails where a choice reads it (`_test_chooses`); a walked
  organization's people read otherwise only in WALK_TERMS (the concession's Trouble term);
- the slot key, only in such a comparison and in its store; a display copy, stored for text only;
- the iterated pop's own: an act's argument, or COMPARE_KEYS / COUNTRY_POP_TESTS in the own condition of a country, a
  list element or an organization it chooses (POP_MAY_CHOOSE: the flight's destination, the kin, the pair seen, the
  victims' organization), that chooser doing CHOSEN_BODY only and the names and lists it saves used as CHOSEN_USES
  only, or stored for the text in a CHOSEN_TEXT_VARS variable that no script reads; above an act, compared only with the list the victims' own iteration fills (the pairs handled). An act made
  in a block of a saved scope is chosen by the limits above that scope's saves too (`_saved_choosers`).
Any other is another people's (`c_people`). The narrowing gives up a definition's own scope or a slot key read as a
value (read `scope:te_pa_orgv_mv.culture`), the Trouble term (WALK_TERMS) and a flight gated on whether a kin state
exists (the `own_narrowed` forms). The trusted names (TRUSTED_FILLS) are filled only from the acting organization
(`c_fill`): saved at a definition's own scope or under the name's own links, every call of that definition in an
actor's scope (an on-action is one only by the engine's root, ACTOR_ONACTIONS), the four of TRUSTED_SITES only at their
pinned definitions; or from a variable every write of which, anywhere in the mod, is a `set_variable` from a name only
the acting organization saves or from another such variable (A2b's petition, `te_pa_move_org`). `te_pa_r_firm` is
written only by ROW_WRITERS. The result's `acting_saves` lists every name the organizations' definitions save at an
actor's scope; the test pins it, so a new name is trusted or left out on purpose.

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

**A law an organization asks for is general** (the owner, 2026-12-04, on the identity rule: "the rule I had ... was
that you cannot deliberately target a specific ethnic or religious group - i.e. you cannot enact a 'expel the Jews'
decision or destroy Mecca or the like. Having fascists unable to oppose minority protections is nonsensical at best
and whitewashing at worst."). A law names no people. So an organization may ask for a law of any group, the groups
above included, in either direction: its Demand (`most_desired_law`), its petition, the government's pledge and the
AI's answer read a law (`has_law`, `is_enacting_law`, `law_is_available`, `law_stance`), store its number and name it
in text, and none of that is a flag (test_pa_identity_audit.py's DemandRuleTest pins the forms both ways). What the
law groups bind is script that changes a law (`activate_law`, `start_enactment`, `copy_laws`), or that adds a modifier
type named for one of these laws (`country_enactment_success_chance_<law>_add` and the like, KIND_ENACTMENT): in a
state action (b), which is aimed at one organization, often one people's, so a law it changed would
answer that people with a law on everyone of their standing; and in the organizations' own doing (c), since no
organization enacts a law (the country does, through its own enactment). Slices B1 and C of the organizations had
read the law groups as a bar on what an organization may ask for and left those laws out of its Demand; the owner's
note of 2026-12-04 corrected that over-strict reading. What limits a Demand is relevance, not this audit: an
organization petitions only for laws that bear on the people it speaks for (the owner's ruling of the same day: a law
"orthogonal to the reason for the organization" is not its Demand), each type's groups listed with a reason in
`private_actors_config.ORG_DEMAND_GROUPS` and held by test_pa_org_pt.py.

Not caught, and what guards it (#2287's residue too): a walk over the organizations made in a definition of theirs
that nothing calls is read as a dispatcher's (each walked organization's own doing), as a country's quarter is; the row's
builders and a stage event are trusted to fill `te_pa_r_firm` and `te_pa_org_ev_mv` from the organization they name,
not read; a link of the pop's own (its state, its country's capital) acted on behind an `if` on the pop's people; a
number from a walk over the organizations stored by an effect and read later by a choosing condition. And a variable,
flag or list set by the organizations' script that a system outside the
reach (an on-action, another system's pulse) reads to act by kind, or that a state action iterates after a general
effect filled it by a people's share (the audit follows calls, not data: review, and § 21.19's rule that the deed
stores countries and states, never a people); a script-only modifier type with a neutral name that the mod's script
reads elsewhere to act by kind (review of any new type: `acts_by_kind`'s words, and its note in
`modifier_type_definitions`); an ideology given to a character or a group, a diplomatic action, a building's methods
changed later by the player. A general enactment modifier (`country_law_enactment_success_add` and the like) added
behind a test of which law is being enacted (`is_enacting_law`): only a modifier type named for one of the law groups'
laws is read as a push on that law (DemandRuleTest's DEMAND_GAP pins it; review).

**Availability and price** (decided by the owner, 2026-12-02; held by the reviewed list since the coordinator's
decision of the same day). The owner, asked "whether a government action may read an organization's own people when
deciding only its availability or price, and never whom it affects": "I think this is fair to allow, I think." No
rule tells such a read from one that targets: two break-it reviews of a rule for it (#2277) found 34 of 64 and then 63
of 67 forbidden forms passing it (a read made in the clicked state, through `owner` or `root` of a foreign scope, in
an existence test narrowed to one target, behind a call the text does not spell, through a name filled from a pop, in
a reward in a price's place, in the AI's bookkeeping). The rule and the forms it pinned are kept on the branch
`pa7-audit-avail-rule`. So the audit flags every such read under (b), and the coordinator, after reading it against
AVAILABILITY_CHECKLIST, lists the flag in OWNER_ALLOWED with `decision = "availability_or_price"` and the owner's
sentence quoted; a builder never adds an entry. test_pa_identity_audit.py pins the forms such an entry would be for.

**Entities read whole** (#2277's reviews): a journal entry, a scripted button and a scripted progress bar an action
starts are read whole (WHOLE_ENTITIES): its conditions, its `outcome` blocks, `current_value`, `is_progressing`, its
button and bar (followed), and `scaling_modifiers_while_active`'s modifiers, all but its cosmetic fields. Reading only
`immediate`, `effect` and `on_*` let an action start an entry whose 1.15 outcome or button acted by kind.

No comment suppresses a flag (the design: `where=None`). A flag the owner has allowed is listed in OWNER_ALLOWED with their
words, the decision it rests on (OWNER_DECISIONS) and the date (the owner, 2026-12-02), and the report prints the list
with the checklist; `--strict` exits 1 on any other flag and on an entry that lacks a field, rests on no decision of
the owner's or matches no live flag. A token scan of `common/`
and `events/` that reads past a stray closing brace as the engine does (an unclosed brace is `mod_structure_audit`'s:
the engine drops the rest of the file); culture and religion keys from `vanilla_parsed/` and the mod's own
`common/cultures` and `common/religions`, discrimination traits and their groups likewise; the laws' groups from
`vanilla_parsed/` and the mod's `common/laws`; the engine's identity triggers, effects and iterators by name (any
outside the mod's `te_` names holding culture, religion, homeland, acceptance, discrimination or heritage).
test_pa_identity_audit.py holds a fixture of each forbidden form and each allowed one, and every evasion its two
reviews found and the two #2277 reviews' batteries (`test_fixtures/pa_identity/review_forms.json`: X01 to X89, Y01 to
Y67), none of which the audit lets pass, and #2287's forms (OWN_P1 to OWN_Q32, each flag pinned; OWN_G01 to OWN_G10
pass), and #2294's (ENS_F01 to ENS_F10 flagged, each flag pinned; ENS_H01 to ENS_H06 pass).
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
# the counterpart of the page's posture buttons, te_pa_osa_posture_*_sgui). And the government's answer to an
# organization's petition (the review of 2026-12-04): its grant, its refusal, standing aside, the default when the time
# runs out, the AI's answer and the AI's lean, each the state's act on one organization, held to (b) as a te_pa_osa_*.
STATE_NAMES = ("te_pa_org_ai_quarter", "te_pa_org_ai_posture",
               "te_pa_org_pt_grant", "te_pa_org_pt_refuse", "te_pa_org_pt_stand", "te_pa_org_pt_default",
               "te_pa_org_pt_ai_answer", "te_pa_org_pt_ai_lean")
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
# ... and in the organizations' own doing, the engine's other acts on a pop (effects.log's pop-scope effects: its
# wealth, literacy and qualifications), whose choice of pops is read as a kill's is (#2287's review: a verb
# impoverished the pops of a people)
VERB_POP_ACTS = POP_SCOPE_ACTS + ("add_pop_wealth", "set_pop_wealth", "set_pop_literacy", "set_pop_qualifications")
ARG_ACTS = ("kill_population", "add_radicals", "add_loyalists", "create_mass_migration")
# (e) enslavement as a chooser of people (#2294). The enslaved are a people to this audit (KIND_SLAVES: a modifier on
# slaves acts by kind), so harm aimed at the pops a test of enslavement selects fails as harm aimed at a named people
# would: `is_pop_type = slaves` (the engine's one test of it) holding in a limit above the act, or `pop_type = slaves`
# as the act's own argument. What frees or helps them is allowed (the slave revolt's and abolition's own doings):
# `change_poptype`, loyalists, radicals taken away, wealth given.
ENSLAVED_TESTS = ("is_pop_type", "pop_type")
ENSLAVED_VALUES = ("slaves", "pop_type:slaves")
# The harm read: a removal or a move, radicals, a change of who the pops are, and a wealth, literacy or qualification
# cut. An act whose figure decides its direction is read by ENSLAVED_SIGNED: harm at the listed sign; where the
# figure is a script value, radicals are read as added and loyalists and wealth as given (the common forms: the
# owner's bar on over-firing). A `set_` cannot be read as a raise at all.
ENSLAVED_HARM = ("kill_population", "move_partial_pop", "move_pop", "create_mass_migration", "change_pop_culture",
                 "change_pop_religion", "convert_population", "set_pop_wealth", "set_pop_literacy",
                 "set_pop_qualifications")
ENSLAVED_SIGNED = {"add_radicals": 1, "add_loyalists": -1, "add_pop_wealth": -1}
# The slot key of § 14 (`te_pa_mai<n>_who`): a culture or religion stored from the movement's own link, which § 13.4
# (d) allows an effect to store, and a verb to read (its people's homeland states).
SLOT_KEY = re.compile(r"^te_pa_mai(?:\d+|\$[A-Za-z0-9_]+\$)_who$")
# The display copies of an organization's people (§ 21.13: a ledger entry copies `[Who]` when written, so a line of a
# disbanded movement still renders; § 21.10: the row shows it): a culture or religion stored for the text alone,
# from the movement's own link or the slot key, wherever the ledger or the row is written (a state action's line
# included). No script may read one (`a_display`): only loc and the GUI do, so a copy never selects anyone.
DISPLAY_KEYS = ("te_pa_l_who", "te_pa_r_who")
DISPLAY_WORD = re.compile(r"(?<![A-Za-z0-9_])te_pa_[lr]_who(?![A-Za-z0-9_])")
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
# action reaches, under the action's rules; its modifier blocks (every block whose key holds `modifier`, and a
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
# A journal entry, a scripted button and a scripted progress bar an action starts are read whole (#2277's reviews): since
# vanilla 1.15 a journal entry's ends are its `outcome` blocks (`trigger`, `effect`, `effect_all_involved`), what
# decides them is its conditions (`possible`, `complete`, `fail`, `invalid` ...), `current_value`, `goal_add_value`,
# `is_progressing`, its bar's progress and its buttons (`scripted_button`, `scripted_progress_bar`, each followed), and
# `scaling_modifiers_while_active` adds modifiers as `modifiers_while_active` does. Reading only `immediate`, `effect`
# and `on_*` let an action start an entry whose outcome or button acted by kind, or whose conditions read a people.
# Only these cosmetic fields are left out.
WHOLE_ENTITIES = ("journal_entries", "scripted_buttons", "scripted_progress_bars")
ENTITY_COSMETIC = {"icon", "group", "name", "desc", "short_desc", "second_desc", "status_desc", "progress_desc",
                   "activation_description", "how_tutorial", "why_tutorial", "map_color", "map_color_second",
                   "map_tooltip", "widget", "highlight", "progress_texture", "glow_texture", "glow_line_texture",
                   "background_texture", "left_icon", "right_icon", "marker", "tags"}
# a journal entry's fields that name another entity it runs, in its scope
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
# not let through with it), the reason in a sentence, the owner's decision it rests on (`decision`, a key of
# OWNER_DECISIONS), the date (YYYY-MM-DD) and the owner's words that allowed it, quoted (they must quote that
# decision's sentence). A listed flag is reported as reviewed and does not fail `--strict`; an entry without each
# field, without a quoted sentence of the owner's and a date, resting on no decision of theirs, or that matches no live
# flag, fails it (`Stale`), so no exemption lingers. test_pa_identity_audit.py names the entries too
# (EXPECTED_OWNER_ALLOWED), so one is added on purpose, in both places. The coordinator adds an entry, after reading
# the flagged script against AVAILABILITY_CHECKLIST where it rests on `availability_or_price`; a builder never does.
OWNER_ALLOWED: tuple[dict, ...] = ()
OWNER_ALLOWED_FIELDS = ("definition", "rule", "file", "says", "reason", "decision", "date", "owner")
# The owner's decisions an entry may rest on, each with the sentence of theirs the entry's `owner` quotes:
# - a false positive marked as reviewed (the owner, 2026-12-02, the words above);
# - a state action's read of its own organization's people that decides only its availability or price (the owner,
#   2026-12-02, asked "whether a government action may read an organization's own people when deciding only its
#   availability or price, and never whom it affects"). Held by this list, not by a rule, since the coordinator's
#   decision of the same day: two break-it reviews of a rule for it (#2277) found 34 of 64 and then 63 of 67 forbidden
#   forms passing; the rule and its pinned forms are kept on the branch `pa7-audit-avail-rule`.
OWNER_DECISIONS = {
    "reviewed_false_positive": "The false positives aren't terrible if we can mark them as reviewed",
    "availability_or_price": "I think this is fair to allow, I think.",
}
# What the coordinator checks before an `availability_or_price` entry: what both reviews showed no audit can hold.
AVAILABILITY_CHECKLIST = (
    "The read decides availability or price for the action as a whole, never per target: an action offered only where "
    "the people live is refused (the coordinator's reading of \"never whom it affects\").",
    "A price is a cost, never a reward (the coordinator's reading of \"what it costs\"): authority given back, "
    "legitimacy or approval gained, money or Favor received, a standing cost lifted are rewards.",
    "An AI weight sized by the people is a bounded factor on a base, never 0 and never forcing the choice.",
    "The read is of the acted-on organization's own movement, reached from the action's own scope.",
    "It is not one piece of a pattern that works as a campaign against a people.",
)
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
    decision = entry.get("decision")
    if isinstance(decision, str) and decision.strip():
        if decision not in OWNER_DECISIONS:
            out.append(f"`decision` names none of the owner's decisions ({', '.join(OWNER_DECISIONS)})")
        elif isinstance(entry.get("owner"), str) and OWNER_DECISIONS[decision] not in entry["owner"]:
            out.append(f"`owner` does not quote the decision it rests on (`{decision}`)")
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
    law_groups: dict = field(default_factory=dict)
    # {name: the definitions} for each name the organizations' definitions save at an actor's own scope (#2287): the
    # test pins it, so a new name for the acting organization is trusted (ACTING_NAMES) or left out on purpose
    acting_saves: dict = field(default_factory=dict)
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
    # the calls the mod's text does not spell (#2287): (callee, the calling definition, its kind, the call's ancestors,
    # the call's node) for a name built from a parameter that the reach resolved through a call's arguments or a
    # pattern, so the check of "its own movement" knows where such a callee runs
    dyn: list = field(default_factory=list)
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
          entities: EntityTable | None = None) -> Reach:
    """Every definition the roots reach. A call is followed with its arguments put in for the callee's `$X$` names
    (so a dispatch through a parameter, `$DO$ = { ... }`, reaches what it names); an event an effect fires is followed;
    a name still built from a parameter no argument resolves is followed to every definition it can name. A call into
    vanilla (a key in `vanilla`) carries the site where it left the mod down its chain. An event the mod does not
    define, and a call built from a parameter that resolves to no definition and no engine name (`engine`), cannot be
    followed: each is returned in `unresolved`. `seeds` are further (definition, arguments) to start from (a call
    from outside the reach, with its arguments), walked on into `into` where given. With `entities`, an entity an
    effect starts (ENTITY_STARTS: a journal entry, a decree, a trait, ...) is followed as a definition, and one that
    cannot be read is returned in `unresolved`."""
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
        for n, _anc in walk(nodes):
            # an event's, a button's, a journal entry's or a started entity's own fields (`hidden = yes`,
            # `can_revolution_inherit = yes`, `complete = { NOT = { ... } }`) are not calls; what their blocks hold is
            field = not _anc and _kind in ("event", "sgui", "je", "entity")
            for ev in _event_ids(n):
                ev2 = _subst(ev, argd)
                if "$" not in ev2 and ev2 not in events:
                    unresolved(name, rel, n.line, site,
                               f"fires `{ev2}`, an event the mod does not define: the snapshot holds no events, so "
                               "what it does cannot be read")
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
                            call_args = tuple(sorted((c.key, _subst(c.value, argd)) for c in n.value
                                                     if c.key and isinstance(c.value, str)))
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
            # an ordered iterator's `order_by` chooses too, with `max` or `position` (#2287's review)
            out += [(c if isinstance(c.value, list) else Node("limit", "=", [Node(c.value, "=", "yes", c.line)],
                                                                c.line), i)
                    for c in a.value if c.key == "order_by"]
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


def _list_of(a: Node) -> str | None:
    """The list a list iteration walks (`list = x` or `variable = x`)."""
    return next((c.value for c in a.value if c.key in ("list", "variable") and isinstance(c.value, str)), None) \
        if isinstance(a.value, list) else None


def _pair_lists(it: Node | None, links=frozenset()) -> set[str]:
    """The lists the pop iteration `it` puts its own pops into (the deed's pairs handled, § 13.3): at its own scope,
    not inside a further iteration or link (#2287's review: a nested iteration filled it with the accepted pops)."""
    out: set[str] = set()
    for x, xa in walk(it.value if it is not None and isinstance(it.value, list) else []):
        if x.key in ("add_to_temporary_list", "add_to_list") and isinstance(x.value, str) and \
                not any(_changes_scope(a, links) for a in xa):
            out.add(x.value)
    return out


def _trigger_people(name: str, ctx: dict, depth: int = 0) -> tuple[str | None, frozenset]:
    """(the first test of a people in a scripted trigger or script value and what it calls, or None; the lists in
    which it compares the iterated pop's own people, which the caller holds to the victims' own list). The pop's own
    people compared anywhere but in a list iteration choose by them (#2287's review: peoples with a kin state)."""
    cache = ctx.setdefault("trigger_cache", {})
    if name in cache:
        return cache[name]
    cache[name] = (None, frozenset())  # a cycle reads as clean; the first visit decides
    defs, found, lists = ctx["defs"], None, set()
    follow = ctx["triggers"] | ctx.get("values", set())
    for c in [name, *_copies(defs, name)]:
        body = defs[c][2].value if isinstance(defs[c][2].value, list) else []
        for n, anc in walk(body):
            if n.key in follow and depth < 8:
                inner, inner_lists = _trigger_people(n.key, ctx, depth + 1)
                lists |= inner_lists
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
            chooser = next((a for a in reversed(anc) if a.key and ITER.match(a.key)), None)
            if chooser is not None:
                listed = _list_of(chooser) if chooser.key.endswith("_in_list") else None
                if listed is None or "$" in listed:
                    found = f"`{n.key} = {n.value if isinstance(n.value, str) else '{ ... }'}` in `{chooser.key}`, " \
                            "the iterated pop's people choosing by what they have elsewhere"
                    break
                lists.add(listed)
        if found:
            break
    cache[name] = (found, frozenset(lists))
    return cache[name]


def _saved_choosers(saved: str, ctx: dict) -> list[Node]:
    """The limits (and `order_by`s) above every save of `saved` in the mod's definitions: what chooses the scope."""
    if "saved_choosers" not in ctx:
        index: dict[str, list[Node]] = {}
        for name, (_kind, _rel, node) in ctx["defs"].items():
            if not name.startswith("te_") or not isinstance(node.value, list):
                continue  # the mod's: a vanilla definition saves none of its names
            for x, xa in walk(node.value):
                if x.key in SAVE_SCOPE and isinstance(x.value, str):
                    index.setdefault(x.value.strip('"'), []).extend(lim for lim, _i in _limits_above(xa))
        ctx["saved_choosers"] = index
    return ctx["saved_choosers"].get(saved, [])


def _people_chosen(anc, ctx: dict | None) -> list[str]:
    """The tests of a people among the limits that choose what an act acts on. Inside the pop iterator, a test of the
    iterated pop's own identity is its own (the deed's pairs, its destination by the pop's culture); any other test
    of a culture, religion, trait or homeland, in the act's own limits or in a scripted trigger they call, chooses a
    people. Standing (acceptance, discrimination) is not a people."""
    out = []
    pop_i = max((i for i, a in enumerate(anc) if a.key and POP_ITER.match(a.key)), default=None)
    it = anc[pop_i] if pop_i is not None else None
    follow = (ctx["triggers"] | ctx.get("values", set())) if ctx else set()
    pairs = _pair_lists(it, ctx["links"] if ctx else frozenset())
    limits = _limits_above(anc)
    if ctx:
        # a block of a saved scope is chosen where the scope was saved (#2287's review: the deed's state saved by an
        # iterator over its own homeland states, the kill made in it)
        limits += [(lim, -1) for a in anc if a.key and a.key.startswith("scope:") and "." not in a.key
                   and isinstance(a.value, list) for lim in _saved_choosers(a.key[6:], ctx)]
    for lim, i in limits:
        base = anc[: i + 1] + (lim,)
        for n2, anc2 in walk(lim.value):
            if n2.key in follow:
                bad, lists = _trigger_people(n2.key, ctx)
                if bad:
                    out.append(f"`{n2.key}`, which tests {bad}")
                elif lists - pairs:
                    out.append(f"`{n2.key}`, which compares the pop's people with the list "
                               f"`{sorted(lists - pairs)[0]}`, not the victims' own handled pairs")
                continue
            if not _identity_test(n2.key):
                continue
            full = base + anc2
            vals = [n2.value] if isinstance(n2.value, str) else [x.value for x in n2.value if x.key == "this"]
            whole = isinstance(n2.value, str) or (vals and len(vals) == len(n2.value))
            if it is not None and i >= pop_i and whole and all(_own_identity(full, it, v) for v in vals):
                # the pop's own people compared: only with the victims' own handled pairs (§ 13.3's pair seen),
                # never in a country's, an organization's or another list's condition (#2287's review)
                chooser = next((a for a in reversed(full[pop_i + 1:]) if a.key and ITER.match(a.key)), None)
                if chooser is None or (chooser.key.endswith("_in_list") and _list_of(chooser) in pairs):
                    continue
                out.append(f"`{n2.key} = {n2.value if isinstance(n2.value, str) else '{ ... }'}` in "
                           f"`{chooser.key}`, the pop's people choosing by what they have elsewhere")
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
    if re.fullmatch(r"law_[A-Za-z0-9_$-]+", value) and "$" in value:
        return value
    return None


def _law_readings(law: str, calls) -> list[str]:
    """The laws a law name written in a definition names: itself, or, built from a parameter (`$LAW$`,
    `law_minority_rights_$KIND$`), the name with each call's arguments put in (still holding a `$` where none fills it,
    so the caller fails it closed)."""
    if "$" not in law:
        return [law]
    got = sorted({_subst(law, dict(args)) for args in calls})
    return got or [law]


# --- (c) and (d): "its own movement", checked (#2287) ---------------------------------------------------------------
# Rules (c) and (d) let the organizations' own doing read its own movement's people (its homeland states for a general
# modifier, Disobedience and Parallel Administration; the slot key; the iterated pop's own). Until #2287 the audit took
# any `scope:<s>.culture` for "its own": a verb could pick states by the homeland of a pop's, another movement's or a
# rival's culture. Now a culture or religion read in the organizations' own doing (a value through a culture or
# religion link, a block entered through one, a test's argument) must be one of:
# - the acting organization's, through the names the merged script gives it (ACTING_NAMES: te_pa_org_month's
#   `te_pa_org_mv`, the verbs' `te_pa_orgv_mv`) or its voice (VOICE_NAMES: `te_pa_exec_now`, a firm's executive or a
#   movement's most popular supporting character, te_pa_read_temperament and te_pa_ma_turn);
# - the current scope's own where that is the acting organization: a definition's own scope (every call of it made in
#   a walk over movements or companies, or at the top of a definition that is), or a block of one of those names;
# - inside a pop iterator, the iterated pop's own (`culture`, `this.culture`, `prev.culture` one below it, a scope saved
#   on the pop), which a deed's limits may still not compare with any people (§ 13.3's condition 2: `_people_chosen`);
# - the slot key (`te_pa_mai<n>_who`) and a display copy (`te_pa_l_who`, `te_pa_r_who`), which rule (a) holds.
# Any other saved scope's, variable's, link's or iterator's culture or religion is another people's (`c_people`). The
# names are filled only from the acting organization (`own_fill_flags`, `c_fill`): saved at a definition's own scope,
# under its own links (an executive, a supporting character, the group it influences), every call of it made in a walk
# over movements or companies; a save in any other scope, or at the top of a definition no readable call reaches, fails.
ACTING_NAMES = ("te_pa_org_mv", "te_pa_orgv_mv")
VOICE_NAMES = ("te_pa_exec_now",)
OWN_HEADS = {f"scope:{n}" for n in ACTING_NAMES + VOICE_NAMES}
VOICE_HEADS = {f"scope:{n}" for n in VOICE_NAMES}
# #2287's review: the definitions that alone may save each name whose people are read as the acting organization's or
# its voice's, at their own top. A save of one anywhere else is `c_fill`, whatever its callers: a new site is pinned
# here and in the test, on purpose. (A stage event's organization, `te_pa_org_ev_mv`, is saved wherever an event about
# one is fired; its people are not read as the acting organization's, and its fill is held by TRUSTED_FILLS alone.)
TRUSTED_SITES = {
    "te_pa_org_mv": ("te_pa_org_month",),
    "te_pa_orgv_mv": ("te_pa_orgv_turn", "te_pa_orgv_suspend", "te_pa_orgv_reveal_cell", "te_pa_orgv_reveal_arm"),
    "te_pa_exec_now": ("te_pa_ma_turn", "te_pa_read_temperament"),
    "te_pa_ma_ig_now": ("te_pa_ma_turn",),
}
# #2287's review: the forms in which a culture or religion may be read in the organizations' own doing, by whose it
# is (`_subject`). Everything else is `c_people`:
# - the acting organization's (`scope:te_pa_org_mv`, `scope:te_pa_orgv_mv`): as a test's value anywhere but inside a
#   pop iteration (a state chosen by its homeland, Disobedience; its people's acceptance, Autonomy), or a block of
#   tests that changes no scope;
# - its voice's (`scope:te_pa_exec_now`): a block of VOICE_TESTS only (whether the voice is of a primary culture);
# - a definition's own scope (`_actor_top`) and a walked organization's (in its walk's own limit): compared, in a block
#   of `this` tests or a `culture =` / `religion =` test, with the slot key (§ 14's attach) or the iterated pop's own
#   (the deed's verdict, D6); a walked organization's otherwise only in WALK_TERMS;
# - the iterated pop's own: an act's argument, or COMPARE_KEYS / COUNTRY_POP_TESTS in the own condition of a country, a
#   list element or an organization it chooses (the deed's flight and kin, its pair seen, its victims' organization),
#   that chooser doing CHOSEN_BODY only and the countries it saves used as CHOSEN_USES only;
# - a test that reads a people with no link (`pop_has_primary_culture`, `has_state_religion`,
#   `is_homeland_of_country_cultures`), and an iteration over peoples (`every_scope_culture`, `every_primary_culture`,
#   `every_scope_homeland_state`), only inside an allowed block's tests.
COMPARE_KEYS = ("culture", "religion", "this")
COUNTRY_POP_TESTS = ("country_has_primary_culture", "country_has_state_religion")
VOICE_TESTS = ("is_primary_culture_of",)
LOGIC_KEYS = ("NOT", "AND", "OR", "NOR", "NAND")
CHOSEN_BODY = ("limit", "order_by", "position", "max", "min", "check_range_bounds", "list", "variable", "save_scope_as",
               "save_temporary_scope_as", "change_relations", "add_to_temporary_list", "add_to_list",
               "add_to_variable_list")
# where a country the iterated pop's people chose may be named: the flight's destination, the relations, a test that it
# is there (the key and, where it sits in a block, that block's key)
CHOSEN_USES = {("state", "move_partial_pop"), ("state", "move_pop"), ("country", "change_relations"),
               ("exists", None)}
# the variables a chosen country may be stored in, on the home country, for the text alone (the owner, 2026-12-03, on
# the attack's event: "If you are not directing those people, I don't see how this violates the spirit of the rule"):
# naming where the victims fled acts on no one. `set_variable = { name = <one of these> value = scope:<chosen> }` is the
# store; a script read of the variable (`var:<it>`) in the organizations' own doing fails, so it is read only by the
# localization (§ 13.3's event).
CHOSEN_TEXT_VARS = ("te_pa_c_deed_dest",)
# the home country, whose list a chosen country may join (the deed's kin kept for the verdict, § 21.19)
HOME_SCOPES = ("root", "root.owner", "owner", "scope:te_pa_home")
# The definitions in which a walked organization's own people may be read beyond the comparison above (the concession's
# Trouble term, § 13.4 (d): whether an organization's homeland holds the state). Its number is read by the concession's
# Trouble alone (te_pa_cn_trouble_value, +te_pa_cn_t_org while the term holds), never stored or handed on; the test
# pins the list.
WALK_TERMS: tuple[str, ...] = ("te_pa_org_cn_homeland_term",)
# each trusted name, and the links (besides the names' own blocks) a save of it may sit under, from the actor's scope
TRUSTED_FILLS = {
    "te_pa_org_mv": (),
    "te_pa_orgv_mv": (),
    "te_pa_exec_now": ("executive", "leader", "ordered_supporting_character", "random_supporting_character",
                       "scope:te_pa_ma_ig_now"),
    "te_pa_ma_ig_now": ("ordered_influenced_interest_group", "random_influenced_interest_group", "interest_group"),
    # the organization a stage event is about, in whose scope its option runs a verb (ACTOR_CALL_HOLDERS)
    "te_pa_org_ev_mv": (),
}
# a call made in one of these runs in an actor's scope (a movement's or a firm's), its own doing; and in the row's
# organization (`var:te_pa_r_firm`, written by the row's builders alone: ROW_WRITERS) and a stage event's
# (`scope:te_pa_org_ev_mv`, filled as the names are), where a state action runs a verb of the organization it acts on
# (Sweep's te_pa_orgv_reveal_cell)
ACTOR_CALL_ITER = re.compile(r"^(?:every|random|ordered)_(?:political_movement|company)$")
ACTOR_CALL_HOLDERS = {"var:te_pa_r_firm", "scope:te_pa_row.var:te_pa_r_firm", "scope:te_pa_org_ev_mv"}
ROW_WRITERS = ("te_pa_row_make", "te_pa_row_sync")
# A walk over the country's organizations (its limit holds it to their records): inside it, the walked organization's
# own people are its own, where they decide what is done to that organization (the deed's verdict D6 raises the
# victims' own organization's Grievance; a concession's Trouble term asks whether an organization's homeland holds the
# state). A walk inside a condition that chooses something outside it (an iterator's limit, an `if`'s) chooses that by
# another organization's people, and fails.
ORG_WALK = re.compile(r"^(?:every|any|random|ordered)_political_movement$")
ORG_RECORD_TESTS = ("te_pa_osa_is_org", "te_pa_osa_live", "te_pa_is_ma", "te_pa_gen_org_built")


def _org_walk(a: Node) -> bool:
    """Whether a block walks the country's organizations: an iteration over movements whose own conditions (its limit,
    an `any_`'s body) test their record."""
    if not ORG_WALK.match(a.key or "") or not isinstance(a.value, list):
        return False
    tests = next((c.value for c in a.value if c.key == "limit" and isinstance(c.value, list)), None)
    if tests is None and (a.key or "").startswith("any_"):
        tests = a.value
    for c in tests or []:
        if (c.key in ORG_RECORD_TESTS and c.value == "yes") or (c.key == "has_variable" and c.value == "te_pa_init"):
            return True
    return False
# the engine's on-actions whose root is a movement (`game/common/on_actions/00_code_on_actions.txt`: "Root = political
# movement"); a custom on-action is a movement's when every on-action that runs it (`on_actions = { ... }`) is. The
# company on-actions' root is the country (`on_company_established`, `on_company_disbanded`: "Root = Country"), and a
# name is not a root: #2287's review found a country's pulse named `..._company_...` read as an actor's.
ACTOR_ONACTIONS = ("on_political_movement_formed", "on_political_movement_disbanded",
                   "on_political_movement_supported_law_cancelled")


def onaction_parents(others) -> dict[str, set[str]]:
    """{custom on-action: the on-actions that run it (`on_actions = { ... }`)}."""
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


def _onaction_is_actor(name: str | None, ctx: dict, seen: frozenset = frozenset()) -> bool:
    """Whether an on-action's root is a movement: one of ACTOR_ONACTIONS, or a custom one every runner of which is."""
    if not name or name in seen or len(seen) > 50:
        return False
    if name in ACTOR_ONACTIONS:
        return True
    parents = ctx.get("onaction_parents", {}).get(name)
    return bool(parents) and all(_onaction_is_actor(p, ctx, seen | {name}) for p in parents)


def _actor_onaction(canc, ctx: dict) -> bool:
    """Whether a file outside the definitions runs a call in an actor's scope: an on-action whose root is a movement
    (ACTOR_ONACTIONS, or a custom one every runner of which is)."""
    if not canc or not canc[0].key:
        return False
    return _onaction_is_actor(canc[0].key, ctx)
_LINKS_CACHE: dict = {}


def scope_links(repo: str = REPO) -> set[str]:
    """The engine's links that change the scope (event_targets_summary.txt's, an output that is not a value)."""
    path = os.path.join(repo, "docs", "engine", "event_targets_summary.txt")
    if path not in _LINKS_CACHE:
        out: set[str] = set()
        try:
            with open(path, encoding="utf-8") as fh:
                for line in fh:
                    parts = line.split("|")
                    if len(parts) > 3 and not line.startswith("#") and parts[2].strip() != "value":
                        out.add(parts[1].strip())
        except OSError:
            pass
        _LINKS_CACHE[path] = out
    return _LINKS_CACHE[path]


def _changes_scope(a: Node, links) -> bool:
    """Whether a block changes the scope: an iterator, a saved scope, a variable, a chain, `prev`/`root`/`owner`, or an
    engine link (`state_region`, `capital`, `executive`, `culture` ...); not a control block, a limit or a trigger's or
    effect's argument block."""
    key = a.key or ""
    if not key or key in CONTROL_KEYS or key in ("limit", "this", "THIS") or key.isdigit():
        return False
    return bool(ITER.match(key)) or key.startswith(("scope:", "var:", "local_var:", "global_var:")) or "." in key \
        or key in ("prev", "PREV", "root", "ROOT", "owner") or key in links


def _scope_changes(anc, links) -> list:
    """The ancestors that change the scope, a `switch`'s case (`scope:x = { ... }` under `switch`) not among them."""
    return [a for i, a in enumerate(anc) if _changes_scope(a, links) and not (i and anc[i - 1].key == "switch")]


def _saves_here(it: Node, saved: str, links) -> bool:
    """Whether a block saves its own scope as `saved` (at its own level: under no change of scope inside it)."""
    return isinstance(it.value, list) and any(
        x.key in SAVE_SCOPE and isinstance(x.value, str) and x.value.strip('"') == saved and not _scope_changes(xa, links)
        for x, xa in walk(it.value))


def _pop_at_calls(name: str | None, saved: str, ctx: dict, depth: int = 0, seen: frozenset = frozenset()) -> bool:
    """Whether every call of a definition is made inside a pop iterator that saves the iterated pop as `saved` (or at
    the top of a definition every call of which is): there `scope:<saved>` is the iterated pop, as in the deed's
    helpers (§ 13.3's pair seen)."""
    if name is None or depth > 10:
        return False
    base = name.split("#")[0]
    sites = ctx["callers"].get(base, ())
    if not sites or base in seen:
        return False
    for caller, _ckind, canc, _n in sites:
        changes = _scope_changes(canc, ctx["links"])
        pops = [a for a in changes if POP_ITER.match(a.key or "")]
        if pops and _saves_here(pops[-1], saved, ctx["links"]):
            continue
        if changes or not _pop_at_calls(caller, saved, ctx, depth + 1, seen | {base}):
            return False
    return True


def _split_link(word: str) -> tuple[str, str] | None:
    """(head, link) of a word read through a culture or religion link (`scope:x.culture` -> (`scope:x`, `culture`),
    `culture` -> (``, `culture`)), or None."""
    word = word.strip('"')
    segs = word.split(".")
    for i in range(len(segs) - 1, -1, -1):
        if segs[i].split(":")[-1] in IDENTITY_LINKS_ALL:
            return ".".join(segs[:i]), segs[i]
    return None


def _aliases(body, links) -> set[str]:
    """The names a definition saves its own scope under (`save_temporary_scope_as = x` at its top, under no scope
    change), and saves nowhere else in it: a read through one is a read of its own scope."""
    top, other = set(), set()
    for n, anc in walk(body):
        if n.key in SAVE_SCOPE and isinstance(n.value, str):
            (other if _scope_changes(anc, links) else top).add(n.value.strip('"'))
    return top - other


def _subject(head: str, anc, links, aliases=frozenset(), at_calls=None) -> tuple[str, str]:
    """Whose people a read through a culture or religion link is: ("own" | "voice" | "pop" | "top" | "walk" |
    "walktest" | "other", what): `own` the acting organization's names (ACTING_NAMES), `voice` its voice's
    (VOICE_NAMES), `top` the definition's own scope, `walk` a walked organization's (#2287's review)."""
    if head in OWN_HEADS:
        return ("voice" if head in VOICE_HEADS else "own"), head
    if head.startswith("scope:") and head.removeprefix("scope:") in aliases:
        return "top", ""
    changes = _scope_changes(anc, links)
    if head in ("", "this", "THIS"):
        target = changes[-1] if changes else None
    elif head in ("prev", "PREV"):
        if not changes:
            return "other", "`prev` at a definition's top (its caller's scope)"
        target = changes[-2] if len(changes) > 1 else None
        if target is not None and POP_ITER.match(target.key or "") and _picks_by_pop(changes[-1]):
            return "other", f"the iterated pop's, choosing in `{changes[-1].key}` by its people"
    elif head.startswith("scope:") and "." not in head:
        saved = head.removeprefix("scope:")
        pops = [a for a in changes if POP_ITER.match(a.key or "")]
        if pops and _saves_here(pops[-1], saved, links):
            below = changes[next(i for i, a in enumerate(changes) if a is pops[-1]) + 1:]
        elif not pops and at_calls is not None and at_calls(saved):
            below = changes
        else:
            return "other", f"`{head}`"
        picks = next((a.key for a in below if _picks_by_pop(a)), None)
        if picks:
            return "other", f"`{head}`, the iterated pop's, choosing in `{picks}` by its people"
        return "pop", head
    else:
        return "other", f"`{head}`"
    if target is None:
        return "top", ""
    if target.key in OWN_HEADS:
        return ("voice" if target.key in VOICE_HEADS else "own"), target.key
    if POP_ITER.match(target.key or ""):
        return "pop", target.key
    if _org_walk(target):
        outer = anc[:next(i for i, a in enumerate(anc) if a is target)]
        iters = [i for i, a in enumerate(outer) if _choosing_iter(a)]
        if any(outer[i].key.startswith("any_") for i in iters) or \
                (iters and any(a.key == "limit" for a in outer[iters[0] + 1:])):
            return "other", f"`{target.key}`, a walk over the organizations inside a condition that chooses what is " \
                            "outside it"
        if target.key.startswith("any_") or any(a.key == "limit" for a in outer):
            # a test of the organizations at the definition's own level: whoever reads the definition must not
            # choose by it (`_test_chooses`)
            return "walktest", target.key
        return "walk", target.key
    return "other", f"`{target.key}`"


# below a pop iterator, its own people may choose a country (the deed's kin and the flight's destination), a list's
# element (the deed's pair seen) or its own organization (D6), never a state, a pop or a character
POP_MAY_CHOOSE = re.compile(r"^(?:every|random|ordered|any)_(?:country|in_list|in_global_list)$")


def _picks_by_pop(a: Node) -> bool:
    """A block below a pop iterator in which a read of the pop's people would choose among others of the country."""
    return _choosing_iter(a) and not POP_MAY_CHOOSE.match(a.key or "")


def _choosing_iter(a: Node) -> bool:
    """A block that iterates over something other than the actors themselves (states, pops, characters, countries ...):
    a condition met inside it chooses among them."""
    key = a.key or ""
    return bool(ITER.match(key)) and not ACTOR_CALL_ITER.match(key) and not ORG_WALK.match(key)


def _in_condition(canc) -> bool:
    """Whether a call sits in a condition (a limit, a trigger block, an `any_` iterator's body, an `order_by`)."""
    return any(a.key in ("limit", "trigger", "order_by") or (a.key or "").startswith("any_") for a in canc)


def _test_chooses(name: str | None, ctx: dict, depth: int = 0, seen: frozenset = frozenset()) -> str | None:
    """Why a definition that tests the organizations' own people (a walk over them, at its own level) may choose among
    other things by it: a call of it, or of a trigger or value that depends on it, or a condition of an effect, made
    inside an iteration over states, pops, characters or countries. None when no reader chooses by it."""
    if name is None:
        return None
    base = name.split("#")[0]
    cache = ctx.setdefault("test_chooses_cache", {})
    if base in cache:
        return cache[base]
    if base in seen:
        return None
    if depth > 10:
        return f"a chain of calls from `{base}` too deep to read"
    cache[base] = None
    found = None
    # an effect reached here acts on a condition that depends on the test: each call of it chooses where it is made;
    # a trigger's or a value's number chooses only where a condition reads it (a value stored by an effect does not)
    acts = ctx["defs"].get(name, ("",))[0] == "effect"
    for caller, ckind, canc, _n in ctx["callers"].get(base, ()):
        iters = [a for a in canc if _choosing_iter(a)]
        if not acts and ckind == "effect" and not _in_condition(canc):
            continue
        if iters:
            found = f"`{base}` read in `{iters[-1].key}` of `{(caller or 'a file').split('#')[0]}`"
            break
        if caller is not None:
            found = _test_chooses(caller, ctx, depth + 1, seen | {base})
            if found:
                break
    cache[base] = found
    return found


def _actor_top(name: str | None, kind: str, ctx: dict, depth: int = 0, seen: frozenset = frozenset()) -> str | None:
    """Why the own scope of `name` may not be the acting organization (None when every call of it is made in a walk
    over movements or companies, in a block of one of the acting organization's names, or at the top of a definition
    that is; a definition of the organizations' no readable call reaches is trusted as one of their tops)."""
    if name is None:
        return "a file outside the definitions (an on-action)"
    base = name.split("#")[0]
    if kind in ("sgui", "event", "je", "entity"):
        return f"`{base}`'s own scope (a country's)"
    cache = ctx.setdefault("actor_top_cache", {})
    if base in cache:
        return cache[base]
    if base in seen:
        return None
    if depth > 10:
        return f"a chain of calls from `{base}` too deep to read"
    cache[base] = None
    found = None
    sites = ctx["callers"].get(base, ())
    if not sites:
        # a verb nothing calls runs, by its prefix, in its organization's scope; any other definition nothing calls
        # (a country's quarter, a state action, an organization's helper) is not an actor's top: fail closed
        found = None if base.startswith(VERB_PREFIX) and _is_root(base, kind) else \
            f"the top of `{base}`, which no call the audit reads reaches from an actor's scope"
    for caller, ckind, canc, _n in sites:
        changes = _scope_changes(canc, ctx["links"])
        if changes:
            key = changes[-1].key or ""
            why = None if key in OWN_HEADS or key in ACTOR_CALL_HOLDERS or ACTOR_CALL_ITER.match(key) else f"`{key}`"
            if why is None and ACTOR_CALL_ITER.match(key) and caller is not None and ckind not in (
                    "sgui", "event", "je", "entity") and (
                    caller.startswith(VERB_PREFIX) or (ctx["callers"].get(caller.split("#")[0]) and _actor_top(
                        caller, ckind, ctx, depth + 1, seen | {base}) is None)):
                # a walk over the actors made inside one actor's own doing (a verb, or a definition every call of
                # which is an actor's) runs the call as another's, a verb reaching each rival's people; a
                # dispatcher's walk (a country's pulse, or a definition of theirs nothing calls) runs each actor's own
                why = f"`{key}` inside the organizations' own doing (each walked actor is another organization)"
        elif caller is None:
            why = None if _actor_onaction(canc, ctx) else \
                f"the on-action `{canc[0].key if canc else '?'}`, not a movement's or a company's"
        else:
            why = _actor_top(caller, ckind, ctx, depth + 1, seen | {base})
        if why:
            found = why if " from `" in why or caller is None else f"{why} from `{caller.split('#')[0]}`"
            break
    cache[base] = found
    return found


def _pop_called(name: str | None, ctx: dict, depth: int = 0, seen: frozenset = frozenset()) -> bool:
    """Whether a definition is called inside a pop iteration (an iterator's limit, `order_by` or body), directly or
    through the definitions that call it (#2287's review)."""
    if name is None or depth > 10:
        return False
    base = name.split("#")[0]
    cache = ctx.setdefault("pop_called_cache", {})
    if base in cache:
        return cache[base]
    if base in seen:
        return False
    found = False
    for caller, _ckind, canc, _n in ctx["callers"].get(base, ()):
        if any(a.key and POP_ITER.match(a.key) for a in canc) or \
                (caller is not None and _pop_called(caller, ctx, depth + 1, seen | {base})):
            found = True
            break
    if depth == 0 or found:
        cache[base] = found
    return found


def _whose(head: str, anc, name: str, ctx: dict) -> tuple[str, str]:
    """`_subject` with the definition's aliases and its calls' saved pops."""
    cache = ctx.setdefault("alias_cache", {})
    if name not in cache:
        body = ctx["defs"][name][2].value if name in ctx["defs"] else []
        cache[name] = _aliases(body if isinstance(body, list) else [], ctx["links"])
    return _subject(head, anc, ctx["links"], cache[name], lambda saved: _pop_at_calls(name, saved, ctx))


def _nearest_change(anc, links) -> tuple[int | None, Node | None]:
    """(index, node) of the nearest ancestor that changes the scope (a `switch`'s case is not one)."""
    for i in range(len(anc) - 1, -1, -1):
        if _changes_scope(anc[i], links) and not (i and anc[i - 1].key == "switch"):
            return i, anc[i]
    return None, None


def _in_own_condition(anc, i: int) -> bool:
    """Whether what lies below `anc[i]` sits in that iterator's own condition: its `limit`, or an `any_` iterator's
    body (a trigger), with no `if` between."""
    below = anc[i + 1:]
    if any(a.key in ("if", "else_if", "else", "trigger_if", "trigger_else_if", "trigger_else") for a in below):
        return False
    if (anc[i].key or "").startswith("any_"):
        return True
    return bool(below) and below[0].key == "limit"


def _identity_block(a: Node) -> bool:
    """A block entered through a culture or religion link (`culture = { ... }`, `scope:x.religion ?= { ... }`)."""
    return bool(a.key) and isinstance(a.value, list) and _split_link(a.key) is not None


def _block_changes(block: Node, links) -> str | None:
    """The first key inside a block that changes the scope, or None."""
    for x, xa in walk(block.value if isinstance(block.value, list) else []):
        if _changes_scope(x, links) and not (xa and xa[-1].key == "switch"):
            return x.key
    return None


def _slot_value(v) -> bool:
    """A value that is the slot key (§ 14's `te_pa_mai<n>_who`, through any scope)."""
    if not isinstance(v, str):
        return False
    m = re.search(r"(?:^|\.)var:([A-Za-z0-9_$]+)$", v)
    return bool(m and SLOT_KEY.match(m.group(1)))


def _compare_body_problem(block: Node, links, allow=COMPARE_KEYS[2:]) -> str | None:
    """Why a culture or religion block is not a block of comparisons (`this = <value>`, under NOT/AND/OR only)."""
    changes = _block_changes(block, links)
    if changes:
        return f"it enters `{changes}` inside, carrying the people elsewhere"
    for x, _xa in walk(block.value if isinstance(block.value, list) else []):
        if x.key and x.key not in allow and x.key not in LOGIC_KEYS:
            return f"it tests `{x.key}` inside"
    return None


def _value_ok(v, anc, name, ctx) -> bool:
    """A comparison's other side that is allowed: the slot key, or a read through a link (judged where it is read)."""
    return _slot_value(v) or (isinstance(v, str) and _split_link(v) is not None)


def _chosen_body_problem(body, top: bool = True) -> str | None:
    """The first thing a country or a list element the iterated pop's people chose does beyond CHOSEN_BODY: conditions
    (`limit`, `if`) may choose among them, and a block of the home country's (HOME_SCOPES) may take one into its list
    and change relations with it (the deed's kin, § 13.3 D1)."""
    for x in body:
        if x.key in ("limit", "trigger"):
            continue
        if x.key in ("if", "else_if", "else") and isinstance(x.value, list):
            bad = _chosen_body_problem(x.value, top)
        elif top and x.key in HOME_SCOPES and isinstance(x.value, list):
            bad = _chosen_body_problem(x.value, False)
            bad = f"{x.key}.{bad}" if bad else None
        elif x.key in SAVE_SCOPE and isinstance(x.value, str) and "$" in x.value:
            bad = f"{x.key} = {x.value} (a name built from a parameter)"
        else:
            bad = None if x.key in CHOSEN_BODY else x.key
        if bad:
            return bad
    return None


def _note_chosen(body, ctx: dict) -> None:
    """Record the names and lists a chooser by the iterated pop's people saves its choice in (`chosen_use_flags`)."""
    for x, _xa in walk(body):
        if x.key in SAVE_SCOPE and isinstance(x.value, str):
            ctx.setdefault("chosen_names", set()).add(x.value.strip('"'))
        if x.key and x.key.startswith("add_to_") and x.key.endswith("list"):
            if isinstance(x.value, str):
                ctx.setdefault("chosen_lists", set()).add(x.value)
            else:
                ctx.setdefault("chosen_lists", set()).update(
                    y.value for y in x.value if y.key == "name" and isinstance(y.value, str))


def _pop_form(n: Node, anc, ctx: dict) -> str | None:
    """Why a read of the iterated pop's own culture or religion is not one of its forms (None when it is): an act's
    argument, or a comparison in the own condition of a country, a list element or an organization it chooses."""
    links = ctx["links"]
    if n.key in ("culture", "religion") and anc and (anc[-1].key or "").startswith(ARG_ACTS + VERB_REMOVALS):
        return None
    i, c = _nearest_change(anc, links)
    if c is not None and _identity_block(c):
        # `culture ?= { this = <the pop's> }` of an organization walked in the pop's iteration (the deed's verdict, D6)
        j, w = _nearest_change(anc[:i], links)
        if n.key == "this" and w is not None and _org_walk(w) and _in_own_condition(anc[:i + 1], j):
            return None
        return "the iterated pop's people compared inside another culture's or religion's scope"
    if c is not None and (POP_MAY_CHOOSE.match(c.key or "") or _org_walk(c)) and _in_own_condition(anc, i):
        if n.key not in COMPARE_KEYS + COUNTRY_POP_TESTS:
            return f"the iterated pop's people read by `{n.key}`, not compared (`culture`, `religion`, `this`, " \
                   f"{', '.join(f'`{k}`' for k in COUNTRY_POP_TESTS)})"
        if not (c.key or "").startswith("any_") and not _org_walk(c):
            body = c.value if isinstance(c.value, list) else []
            bad = _chosen_body_problem(body)
            if bad:
                return f"`{c.key}`, chosen by the iterated pop's people, does `{bad}` (it may be saved, join a list " \
                       "or have its relations changed: the deed's flight and its kin)"
            _note_chosen(body, ctx)
        return None
    return "the iterated pop's people read at its own level or below a choice (only an act's argument, or a " \
           "comparison in the own condition of a country, a list element or an organization it chooses, may read it)"


def identity_problems(n: Node, anc, name: str, kind: str, ctx: dict, reads: list[str]) -> list[str]:
    """(c), (d) in the organizations' own doing (#2287 and its review): why each culture or religion read at `n` is
    not one of the forms the identity bar allows (the comment above COMPARE_KEYS). `reads` are its words read through
    a culture or religion link (a value, a block's key)."""
    links = ctx["links"]
    out: list[str] = []
    block = isinstance(n.value, list)
    base = name.split("#")[0]
    for word in reads:
        head, _link = _split_link(word)
        whose, what = _whose(head, anc, name, ctx)
        entered = block and word == n.key
        if whose == "own":
            # (an `any_` pop test chooses no pops: it asks whether its people are there, as `culture_percent_state`
            # does; a deed's victims narrowed by it are `_people_chosen`'s)
            in_pop = any(a.key and POP_ITER.match(a.key) and not a.key.startswith("any_") for a in anc) or \
                _pop_called(name, ctx)
            if in_pop:
                out.append(f"the acting organization's ({what}) inside a pop iteration (or a definition one calls), "
                           "choosing pops by a people")
            elif entered and _block_changes(n, links):
                out.append(f"the acting organization's ({what}) entered as a scope that then enters "
                           f"`{_block_changes(n, links)}`: test it as a value (`is_homeland = {what}.culture`)")
        elif whose == "voice":
            why = _compare_body_problem(n, links, allow=VOICE_TESTS) if entered else \
                "read as a value: the voice's people choose nothing"
            if why:
                out.append(f"its voice's ({what}): {why} (only `{what} = {{ culture ?= {{ is_primary_culture_of = "
                           "... } }`)")
        elif whose == "pop":
            if entered:
                body = n.value if isinstance(n.value, list) else []
                why = None if body and all(x.key in SAVE_SCOPE for x in body) else \
                    "entered as a scope (only to be saved for the text: `culture = { save_scope_as = <name> }`)"
                if why is None:
                    ctx.setdefault("pop_people_names", set()).update(
                        x.value.strip('"') for x in body if isinstance(x.value, str))
            else:
                why = _pop_form(n, anc, ctx)
            if why:
                out.append(f"the iterated pop's ({what}): {why}")
        elif whose in ("top", "walk", "walktest"):
            if whose != "top" and base in WALK_TERMS:
                continue
            if whose == "top":
                why = _actor_top(name, kind, ctx)
                if why:
                    out.append(f"its own scope, not the acting organization's ({why})")
                    continue
            else:
                i, c = _nearest_change(anc, links)
                if c is None or not _org_walk(c) or not _in_own_condition(anc, i):
                    out.append(f"a walked organization's (`{what}`) outside its walk's own condition: only "
                               f"{', '.join(WALK_TERMS) or 'WALK_TERMS (none)'} may read it so")
                    continue
                chooses = _test_chooses(name, ctx) if whose == "walktest" else None
                if chooses:
                    # a test of the organizations at the definition's level, read where something is chosen by it
                    # (#2287's review: states chosen by whether a pop's people have an organization)
                    out.append(f"a walked organization's (`{what}`) in a test read where it chooses ({chooses})")
                    continue
            why = _compare_body_problem(n, links) if entered else \
                "read as a value (only compared, in a block of `this` tests, with the slot key or the iterated pop's)"
            if entered and why is None:
                bad = [x.value for x, _xa in walk(n.value) if x.key == "this" and not _value_ok(x.value, anc, name,
                                                                                                    ctx)]
                why = f"compared with `{bad[0]}`, not the slot key or a people read through a link" if bad else None
            if why:
                who = "its own scope" if whose == "top" else f"a walked organization's (`{what}`)"
                out.append(f"{who}: {why}; the acting organization's people are read as `scope:te_pa_orgv_mv.culture`"
                           " (the verbs') or `scope:te_pa_org_mv.culture` (the month's)")
        else:
            out.append(what)
    return out


def implicit_problem(n: Node, anc, name: str, kind: str, ctx: dict) -> str | None:
    """(c), (d) a test or an iteration that reads a people with no culture or religion link (#2287's review): an
    iteration over cultures, religions or homelands; a comparison (`culture = <value>`) of the current scope's people
    judged by whose that scope is; any other test of a people allowed only inside an allowed block of a people (its
    tests are that block's). None when allowed."""
    key = n.key
    if not _identity_test(key) or key in ctx["defs"]:
        return None  # (a call of a scripted trigger, effect or value is read in its definition)
    links = ctx["links"]
    if ITER.match(key):
        return f"`{key}`: an iteration over a kind of people"
    if _split_link(key) is not None and isinstance(n.value, list):
        return None  # a block entered through a link: identity_problems
    _i, c = _nearest_change(anc, links)
    if c is not None and _identity_block(c):
        return None  # a test inside a block of a people: judged at the block
    if key in ("culture", "religion") and isinstance(n.value, str):
        if anc and (anc[-1].key or "").startswith(ARG_ACTS + VERB_REMOVALS + KIND_MODIFIER_EFFECTS):
            return None  # an act's argument, not a test (c_arg, and the modifier rules)
        # the current scope's people compared with the value's: the value is judged where it is read
        if not _value_ok(n.value, anc, name, ctx):
            return f"`{key} = {n.value}`: compared with a people held in a bare scope"
        split = _split_link(n.value)
        if split and _whose(split[0], anc, name, ctx)[0] == "pop" and _pop_form(n, anc, ctx) is None:
            return None  # a country, list element or organization the iterated pop's people choose (its form)
        whose, what = _whose("", anc, name, ctx)
        if whose == "own":
            return None
        if whose in ("top", "walk", "walktest"):
            if whose == "top":
                why = _actor_top(name, kind, ctx)
                return None if why is None and _slot_value(n.value) else \
                    f"`{key} = {n.value}` of its own scope: only compared with the slot key, and at an actor's top" \
                    + (f" ({why})" if why else "")
            i, c2 = _nearest_change(anc, links)
            if whose == "walktest" and _test_chooses(name, ctx):
                return f"`{key} = {n.value}` of a walked organization in a test read where it chooses " \
                       f"({_test_chooses(name, ctx)})"
            if name.split("#")[0] in WALK_TERMS or (c2 is not None and _org_walk(c2) and _in_own_condition(anc, i)):
                return None
            return f"`{key} = {n.value}` of a walked organization outside its walk's own condition"
        if whose == "pop":
            if split and what.startswith("any_") and _whose(split[0], anc, name, ctx)[0] == "own":
                return None  # whether its own people are there (an `any_` test chooses no pops)
            return f"`{key} = {n.value}`: the iterated pop chosen by its people at its own level"
        return f"`{key} = {n.value}` tests the people of {what or 'a scope'}"
    values = [x.value for x, _xa in walk([n]) if isinstance(x.value, str)]
    if any(_slot_value(v) for v in values):
        return f"`{key}` reads the slot key other than in a comparison with a movement's own people (`culture ?= {{ " \
               "this = <slot key> }`, § 14's attach): a slot may hold another organization's people, and the audit " \
               "cannot tell its own slot from another's; read its own people as `scope:te_pa_orgv_mv.culture`"
    if any(_split_link(v) for v in values):
        return None  # the people are read through a link, judged there
    return f"`{key} = {n.value if isinstance(n.value, str) else '{ ... }'}` reads a people with no link (by the " \
           "current scope's own identity, a country's cultures or a bare scope)"


def _text_store(node: Node) -> bool:
    """Whether a `set_variable` block stores into one of CHOSEN_TEXT_VARS (its `name` a literal one of them)."""
    return isinstance(node.value, list) and any(
        c.key == "name" and isinstance(c.value, str) and c.value.strip('"') in CHOSEN_TEXT_VARS for c in node.value)


def chosen_use_flags(defs, own_names, ctx: dict) -> list[Flag]:
    """(c) a country a pop's people chose (the deed's flight and kin, saved in its chooser: `chosen_names`) named in the
    organizations' own doing other than as CHOSEN_USES (#2287's review): entered as a scope, or picked again by
    `this = scope:<it>`, it would be acted on as the victims' kin."""
    out: list[Flag] = []
    names = ctx.get("chosen_names") or set()
    lists = ctx.get("chosen_lists") or set()
    texts = ctx.get("pop_people_names") or set()

    def rx(xs):
        return re.compile(r"(?:^|[^A-Za-z0-9_])scope:(" + "|".join(re.escape(x) for x in sorted(xs)) +
                          r")(?![A-Za-z0-9_])") if xs else None

    word, text = rx(names), rx(texts)
    stored = re.compile(r"(?:^|[^A-Za-z0-9_])var:(" + "|".join(re.escape(x) for x in CHOSEN_TEXT_VARS) +
                        r")(?![A-Za-z0-9_])")
    for name in sorted(own_names):
        _kind, rel, node = defs[name]
        for n, anc in walk(node.value if isinstance(node.value, list) else []):
            shown = f"`{n.key} = {n.value if isinstance(n.value, str) else '{ ... }'}`"
            if any(isinstance(w, str) and stored.search(w) for w in (n.key, n.value)):
                out.append(Flag(rel, n.line, "c_people", name.split("#")[0],
                                f"{shown}: a country the iterated pop's people chose, stored for the text, read by "
                                "script (only the localization may read a CHOSEN_TEXT_VARS variable)"))
            if n.key in SAVE_SCOPE or n.key == "clear_saved_scope":
                continue
            if lists and n.key and ITER.match(n.key) and n.key.endswith("_in_list") and isinstance(n.value, list) \
                    and any(c.key in ("list", "variable") and isinstance(c.value, str)
                            and (c.value in lists or "$" in c.value) for c in n.value):
                bad = _chosen_body_problem([c for c in n.value if c.key not in ("list", "variable")])
                if bad and not n.key.startswith("any_"):
                    out.append(Flag(rel, n.line, "c_people", name.split("#")[0],
                                    f"{shown}: a list of the countries the iterated pop's people chose, walked to do "
                                    f"`{bad}`: the victims' kin only have their relations changed"))
            for w, as_key in ((n.key, True), (n.value if isinstance(n.value, str) else None, False)):
                if not w:
                    continue
                if text and text.search(w) and n.key != "exists":
                    out.append(Flag(rel, n.line, "c_people", name.split("#")[0],
                                    f"{shown}: the iterated pop's culture or religion, saved for the text, read by "
                                    "script (only the customizable localization may read it)"))
                if not word or not word.search(w):
                    continue
                holder = anc[-1].key if anc else None
                if not as_key and ((n.key, holder) in CHOSEN_USES or (n.key, None) in CHOSEN_USES):
                    continue
                if not as_key and n.key == "value" and holder == "set_variable" and _text_store(anc[-1]):
                    continue
                out.append(Flag(rel, n.line, "c_people", name.split("#")[0],
                                f"{shown}: a country the iterated pop's people chose, used other than as the flight's "
                                "destination (`move_partial_pop`'s `state`), the relations' country or `exists`: the "
                                "victims' kin are never acted on"))
    return out


def call_sites(defs, vanilla: set[str], others, runs=()) -> dict:
    """{callee: [(caller, its kind, the call's ancestors, the call's node)]} for every literal call of a scripted
    effect, trigger or value in the mod's definitions and in the files outside them (caller None, the file's top block
    the first ancestor), and every call the reaches (`runs`) resolved through a parameter or a pattern."""
    names = {n.split("#")[0] for n, (k, _f, _d) in defs.items() if k in ("effect", "trigger", "value")}
    callers: dict = {}

    def scan(caller, kind, body, base=()):
        for n, anc in walk(body, base):
            for w in (n.key, n.value if isinstance(n.value, str) else None):
                if w in names:
                    callers.setdefault(w, []).append((caller, kind, anc, n))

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
                callers.setdefault(callee, []).append((caller, kind, anc, n))
    return callers


ORG_DEFINITIONS = ("te_pa_org", "te_pa_ma_")
VERB_PREFIX = "te_pa_orgv_"


def acting_saves(defs, vanilla: set[str], ctx: dict) -> dict:
    """{name: sorted definitions}: each name an organization's definition (ORG_DEFINITIONS) saves at its own scope
    where that is an actor's (`_actor_top`), the names a verb could take for the acting organization."""
    out: dict = {}
    for name, (kind, _rel, node) in defs.items():
        base = name.split("#")[0]
        if name in vanilla or not base.startswith(ORG_DEFINITIONS) or not isinstance(node.value, list) or \
                kind in ("sgui", "event", "je", "entity"):
            continue
        for n, anc in walk(node.value):
            if n.key in SAVE_SCOPE and isinstance(n.value, str) and "$" not in n.value and \
                    not _scope_changes(anc, ctx["links"]) and _actor_top(name, kind, ctx) is None:
                out.setdefault(n.value.strip('"'), set()).add(base)
    return {k: sorted(v) for k, v in sorted(out.items())}


def own_fill_flags(defs, vanilla: set[str], others, ctx: dict, index=()) -> list[Flag]:
    """(c) the acting organization's names (TRUSTED_FILLS), filled only from it, anywhere in the mod: a save at a
    definition's own scope or under the name's own links, every call of that definition made in an actor's scope. A
    name built from a parameter is read as each call makes it."""
    out: list[Flag] = []
    index_by: dict = {}
    for callee, args, _caller in index:
        index_by.setdefault(callee, []).append(args)
    items = [(name, kind, rel, node.value) for name, (kind, rel, node) in defs.items()
             if name not in vanilla and isinstance(node.value, list)]
    items += [(None, "other", rel, [t]) for rel, tops in others for t in tops]

    def names_of(word: str, name: str | None) -> list[str]:
        word = word.strip('"')
        return [word] if "$" not in word else [
            w.strip('"') for args in index_by.get((name or "").split("#")[0], ())
            if "$" not in (w := _subst(word, dict(args)))]

    def acting_name(saved: str, seen: frozenset) -> str | None:
        """Why `scope:<saved>` may not be the acting organization (None when every save of it is one: at its
        definition's own scope, every call of that definition in an actor's scope)."""
        if saved in TRUSTED_FILLS:
            return None  # its own saves are checked as the trusted names'
        found = False
        for nm, kd, _rl, body in items:
            for x, xa in walk(body):
                if x.key in SAVE_SCOPE and isinstance(x.value, str) and saved in names_of(x.value, nm):
                    found = True
                    ch = _scope_changes(xa, ctx["links"])
                    if ch and not (len(ch) == 1 and ch[0].key.startswith("var:")
                                   and not holder(ch[0].key[4:], seen)):
                        return f"`scope:{saved}`, saved under `{ch[0].key}` in `{(nm or '?').split('#')[0]}`"
                    if ch:
                        continue
                    why = (None if _actor_onaction(xa, ctx) else "an on-action not a movement's") if nm is None \
                        else _actor_top(nm, kd, ctx)
                    if why:
                        return f"`scope:{saved}`, saved in {why}"
        return None if found else f"`scope:{saved}`, saved nowhere the audit reads"

    def holder(var: str, seen: frozenset = frozenset()) -> str | None:
        """Why the variable `var` may hold another organization than an acting one (None when every write of it,
        anywhere in the mod, is `set_variable` from an acting name or another such holder: the petition's
        `te_pa_move_org`, from `te_pa_move_ocand`, from the nominating organization's `te_pa_org_nom`; #2287's review).
        A cycle or a write of another kind fails closed."""
        if var in seen:
            return f"`var:{var}`, written from itself"
        seen = seen | {var}
        found = False
        for nm, _kd, _rl, body in items:
            for x, _xa in walk(body):
                if x.key not in STORE_EFFECTS | {"change_variable", "clamp_variable"}:
                    continue
                if isinstance(x.value, str):
                    if var in names_of(x.value, nm):
                        return f"`{x.key} = {x.value}` in `{(nm or '?').split('#')[0]}`"
                    continue
                if not any(c.key == "name" and isinstance(c.value, str) and var in names_of(c.value, nm)
                           for c in x.value):
                    continue
                found = True
                vals = [c.value for c in x.value if c.key == "value"]
                v = vals[0] if len(vals) == 1 and isinstance(vals[0], str) and x.key == "set_variable" else None
                if v and v.startswith("scope:") and "." not in v:
                    why = acting_name(v[6:], seen)
                elif v and v.startswith("var:") and "." not in v:
                    why = holder(v[4:], seen)
                else:
                    why = f"`{x.key}` of `{var}` in `{(nm or '?').split('#')[0]}` from " \
                          f"`{vals[0] if vals and isinstance(vals[0], str) else '{ ... }'}`"
                if why:
                    return why
        return None if found else f"`var:{var}`, written nowhere the audit reads"

    for name, kind, rel, body in items:
        for n, anc in walk(body):
            if n.key in STORE_EFFECTS and isinstance(n.value, list) and \
                    any(c.key == "name" and c.value == "te_pa_r_firm" for c in n.value) and \
                    (name or "").split("#")[0] not in ROW_WRITERS:
                out.append(Flag(rel, n.line, "c_fill", (name or rel).split("#")[0],
                                f"`{n.key}` of `te_pa_r_firm` outside the row's builders ({', '.join(ROW_WRITERS)}): a "
                                "verb called in a row's organization (`var:te_pa_r_firm`) runs as that organization"))
            if n.key not in SAVE_SCOPE or not isinstance(n.value, str):
                continue
            word = n.value.strip('"')
            saved = [word] if "$" not in word else [
                w.strip('"') for args in index_by.get((name or "").split("#")[0], ())
                if "$" not in (w := _subst(word, dict(args)))]
            for s in saved:
                if s not in TRUSTED_FILLS:
                    continue
                allowed = set(TRUSTED_FILLS[s]) | OWN_HEADS
                changes = _scope_changes(anc, ctx["links"])
                bad = next((a.key for a in changes if a.key not in allowed), None)
                held = changes[0].key[4:] if len(changes) == 1 and changes[0].key.startswith("var:") and \
                    "." not in changes[0].key else None
                if s in TRUSTED_SITES and (name or "").split("#")[0] not in TRUSTED_SITES[s]:
                    # #2287's review: a trusted name is saved only at its pinned sites, whatever the callers
                    why = f"`{(name or rel).split('#')[0]}`, not one of its pinned sites " \
                          f"({', '.join(TRUSTED_SITES.get(s, ())) or 'none'}; TRUSTED_SITES)"
                elif held is not None:
                    # a variable that holds the acting organization (#2287's review: A2b's petition)
                    why = holder(held)
                    why = f"`var:{held}`, which may hold another: {why}" if why else None
                elif bad:
                    why = f"`{bad}`"
                elif name is None:
                    why = None if _actor_onaction(anc, ctx) else \
                        f"the on-action `{anc[0].key if anc else '?'}`, not a movement's or a company's"
                else:
                    why = _actor_top(name, kind, ctx)
                if why:
                    out.append(Flag(rel, n.line, "c_fill", (name or rel).split("#")[0],
                                    f"`{n.key} = {s}` in {why}: the organizations' own doing reads "
                                    f"`scope:{s}` as the acting organization (or its voice), so it is saved only "
                                    "from it: at a definition's own scope or under its own links, every call of that "
                                    "definition made in a walk over movements or companies"))
    return out


def _enslaved_test(n: Node) -> bool:
    return n.key in ENSLAVED_TESTS and isinstance(n.value, str) and n.value.strip('"') in ENSLAVED_VALUES


def _enslaved_polarities(nodes, ctx: dict | None, depth: int = 0, seen: frozenset = frozenset()) -> set[bool]:
    """How a condition tests enslavement: True where it can hold only of the enslaved (`is_pop_type = slaves`), False
    where only of the free (the test under a NOT, NOR or NAND). A test inside an iteration within the condition asks
    whether slaves are somewhere (`any_scope_pop`), which chooses no pop, and is not read. A scripted trigger the
    condition calls is read too (`x = no` turns it over)."""
    out: set[bool] = set()
    follow = ctx["triggers"] if ctx else set()
    for n, anc in walk(nodes):
        if any(a.key and ITER.match(a.key) for a in anc):
            continue
        negated = sum(1 for a in anc if a.key in ("NOT", "NOR", "NAND")) % 2 == 1
        if _enslaved_test(n):
            out.add(not negated)
        elif n.key in follow and n.key not in seen and depth < 8:
            flip = negated != (n.value == "no")
            for c in [n.key, *_copies(ctx["defs"], n.key)]:
                body = ctx["defs"][c][2].value
                if isinstance(body, list):
                    out |= {p != flip for p in _enslaved_polarities(body, ctx, depth + 1, seen | {n.key})}
    return out


def _enslaved_harm(n: Node) -> str | None:
    """Why an act harms the pops it reaches (ENSLAVED_HARM, ENSLAVED_SIGNED), or None: it frees or helps them, or is
    no act on pops."""
    if not n.key or not isinstance(n.value, (list, str)):
        return None
    if n.key.startswith(ENSLAVED_HARM):
        return "a `set_` is not read as a raise" if n.key.startswith("set_") else "it removes, moves or changes them"
    sign = next((s for k, s in ENSLAVED_SIGNED.items() if n.key.startswith(k)), None)
    if sign is None:
        return None
    figures = [n.value] if isinstance(n.value, str) else [
        c.value for c in n.value if c.key in ("value", "wealth_distribution", "percent")]
    try:
        numbers = [float(f) for f in figures]
    except (TypeError, ValueError):
        numbers = []
    if not numbers or len(numbers) != len(figures):
        # a script value: radicals are read as added (the common form), loyalists and wealth as given
        return "it adds radicals, or by a figure the audit cannot read as negative" if sign > 0 else None
    return ("it adds radicals" if sign > 0 else "its figure is negative") if any(x * sign > 0 for x in numbers) \
        else None


def _enslaved_chosen(n: Node, anc, ctx: dict | None) -> str | None:
    """How enslavement chooses the pops the act `n` reaches, or None: `pop_type = slaves` as its own argument, or a
    test of enslavement that holds in a limit above it (an iterator's or an `if`'s; for an `else`, the test under a
    NOT in the `if` that failed)."""
    if isinstance(n.value, list) and any(c.key == "pop_type" and _enslaved_test(c) for c in n.value):
        return "its argument `pop_type = slaves`"
    for i, a in enumerate(anc[:-1]):
        # `switch = { trigger = is_pop_type slaves = { ... } }`: the case is the test
        if a.key == "switch" and anc[i + 1].key in ENSLAVED_VALUES and any(
                c.key == "trigger" and c.value == "is_pop_type" for c in a.value):
            return "the `slaves` case of a `switch` on `is_pop_type` above it"
    for lim, i in _limits_above(anc):
        if any(lim is c for c in anc[i].value):
            failed = False
        elif anc[i].key in ("else", "else_if"):
            failed = True  # the limit of an `if` before this `else`: the act runs where it did not hold
        else:
            continue
        if (not failed) in _enslaved_polarities(lim.value, ctx):
            return "`is_pop_type = slaves` in a limit above it" + (" (the `else` of a test for the free)" if failed
                                                                   else "")
    return None


def check_definition(name: str, kind: str, rel: str, node: Node, keys: set[str], laws: set[str], *,
                     state: bool, verb: bool, ctx: dict | None = None) -> list[Flag]:
    """The flags of one definition. `state`: reached from a state action, rule (b); `verb`: the organizations' own
    doing (a verb, and every other of their effects but a state action's: their turn, a stage's change, the deed's
    verdict), rule (c). `ctx` holds the definitions (`defs`), the scripted triggers' names (`triggers`) and the scopes
    saved on a pop (`pop_saved`), for the reading of what chooses an act's people."""
    flags: list[Flag] = []
    pop_saved = ctx["pop_saved"] if ctx else set()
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
        # (b) a state action: no reading of or argument by a kind of people at all
        if state:
            if n.key in IDENTITY_ARGS or (n.key and IDENTITY_NAME.search(n.key) and not n.key.startswith("te_")):
                flag(n, "b_arg", f"a culture, religion, homeland or acceptance reading in a state action, `{n.key}`")
            elif isinstance(n.value, str) and _has_identity_link(n.value) and not (
                    n.key == "value" and anc and _display_store(anc[-1])):
                # (a display copy is kept for the text, wherever the ledger or the row is written)
                flag(n, "b_arg", f"a value read through a culture or religion link in a state action, "
                                 f"`{n.key} = {n.value}`")
            if n.key and n.key.startswith(STATE_FORBIDDEN):
                flag(n, "b_effect", f"`{n.key}` in a state action: it acts on a kind of people, not the organization")
        # a law changed: (b) in a state action, (c) by the organizations' own script (nothing in the design changes a
        # law from an organization's effect; one of a group that acts by kind would be the same act)
        if (state or verb) and n.key in LAW_CHANGES:
            code, by = ("b_law", "a state action") if state else ("c_law", who)
            written = n.value if isinstance(n.value, str) else "{ ... }"
            law = _law_of(n.value)
            if law is None:
                flag(n, code, f"`{n.key}` in {by} names a law the audit cannot read (`{written}`)")
            else:
                # the review of 2026-12-04: a law built from a parameter is read with each call's arguments, and one
                # still built from a parameter, or that neither the mod nor vanilla defines, fails closed
                known = (ctx or {}).get("all_laws")
                for one in _law_readings(law, (ctx or {}).get("args_of", {}).get(name, ())):
                    if "$" in one or (known is not None and one not in known):
                        flag(n, code, f"`{n.key}` in {by} names a law the audit cannot read (`{written}`"
                                      + (f", read as `{one}`" if one != law else "") + "): built from a parameter "
                                      "no call fills, or a law neither the mod nor vanilla defines")
                    elif one in laws:
                        why = (ctx or {}).get("law_why", {}).get(one)
                        flag(n, code, f"{by} changes `{one}`, a law of a group that acts by kind of people"
                                      + (f" (`{written}`)" if one != law else "") + (f" ({why})" if why else ""))
        # (e) harm chosen by enslavement (#2294): in a state action and in the organizations' own doing alike
        if state or verb:
            harm = _enslaved_harm(n)
            chosen = _enslaved_chosen(n, anc, ctx) if harm else None
            if chosen:
                flag(n, "b_enslaved" if state else "c_enslaved",
                     f"`{n.key}` in {'a state action' if state else who} harms the enslaved, chosen by {chosen} "
                     f"({harm}): the enslaved are a people, so only what frees or helps them may select by "
                     "enslavement (`change_poptype`, loyalists, radicals taken away, wealth given)")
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
            # (c), (d) a culture or religion read is its own movement's, its voice's or the iterated pop's (#2287)
            if not state and ctx and "callers" in ctx:
                reads = []
                if isinstance(n.value, str) and _split_link(n.value) and not (
                        anc and (_slot_store(anc[-1], pop_saved) or _display_store(anc[-1]))):
                    reads.append(n.value)
                if n.key and isinstance(n.value, list) and _split_link(n.key):
                    # a block entered through a culture or religion link (`scope:x.culture = { ... }`,
                    # `culture ?= { ... }`); a test written `culture = <value>` is judged by its value
                    reads.append(n.key)
                shown = n.value if isinstance(n.value, str) else "{ ... }"
                for whose in identity_problems(n, anc, name, kind, ctx, reads)[:1]:
                    flag(n, "c_people", f"`{n.key} = {shown}` in {who}: a culture or religion of {whose}; not one of "
                                        "the forms its own movement's, its voice's, the slot key's or the iterated "
                                        "pop's people may be read in (pa_identity_audit's COMPARE_KEYS comment)")
                why = implicit_problem(n, anc, name, kind, ctx)
                if why:
                    flag(n, "c_people", f"{why}, in {who}: the organizations' own doing reads only its own movement's "
                                        "people (`scope:te_pa_orgv_mv.culture`), its voice's, the slot key's or the "
                                        "iterated pop's, in the forms the audit names")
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
            # (#2287: a removal is such an act whatever its arguments, so a kill or a move inside the acceptance
            # iterator is chosen by standing alone, never narrowed by a people, its own movement's included)
            acts = isinstance(n.value, (list, str)) and n.key and (
                n.key in VERB_POP_ACTS or n.key.startswith(VERB_REMOVALS)
                or (n.key.startswith(ARG_ACTS) and isinstance(n.value, list)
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
            # vanilla 1.15's declared modifiers: `modifier = <name>` at the strength its `value` reads (#2277's review)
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


def _args_of(runs) -> dict:
    """{definition: [the arguments of each call the reaches followed into it]}, a call without arguments (a root's own
    reading, or a call with none) left out where another fills them: a law named from a parameter is read with these
    (`_law_readings`), and with none it stays unread and fails closed."""
    out: dict = {}
    for run in runs:
        for name, args, _site in run.contexts:
            out.setdefault(name, set()).add(tuple(args))
    return {name: sorted(a for a in calls if a) or [()] for name, calls in out.items()}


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


def audit(mod_state=None, mod_path: str | None = None, vanilla_dir: str | None = None,
          reviewed: tuple[dict, ...] | None = None) -> AuditResult:
    """The flags of the organizations' script under `mod_path`, those OWNER_ALLOWED allows (or `reviewed`, for a test)
    marked, and the entries that fail in `stale`."""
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
    for label, rs in (("all", roots), ("b", state_roots), ("c", verb_roots)):
        run = runs[label] = reach(defs, rs, vanilla=vanilla, patterns=patterns, engine=engine, entities=entities)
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
                  entities=entities)
    reached = {n for n in runs["all"].names if n not in vanilla}
    state_reached = {n for n in runs["b"].names if n not in vanilla}
    verb_reached = {n for n in runs["c"].names if n not in vanilla}
    # (c) binds the organizations' own doing: a verb, and every other of their effects a state action does not reach
    # (their turn, a stage's change, the deed's verdict), #2262's review
    own = verb_reached | (reached - state_reached)
    ctx = {"defs": defs, "triggers": {n for n, (k, _f, _d) in defs.items() if k == "trigger"},
           "values": {n for n, (k, _f, _d) in defs.items() if k == "value"},
           "law_why": {law: f"{group_of[law]}, {law_groups[group_of[law]]}" for law in laws},
           # every law the mod or vanilla defines, and each definition's calls' arguments (a law built from a
           # parameter, the review of 2026-12-04)
           "all_laws": set(group_of) or None,
           "args_of": _args_of(runs.values()),
           "pop_saved": _pop_saved(defs, runs["all"].names | runs["b"].names | runs["c"].names),
           "callers": call_sites(defs, vanilla, others, runs.values()), "links": scope_links(),
           "onaction_parents": onaction_parents(others)}
    result = AuditResult(roots=len(roots), law_groups=law_groups)
    for name in sorted(reached | state_reached | verb_reached):
        kind, rel, node = defs[name]
        result.definitions_read += 1
        if not isinstance(node.value, list):
            node = Node(node.key, node.op, [Node("value", "=", node.value, node.line)], node.line)
        found = check_definition(name, kind, rel, node, keys, laws, state=name in state_reached,
                                 verb=name in own, ctx=ctx)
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
        state, verb = "b" in labels, "c" in labels or labels == {"all"}
        if (name, state, verb) not in checked:
            kind, vrel, node = defs[name]
            if not isinstance(node.value, list):
                node = Node(node.key, node.op, [Node("value", "=", node.value, node.line)], node.line)
            checked[(name, state, verb)] = check_definition(name, kind, vrel, node, keys, laws, state=state,
                                                            verb=verb, ctx=ctx)
        for f in checked[(name, state, verb)]:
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
    # (c) the acting organization's names, filled only from it (#2287)
    result.flags.extend(own_fill_flags(defs, vanilla, others, ctx, index))
    # (c) a country the iterated pop's people chose, used only as the flight's destination or the relations' (#2287's
    # review)
    result.flags.extend(chosen_use_flags(defs, {n for n in own if n not in vanilla}, ctx))
    result.acting_saves = acting_saves(defs, vanilla, ctx)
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
                f"vanilla's, {result.modifiers_read} static modifiers, {result.entities_read} entities started")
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
           "with the owner's words and the decision it rests on, and printed below.", "",
           "A state action's read of its own organization's people that decides only its availability or price was "
           "decided by the owner, 2026-12-02 (\"I think this is fair to allow, I think.\"), and is held by this list "
           "since the coordinator's decision of the same day, not by a rule: the audit flags every such read, and the "
           "coordinator lists one after reading it against the checklist below (`AVAILABILITY_CHECKLIST`). Two "
           "break-it reviews of a rule for it found 34 of 64 and then 63 of 67 forbidden forms passing; it is kept on "
           "the branch `pa7-audit-avail-rule`.", ""]
    out += [f"{i}. {c}" for i, c in enumerate(AVAILABILITY_CHECKLIST, 1)]
    out += ["", "A verb's \"own movement\" is checked, not assumed (#2287, narrowed by its review to a list of forms): in "
            "the organizations' own doing a culture or religion read is the acting organization's only as a test's "
            "value or a block of tests through the two names below (never inside a pop iteration that chooses), as "
            "its voice's in a block of `is_primary_culture_of`, as its own scope's or a walked organization's only "
            "compared with the slot key or the iterated pop's own, or as the iterated pop's own choosing a country, a "
            "list's element or its own organization; any other is another people's (`c_people`), and a trusted name "
            "filled from anything but the acting organization, or from a variable some write of which is not, fails "
            "(`c_fill`). Pinned sites (`TRUSTED_SITES`): "
            + "; ".join(f"`{k}` at {', '.join(f'`{d}`' for d in v)}" for k, v in TRUSTED_SITES.items())
            + f". `WALK_TERMS`: {', '.join(f'`{w}`' for w in WALK_TERMS) or 'none'}.", "",
            "## The acting organization's names", "",
            f"- trusted: {', '.join(f'`scope:{n}`' for n in ACTING_NAMES)} (the acting organization), "
            f"{', '.join(f'`scope:{n}`' for n in VOICE_NAMES)} (its voice); a verb is also run in "
            f"{', '.join(f'`{h}`' for h in sorted(ACTOR_CALL_HOLDERS))}",
            "- every name the organizations' definitions save at an actor's own scope (a read of an untrusted one's "
            "people fails):"]
    holders = {h.removeprefix("scope:") for h in ACTOR_CALL_HOLDERS}
    for saved, where in result.acting_saves.items():
        mark = "trusted" if saved in ACTING_NAMES + VOICE_NAMES else \
            "a verb run in it is the organization's; a read of its people fails" if saved in holders else "not trusted"
        out.append(f"  - `{saved}` ({mark}): {', '.join(f'`{d}`' for d in where)}")
    out += ["", "## Flags", ""]
    if not result.unreviewed:
        out += ["_None._", ""]
    for f in result.unreviewed:
        out.append(f"- `{f.file}` — `{f.definition}` — [{f.rule}] {f.message}")
    out += ["", "## Reviewed: the owner's allowances (`OWNER_ALLOWED`)", ""]
    if not entries:
        out += ["_None._", ""]
    for e in entries:
        out.append(f"- `{e.get('file')}` — `{e.get('definition')}` — [{e.get('rule')}] \"{e.get('says')}\": "
                   f"{e.get('reason')} (`{e.get('decision')}`) **{e.get('date')}**, the owner: {e.get('owner')}")
    if result.stale:
        out += ["", "### Entries that fail", ""]
        out += [f"- {t.tag}" for t in result.stale]
    out += ["", "## Coverage", "", f"- roots: {result.roots}", f"- definitions read: {result.definitions_read}",
            f"- vanilla definitions reached: {result.vanilla_read}",
            f"- static modifiers read (added by a state action or the organizations' own script): "
            f"{result.modifiers_read}",
            f"- entities started (a journal entry, a decree, a trait, ...): {result.entities_read}",
            f"- flags: {len(result.unreviewed)}", f"- reviewed: {len(result.exemptions)}", "",
            "## Law groups that act by kind of people", "",
            "A state action, or the organizations' own script, that changes a law of one of these groups, or adds a "
            "modifier type named for one of these laws (its enactment chance or speed), fails; a general enactment "
            "modifier added behind a test of which law is being enacted is not caught. An organization may still ask "
            "for any of them, in either direction (its Demand, its petition, the government's pledge): a law names no "
            "people, and the identity rule is that nothing targets a specific ethnic or religious group (the owner, "
            "2026-12-04). What limits a Demand is relevance: an organization petitions only for laws that bear on the "
            "people it speaks for (`ORG_DEMAND_GROUPS`, each type's groups with a reason).", ""]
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
