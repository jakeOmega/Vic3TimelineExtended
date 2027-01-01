"""Private Actors chassis: the reach test (docs/superpowers/specs/2026-12-01-pa-actor-chassis-design.md § 7.7).

A movement actor runs the firms' shared definitions with a political movement as THIS, and a read the engine supports
for a company and not for a political movement returns 0 there with no log line. So a movement actor's path is proved
here, by scripts/analysis/pa_actor_reach.py, not by a clean log:

- from the movement roots (MA_ROOTS, which each slice extends: a definition, or a walk's body in one, named
  <definition>@<iterator>#<n>), entering only the movement's side of a kind gate (te_pa_is_ma), nothing reached is
  bound to a company: no company-only engine token, company or building type,
  per-type generated name or company-type index; no variable read on the actor that only the firm's side writes; no
  walk over companies; no timed mark on the actor (a days/months/years variable never expires on a movement);
- every walk over companies in the system is classed in the walk table (WALKS, § 7.3), and the table has no row no walk
  matches, so a builder who adds a walk classes it; each walk classed S2 has its sibling over the country's political
  movements beside it, and the sibling's body is a movement root;
- no firm's path calls a movement actor's own definitions (te_pa_ma_*, te_pa_gen_ma_*) outside the movement's side of a
  kind gate or a political movement's scope (§ 7.7, 1);
- the classifier still classes the inventory's twenty definitions checked by hand as the hand did, and finds each kind
  of finding on the firm's code it is known to be in, so a fault that blinds it fails here;
- (the chassis S3, § 7.6) what a player reads of a movement actor, the text the reach and the GUI types that draw one
  (MA_GUI_ROOTS) reach, says no "firm" or "company" and reads no company, and those types read no company (TextTest,
  shown to fail on a planted key).

A finding that may stand goes in ALLOW, keyed (kind, definition, what), with the reason; a row no finding uses fails.

Run: .venv/bin/python -m pytest test_pa_actor_reach.py -q (about 18 seconds: one parse of every scripted file and the
English loc, about 14 seconds, cached for the file's tests in a process).
"""

import sys
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "analysis"))

import pa_actor_reach as reach  # noqa: E402

PM = "political_movement"

# The movement roots, entered with a political movement as THIS. Each slice adds its own (§ 7.7).
MA_ROOTS = {
    # S1: the Funds rate's dispatcher (its movement branch) and a movement actor's readings (§ 7.2)
    "te_pa_funds_year": PM,
    "te_pa_ma_dues_year": PM,
    "te_pa_ma_dues_quarter": PM,
    "te_pa_ma_support_value": PM,
    "te_pa_ma_home_gdp": PM,
    "te_pa_ma_cond_value": PM,
    "te_pa_gen_ma_temper_bold": PM,
    "te_pa_gen_ma_temper_force": PM,
    "te_pa_gen_ma_temper_patern": PM,
    "te_pa_gen_ma_temper_attach": PM,
    "te_pa_gen_ma_hosted": PM,
    # S2: a movement actor's own turn and quarter (te_pa_ma_effects.txt), and the bodies of the five sibling walks
    # (§ 7.3), each rooted as <definition>@<iterator>#<n>, so what a walk does to the movement before the call is held
    # too (the turn's countdown, the rows' rebuild, the teardown's)
    "te_pa_ma_turn": PM,
    "te_pa_ma_quarter_one": PM,
    "te_pa_monthly@every_political_movement#2": PM,
    "te_pa_quarter@every_political_movement#2": PM,
    "te_pa_rows_check@any_political_movement#1": PM,
    "te_pa_rows_check@every_political_movement#1": PM,
    "te_pa_teardown@every_political_movement#2": PM,
    # S4: the host (§ 7.4). Attach and suspend; te_pa_monthly's host walk (its first walk over movements, before the
    # turn's countdown, S2's, which is now its second); the resume's walk over the movement actors' stamps; a
    # revolution's restore, whose walk lets the winner's war-time record go; and the disbanding's on-action body. The
    # mirror's write, read and stamps' shift are reached from these through te_pa_gen_ma_type_do and te_pa_row_sync.
    "te_pa_ma_attach": PM,
    "te_pa_ma_suspend": PM,
    "te_pa_monthly@every_political_movement#1": PM,
    "te_pa_resume@every_political_movement#1": PM,
    "te_pa_gen_ma_cw_restore@every_political_movement#1": PM,
    # Organizations A1a: the month's walk over the organizations (te_pa_org_monthly, from te_pa_monthly), where each
    # reads its movement's uprising and is found defeated; the quarter's org logic, the founding and the took-power read
    # are reached from te_pa_ma_quarter_one and te_pa_ma_attach.
    "te_pa_org_monthly@every_political_movement#1": PM,
    # Organizations A1b: the state's actions and the requests, each a movement-scope effect a scripted GUI, a stage
    # event's option or the AI quarter calls inside the row's actor or the saved movement (te_pa_osa_effects.txt); the
    # AI quarter's walks over the country's movements (the retired pairing's release, then its three passes, Armed, Underground and open);
    # and the teardown's walk that takes the movements' modifiers. The turn's, quarter's and month's steps (te_pa_org_turn,
    # te_pa_osa_quarter, te_pa_osa_month) are reached from te_pa_ma_turn, te_pa_ma_quarter_one and te_pa_org_monthly.
    "te_pa_osa_inquiry": PM,
    "te_pa_osa_recognize": PM,
    "te_pa_osa_revoke": PM,
    "te_pa_osa_ban": PM,
    "te_pa_osa_lift": PM,
    "te_pa_osa_prosecute": PM,
    "te_pa_osa_sweep": PM,
    "te_pa_osa_terms": PM,
    "te_pa_ofv_hold": PM,
    "te_pa_ofv_open": PM,
    "te_pa_ofv_arms": PM,
    "te_pa_org_ai_quarter@every_political_movement#1": PM,
    "te_pa_org_ai_quarter@ordered_political_movement#1": PM,
    "te_pa_org_ai_quarter@ordered_political_movement#2": PM,
    "te_pa_org_ai_quarter@ordered_political_movement#3": PM,
    "te_pa_osa_teardown@every_political_movement#1": PM,
    # Organizations A2a: the firms' hook into the Union (te_pa_org_hit, called on a firm's path: its walk over the
    # country's movements is a movement root, so what it does to the Union is held); the Union's turn, verbs, exposure's
    # reveal and suspend are reached from te_pa_ma_turn, te_pa_org_turn and te_pa_org_suspend.
    "te_pa_org_hit@random_political_movement#1": PM,
    # A2a's review: a firm dissolved unnames itself on the organizations' holdings it pressed (te_pa_orgv_unname, from
    # te_pa_rv_clear), and a law passed resets the lockout's stamp of each organization that wanted it
    # (te_pa_org_law_passed, from on_law_activated): each a walk over the country's movements.
    "te_pa_orgv_unname@every_political_movement#1": PM,
    "te_pa_org_law_passed@every_political_movement#1": PM,
    # Organizations A2b: the petition's answers (te_pa_org.5's options and the petition box's buttons call them inside
    # the saved organization), an AI government's answer, the petition's line and marks (the country-scope frame steps,
    # te_pa_org_pt_declare, _close and _lapse, call them inside var:te_pa_move_org); the talks' three choices (te_pa_org.10
    # and .11's options); Call Off the Strike (its row's button and the AI quarter). The nomination, the pledge's month,
    # the talks' opening and rounds, and the armed verbs are reached from te_pa_ma_turn, te_pa_org_monthly and
    # te_pa_osa_terms; the suspend's from te_pa_ma_suspend; the teardown's from te_pa_osa_teardown's walk.
    "te_pa_org_pt_grant": PM,
    "te_pa_org_pt_stand": PM,
    "te_pa_org_pt_refuse": PM,
    "te_pa_org_pt_default": PM,
    "te_pa_org_pt_ai_answer": PM,
    "te_pa_org_pt_line": PM,
    "te_pa_org_pt_drop": PM,
    "te_pa_org_talks_accept": PM,
    "te_pa_org_talks_counter": PM,
    "te_pa_org_talks_break_off": PM,
    "te_pa_ofv_calloff": PM,
    # A2b's shared requests (their buttons, te_pa_osa_sguis.txt) and its organizations' marks at a law's settlement
    "te_pa_ofv_down": PM,
    "te_pa_ofv_back": PM,
    "te_pa_ofv_gov": PM,
    "te_pa_fv_law_settled@every_political_movement#1": PM,
    "te_pa_osa_teardown@every_political_movement#2": PM,
    # Organizations C: the identity slots (te_pa_org_slot_effects.txt). The ranking's walks over the country's movements
    # (the slot found on each with no record, each record's reading), a slot's take (which runs the attach) and the
    # challenge, and the eviction's walk (its line, then the suspend); the guard and the find are reached from the attach.
    "te_pa_org_slots_rank@every_political_movement#1": PM,
    "te_pa_org_slots_rank@every_political_movement#2": PM,
    "te_pa_org_slot_take": PM,
    "te_pa_org_slot_challenge": PM,
    "te_pa_org_slot_displace@every_political_movement#1": PM,
}

CA = "container"

# The container roots (Private Actors Phase 1, the container host: docs/superpowers/plans/2026-12-09-pa-container-host.md
# Task 3), entered with a container actor as THIS: a script container holding a record, te_pa_kind 3, its country its
# parent (te_pa_ca_effects.txt). Each type Phase 2 and Phase 3 build adds its own turn, quarter and verbs here.
CA_ROOTS = {
    # nukes step 4: a loose-warhead plot's carrier (te_pa_nk_triggers.txt, te_pa_nk_effects.txt)
    "te_pa_nk_has_carrier@any_in_list#1": CA,
    "nd_loose_surface@random_in_list#1": CA,
    # the Funds rate's and Standing's dispatchers (their container branches, te_pa_ca_income_year and
    # te_pa_ca_stand_neutral), as MA_ROOTS' S1 roots the movement's
    "te_pa_funds_year": CA,
    "te_pa_stand_neutral_now": CA,
    # its making (te_pa_ca_make's body in the new container: the record's fields, its seat, its starting Funds, the
    # ledger's 700, its row) and its ending (701, its lines marked gone, its row destroyed), its seat, and whether its
    # type is hosted
    "te_pa_ca_make@scope:te_pa_ca_new#1": CA,
    "te_pa_ca_end": CA,
    "te_pa_ca_seat": CA,
    "te_pa_ca_hosted": CA,
    # its turn, its quarter and its row's copy (te_pa_row_sync's container branch)
    "te_pa_ca_turn": CA,
    "te_pa_ca_quarter_one": CA,
    "te_pa_ca_row_copy": CA,
    # Phase 2's Regional Blocs (te_rb_effects.txt, plan docs/superpowers/plans/2026-12-10-pa-regional-blocs.md,
    # Review Focus 3): what a bloc runs as THIS: its making (te_rb_make_in's body in the new container), its end, its
    # anchor's move, its culture's store and its row's branch
    "te_rb_make_in@scope:te_pa_ca_new#1": CA,
    "te_rb_end": CA,
    "te_rb_anchor_move": CA,
    "te_rb_profile_culture": CA,
    # the country's steps' walks over its container actors (CA_LISTS; ContainerReachTest holds every such walk to this
    # table): the month's hosted test, the ending of an actor no longer hosted and the turn's countdown; the quarter's;
    # the rows' rebuild; the teardown's walk of the actors (its first two walk the rows); the resume's stamps; a
    # revolution's winner taking the loser's (te_pa_ca_cw_take: each re-seated on the winner); the prune's test and its
    # two rebuilding walks; and the trigger whether a type is held
    "te_pa_ca_monthly@every_in_list#1": CA,
    "te_pa_ca_monthly@every_in_list#2": CA,
    "te_pa_ca_monthly@every_in_list#3": CA,
    "te_pa_ca_quarter@every_in_list#1": CA,
    "te_pa_ca_rows_check@every_in_list#1": CA,
    "te_pa_ca_teardown@every_in_list#3": CA,
    "te_pa_ca_resume@every_in_list#1": CA,
    "te_pa_ca_cw_take@every_in_list#1": CA,
    "te_pa_ca_prune@any_in_list#1": CA,
    "te_pa_ca_prune@every_in_list#1": CA,
    "te_pa_ca_prune@every_in_list#2": CA,
    "te_pa_ca_holds_type@any_in_list#1": CA,
    # the grants' country sums, one an axis (te_pa_pv_values.txt): each container actor's upkeep beside its firms' and
    # movement actors' (a container grant, PV_GRANTS kind "ca")
    "te_pa_pv_sum_auth@every_in_list#1": CA,
    "te_pa_pv_sum_bur@every_in_list#1": CA,
    "te_pa_pv_sum_exp@every_in_list#1": CA,
    "te_pa_pv_sum_legit@every_in_list#1": CA,
    # the Domestic Investigation's AI choice (te_pa_di_effects.txt): whether the country has a criminal network at
    # Organized or above, and that network saved as its pick (the country runs the investigation, not the network)
    "te_pa_di_ai_quarter@any_in_list#1": CA,
    "te_pa_di_ai_quarter@random_in_list#1": CA,
}

# The GUI types that draw a container actor (gui/te_pa_ca.gui, Task 2): the tab's section and its rows, the window's
# list and its switch rows, the page and its ledger line, for the text check on the container side as MA_GUI_ROOTS is
# for the movement's. Each type a later phase adds that draws one is an entry here.
CA_GUI_ROOTS = (
    "te_pa_ca_roster_panel",
    "te_pa_ca_row",
    "te_pa_ca_actor_list",
    "te_pa_ca_switch_row",
    "te_pa_ca_page",
    "te_pa_ca_ledger_row",
)

# (kind, definition, what) -> why it may stand.
ALLOW = {
    ("databound", "te_pa_ofv_back_spend", "var:te_pa_ofv_click"):
        "A2b's click-only marker (tooltip_walk_variable_audit): te_pa_ofv_back_spend and te_pa_ofv_gov each write it and "
        "remove it in the same body, on the organization; they read as bound alone only through te_pa_campaign_spend's "
        "walks of its country's firms (te_pa_pol_refresh), which the organizations' own Campaign reaches the same way",
    ("databound", "te_pa_rl_cap_raise_value", "var:te_pa_rl_cap_raise"):
        "A relief line's raise of the Funds cap, written only by the relief quarter: relief is the firm's own (chassis "
        "§ 7.5), so the field is never set on a movement actor, and te_pa_rl_cap_raise_value reads it guarded "
        "(has_variable), as 0: a movement actor's cap is five years' dues (S1, te_pa_ma_dues_quarter).",
    # S2. The strength module's quarter and the roll-over (te_pa_ma_quarter_one, te_pa_ma_turn) read what only a firm's
    # own modules write. Each read is guarded and reads 0 or nothing on a movement actor, which holds no holding, no
    # concession and no verb until S5.
    ("databound", "te_pa_strength_rollover", "var:te_pa_short_of_funds"):
        "The turn's shortage mark (te_pa_note_short), set only in a firm's verb lists: read as has_variable. A movement "
        "actor takes no verb until S5, so it is never short and its roll-over runs, buying nothing while it holds no "
        "holding (te_pa_strength_buy reads each holding's strength above 0 first).",
    # S2's six rows for Standing's firm terms (te_pa_v_sn_<term>) went with Organizations A1b: te_pa_stand_neutral_now
    # now reads a movement actor's own neutral (te_pa_ma_stand_neutral, § 21.14) on the movement's side of a kind gate,
    # so the firm's terms are no longer reached from a movement root.
    # Organizations A2a: the Union presses its country's firms (§ 10.3, § 21.18), so its verbs walk them by design. Each
    # walk is the owner's companies (owner = { ... }), its scope a firm, and what it writes there is the firms' own
    # writers' (te_pa_rv_set, te_pa_stand_set, te_pa_conn_set) or the author's knownness the Union set; none of them
    # stores the walked firm on the movement but as the verb's saved target (WALK_SAVED).
    **{("walker", name, it): "The Union's verb picks or tests the firm it presses (organizations A2a, § 10.3, § 21.18): a "
                             "walk over its country's firms by design, read in each firm's own scope."
       for name, it in (("te_pa_orgv_pick", "ordered_company"), ("te_pa_orgv_can_drive", "any_company"),
                        ("te_pa_orgv_can_strike", "any_company"), ("te_pa_orgv_can_boycott", "any_company"),
                        # Organizations A2b: the Union's armed verbs (§ 10.3) test the harsh town's firm likewise
                        ("te_pa_orgv_can_sabotage", "any_company"), ("te_pa_orgv_can_assassinate", "any_company"),
                        # Organizations D: the Reform league's Boycott tests and picks the firm whose open side money
                        # is against the law it demands (§ 10.7), read in the firm's own scope
                        ("te_pa_orgv_can_boycott_rl", "any_company"),
                        ("te_pa_orgv_do_boycott_rl", "ordered_company"))},
    # Not Now and No (the owner, 2026-12-17): an organization's Demand answered walks the country's firms that back or
    # oppose the law, as a firm's law petition does, in each firm's own scope: their Grievance or Favor, through the
    # firms' own writers. Nothing is stored on the movement but the petitioner's mark, which the answer drops.
    ("walker", "te_pa_no_firms", "every_company"):
        "A No to an organization's Demand: each firm backing the law gains Grievance and each opposing it Favor, written "
        "in the firm's own scope; nothing is stored on the movement.",
    ("walker", "te_pa_nn_firms", "every_company"):
        "A Demand put off a third time: each firm backing the law gains Grievance, written in the firm's own scope; "
        "nothing is stored on the movement.",
    ("walker", "te_pa_orgv_reveal_cell", "every_company"):
        "Its network exposed (§ 21.7): each firm's town it pressed in secret becomes known to be its (te_pa_rv_town_known "
        "1), behind te_pa_rv_by_org and its own reference; written on the firm, read by the firm's card.",
    ("walker", "te_pa_orgv_kill", "every_company"):
        "Organizations B1: before an Assassinate of a leader or a regicide kills its victim, each of the country's firms "
        "whose executive he is lets go of him (remove_variable te_pa_exec, then te_pa_row_sync, the firm's own writer), "
        "as the Union's kill does on its target firm: a stored reference is cleared where the object goes. It reads and "
        "writes the firm in its own scope and stores nothing on the movement.",
    ("walker", "te_pa_orgv_suspend", "every_company"):
        "Its movement disbanded: its authorship of a firm's town pressure goes from each firm it pressed (behind "
        "te_pa_rv_by_org and its own reference), so no card or comparison reads a movement that is gone.",
    ("walker", "te_pa_pol_refresh", "every_company"):
        "The politics view's refresh after any campaign spend (te_pa_campaign_spend's last line, in the country's scope): "
        "it sums the country's firms' secret campaign money into the country's figure. An organization's Campaign "
        "(A2a) moves momentum as a firm's does, so the country's view is refreshed the same way; it reads the firms, "
        "writes the country, and stores nothing on the movement.",
    **{("walker", name, it): "pa7: the Politics view's refresh (te_pa_pol_refresh, after any campaign spend, in the "
                             "country's scope) ranks the country's firms by their own patronage records for each row's "
                             "hover; it reads the firms, writes the country's rows and stores nothing on the movement. An "
                             "organization's part is read from its country's te_pa_pom_<group>, not from a walk."
       for name, it in (("te_pa_pv_firms", "every_company"), ("te_pa_pv_slot", "any_company"),
                        ("te_pa_pv_slot", "ordered_company"))},
    ("firm_enters_ma", "te_pa_org_hit", "te_pa_gen_ma_any_hosted"):
        "The firms' hook's first condition (A2a, § 11.1): te_pa_gen_ma_any_hosted is the host's switch, a comparison of "
        "a constant (te_pa_ma_debug_on > 0) that reads nothing of its scope, so a firm's call tests it as a country's "
        "would; false on main, where the hook does nothing.",
    ("firm_enters_ma", "te_pa_org_law_passed", "te_pa_gen_ma_any_hosted"):
        "A law passed (on_law_activated, ROOT the law: the reach reads its scope as unknown) resets the lockout's stamp of "
        "the organizations that wanted it (A2a's review); its first condition is the host's switch, a comparison of a "
        "constant that reads nothing of its scope, so the law's call tests it as a country's would; false on main.",
}

# (kind, definition, what) -> why it may stand on a container actor's path (CA_ROOTS; the container host, Phase 1). Each
# is a read the reach cannot see is closed or harmless for a container, argued from the script.
_CA_ORG_LINE = ("te_pa_ledger_add enters te_pa_org_ledger_fields only behind scope:te_pa_l_actor ?= { has_variable = "
                "te_pa_org_name }: an organization's name, drawn on a political movement (te_pa_gen_org_name_draw) and "
                "mirrored onto its movement actor's record, never on a container actor, so on a container's line (its "
                "700, its 701, its posture's 14 to 16) the guard is false and none of the organization's fields is read. "
                "The reach does not read a variable guard on another scope.")
CA_ALLOW = {
    # An AI government's free authority before it grants a bloc or a network a privilege (te_pa_pv_ai_can_pay)
    ("walker", "te_pa_pv_sum_auth", "every_company"):
        "Run at country scope through scope:te_pa_home: the sum of its firms' upkeep is the country's own figure.",
    # Phase 3 step 3b: a network's Skim Firms walks its country's companies by design (te_crim_skim), each firm
    # filtered on its own record (te_pa_init, te_pa_hq_state), never compared with the network
    ("walker", "te_crim_verb", "every_company"):
        "Skim Firms takes from the firms headquartered in the network's states: the walk is its country's companies, "
        "each read on its own fields; the network is reached only as scope:te_crim_skimmer to credit the sum.",
    # Phase 3's Criminal Networks (te_crim_effects.txt): three of the network's own fields, written by its country's
    # store (te_crim_store, at country scope inside the network's scope) and read guarded on the chassis's paths
    # Phase 3 step 4a: Leniency for Cooperation's upkeep halves under a reforming criminal-justice law, read on the
    # actor's country (parent ?=, the container's country, as every container grant's upkeep is)
    ("direct", "te_pa_pv_len_auth_value", "engine:has_law"):
        "Read inside parent ?= { }, the container's country, whose laws are the ones that halve the upkeep; on a firm "
        "or movement that has no Leniency the grant's upkeep is never summed.",
    # Phase 3 step 4b: a Special Task Force's upkeep moves with the privacy law, read on the network's country
    ("direct", "te_pa_pv_stf_auth_value", "engine:has_law"):
        "Read inside parent ?= { }, the container's country, whose privacy law prices the task force; on a firm or "
        "movement that has no Special Task Force the grant's upkeep is never summed.",
    ("databound", "te_pa_ledger_actor_fields", "var:te_crim_kind"):
        "Copied onto a ledger line (te_pa_l_crim_kind) only behind scope:te_pa_l_actor = { has_variable = "
        "te_crim_kind }: a network's kind, written by its country's te_crim_kind_check before its first line (860); on "
        "any other container the guard is false.",
    ("databound", "te_crim_income_year", "var:te_crim_opp_n"):
        "Read behind has_variable = te_crim_opp_n, written by its country's te_crim_store each refresh; at the making "
        "(te_pa_ca_make's starting Funds, before the store) it is unset and the income reads 0.",
    ("databound", "te_crim_v_enf", "var:te_crim_enf_n"):
        "Step 2's aim and ceilings read the network's Enforcement through te_crim_v_enf, which reads it behind "
        "has_variable (0 while unset); its country's te_crim_store writes it each refresh, before the network's first "
        "turn or quarter.",
    ("databound", "te_pa_ca_seat", "var:te_crim_seat"):
        "Read only for type 3 and behind var:te_crim_seat ?= { has_variable = te_crim_in }, written by its country's "
        "te_crim_seat_check; at the making it is unset and the seat falls back to the capital until the store.",
    ("databound", "te_pa_ledger_actor_fields", "var:te_pa_org_name"): _CA_ORG_LINE,
    ("databound", "te_pa_org_ledger_fields", "var:te_pa_org_wing"): _CA_ORG_LINE,
    ("direct", "te_pa_org_ledger_fields", "link:culture"): _CA_ORG_LINE,
    ("direct", "te_pa_org_ledger_fields", "link:religion"): _CA_ORG_LINE,
    ("direct", "te_pa_gen_org_people", "engine:is_political_movement_type"): _CA_ORG_LINE,
    ("databound", "te_pa_holds_cartel", "var:te_pa_cartel"):
        "A cartel's membership, written on a company (te_pa_do_form_cartel, te_pa_cartel_quarter) and mirrored onto a "
        "movement actor's record: a container actor never joins one, so te_pa_ai_posture's trust-busting test "
        "(te_pa_holds_cartel, has_variable first) reads no on its turn (te_pa_ca_turn), and an AI country's container "
        "takes the posture its interest groups give it, as a firm outside any cartel does.",
    ("databound", "te_pa_rl_cap_raise_value", "var:te_pa_rl_cap_raise"):
        "ALLOW's row for the movement, as true of a container: relief is the firm's own (chassis § 7.5), the raise "
        "written only by the relief quarter and read guarded (has_variable) as 0, so a container actor's Funds cap "
        "(te_pa_row_sync's te_pa_funds_fill_value) is its year's income (te_pa_ca_income_year) times "
        "te_pa_funds_cap_years.",
    ("firm_gate", "te_pa_gen_pv_row_copy", "else of te_pa_is_ma = yes"):
        "The grants card's row copy (te_pa_ca_row_copy runs it, as a firm's and a movement actor's rows do): each kind's "
        "grants are read under their kind's gate and set to 0 in its else (#2499), so a container actor takes the "
        "organization's else and its row reads 0 for every organization grant, as it holds none; its own grants (kind "
        "\"ca\") are read under te_pa_is_ca = yes.",
    ("databound", "te_pa_v_found", "var:te_pa_found"):
        "A firm's foundation (te_pa_do_endow and the hiring and taint paths write it; a movement actor's record mirrors "
        "it): a container actor holds none, so te_pa_v_found reads it guarded (has_variable) as 0, and Standing's "
        "ceiling (te_pa_stand_ceiling, its quarter's anchor) is the container's neutral (te_pa_ca_stand_neutral).",
}

# ("text", "text set", loc key) -> why its wording may stand where a container actor's is read. The keys its path writes
# (700, 701, the posture's 14 to 16 and their labels) say nothing of firms.
CA_TEXT_ALLOW: dict = {
    ("text", "text set", "te_pa_ledger_verb_880"):
        "a Criminal Network's Skim Firms (step 3b) names the firms it skims, which are what the line is about",
    # The grant window's second round (2026-12-17): Grievance is one concept for every kind of actor, and says what it
    # does to each, a firm among them.
    ("text", "text set", "concept_te_pa_grievance_desc"):
        "Grievance's concept is shared by every kind of actor and says what it does to each, a firm's among them",
}

# The kind table (S3's review; the chassis S4, § 7.6): each saved scope and variable that holds an actor, by what it can
# hold. "company": a firm alone; "movement": a movement actor alone; "container": a container actor alone (Phase 1's
# container host); "either": an actor of any of the three kinds (a firm, a movement actor or, since the container host,
# a container actor: the shared turn, row and ledger references the container's path fills too). The engine logs "Left
# side and right side during comparison were of different types" at each comparison (= or ?=) of a political movement
# with a company, and a container is a third type, so a comparison of two references of different kinds must come after
# a test of the kind (te_pa_is_ma, te_pa_is_ca, te_pa_l_akind, te_pa_l_is_ma_value, or a ledger verb only a firm
# writes). actor_store_findings fails on a reference a side's path stores its actor in that the table does not call that
# kind or "either"; kind_compare_table_findings on a comparison across kinds with no test before it, over what a side's
# roots reach and every definition that names an "either", a "movement" or a "container". S4's "either" set is what its
# attach, suspend, mirror and repair make reachable; the declared move's references (te_pa_move_firm, te_pa_pt_firm,
# the petition's and the sides') stay "company" until S5 opens the moves to a movement actor, and S5 moves each it
# opens here.
REF_KINDS = {
    # where a movement actor is stored on its path (actor_store_findings holds this list to the reach), and, of these,
    # where a container actor is too (the turn's, the row's and the ledger's: the container side holds those)
    ("scope", "te_pa_firm"): "either",          # the turn's own (te_pa_turn, te_pa_ma_turn, te_pa_ca_turn)
    ("scope", "te_pa_sync_firm"): "either",     # te_pa_row_sync
    ("scope", "te_pa_no_asker_sc"): "either",   # Not Now and No: a petition's asker (te_pa_no_mark_asker)
    ("scope", "te_pa_row_firm"): "either",      # te_pa_row_make
    ("scope", "te_pa_l_actor"): "either",       # a ledger line's author (te_pa_ledger_firm, te_pa_ledger_add)
    ("var", "te_pa_l_actor"): "either",         # a ledger entry's author
    ("var", "te_pa_r_firm"): "either",          # a row's actor (te_pa_rows' a firm, te_pa_ma_rows' a movement, te_pa_ca_rows' a container)
    ("scope", "te_pa_di_new"): "either",        # the Domestic Investigation's new actor (te_pa_di_effects.txt)
    ("scope", "te_pa_nk_plotter"): "either",    # a loose-warhead plot's carrier, an organization or a network (te_pa_nk_effects.txt)
    ("var", "te_pa_di_target"): "either",       # an old save's single investigation, moved into its list (te_pa_di_migrate)
    # a container actor alone (te_pa_ca_effects.txt): the new one (te_pa_ca_make), the one ending (te_pa_ca_end), each
    # kept by the prune's rebuild (te_pa_ca_prune), and each a revolution's winner takes (te_pa_ca_cw_take)
    ("scope", "te_pa_ca_new"): "container",
    ("scope", "te_pa_ca_gone"): "container",
    ("scope", "te_pa_ca_one"): "container",
    ("scope", "te_pa_ca_moved"): "container",
    # Phase 2's Regional Blocs (slice c2): the bloc a state action acts on, and the bloc an Interstate Compact compares
    # with its country's others (te_rb_effects.txt)
    ("scope", "te_rb_act"): "container",
    # the network that skims (te_crim_skim, step 3b)
    ("scope", "te_crim_skimmer"): "container",
    ("scope", "te_rb_cmp_me"): "container",
    # slice c3c: an Entitled bloc's demand, the bloc saved and held on its country for te_pa.6
    ("scope", "te_rb_ent_bloc"): "container",
    ("var", "te_rb_ent_ask"): "container",
    ("scope", "te_crim_ent_net"): "container",
    ("var", "te_crim_ent_ask"): "container",
    ("scope", "te_pa_ma_gone"): "movement",     # te_pa_ma_suspend
    # the law pledges' journal entries (te_pa_pledge_je_effects.txt): the firm or the organization a slot tracks,
    # compared with the slot's holder only after its kind (te_pa_pje_holds)
    ("scope", "te_pa_pje_who"): "movement",
    ("scope", "te_pa_mam_actor"): "movement",   # te_pa_gen_ma_mirror_write
    ("scope", "te_pa_note_mv"): "movement",     # organizations A1a: a stage notice's movement (te_pa_org_stage_set)
    ("scope", "te_pa_org_ledger_mv"): "movement",  # te_pa_org_stage_set's line code read off the movement
    ("scope", "te_pa_org_mv"): "movement",      # te_pa_org_month: its movement, for the civil war's link
    # organizations A1b: the actor an action is taken on (a firm's for the firms' actions, an organization's for the
    # state's actions against it and its requests: te_pa_sa_cost reads its kind first) and a stage event's movement
    ("scope", "te_pa_act_firm"): "either",
    ("scope", "te_pa_org_ev_mv"): "movement",
    # the privileges spec's package 5: counter-polarization's overmighty organization and rival movement
    # (te_pa_pv_counter_quarter, te_pa_pv_counter_note), the notice's organization, and a ledger line's other movement
    ("scope", "te_pa_pv_cr_org"): "movement",
    ("scope", "te_pa_pv_cr_mv"): "movement",
    ("scope", "te_pa_note_by"): "movement",
    ("var", "te_pa_l_rival"): "movement",
    # organizations A2a: the Union at its turn and its verbs, Defend Its Own's foe; a holding's author on a firm, which
    # the Union's Drive and Strike fill with a movement (te_pa_rv_by_firm / _by_org test its kind before a comparison),
    # and the Union's authorship as the state knows it, on the firm and on its row; its campaign money's spender
    # (te_pa_campaign_spend saves the actor that spends, a firm or an organization)
    ("scope", "te_pa_orgv_mv"): "movement",
    # Actionable Secrecy: the organization the sole-suspect test leaves out of its walk (te_pa_org_sole_suspect)
    ("scope", "te_pa_sus_mv"): "movement",
    # holding requests step 4: the organization whose locals a walk loads and saves (te_pa_lc_effects.txt)
    ("scope", "te_pa_lc_mv"): "movement",
    ("scope", "te_pa_orgv_foe"): "movement",
    # the follow-up of 2026-12-04: the organization whose Demand Recognize's and Terms' cost reads (te_pa_osa_hostile_govt)
    ("scope", "te_pa_osa_dmv"): "movement",
    ("var", "te_pa_rv_town_by"): "either",
    ("var", "te_pa_rv_$H$_by"): "either",
    ("var", "te_pa_rv_town_by_mv_shown"): "movement",
    ("var", "te_pa_rv_$H$_by_mv_shown"): "movement",
    ("var", "te_pa_r_rv_town_by_mv"): "movement",
    ("scope", "te_pa_stake_firm"): "either",
    # pa7: a campaign spend's ledger line keeps its spender (te_pa_cm_line), a firm or an organization; the line's
    # previous one is found by the line's kind and the spender's, tied, before its author is compared
    # (te_pa_cm_line_prev; #2321: the line's kind alone compared every firm's line with an organization)
    ("scope", "te_pa_cm_line_firm"): "either",
    # organizations A2b: an organization's petition on the declared move's frame (its own country variables beside
    # the firms' te_pa_move_firm and te_pa_move_cand, so no firm reader compares it: te_pa_org_pt_effects.txt), the
    # organization a petition, a line or a suspend saves, and the org_assassin_exec self-check's firm
    ("var", "te_pa_move_org"): "movement",
    ("var", "te_pa_move_ocand"): "movement",
    ("scope", "te_pa_org_nom"): "movement",
    ("scope", "te_pa_org_pt_mv"): "movement",
    ("scope", "te_pa_org_line_mv"): "movement",
    ("scope", "te_pa_org_gone_mv"): "movement",
    ("scope", "te_pa_sc_assn_firm"): "company",
    # an organization's secret campaign money (A2b, § 21.7): the Politics box's sum walks the organizations
    # (te_pa_pol_refresh), and its exposure reveals its own lines (te_pa_org_cm_reveal)
    ("scope", "te_pa_pv_org"): "movement",
    ("scope", "te_pa_org_cm_mv"): "movement",
    # organizations C: the identity slots' movements, a slot's taker, its challenger and the record a displacement
    # closes (te_pa_org_slot_effects.txt)
    ("scope", "te_pa_slot_taker"): "movement",
    ("scope", "te_pa_slot_chal"): "movement",
    ("scope", "te_pa_slot_old"): "movement",
    # organizations D: the press's owner added to or dropped from its country's te_pa_presses (a firm's press, and
    # since slice D a Reform league's; te_pa_press_hits tests an entry's kind before comparing it with a firm)
    ("scope", "te_pa_press_new"): "either",
    ("scope", "te_pa_press_gone"): "either",
    # a firm alone
    ("scope", "te_pa_gone_firm"): "company",    # te_pa_clear_firm
    # organizations A2a: the firm a Union's verb strikes, the firm a hook reports, and the rivals' firms whose
    # comparisons with a holding's author now test its kind first (a stirrer exposed, a stirrer's exposure roll, a
    # dissolved firm unnamed)
    ("scope", "te_pa_orgv_target"): "company",
    ("scope", "te_pa_hit_firm"): "company",
    ("scope", "te_pa_rv_stirrer"): "company",
    ("scope", "te_pa_rv_stirrer_t"): "company",
    ("scope", "te_pa_rv_gone"): "company",
    ("scope", "te_pa_rv_attacker"): "company",
    ("scope", "te_pa_wound_firm"): "company",
    ("scope", "te_pa_cn_firm"): "company",      # a concession's
    ("scope", "te_pa_reveal_firm"): "company",
    ("scope", "te_pa_cleared_firm"): "company",
    ("scope", "te_pa_hand_firm"): "company",
    ("scope", "te_pa_mv_firm"): "company",
    ("scope", "te_pa_k_line_firm"): "company",
    ("scope", "te_pa_ch_sc_firm"): "company",
    ("scope", "te_pa_expose_firm"): "company",
    ("scope", "te_pa_fr_firm"): "company",
    ("scope", "te_pa_fv_sued_firm"): "company",
    ("scope", "te_pa_pt_gone"): "company",
    ("scope", "te_pa_pt_petitioner"): "company",
    ("var", "te_aip_pa_mv_firm"): "company",     # the AI probe's firm under a move
    ("var", "te_pa_ab_firm"): "company",         # an Abroad row's firm
    ("var", "te_pa_k_firm"): "company",          # a holding card's line
    ("var", "te_pa_pp_firm"): "company",         # a pledge's
    ("var", "te_pa_suit_view"): "company",
    # the declared move's, "company" until S5 (§ 7.6: te_pa_move_firm and the petition box are S5's to open)
    ("var", "te_pa_move_firm"): "company",
    ("var", "te_pa_move_cand"): "company",
    ("var", "te_pa_pt_firm"): "company",
}

# ("kind_compare", definition, the comparison) -> why it may stand. Each is a firm's own definition that names a
# reference the table calls "either" and that no movement root or container root reaches (KindTableTest holds them to
# that), read only where the reference holds a firm.
_FIRM_TURN = ("scope:te_pa_firm is the firm whose turn it is: te_pa_turn saves it first, and its modules read it there "
              "(the politics turn, a campaign's start, the rivals' and the cartel suits' picks); a movement actor's turn "
              "(te_pa_ma_turn) and a container actor's (te_pa_ca_turn) save their own and reach none of these")
_FIRM_SYNC = ("read only in te_pa_row_sync's firm branch (te_pa_is_ma = no, after the container's te_pa_is_ca = yes), "
              "where scope:te_pa_sync_firm is the firm; a movement actor's row is the else branch and a container "
              "actor's the first (te_pa_ca_row_copy), which read no move or pledge")
KIND_ALLOW = {
    ("kind_compare", "te_pa_is_move_firm", "var:te_pa_move_firm = scope:te_pa_firm"): _FIRM_TURN,
    ("kind_compare", "te_pa_rv_candidate", "this = scope:te_pa_firm"): _FIRM_TURN,
    ("kind_compare", "te_pa_cartel_makes_buyer_input", "this = scope:te_pa_firm"): _FIRM_TURN,
    ("kind_compare", "te_pa_move_shown_kind_value", "var:te_pa_move_firm = scope:te_pa_sync_firm"): _FIRM_SYNC,
    ("kind_compare", "te_pa_move_shown_months_value", "var:te_pa_move_firm = scope:te_pa_sync_firm"): _FIRM_SYNC,
    ("kind_compare", "te_pa_move_shown_ask_value", "var:te_pa_move_firm = scope:te_pa_sync_firm"): _FIRM_SYNC,
    ("kind_compare", "te_pa_pp_shown_value", "var:te_pa_pp_firm = scope:te_pa_sync_firm"): _FIRM_SYNC,
}

# The GUI types that draw a movement actor (the chassis S3, gui/te_pa_movement.gui): the tab's section (its rows, and
# their arrow), the window's list, a page (its Recent among it) and a ledger line, which the tab's ledger and the page
# draw by the entry's kind. The text check reads them and every type they draw. Each slice that adds a type a movement
# actor's row, page or ledger line draws adds it here.
MA_GUI_ROOTS = (
    "te_pa_ma_roster_panel",
    "te_pa_ma_actor_list",
    "te_pa_ma_page",
    "te_pa_ma_ledger_row",
    # Organizations A1b: the page's Requests and State's Actions, and the posture's buttons (drawn by te_pa_ma_page;
    # named so a later move of them keeps them in the check)
    "te_pa_ma_page_requests",
    "te_pa_ma_page_actions",
    "te_pa_org_posture_buttons",
)

# ("text", "text set", loc key) -> why its wording may stand where a movement actor's is read. Empty: every key the
# text set holds is the movement's own or says nothing of firms (S3).
TEXT_ALLOW: dict = {
    # Organizations A2a: the Union's Drive presses a firm's company town (§ 10.3): its line names the firm, as the
    # firms' own press on a rival (234) does, and the town by its in-game name; the Ceiling it lowers is the firms'
    # concept, linked as 234 links it, with the concepts that one links.
    # Not Now and No (2026-12-17): a No's bar on a law holds for every actor, and its line says so to both kinds.
    ("text", "text set", "te_pa_no_bar_tt"): "a No's bar on a law names both kinds of actor it holds for",
    ("text", "text set", "te_pa_ledger_verb_400"): "the Union's Drive names the firm whose company town it presses",
    ("text", "text set", "te_pa_ledger_verb_401"): "the Union's secret Drive names the firm whose company town it presses",
    ("text", "text set", "te_pa_ledger_rv_named"): "the firm a Union's verb presses, named as the rivals' lines name it",
    ("text", "text set", "te_pa_ledger_rv_name"): "the firm a Union's verb presses, named as the rivals' lines name it",
    ("text", "text set", "te_pa_ledger_rv_gone"): "the firm a Union's verb pressed, since dissolved",
    **{("text", "text set", f"concept_te_pa_{c}_desc"):
       "a firm's concept the Ceiling link of the Union's Drive line (400, 401) reaches: the Ceiling lowered is a firm's"
       for c in ("ceiling", "boldness", "connections", "funds", "goal_dominance", "grievance", "hold", "market_power",
                 "petition", "posture", "reason_market_power", "reason_rival_abroad", "standing", "strength",
                 "investment_reduction")},
    # The privileges spec (§ 2): a privilege, a liability, Entrenchment and Burden are a firm's and an organization's
    # alike, and their concepts give what each does to either kind.
    **{("text", "text set", f"concept_te_pa_pv_{c}_desc"):
       "the privileges' concepts, shared by firms and organizations, say what each does to either kind"
       for c in ("privilege", "liability", "entr", "burden", "entitled")},
    # Each grant's own concept (the owner, 2026-12-08), which Privilege's and Liability's link as examples: a firm's
    # grants name the firm they bind, and Special Oversight, a firm's and an organization's, names both.
    **{("text", "text set", f"concept_te_pa_pv_{c}_desc"):
       "a grant's concept, linked from Privilege's or Liability's as an example: a firm's grant names the firm"
       for c in ("charter", "champ", "oversight", "gold", "ip", "levy")},
    # Issue #2453: the grant concepts link the holdings they name, a firm's among them: Compulsory IP Licensing a firm's
    # laboratory, and Special Oversight, a firm's and an organization's, a firm's captured regulator.
    ("text", "text set", "concept_te_pa_laboratory_desc"):
        "a firm's holding, linked from Compulsory IP Licensing's concept, which Liability's links as an example",
    ("text", "text set", "concept_te_pa_regulator_desc"):
        "a firm's holding, linked from Special Oversight's concept, a firm's and an organization's alike",
    # The pa7 follow-up: the Investment Reduction concept, which the Funds concept above links, ends on the player's
    # firms together (te_pa_kb_concept_line).
    **{("text", "text set", f"te_pa_kb_concept_{k}"):
       "the Investment Reduction concept's line on the player's firms together: a firm's figure"
       for k in ("share", "plain", "none")},
    # Playtest notes U2 (2026-12-03): the aims' and kinds' concepts give each its moves by stage, and a Union's press
    # firms: the Drive against a company town, the boycott of its firm, sabotage of a firm's works.
    ("text", "text set", "concept_te_pa_org_goal_growth_desc"): "Growth's moves: a Union's Drive against a company town",
    ("text", "text set", "concept_te_pa_org_goal_share_desc"):
        "the Share aim is labor's share from the firms: its Drive, boycott and sabotage press firms",
    ("text", "text set", "concept_te_pa_org_kind_union_desc"):
        "the Union's moves by stage: Drives against company towns, sabotage of firms",
    # Play-test notes P5 (2026-12-03): the Bombing concept, which the aims and kinds link, names the acts Dynamite
    # gates, among them a Union's or the Vanguard's sabotage of a firm's works.
    ("text", "text set", "concept_te_pa_org_bombing_desc"):
        "the bombings Dynamite gates include the sabotage of a firm's works",
    # Organizations D: the Reform league boycotts firms funding against its Demand and, Armed, sabotages a firm's works;
    # its press (on its holdings page) is the firms' Press, whose concept gives the firm's rule and then the league's.
    ("text", "text set", "concept_te_pa_org_kind_reform_desc"):
        "the Reform league's moves by stage: the Boycott of firms funding against its Demand, sabotage of firms",
    ("text", "text set", "concept_te_pa_press_desc"):
        "the Press is a firm's holding first; a Reform league keeps one too, as its last line says",
    # #2459: the pledge and the resting level are concepts both kinds of actor link; each names the firm's rule where
    # it differs from the organization's
    ("text", "text set", "concept_te_pa_pledge_desc"):
        "a firm speeds a pledged law at no cost; the pledge's terms are every actor's",
    ("text", "text set", "concept_te_pa_rest_level_desc"):
        "a firm's resting level moves with six factors; an organization's has its own paragraph",
    ("text", "text set", "te_pa_org_h_press_tt"):
        "the league's press pushes the exposure of each firm spending against its Demand while it is enacted",
}

# The walk table (§ 7.3): every walk over companies, or over a list of them, in a Private Actors definition, by its
# definition and iterator, one class a site in the order the sites stand (a generated definition whose count follows
# its lists: (class, "*")). The classes:
#   S2         the chassis walks a movement actor too (S2 writes the sibling walk)
#   S4         the host's own walk beside it (S4)
#   S5         a shared module's walk, given a movement sibling when a movement actor joins the module (S5 or later)
#   firm       picks among firms, or the firm's own content in a shared module: no movement sibling
#   aiprobe    the AI probe's count of firms: S4 adds counterparts for movement actors, not siblings
#   own        in a module that is the firm's own (the trust, technology, the workforce, relief, abroad, rivals, the
#              generated law tooltip): stays a company walk
#   org        an organization's own verb walks the firms it presses (organizations A2a): no movement sibling
#   brief      the Year in Brief's list of this year's authors (te_pa_br_who), every kind of actor on it: no sibling
#   di         the Domestic Investigations' lists (te_pa_di_p1 to _p3, and the prune's te_pa_di_tmp), every kind of
#              actor an investigation can watch on them: no sibling
WALKS = {
    "te_pa_di_prune": {"every_in_list:te_pa_di_p$P$": ["di"], "every_in_list:te_pa_di_tmp": ["di"]},
    "te_pa_di_running": {"any_in_list:te_pa_di_p1": ["di"], "any_in_list:te_pa_di_p2": ["di"],
                         "any_in_list:te_pa_di_p3": ["di"]},
    "te_pa_di_any_worth": {"any_in_list:te_pa_di_p1": ["di"], "any_in_list:te_pa_di_p2": ["di"],
                           "any_in_list:te_pa_di_p3": ["di"]},
    "te_pa_di_n1": {"every_in_list:te_pa_di_p1": ["di"]},
    "te_pa_di_n2": {"every_in_list:te_pa_di_p2": ["di"]},
    "te_pa_di_n3": {"every_in_list:te_pa_di_p3": ["di"]},
    # the firms' account's roll (te_pa_brief_effects.txt): the country's own firms, with a record
    "te_pa_bs_roll": {"every_company": ["firm"]},
    "te_pa_brief_roll_one": {"any_in_list:te_pa_br_who": ["brief"], "ordered_in_list:te_pa_br_who": ["brief"],
                             "every_in_list:te_pa_br_who": ["brief"]},
    # S2: the chassis walks a movement actor too (§ 7.3: 6 sites in 4 definitions; S2 wrote five siblings, each a root
    # in MA_ROOTS, test_each_s2_walk_has_its_movement_sibling). te_pa_monthly's first walk, the record walk, gets S4's
    # attach walk beside it rather than a sibling; its second, the turn's countdown, has S2's.
    "te_pa_monthly": {"every_company": ["S4", "S2", "own", "own", "S5", "S5", "S5", "S5", "own", "S5", "own", "own"]},
    "te_pa_quarter": {"every_company": ["own", "S5", "S2", "S5"], "any_company": ["S5"], "random_company": ["S5"]},
    "te_pa_rows_check": {"any_company": ["S2"], "every_company": ["S2", "firm"]},
    "te_pa_teardown": {"every_company": ["firm", "firm", "firm", "firm", "S5", "S5", "S2"]},
    # the late-era holdings (te_pa_late_effects.txt): the home's best Launch Provider and Data Platform, and an AI
    # government's pick of an exposed Offshore Subsidiary to close, among its firms
    "te_pa_late_country_end": {"ordered_company": ["firm", "firm", "firm"], "any_company": ["firm"]},
    # S5: a shared module's walk, given a movement sibling when a movement actor joins the module (46 sites in 30
    # definitions on 2026-12-04, and the press list's walk)
    "te_pa_actions_resume": {"every_company": ["S5"]},
    # Not Now and No (2026-12-17): a law's backers and opponents among the firms, beside each its organizations' walk
    # (te_pa_no_orgs, te_pa_nn_orgs): no movement sibling
    "te_pa_no_firms": {"every_company": ["firm", "firm"]},
    "te_pa_nn_firms": {"every_company": ["firm"]},
    # the privileges spec: the country's upkeep sums walk firms and movement actors alike (every_political_movement
    # beside each), and a group's resentment counts the grants it resents, a movement walk where one is an
    # organization's (generated from PV_GRANTS)
    "te_pa_pv_sum_auth": {"every_company": ["S5"]},
    "te_pa_pv_sum_bur": {"every_company": ["S5"]},
    "te_pa_pv_sum_exp": {"every_company": ["S5"]},
    "te_pa_pv_sum_legit": {"every_company": ["S5"]},
    # a group's resentment counts the firm grants it resents, one company walk each (an organization's grant walks
    # movements beside them), generated from PV_GRANTS
    "te_pa_gen_pv_resent_refresh": {"every_company": ("firm", "*")},
    "te_pa_answer_law_refuse": {"every_company": ["S5"]},
    "te_pa_camp_resume": {"every_company": ["S5"]},
    "te_pa_cards_refresh": {"every_company": ["S5"]},
    # issue #2383: the Abroad rows from the firms' own indexes of their concessions (abroad is the firm's own module)
    "te_pa_ab_firms_listed": {"any_company": ["own"]},
    "te_pa_ab_out_by_lists": {"every_company": ["own", "own"]},
    "te_pa_favor_resume": {"every_company": ["S5"]},
    "te_pa_fv_ai_quarter": {"any_company": ["S5", "S5", "S5"], "ordered_company": ["S5", "S5", "S5"]},
    "te_pa_fv_law_settled": {"every_company": ["S5", "S5"]},
    "te_pa_fv_sides_open": {"every_company": ["S5"]},
    "te_pa_gen_ver_check": {"every_company": ["S5", "S5", "S5", "S5"]},
    "te_pa_pol_refresh": {"every_company": ["S5"]},
    # the pledges' journal entries: a firm's law pledge takes a slot, an organization's beside it (S5); a firm's
    # pledges abroad, investment rights and protection, take theirs (own: the rights and protection modules')
    # pa7: each firm's own patronage records fade with the groups' totals (te_pa_gen_pu_quarter)
    "te_pa_resume": {"every_company": ["S5", "S5", "firm", "firm", "S5", "firm", "firm", "firm", "firm", "firm", "firm", "firm"]},
    "te_pa_press_rival_term": {"every_in_list:te_pa_presses": ["S5"]},
    "te_pa_pt_close": {"every_company": ["S5"]},
    "te_pa_pt_count_against": {"every_company": ["S5"]},
    "te_pa_pt_count_against_live": {"every_company": ["S5"]},
    "te_pa_pt_top_one": {"any_company": ["S5"], "ordered_company": ["S5"]},
    # pa7: the Politics row's hover ranks the firms by their patronage records (te_pa_pu_<group>); an organization's
    # open patronage (A2a) is counted on its country by group (te_pa_pom_<group>) and shown as one line, so no movement
    # sibling is needed
    "te_pa_pv_firms": {"every_company": ["S5", "S5"]},
    "te_pa_pv_slot": {"any_company": ["S5"], "ordered_company": ["S5"]},
    "te_pa_side_count_against": {"every_company": ["S5"]},
    "te_pa_side_count_for": {"every_company": ["S5"]},
    "te_pa_side_top_one": {"any_company": ["S5"], "ordered_company": ["S5"]},
    "te_pa_sides_settle": {"every_company": ["S5"]},
    # firm: picks among firms, or the firm's own content in a shared module (49 sites in 36 definitions on
    # 2026-12-04), and the walks over the cartels' and a suit's buyers' lists
    "te_pa_abroad_resume": {"every_company": ["firm"]},
    "te_pa_wk_resume": {"every_company": ["firm"]},
    "te_pa_can_declare_suit": {"any_in_list:te_pa_cartels": ["firm"]},
    "te_pa_can_press_cartel_but_money": {"any_in_list:te_pa_cartels": ["firm"]},
    "te_pa_debug_lawtip_read": {"any_company": ["firm"]},
    "te_pa_debug_revolution_arm": {"any_company": ["firm", "firm"], "every_company": ["firm", "firm"]},
    "te_pa_debug_revolution_read": {"every_company": ["firm"]},
    "te_pa_act": {"ordered_in_list:te_pa_cartels": ["firm"], "random_in_list:te_pa_cartels": ["firm"], "ordered_company": ["own", "own", "own", "own"]},
    "te_pa_favored_rival_quarter": {"any_company": ["firm"]},
    "te_pa_fv_ai_inv": {"any_company": ["firm"], "ordered_company": ["firm"]},
    "te_pa_fv_ai_peace": {"any_company": ["firm"], "ordered_company": ["firm"]},
    "te_pa_fv_inv_list_open": {"every_company": ["firm"]},
    "te_pa_fv_inv_state_monthly": {"every_company": ["firm"]},
    # P3 of the play-test notes of 2026-12-03: an AI government's holding on request picks the firm (a foundation's,
    # then a town's): firms' alone, as Invest Here's ask is
    "te_pa_hr_ai": {"any_company": ["firm", "firm"], "ordered_company": ["firm", "firm"]},
    # P2 of the play-test notes of 2026-12-03: Favor's three more routes and What Our Firms Want are firms' alone (a
    # movement actor exports nothing, researches nothing and holds no concession)
    "te_pa_fv_mk_monthly": {"every_company": ["firm", "firm"]},
    "te_pa_fv_req2_resume": {"every_company": ["firm"]},
    "te_pa_fv_sued": {"every_company": ["firm"], "ordered_in_list:te_pa_fv_buyers": ["firm"]},
    "te_pa_fv_rights_line": {"every_company": ["firm"]},
    "te_pa_fv_tech_settle": {"every_company": ["firm"]},
    "te_pa_fv_wants_law_passed": {"every_company": ["firm"]},
    "te_pa_fw_firms_n": {"every_company": ["firm"]},
    "te_pa_gen_ver_state": {"random_company": ["firm", "firm", "firm"]},
    # step 2 of the holding requests: each firm's records made once a country from a save's variables
    "te_pa_holds_cartels": {"any_in_list:te_pa_cartels": ["firm"]},
    "te_pa_k_found_claimed": {"any_company": ["firm"]},
    "te_pa_k_post_line": {"random_company": ["firm"]},
    "te_pa_mvm_quarter_one": {"every_company": ["firm"]},
    "te_pa_orders_month": {"every_company": ["firm"]},
    # the posture doctrine sets firms' postures; an organization's posture stays the government's by hand
    "te_pa_doc_month": {"every_company": ["firm"]},
    "te_pa_doc_cmd_set": {"every_company": ["firm"]},
    # playtest notes P6, the second step: the tab's count of firms and organizations exempt from the standing orders
    # (its organizations' walk beside it)
    "te_pa_ord_exempt_n": {"every_company": ["firm"]},
    # the privileges spec: a National Champion, the Charter and the Levy are a firm's grants (an organization's are
    # its movement's variables, shifted and stamped by its own module), and the AI names champions among its firms
    # (and the firm privileges of 2026-12-08: four lapses a month, and a save's charter abroad once)
    "te_pa_pv_month": {"any_company": ["firm", "firm"], "every_company": ["firm", "firm", "firm", "firm", "firm", "firm", "firm", "firm", "firm", "firm", "firm"], "random_company": ["firm"]},
    "te_pa_pv_migrate_if": {"every_company": ["firm", "firm", "firm"]},
    "te_pa_pv_ai_quarter": {"any_company": ["firm", "firm", "firm", "firm"],
                            "ordered_company": ["firm", "firm", "firm", "firm"]},
    # short of authority, an AI government gives up its newest, a firm's or (its movement walk beside it) an
    # organization's
    "te_pa_pv_ai_shed": {"ordered_company": ["firm"]},
    # package 3: the month's one negotiated liability whose charge went unpaid, put to the government (its movement
    # walk beside it)
    "te_pa_pv_resume": {"every_company": ["firm"]},
    "te_pa_pv_champ_n": {"every_company": ["firm"]},
    "te_pa_press_month": {"every_company": ["firm"]},
    "te_pa_press_total_value": {"every_company": ["firm"]},
    "te_pa_pt_ask_antitrust": {"any_in_list:te_pa_cartels": ["firm"]},
    "te_pa_sa_ai_quarter": {"every_company": ["firm"]},
    # aiprobe: the AI probe's counts of firms (15); S4 adds te_aip_pa_ma_* counterparts
    "te_aip_pa_c_failing": {"every_company": ["aiprobe"]},
    "te_aip_pa_c_prospering": {"every_company": ["aiprobe"]},
    "te_aip_pa_c_steady": {"every_company": ["aiprobe"]},
    "te_aip_pa_firms": {"every_company": ["aiprobe"]},
    "te_aip_pa_g_abroad": {"every_company": ["aiprobe"]},
    "te_aip_pa_g_dominance": {"every_company": ["aiprobe"]},
    "te_aip_pa_g_inputs": {"every_company": ["aiprobe"]},
    "te_aip_pa_g_labor": {"every_company": ["aiprobe"]},
    "te_aip_pa_g_law": {"every_company": ["aiprobe"]},
    "te_aip_pa_g_market": {"every_company": ["aiprobe"]},
    "te_aip_pa_g_none": {"every_company": ["aiprobe"]},
    "te_aip_pa_g_survival": {"every_company": ["aiprobe"]},
    "te_aip_pa_g_tech": {"every_company": ["aiprobe"]},
    "te_aip_pa_surv80": {"every_company": ["aiprobe"]},
    "te_aip_pa_unturned": {"every_company": ["aiprobe"]},
    # own: the firm's own modules (the trust, the charters, rivals, relief, abroad, rights, espionage, the workforce's AI)
    # and the generated law tooltip, whose site counts follow the laws
    "te_pa.5": {"ordered_company": ["own", "own", "own", "own"]},
    "te_pa_can_hire_away_but_money": {"any_company": ["own"]},
    "te_pa_can_press_war_but_money": {"any_company": ["own"]},
    "te_pa_can_stir_town_but_money": {"any_company": ["own"]},
    "te_pa_can_undercut_but_money": {"any_company": ["own"]},
    # Hold by type (P1 of the 2026-12-03 play-test notes): the sums of the firms' counts by building type, which a
    # movement actor, owning no buildings, has none of
    "te_pa_hold_seed": {"every_company": ["own"]},
    "te_pa_hold_sums_rebuild": {"every_company": ["own"]},
    "te_pa_cc_check": {"any_company": ["own"], "random_company": ["own"]},
    "te_pa_ch_ai_keeps": {"any_company": ["own"]},
    "te_pa_ch_count_value": {"every_company": ["own"]},
    "te_pa_ch_end_all": {"every_company": ["own"]},
    "te_pa_ch_fv_paying_value": {"every_company": ["own"]},
    "te_pa_ch_fv_unpaid_value": {"every_company": ["own"]},
    "te_pa_ch_keep_all": {"any_company": ["own"], "every_company": ["own"]},
    "te_pa_ch_monthly": {"any_company": ["own", "own"], "every_company": ["own", "own"]},  # #2490: the charter type found
    "te_pa_ch_sc_clean": {"any_company": ["own"]},
    "te_pa_cn_host_presses": {"any_company": ["own"]},
    # colonial step 3a: at a peaceful release the metropole's firms keep their holdings in the freed states as
    # concessions (the firm's own abroad module)
    "te_pa_ce_exit": {"any_company": ["own"], "every_company": ["own"]},
    # nukes step 2: a UN ballot moves the voter's firms and organizations once (te_pa_un_effects.txt); the walk over
    # organizations sits beside it in the same definition
    "te_pa_un_vote": {"every_company": ["own"]},
    "te_pa_un_any_stance": {"any_company": ["own"]},
    "te_pa_gen_tip_n_against": {"every_company": ("own", "*")},
    "te_pa_gen_tip_n_for": {"every_company": ("own", "*")},
    "te_pa_gen_tip_names_against": {"ordered_company": ("own", "*")},
    "te_pa_gen_tip_names_for": {"ordered_company": ("own", "*")},
    "te_pa_gen_tip_shown": {"any_company": ("own", "*")},
    "te_pa_holds_twice_rescued": {"any_company": ["own"]},
    "te_pa_pr_ai_quarter": {"random_company": ["own"]},
    "te_pa_pr_country_defied": {"any_company": ["own"]},
    # F6 of the 2026-12-07 play-test feedback: the overview's sum of the firms' research grants over the last year (a
    # movement actor researches nothing)
    "te_pa_rs_country_firms_value": {"every_company": ["own"]},
    "te_pa_rs_country_year_value": {"every_company": ["own"]},
    # the 2026-12-13 pledges design: a protection pledge broken costs every firm of the home Connections; the month
    # walks the home's firms that hold a pledge (te_pa_gp_until: firms' alone, as only a firm is Backed abroad)
    "te_pa_gp_break": {"every_company": ["own"]},
    "te_pa_pr_monthly": {"every_company": ["own"]},
    "te_pa_rv_clear": {"every_company": ["own"]},
    "te_pa_turn": {"every_company": ["own"]},
    "te_pa_rv_stirs_secretly": {"any_company": ["own"]},
    "te_pa_act_tech": {"every_company": ["own"]},
    "te_pa_steal_find": {"any_company": ["own"]},
    "te_pa_wf_ai_quarter": {"every_company": ["own"]},
    # org: an organization's verb picks the firm it presses, or its exposure or its movement's disbanding walks the firms
    # whose holdings it pressed (organizations A2a, te_pa_orgv_*): a company walk on the movement's path, its scope a
    # firm, by design (the Union presses firms); no movement sibling
    "te_pa_orgv_pick": {"ordered_company": ["org"]},
    "te_pa_orgv_can_drive": {"any_company": ["org"]},
    "te_pa_orgv_can_strike": {"any_company": ["org"]},
    "te_pa_orgv_can_boycott": {"any_company": ["org"]},
    # Organizations A2b: Sabotage and Assassinate test the firm they strike at, as the verbs above
    "te_pa_orgv_can_sabotage": {"any_company": ["org"]},
    "te_pa_orgv_can_assassinate": {"any_company": ["org"]},
    # Organizations D: the Reform league's Boycott tests and picks the firm spending against its Demand
    "te_pa_orgv_can_boycott_rl": {"any_company": ["org"]},
    "te_pa_orgv_do_boycott_rl": {"ordered_company": ["org"]},
    "te_pa_orgv_reveal_cell": {"every_company": ["org"]},
    "te_pa_orgv_suspend": {"every_company": ["org"]},
    # A2a's review: a revolution's winner (te_pa_repair_after_civil_war, country scope) lets go of each of its firms'
    # town authors that name an organization or no longer exist (te_pa_orgv_cw_unname)
    "te_pa_orgv_cw_unname": {"every_company": ["org"]},
    # Organizations B1: an Assassinate of a leader or a regicide that kills drops every firm's reference to the victim
    # as its executive before the kill (te_pa_orgv_kill), as the Union's kill drops its target firm's
    "te_pa_orgv_kill": {"every_company": ["org"]},
}


def ma_field_lists():
    """The three lists of the movement actor's record fields (private_actors_config, § 7.4)."""
    sys.path.insert(0, str(ROOT / "scripts" / "generators"))
    import private_actors_config as cfg
    return cfg.MA_MIRROR_FIELDS, cfg.MA_DERIVED_FIELDS, cfg.MA_STAGED_FIELDS


def build():
    # CPU time, not the wall clock, and a loose bound on it: the build takes about 17 seconds alone, but under parallel
    # suites the wall clock read 43 (2026-12-01, load average 13) and CPU time itself passed 40 (2026-12-02, four
    # agents' runs sharing the machine, the suite 740 seconds). The test is there to notice a build that has blown up
    # (minutes, not seconds), so its bound (test_the_model_builds_in_good_time) is 150 seconds of CPU time.
    started = time.process_time()
    m = reach.model(str(ROOT), True)     # with the loc, for the loc/GUI class
    return m, time.process_time() - started


def tearDownModule():
    # The model is the largest thing any test builds, about 430 MB with the loc, and pa_actor_reach caches it for the
    # process. Only this file builds it, so it goes when this file is done rather than riding along in its pytest
    # worker to the end of the suite (conftest.py clears the caches a test file defines, not a tool's, 2026-12-04).
    reach.model.cache_clear()


class ReachTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m, cls.seconds = build()

    def test_the_movement_roots_reach_nothing_bound_to_a_company(self):
        found = reach.reach_findings(self.m, MA_ROOTS)
        left = [str(f) for f in found if f.key not in ALLOW]
        self.assertEqual(left, [], "a movement actor's path reaches a company-bound read (chassis § 7.7): branch it "
                                   "on te_pa_is_ma, or list it in ALLOW with the reason it is harmless")

    def test_every_root_is_defined(self):
        for name in MA_ROOTS:
            with self.subTest(root=name):
                self.assertTrue(reach.root_defined(self.m, name), name)

    def test_every_company_walk_is_in_the_walk_table(self):
        found = reach.check_walk_table(self.m, WALKS)
        self.assertEqual([str(f) for f in found], [], "class each new walk over companies in WALKS (chassis § 7.3)")

    def test_each_s2_walk_has_its_movement_sibling(self):
        """§ 7.3: each company walk the table classes S2 has a walk over the country's political movements of the same
        form in its definition (an every_company an every_political_movement, an any_company an
        any_political_movement), and each such sibling's body is a movement root, so the reach holds it."""
        movement = reach.movement_walks(self.m)
        for name, row in WALKS.items():
            for it, classes in row.items():
                if not isinstance(classes, list) or "S2" not in classes:
                    continue
                sibling = it.replace("_company", "_political_movement")
                want = classes.count("S2")
                with self.subTest(definition=name, iterator=it):
                    self.assertGreaterEqual(movement.get(name, {}).get(sibling, 0), want)
                    roots = [r for r in MA_ROOTS if r.startswith(f"{name}@{sibling}#")]
                    self.assertGreaterEqual(len(roots), want)

    def test_no_firm_path_enters_a_movement_actors_definition(self):
        found = reach.firm_side_findings(self.m)
        left = [str(f) for f in found if f.key not in ALLOW]
        self.assertEqual(left, [])

    def test_every_allowlist_row_is_used(self):
        found = reach.reach_findings(self.m, MA_ROOTS) + reach.firm_side_findings(self.m)
        _left, unused = reach.allowed(found, ALLOW)
        self.assertEqual(unused, [], "an ALLOW row no finding uses: drop it")

    def test_the_model_builds_in_good_time(self):
        """It guards against a build that has blown up (minutes, not seconds): the build takes about 17 seconds of CPU
        time alone, and the bound is loose because contention stretches even CPU time (past 40 seconds under four
        agents' parallel suites, 2026-12-02; the wall clock read 43 under one, 2026-12-01)."""
        self.assertLess(self.seconds, 150)

    def test_a_write_counts_only_on_the_side_of_the_gate_the_reach_walks(self):
        """The data-bound rule (reach_findings) passes a read only when the reach itself writes the variable, not when
        it entered a definition that writes it somewhere (the chassis S3, S2's review): te_pa_row_sync is entered on a
        movement's path, and the fields only its firm branch writes are not written there."""
        r = reach.walked(self.m, MA_ROOTS, "movement")
        self.assertIn("te_pa_row_sync", r.reached)
        self.assertIn("te_pa_r_inc_dues", r.writes)
        for firms in ("te_pa_r_power", "te_pa_r_goal", "te_pa_r_cn_n"):
            with self.subTest(field=firms):
                self.assertNotIn(firms, r.writes)


PLANT = "common/scripted_effects/te_pa_planted.txt"


class ContainerReachTest(unittest.TestCase):
    """Private Actors Phase 1, the container host (Task 3): a container actor (te_pa_kind 3, a script container, its
    country its parent) takes the firm's side of every kind gate that names only the movement, and lacks what a company
    and a political movement have (owner, prosperity, a movement's support), so its path from CA_ROOTS reads nothing a
    script container does not support, walks no companies, marks nothing timed (a timed variable never expires on a
    container: scripting_best_practices.md § "Per-Entity State: Script Containers"), enters no movement actor's own
    definition but CA_SHARED_MA's, and passes no firm's gate unnamed; and no firm's or movement's path enters a
    container actor's own definition. Each mechanism is shown to fail on planted text."""

    @classmethod
    def setUpClass(cls):
        cls.m, _ = build()

    def found_on(self, text: str, root: str = "te_pa_planted", rel: str = PLANT) -> set:
        m = reach.planted(self.m, {rel: text})
        return {(f.kind, f.where, f.what) for f in reach.reach_findings(m, {root: CA}, "container")}

    def test_the_container_roots_reach_nothing_a_container_lacks(self):
        found = reach.reach_findings(self.m, CA_ROOTS, "container")
        left, unused = reach.allowed(found, CA_ALLOW)
        self.assertEqual([str(f) for f in left], [],
                         "a container actor's path reaches a read it cannot make (the plan's Review Focus 2): branch it "
                         "on te_pa_is_ca, or list it in CA_ALLOW with the reason it is harmless")
        self.assertEqual(unused, [], "a CA_ALLOW row no finding uses: drop it")

    def test_every_container_root_is_defined(self):
        for name in CA_ROOTS:
            with self.subTest(root=name):
                self.assertTrue(reach.root_defined(self.m, name), name)

    def test_every_walk_over_container_actors_is_a_root(self):
        walks = reach.container_list_walks(self.m)
        self.assertGreaterEqual(len(walks), 10)
        self.assertEqual(sorted(walks - set(CA_ROOTS)), [], "a walk over a list of container actors (CA_LISTS) runs "
                                                            "its body on one: add its root to CA_ROOTS")

    def test_the_reach_runs_the_container_hosts_steps(self):
        r = reach.walked(self.m, CA_ROOTS, "container")
        for name in ("te_pa_ca_turn", "te_pa_row_sync", "te_pa_ca_row_copy", "te_pa_ledger_add", "te_pa_fv_turn",
                     "te_pa_ai_posture", "te_pa_ca_income_year", "te_pa_ca_stand_neutral", *reach.CA_SHARED_MA):
            with self.subTest(reached=name):
                self.assertIn(name, r.reached)
        self.assertLessEqual({"700", "701"}, {str(v) for v in r.verbs})
        # the firm's own branches it no longer takes: a row's firm fields, a firm's grants
        for firms in ("te_pa_r_cn_n", "te_pa_r_power"):
            with self.subTest(unwritten=firms):
                self.assertNotIn(firms, r.writes)
        self.assertNotIn("te_pa_gen_pv_part_charter", r.reached)

    def test_no_firm_or_movement_path_enters_a_container_actors_definition(self):
        self.assertEqual([str(f) for f in reach.enters_ca_findings(self.m)], [])
        for name in reach.COUNTRY_CA_ENTRIES:
            with self.subTest(entry=name):
                self.assertTrue(name.startswith(reach.CA_PREFIXES))
                self.assertIsNotNone(self.m.get(name), "a COUNTRY_CA_ENTRIES name no definition has: drop it")

    def test_each_shared_movement_definition_reads_only_this_and_its_country(self):
        """CA_SHARED_MA's rule: a movement actor's own definition the container side may enter reads and writes only
        THIS's variables and its country's (scope:te_pa_home), which a script container supports. Shown to fail on a
        body that reads beyond them."""
        for name in reach.CA_SHARED_MA:
            with self.subTest(shared=name):
                self.assertEqual(reach.reads_beyond_this_and_home(self.m.get(name).node), [])
        ok = ("te_pa_gen_ma_stamps_shift = {\n\tif = {\n\t\tlimit = {\n\t\t\thas_variable = te_pa_x\n"
              "\t\t\tscope:te_pa_home = { has_variable = te_pa_ma_gap }\n\t\t}\n"
              "\t\tchange_variable = { name = te_pa_x add = scope:te_pa_home.var:te_pa_ma_gap }\n\t}\nEXTRA}\n")
        for extra, finds in (("", False), ("\towner = { set_variable = { name = te_pa_y value = 1 } }\n", True),
                             ("\tset_variable = { name = te_pa_y value = prosperity }\n", True),
                             ("\tte_pa_ma_turn = yes\n", True),
                             ("\tchange_variable = { name = te_pa_y add = te_pa_ma_dues_quarter }\n", True)):
            with self.subTest(extra=extra):
                m = reach.planted(self.m, {"common/scripted_effects/te_pa_gen_planted.txt": ok.replace("EXTRA", extra)})
                self.assertEqual(bool(reach.reads_beyond_this_and_home(m.get("te_pa_gen_ma_stamps_shift").node)),
                                 finds)

    def test_what_a_container_lacks_is_found(self):
        body = "te_pa_planted = {\n\tREAD\n}\n"
        for read, want in (
                ("owner = { set_variable = { name = te_pa_x value = 1 } }", ("direct", "link:owner")),
                ("set_variable = { name = te_pa_x value = prosperity }", ("direct", "link:prosperity")),
                ("if = { limit = { political_movement_support > 0.1 } set_variable = { name = te_pa_x value = 1 } }",
                 ("direct", "engine:political_movement_support")),
                ("every_company = { set_variable = { name = te_pa_x value = 1 } }", ("walker", "every_company")),
                ("set_variable = { name = te_pa_x value = 1 days = 30 }", ("timed", "te_pa_x (days)")),
                ("te_pa_ma_turn = yes", ("enters_ma", "te_pa_ma_turn"))):
            with self.subTest(read=read):
                self.assertIn((want[0], "te_pa_planted", want[1]), self.found_on(body.replace("READ", read)))
        # what a container has: its parent (its country), its country by the saved scope, its own variables, a shared
        # movement definition, and a movement's own behind the movement's side of the gate
        for read in ("parent = { set_variable = { name = te_pa_x value = 1 } }",
                     "scope:te_pa_home = { set_variable = { name = te_pa_x value = 1 } }",
                     "set_variable = { name = te_pa_x value = 1 }", "te_pa_gen_ma_stamps_shift = yes",
                     "if = { limit = { te_pa_is_ma = yes } te_pa_ma_turn = yes owner = { } }"):
            with self.subTest(has=read):
                self.assertEqual(self.found_on(body.replace("READ", read)), set())

    def test_a_firms_gate_a_container_passes_unnamed_is_found(self):
        """A container actor takes the firm's side of a gate that names only the movement (te_pa_is_ma = no, a NOT of
        yes, the else of yes): the gate is the finding, whatever its block reads, and naming the container (te_pa_is_ca
        = no beside it, or a container branch before it) passes it, and closes what the block reads."""
        body = "te_pa_planted = {\n\tREAD\n}\n"
        set_x = "set_variable = { name = te_pa_x value = 1 }"
        for read, want in (
                (f"if = {{ limit = {{ te_pa_is_ma = no }} {set_x} }}", {"te_pa_is_ma = no"}),
                (f"if = {{ limit = {{ NOT = {{ te_pa_is_ma = yes }} }} {set_x} }}", {"te_pa_is_ma = no"}),
                (f"if = {{ limit = {{ te_pa_is_ma = yes }} }} else = {{ {set_x} }}", {"else of te_pa_is_ma = yes"}),
                (f"if = {{ limit = {{ te_pa_is_ma = no }} owner = {{ {set_x} }} }}", {"te_pa_is_ma = no", "link:owner"}),
                (f"if = {{ limit = {{ te_pa_is_ma = no te_pa_is_ca = no }} owner = {{ {set_x} }} }}", set()),
                ("if = { limit = { te_pa_is_ca = yes } } else_if = { limit = { te_pa_is_ma = no } owner = { } }", set()),
                (f"if = {{ limit = {{ te_pa_is_ma = yes }} }} else_if = {{ limit = {{ te_pa_is_ca = yes }} }} "
                 f"else = {{ owner = {{ {set_x} }} }}", set())):
            with self.subTest(read=read):
                self.assertEqual({f[2] for f in self.found_on(body.replace("READ", read))}, want)

    def test_a_call_into_a_container_actors_definition_is_found(self):
        """enters_ca: a firm's or a movement's definition calling a container actor's own is found, but behind
        te_pa_is_ca = yes, in a walk over the container actors, or (a country's step) in a country's scope."""
        def enters(text: str) -> set:
            m = reach.planted(self.m, {PLANT: text})
            return {(f.where, f.what) for f in reach.enters_ca_findings(m, {"te_pa_planted"})}
        self.assertEqual(enters("te_pa_planted = {\n\tte_pa_ca_turn = yes\n}\n"), {("te_pa_planted", "te_pa_ca_turn")})
        self.assertEqual(enters("# Country scope.\nte_pa_planted = {\n\tte_pa_ca_turn = yes\n}\n"),
                         {("te_pa_planted", "te_pa_ca_turn")})
        for ok in ("te_pa_planted = {\n\tif = { limit = { te_pa_is_ca = yes } te_pa_ca_turn = yes }\n}\n",
                   "# Country scope.\nte_pa_planted = {\n\tte_pa_ca_monthly = yes\n}\n",
                   "# Country scope.\nte_pa_planted = {\n\tevery_in_list = { variable = te_pa_cas te_pa_ca_turn = yes }\n}\n"):
            with self.subTest(ok=ok):
                self.assertEqual(enters(ok), set())


class RecordFieldTest(unittest.TestCase):
    """The chassis S4 (§ 7.4): every record field a movement actor's path writes on it is in one of the three lists
    (private_actors_config.MA_MIRROR_FIELDS, MA_DERIVED_FIELDS, MA_STAGED_FIELDS), and each staged field is removed by
    the definition that writes it, so a field S5 adds is classed when it is added and the mirror misses none."""

    @classmethod
    def setUpClass(cls):
        cls.m, _ = build()
        cls.lists = ma_field_lists()

    def test_every_field_the_movement_path_writes_is_classed(self):
        found = reach.record_field_findings(self.m, MA_ROOTS, *self.lists)
        self.assertEqual([str(f) for f in found], [])

    def test_the_rule_sees_the_record_and_fails_on_an_unlisted_or_unremoved_field(self):
        r = reach.walked(self.m, MA_ROOTS, kind=reach._FieldReach)
        written = {n for n in r.field_writes if n.startswith("te_pa_")}
        self.assertGreater(len(written), 80)
        for field in ("te_pa_funds", "te_pa_init", "te_pa_kind", "te_pa_ma_born", "te_pa_exec",
                      "te_pa_inc_dues_acc", "te_pa_cond", "te_pa_row", "te_pa_conn_new", "te_pa_ma_sc_month"):
            with self.subTest(field=field):
                self.assertIn(field, written)
        mirror, derived, staged = self.lists
        found = reach.record_field_findings(self.m, MA_ROOTS, tuple(f for f in mirror if f != "te_pa_griev"),
                                            derived, staged)
        self.assertEqual([(f.kind, f.what) for f in found], [("record_field", "te_pa_griev")])
        # te_pa_spend_funds leaves its sum for its caller: listed as a temporary, it is found
        found = reach.record_field_findings(self.m, MA_ROOTS, mirror,
                                            tuple(f for f in derived if f != "te_pa_spend_amt"),
                                            staged + ("te_pa_spend_amt",))
        self.assertEqual({(f.kind, f.what, f.where) for f in found},
                         {("staged", "te_pa_spend_amt", "te_pa_spend_funds")})
        found = reach.record_field_findings(self.m, MA_ROOTS, mirror + ("te_pa_cond",), derived, staged)
        self.assertEqual([(f.kind, f.what) for f in found], [("record_field", "te_pa_cond")])

    def test_the_lists_hold_together(self):
        sys.path.insert(0, str(ROOT / "scripts" / "generators"))
        import private_actors_config as cfg
        mirror, derived, staged = self.lists
        self.assertFalse(set(mirror) & set(derived) or set(mirror) & set(staged) or set(derived) & set(staged))
        self.assertLessEqual(set(cfg.MA_MONTH_STAMPS), set(mirror))
        self.assertIn("te_pa_ma_born", mirror)
        self.assertNotIn("te_pa_ma_born", cfg.MA_MONTH_STAMPS)
        for field in ("te_pa_init", "te_pa_kind", "te_pa_turn_in", "te_pa_funds", "te_pa_conn", "te_pa_stand",
                      "te_pa_griev", "te_pa_posture", "te_pa_fv", "te_pa_goal"):
            with self.subTest(lasting=field):
                self.assertIn(field, mirror)
        # S4's review: the voice is written afresh, not mirrored (a character reference that waited for years named
        # someone long dead, and the first turn compared the new voice with it)
        self.assertIn("te_pa_exec", derived)
        # the soak of 2026-12-02: a new voice writes no ledger line (344), so no last voice is kept
        self.assertNotIn("te_pa_ma_exec_was", mirror + derived + staged)


class KindTableTest(unittest.TestCase):
    """S3's review, for the chassis S4: the kind table (REF_KINDS) holds every saved scope and variable the movement path
    stores a movement actor in, and no comparison across kinds runs before a test of the kind; shown to fail on a
    planted comparison."""

    @classmethod
    def setUpClass(cls):
        cls.m, _ = build()

    def test_every_place_a_movement_actor_is_stored_is_in_the_table(self):
        self.assertEqual([str(f) for f in reach.actor_store_findings(self.m, MA_ROOTS, REF_KINDS)], [])
        r = reach.walked(self.m, MA_ROOTS, kind=reach._StoreReach)
        self.assertLessEqual({"te_pa_firm", "te_pa_sync_firm", "te_pa_row_firm", "te_pa_l_actor", "te_pa_ma_gone",
                              "te_pa_mam_actor"}, set(r.saved_actor))
        self.assertLessEqual({"te_pa_l_actor", "te_pa_r_firm"}, set(r.var_actor))
        # a row made inside a create_container block is the row, not the actor; a probe's store held to a firm is not
        self.assertNotIn("te_pa_row_new", r.saved_actor)
        self.assertNotIn("te_aip_pa_mv_firm", r.var_actor)

    def test_no_comparison_across_kinds_runs_before_a_test_of_the_kind(self):
        found = reach.kind_compare_table_findings(self.m, MA_ROOTS, REF_KINDS)
        left, unused = reach.allowed(found, KIND_ALLOW)
        self.assertEqual([str(f) for f in left], [])
        self.assertEqual(unused, [], "a KIND_ALLOW row no finding uses: drop it")
        r = reach.walked(self.m, MA_ROOTS, "movement")
        for _kind, where, _what in KIND_ALLOW:
            with self.subTest(allowed=where):
                self.assertNotIn(where, r.reached, "an allowed comparison the movement roots reach")

    def test_a_planted_comparison_fails(self):
        planted = ("te_pa_planted = {\n\tif = {\n\t\tlimit = { var:te_pa_move_firm = scope:te_pa_sync_firm }\n"
                   "\t\tset_variable = { name = te_pa_x value = 1 }\n\t}\n}\n")
        texts = {"common/scripted_effects/planted.txt": planted}
        found = reach.kind_compare_table_findings(self.m, MA_ROOTS, REF_KINDS, texts)
        self.assertEqual([(f.kind, f.where, f.what) for f in found],
                         [("kind_compare", "te_pa_planted", "var:te_pa_move_firm = scope:te_pa_sync_firm")])
        # a test of the kind before it, in its limit or an enclosing one, passes it; a test after it does not
        for guard, finds in (("scope:te_pa_sync_firm = { te_pa_is_ma = no }", False), ("te_pa_is_ma = no", False),
                             ("var:te_pa_l_akind ?= 2", False)):
            with self.subTest(guard=guard):
                text = planted.replace("limit = { var:", f"limit = {{ {guard} var:")
                self.assertEqual(bool(reach.kind_compare_table_findings(self.m, MA_ROOTS, REF_KINDS,
                                                                        {"x.txt": text})), finds)
        after = planted.replace("scope:te_pa_sync_firm }", "scope:te_pa_sync_firm te_pa_is_ma = no }")
        self.assertTrue(reach.kind_compare_table_findings(self.m, MA_ROOTS, REF_KINDS, {"x.txt": after}))
        # a ledger author against a movement actor's own reference; a row's actor by its list
        movement = "te_pa_planted = {\n\tlimit = { var:te_pa_l_actor = scope:te_pa_gone_firm }\n}\n"
        self.assertTrue(reach.kind_compare_table_findings(self.m, MA_ROOTS, REF_KINDS, {"x.txt": movement}))
        rows = ("te_pa_planted = {\n\tevery_in_list = {\n\t\tvariable = te_pa_LIST\n\t\tlimit = { var:te_pa_r_firm = "
                "scope:te_pa_gone_firm }\n\t}\n}\n")
        self.assertFalse(reach.kind_compare_table_findings(self.m, MA_ROOTS, REF_KINDS,
                                                           {"x.txt": rows.replace("LIST", "rows")}))
        self.assertTrue(reach.kind_compare_table_findings(self.m, MA_ROOTS, REF_KINDS,
                                                          {"x.txt": rows.replace("LIST", "ma_rows")}))

    def test_a_store_the_table_lacks_fails(self):
        table = {k: v for k, v in REF_KINDS.items() if k != ("scope", "te_pa_ma_gone")}
        found = reach.actor_store_findings(self.m, MA_ROOTS, table)
        self.assertEqual([(f.kind, f.what) for f in found], [("kind_table", "scope:te_pa_ma_gone")])
        found = reach.actor_store_findings(self.m, MA_ROOTS, {**REF_KINDS, ("var", "te_pa_r_firm"): "company"})
        self.assertEqual([(f.kind, f.what) for f in found], [("kind_table", "var:te_pa_r_firm")])

    def test_every_place_a_container_actor_is_stored_is_in_the_table(self):
        """The container host: the kind table holds each saved scope and variable a container actor's path stores it
        in, as "container" or "either"; one it lacks, or calls another kind, fails."""
        self.assertEqual([str(f) for f in reach.actor_store_findings(self.m, CA_ROOTS, REF_KINDS, CA)], [])
        r = reach.walked(self.m, CA_ROOTS, CA, reach._StoreReach)
        self.assertLessEqual({"te_pa_ca_gone", "te_pa_firm", "te_pa_sync_firm", "te_pa_row_firm", "te_pa_l_actor"},
                             set(r.saved_actor))
        self.assertLessEqual({"te_pa_l_actor", "te_pa_r_firm"}, set(r.var_actor))
        table = {k: v for k, v in REF_KINDS.items() if k != ("scope", "te_pa_ca_gone")}
        found = reach.actor_store_findings(self.m, CA_ROOTS, table, CA)
        self.assertEqual([(f.kind, f.what) for f in found], [("kind_table", "scope:te_pa_ca_gone")])
        for kind in ("company", "movement"):
            with self.subTest(kind=kind):
                found = reach.actor_store_findings(self.m, CA_ROOTS, {**REF_KINDS, ("scope", "te_pa_ca_gone"): kind}, CA)
                self.assertEqual([(f.kind, f.what) for f in found], [("kind_table", "scope:te_pa_ca_gone")])

    def test_no_comparison_across_kinds_runs_on_the_container_side(self):
        """The rule on the container side: what its roots reach, and every definition that names a container actor's
        reference, compares no two references of different kinds before a test of the kind. KIND_ALLOW's rows are a
        firm's own, which no container root reaches either."""
        found = reach.kind_compare_table_findings(self.m, CA_ROOTS, REF_KINDS, side=CA)
        left, _unused = reach.allowed(found, KIND_ALLOW)
        self.assertEqual([str(f) for f in left], [])
        r = reach.walked(self.m, CA_ROOTS, CA)
        for _kind, where, _what in KIND_ALLOW:
            with self.subTest(allowed=where):
                self.assertNotIn(where, r.reached, "an allowed comparison the container roots reach")
        planted = ("te_pa_planted = {\n\tif = {\n\t\tlimit = { GUARD scope:te_pa_ca_one = scope:te_pa_firm }\n"
                   "\t\tset_variable = { name = te_pa_x value = 1 }\n\t}\n}\n")
        for guard, finds in (("", True), ("scope:te_pa_firm = { te_pa_is_ca = yes }", False)):
            with self.subTest(guard=guard):
                text = planted.replace("GUARD", guard)
                self.assertEqual(bool(reach.kind_compare_table_findings(self.m, CA_ROOTS, REF_KINDS, {"x.txt": text},
                                                                        side=CA)), finds)


class TextTest(unittest.TestCase):
    """§ 7.6, the chassis S3: what a player reads of a movement actor says no "firm" or "company" and reads no company.
    The text set is the loc fields the movement reach walks, the ledger lines of the verbs it writes, and the keys the
    GUI types that draw a movement actor (MA_GUI_ROOTS and the types they draw) name, followed through splices, named
    keys, GetCustom and concept links. A key whose wording may stand goes in TEXT_ALLOW with the reason."""

    @classmethod
    def setUpClass(cls):
        import gui_test_helpers as g
        cls.m, _ = build()
        cls.loc = g.load_loc()
        cls.tset = reach.text_set(cls.m, MA_ROOTS, MA_GUI_ROOTS, cls.loc)

    def test_a_movement_actors_text_says_no_firm(self):
        found = reach.text_findings(self.m, MA_ROOTS, MA_GUI_ROOTS, self.loc, self.tset)
        left = [str(f) for f in found if f.key not in TEXT_ALLOW]
        self.assertEqual(left, [], "a movement actor's text names a firm or reads a company: give the movement its own "
                                   "key (a te_pa_ma_* widget, or a line switched by the entry's kind), reword the shared "
                                   "key, or list it in TEXT_ALLOW with the reason")
        _left, unused = reach.allowed(found, TEXT_ALLOW)
        self.assertEqual(unused, [], "a TEXT_ALLOW row no finding uses: drop it")

    def test_no_widget_that_draws_a_movement_actor_reads_a_company(self):
        """S2's review, point 4: a company read on a movement returns nothing, with no log line."""
        self.assertEqual([str(f) for f in reach.gui_company_reads(self.m, MA_GUI_ROOTS)], [])

    def test_the_set_holds_the_rows_page_and_ledger_lines(self):
        for key in ("te_pa_ma_row_dues", "te_pa_ma_page_posture_tt", "te_pa_ma_ledger_row_named",
                    "te_pa_ma_ledger_row_gone", "te_pa_ma_roster_header", "te_pa_ma_inc_dues_tt",
                    # the verbs a movement actor's path writes: the AI's posture (shared), weakening (a new voice,
                    # 344, is no longer written: the soak of 2026-12-02)
                    "te_pa_ledger_verb_14", "te_pa_ledger_verb_15", "te_pa_ledger_verb_16", "te_pa_ledger_verb_343",
                    # shared keys the page draws, and what they splice
                    "te_pa_aw_recent_none", "te_pa_ledger_row_tt", "te_pa_ledger_row_ago_tt", "te_pa_posture_favored"):
            with self.subTest(key=key):
                self.assertIn(key, self.tset)
        # switched by kind: the firm's ledger row and its verbs are no movement actor's
        for key in ("te_pa_ledger_row_named", "te_pa_ledger_row_gone", "te_pa_ledger_row_unknown", "te_pa_ledger_verb_1",
                    "te_pa_ledger_verb_9", "te_pa_aw_pick", "te_pa_row_funds_tt"):
            with self.subTest(switched=key):
                self.assertNotIn(key, self.tset)
        self.assertGreater(len(self.tset), 70)

    def test_a_firm_word_planted_in_the_set_fails(self):
        """The check is shown to fail: a firm's word or a company read planted in a key of each source (a verb the turn
        writes, a shared verb, the movement's ledger row, a shared label the page draws, a key one splices) is found;
        the same planted in the firm's own ledger row, which a movement actor's line no longer draws, is not."""
        planted = {
            "te_pa_ledger_verb_343": "is weakening, as a failing firm does",
            "te_pa_ledger_verb_14": "is now $te_pa_posture_favored$ by the state, as its companies are",
            "te_pa_ma_ledger_row_named": "#b [ScriptContainer.MakeScope.Var('te_pa_l_actor').GetCompany.GetName]#!",
            "te_pa_aw_recent_none": "Nothing recorded of the firm lately.",
            "te_pa_posture_restrained": "Restrained, as a firm",
        }
        for key, text in planted.items():
            with self.subTest(planted=key):
                loc = dict(self.loc)
                loc[key] = text
                found = reach.text_findings(self.m, MA_ROOTS, MA_GUI_ROOTS, loc)
                self.assertIn(key, {f.what for f in found})
        loc = dict(self.loc)
        loc["te_pa_ledger_row_gone"] = "#b A dissolved firm#! (a firm's line alone)"
        self.assertNotIn("te_pa_ledger_row_gone", {f.what for f in reach.text_findings(self.m, MA_ROOTS, MA_GUI_ROOTS,
                                                                                         loc)})

    def test_every_form_of_a_company_read_or_a_link_is_followed(self):
        """S3's review: the forms the first check let through are found. In loc, a company read through the loc's own
        form (SCOPE.sCompany), a concept linked as [Concept('concept_x', ...)] (its description is read), and an
        inline hover (#tooltippable;tooltip:<key>, plain and with the tooltip tag), each planted in a different key a
        movement's page draws, the hovered or linked key one that names firms. In the markup, FancyTooltip_Company in a
        type that draws a movement actor, and a scripted GUI's ExecuteTooltip whose lines name firms."""
        import dataclasses
        import gui_test_helpers as g
        loc = dict(self.loc)
        planted = {   # key planted -> its text, the key the check must find
            "te_pa_ma_page_griev_tt": ("Grievance [SCOPE.sCompany('te_pa_mv_firm').GetName]", "te_pa_ma_page_griev_tt"),
            "te_pa_ma_page_fv": ("[Concept('concept_te_pa_favor','Favor')]: #v 1#!", "concept_te_pa_favor_desc"),
            "te_pa_ma_page_stand": ("#tooltippable;tooltip:te_pa_how_posture Standing#!: #v 1#!", "te_pa_how_posture"),
            "te_pa_ma_page_conn": ("#tooltippable;tooltip:[GetPlayer.GetTooltipTag],te_pa_aw_pick Connections#!",
                                   "te_pa_aw_pick"),
        }
        for key, (text, _found) in planted.items():
            loc[key] = text
        found = {f.what for f in reach.text_findings(self.m, MA_ROOTS, MA_GUI_ROOTS, loc)}
        for key, (_text, want) in planted.items():
            with self.subTest(planted=key):
                if want != key:   # a hovered or linked key the set did not hold before
                    self.assertNotIn(want, self.tset)
                self.assertIn(want, found)
        types = g.mod_types()
        types["te_pa_ma_row"] = dataclasses.replace(
            types["te_pa_ma_row"], body=types["te_pa_ma_row"].body + "\ntooltipwidget = { FancyTooltip_Company = {} }\n")
        types["te_pa_ma_page_header"] = dataclasses.replace(
            types["te_pa_ma_page_header"], body=types["te_pa_ma_page_header"].body
            + "\ntooltip = \"[GetScriptedGui('te_pa_sa_inquiry_sgui').ExecuteTooltip( GuiScope.SetRoot( GetPlayer.MakeScope"
              " ).End )]\"\n")
        self.assertIn(("gui_company", "gui:te_pa_ma_row", "FancyTooltip_Company"),
                      {f.key for f in reach.gui_company_reads(self.m, MA_GUI_ROOTS, types)})
        tset = reach.text_set(self.m, MA_ROOTS, MA_GUI_ROOTS, self.loc, types)
        self.assertIn("te_pa_sa_inquiry_does_tt",
                      {f.what for f in reach.text_findings(self.m, MA_ROOTS, MA_GUI_ROOTS, self.loc, tset)})
        # the templates the movement's markup uses are read with it
        self.assertIn("template:te_pa_fontsize_row", reach.ma_gui_bodies(str(self.m.root), MA_GUI_ROOTS))

    def test_a_container_actors_text_says_no_firm(self):
        """The container host: the text its path writes (its 700 and 701, the posture's lines) and what the GUI types
        in CA_GUI_ROOTS draw says no "firm" and reads no company; a firm's word planted in its own line is found."""
        found = reach.text_findings(self.m, CA_ROOTS, CA_GUI_ROOTS, self.loc, side=CA)
        left, unused = reach.allowed(found, CA_TEXT_ALLOW)
        self.assertEqual([str(f) for f in left], [], "a container actor's text names a firm or reads a company: give it "
                                                     "its own key, or list it in CA_TEXT_ALLOW with the reason")
        self.assertEqual(unused, [], "a CA_TEXT_ALLOW row no finding uses: drop it")
        self.assertEqual([str(f) for f in reach.gui_company_reads(self.m, CA_GUI_ROOTS)], [])
        tset = reach.text_set(self.m, CA_ROOTS, CA_GUI_ROOTS, self.loc, side=CA)
        for key in ("te_pa_ledger_verb_700", "te_pa_ledger_verb_701", "te_pa_ledger_verb_15", "te_pa_posture_favored"):
            with self.subTest(key=key):
                self.assertIn(key, tset)
        self.assertNotIn("te_pa_ledger_verb_343", tset)          # a movement actor's own verb
        loc = dict(self.loc)
        loc["te_pa_ledger_verb_700"] = "is founded, as a firm is"
        self.assertIn("te_pa_ledger_verb_700",
                      {f.what for f in reach.text_findings(self.m, CA_ROOTS, CA_GUI_ROOTS, loc, side=CA)})
        self.assertNotIn("te_pa_ledger_verb_700", {f.what for f in reach.text_findings(self.m, MA_ROOTS, MA_GUI_ROOTS,
                                                                                         loc)})
        # a GUI type the container's markup draws is an entry in CA_GUI_ROOTS: its keys join the set
        self.assertIn("te_pa_ma_ledger_row_named",
                      reach.text_set(self.m, CA_ROOTS, ("te_pa_ma_ledger_row",), self.loc, side=CA))


class KindCompareTest(unittest.TestCase):
    """S3's review: the engine logs "Left side and right side during comparison were of different types (left was
    'political_movement', right was 'company')" at each comparison of a movement with a company (read in game on
    2026-12-01, 192 lines in a few seconds from te_pa_page_recent_n, which a firm's page reads every frame, once a
    movement actor's lines were in the ledger). In a walk over the ledger a line's actor is compared only after its kind
    (te_pa_l_akind) or a firm-only verb is tested, and its target only after its verb (pa_actor_reach's
    ledger_compare_findings); and (#2321) only where what is tested before it, in the walk's limit and the if and else
    blocks around the walk, leaves the line and the other side of one kind: a reference the kind table calls
    "company" or "movement" against lines of its kind, one that may hold either with its own kind tied to the line's
    (ledger_pair_findings). The container host adds a third kind (te_pa_l_akind 3, te_pa_l_is_ma_value -1, verbs 700 to
    999, te_pa_is_ca), so a firm's side of a tie names the container too."""

    def test_no_ledger_line_is_compared_across_kinds(self):
        self.assertEqual([str(f) for f in reach.ledger_compare_findings(ROOT)], [])

    def test_the_comparison_seen_in_game_is_found(self):
        seen = ("te_pa_page_recent_n = {\n\tvalue = 0\n\tvar:te_pa_r_firm = {\n\t\towner = {\n\t\t\tevery_in_list = {\n"
                "\t\t\t\tvariable = te_pa_ledger_view\n\t\t\t\tlimit = {\n\t\t\t\t\tvar:te_pa_l_known ?= 1\n"
                "\t\t\t\t\tNOT = { has_variable = te_pa_l_gone }\n\t\t\t\t\tvar:te_pa_l_actor ?= root.var:te_pa_r_firm\n"
                "\t\t\t\t}\n\t\t\t\tadd = 1\n\t\t\t}\n\t\t}\n\t}\n}\n")
        found = reach.ledger_compare_findings(ROOT, {"common/script_values/planted.txt": seen})
        self.assertEqual([(f.what, f.where) for f in found], [("te_pa_l_actor", "te_pa_page_recent_n")])
        # guarded by the line's kind, or by a verb only a firm writes, it passes; by a shared posture verb it does not
        for guard, finds in (("var:te_pa_l_akind ?= 2", False), ("NOT = { has_variable = te_pa_l_akind }", False),
                             ("var:te_pa_l_verb ?= 126", False), ("var:te_pa_l_verb ?= 15", True)):
            with self.subTest(guard=guard):
                text = seen.replace("var:te_pa_l_actor ?=", guard + "\n\t\t\t\t\tvar:te_pa_l_actor ?=")
                self.assertEqual(bool(reach.ledger_compare_findings(ROOT, {"common/x.txt": text})), finds)

    # #2321: te_pa_cm_line_prev as it stood, which an organization's Campaign reached with a political movement as the
    # spender (scope:te_pa_l_actor): "Left side and right side during comparison were of different types (left was
    # 'company', right was 'political_movement')", 33 lines in 18 game months of a 2003 game. The line's kind was tested;
    # the spender's was not.
    CM_LINE_PREV = ("te_pa_cm_line_prev = {\n\tclear_saved_scope = te_pa_cm_l_prev\n\tscope:te_pa_home = {\n\t\tif = {\n"
                    "\t\t\tlimit = {\n\t\t\t\texists = scope:te_pa_l_target\n\t\t\t\thas_variable_list = te_pa_ledger\n"
                    "\t\t\t}\n\t\t\tordered_in_list = {\n\t\t\t\tvariable = te_pa_ledger\n\t\t\t\tlimit = {\n"
                    "\t\t\t\t\thas_tag = te_pa_ledger\n\t\t\t\t\tvar:te_pa_l_verb ?= $VERB$\n"
                    "\t\t\t\t\tvar:te_pa_l_known ?= $KNOWN$\n\t\t\t\t\tNOT = { has_variable = te_pa_l_akind }\n"
                    "\t\t\t\t\tvar:te_pa_l_actor ?= scope:te_pa_l_actor\n\t\t\t\t\tNOT = { has_variable = te_pa_l_gone }\n"
                    "\t\t\t\t\tvar:te_pa_l_target ?= scope:te_pa_l_target\n\t\t\t\t}\n"
                    "\t\t\t\torder_by = te_pa_ledger_recency_order\n\t\t\t\tposition = 0\n"
                    "\t\t\t\tcheck_range_bounds = no\n\t\t\t\tsave_scope_as = te_pa_cm_l_prev\n\t\t\t}\n\t\t}\n\t}\n}\n")
    KIND = "\t\t\t\t\tNOT = { has_variable = te_pa_l_akind }\n"
    # the tie as #2321 wrote it for two kinds; since the container host its firm's side names the container too (TIE)
    TIE_TWO = ("\t\t\t\t\tOR = {\n\t\t\t\t\t\tAND = {\n\t\t\t\t\t\t\tvar:te_pa_l_akind ?= 2\n"
               "\t\t\t\t\t\t\tscope:te_pa_l_actor = { te_pa_is_ma = yes }\n\t\t\t\t\t\t}\n\t\t\t\t\t\tAND = {\n"
               "\t\t\t\t\t\t\tNOT = { has_variable = te_pa_l_akind }\n\t\t\t\t\t\t\tscope:te_pa_l_actor = { te_pa_is_ma = no }\n"
               "\t\t\t\t\t\t}\n\t\t\t\t\t}\n")
    TIE = TIE_TWO.replace("{ te_pa_is_ma = no }", "{ te_pa_is_ma = no te_pa_is_ca = no }")

    def pair(self, text: str) -> list:
        return [(f.kind, f.where, f.what) for f in
                reach.ledger_pair_findings(ROOT, REF_KINDS, {"common/scripted_effects/planted.txt": text})]

    def test_no_ledger_line_is_compared_with_an_actor_of_the_other_kind(self):
        self.assertEqual([str(f) for f in reach.ledger_pair_findings(ROOT, REF_KINDS)], [])

    def test_the_campaign_lines_comparison_seen_in_game_is_found(self):
        # the old shape passes the line-kind rule above (its kind is tested) and fails this one
        self.assertEqual(reach.ledger_compare_findings(ROOT, {"common/x.txt": self.CM_LINE_PREV}), [])
        self.assertEqual(self.pair(self.CM_LINE_PREV),
                         [("kind_pair", "te_pa_cm_line_prev", "var:te_pa_l_actor = scope:te_pa_l_actor")])
        # the line's kind and the spender's tied together pass, in the limit or around the walk
        self.assertEqual(self.pair(self.CM_LINE_PREV.replace(self.KIND, self.TIE)), [])
        held = self.CM_LINE_PREV.replace("\t\t\t\texists = scope:te_pa_l_target\n",
                                         "\t\t\t\texists = scope:te_pa_l_target\n"
                                         "\t\t\t\tscope:te_pa_l_actor = { te_pa_is_ma = no te_pa_is_ca = no }\n")
        self.assertEqual(self.pair(held), [])
        # the container host: a firm's side named by te_pa_is_ma = no alone admits a container actor against a firm's
        # line, in the tie and around the walk
        found = reach.ledger_pair_findings(ROOT, REF_KINDS, {"common/scripted_effects/planted.txt":
                                                             self.CM_LINE_PREV.replace(self.KIND, self.TIE_TWO)})
        self.assertEqual([(f.kind, f.where) for f in found], [("kind_pair", "te_pa_cm_line_prev")])
        self.assertIn("a firm's line with a container actor", found[0].note)
        self.assertTrue(self.pair(held.replace(" te_pa_is_ca = no", "")))
        # a tie that pairs a firm's line with a movement, or a guard that may be false on either kind, does not
        crossed = self.TIE.replace("te_pa_is_ma = yes", "te_pa_is_ma = X").replace("te_pa_is_ma = no", "te_pa_is_ma = yes")
        for bad in (crossed.replace("te_pa_is_ma = X", "te_pa_is_ma = no"),
                    "\t\t\t\t\tNOT = { AND = { has_variable = te_pa_l_akind has_variable = te_pa_x } }\n"
                    "\t\t\t\t\tscope:te_pa_l_actor = { te_pa_is_ma = no }\n"):
            with self.subTest(bad=bad):
                self.assertTrue(self.pair(self.CM_LINE_PREV.replace(self.KIND, bad)))
        # an else reads its if's limit as false: the spender is a firm there, so a firm's line alone passes; inside
        # the if, where the spender is a movement, it does not
        walk = ("\t\tordered_in_list = {\n\t\t\tvariable = te_pa_ledger\n\t\t\tlimit = {\n"
                "\t\t\t\tNOT = { has_variable = te_pa_l_akind }\n\t\t\t\tvar:te_pa_l_actor ?= scope:te_pa_l_actor\n"
                "\t\t\t}\n\t\t}\n")
        gate = "\tif = {\n\t\tlimit = { scope:te_pa_l_actor = { te_pa_is_ma = yes } }\n"
        container = "\telse_if = {\n\t\tlimit = { scope:te_pa_l_actor = { te_pa_is_ca = yes } }\n\t}\n"
        self.assertEqual(self.pair("te_pa_planted = {\n" + gate + "\t}\n" + container + "\telse = {\n" + walk
                                   + "\t}\n}\n"), [])
        self.assertTrue(self.pair("te_pa_planted = {\n" + gate + walk + "\t}\n}\n"))
        # since the container host the else of te_pa_is_ma = yes alone holds a firm or a container actor
        self.assertTrue(self.pair("te_pa_planted = {\n" + gate + "\t}\n\telse = {\n" + walk + "\t}\n}\n"))

    def test_a_reference_of_one_kind_is_held_to_lines_of_its_kind(self):
        walk = ("te_pa_planted = {\n\tevery_in_list = {\n\t\tvariable = te_pa_ledger\n\t\tlimit = {\n\t\t\tGUARD\n"
                "\t\t\tvar:te_pa_l_actor ?= OTHER\n\t\t}\n\t}\n}\n")
        for guard, other, finds in (("var:te_pa_l_akind ?= 2", "scope:te_pa_orgv_mv", False),
                                    ("var:te_pa_l_akind ?= 2", "scope:te_pa_gone_firm", True),
                                    ("NOT = { has_variable = te_pa_l_akind }", "scope:te_pa_gone_firm", False),
                                    ("NOT = { has_variable = te_pa_l_akind }", "scope:te_pa_orgv_mv", True),
                                    ("var:te_pa_l_verb ?= 126", "scope:te_pa_cn_firm", False),
                                    ("var:te_pa_l_verb ?= 15", "scope:te_pa_cn_firm", True),
                                    ("has_tag = te_pa_ledger", "scope:te_pa_l_actor", True)):
            with self.subTest(guard=guard, other=other):
                text = walk.replace("GUARD", guard).replace("OTHER", other)
                self.assertEqual(bool(self.pair(text)), finds)
        # the window's form: the row's actor tested in its own scope around the walk, a script value's root its own
        page = ("te_pa_planted = {\n\tvar:te_pa_r_firm = {\n\t\tif = {\n\t\t\tlimit = { te_pa_is_ma = yes }\n"
                "\t\t\towner = {\n\t\t\t\tevery_in_list = {\n\t\t\t\t\tvariable = te_pa_ledger_view\n"
                "\t\t\t\t\tlimit = { GUARD var:te_pa_l_actor ?= root.var:te_pa_r_firm }\n\t\t\t\t}\n\t\t\t}\n\t\t}\n"
                "\t}\n}\n")
        for guard, finds in (("var:te_pa_l_akind ?= 2", False), ("NOT = { has_variable = te_pa_l_akind }", True)):
            with self.subTest(page=guard):
                found = reach.ledger_pair_findings(ROOT, REF_KINDS,
                                                   {"common/script_values/planted.txt": page.replace("GUARD", guard)})
                self.assertEqual(bool(found), finds)

    def test_a_container_actor_is_held_to_its_own_lines(self):
        """The container host's third kind: a container actor's reference (te_pa_ca_gone, "container") is compared only
        with lines tested to be a container's (te_pa_l_akind 3, te_pa_l_is_ma_value below 0, a verb of 700 to 999); a
        line that may be a firm's or a movement's (no test, has_variable, akind 2, is_ma_value 0 or less, a movement's
        verb, a shared one) is found."""
        walk = ("te_pa_planted = {\n\tevery_in_list = {\n\t\tvariable = te_pa_ledger\n\t\tlimit = {\n\t\t\tGUARD\n"
                "\t\t\tvar:te_pa_l_actor ?= scope:te_pa_ca_gone\n\t\t}\n\t}\n}\n")
        for guard, finds in (("has_tag = te_pa_ledger", True), ("has_variable = te_pa_l_akind", True),
                             ("var:te_pa_l_akind ?= 2", True), ("te_pa_l_is_ma_value <= 0", True),
                             ("var:te_pa_l_verb ?= 400", True), ("var:te_pa_l_verb ?= 15", True),
                             ("var:te_pa_l_akind ?= 3", False), ("te_pa_l_is_ma_value < 0", False),
                             ("te_pa_l_is_ma_value = -1", False), ("var:te_pa_l_verb ?= 700", False),
                             ("var:te_pa_l_verb ?= 720", False)):
            with self.subTest(guard=guard):
                self.assertEqual(bool(self.pair(walk.replace("GUARD", guard))), finds)

    def test_each_reading_of_a_lines_kind_against_the_other_sides(self):
        """te_pa_l_is_ma_value (1 a movement actor's line, -1 a container actor's, 0 a firm's), te_pa_l_akind and the
        other side's te_pa_is_ma and te_pa_is_ca, read together on a reference that may hold any kind."""
        walk = ("te_pa_planted = {\n\tevery_in_list = {\n\t\tvariable = te_pa_ledger\n\t\tlimit = {\n\t\t\tLINE\n"
                "\t\t\tscope:te_pa_l_actor = { OTHER }\n\t\t\tvar:te_pa_l_actor ?= scope:te_pa_l_actor\n\t\t}\n\t}\n}\n")
        for line, other, finds in (("te_pa_l_is_ma_value > 0", "te_pa_is_ma = yes", False),
                                   ("te_pa_l_is_ma_value >= 1", "te_pa_is_ma = yes", False),
                                   ("te_pa_l_is_ma_value = 0", "te_pa_is_ma = no te_pa_is_ca = no", False),
                                   ("te_pa_l_is_ma_value = 0", "te_pa_is_ma = no", True),
                                   ("te_pa_l_is_ma_value >= 0", "te_pa_is_ca = no", True),
                                   ("te_pa_l_is_ma_value < 0", "te_pa_is_ca = yes", False),
                                   ("te_pa_l_is_ma_value <= 0", "te_pa_is_ca = yes", True),
                                   ("te_pa_l_is_ma_value < 1", "te_pa_is_ma = no", True),
                                   ("var:te_pa_l_akind ?= 3", "te_pa_is_ca = yes", False),
                                   ("var:te_pa_l_akind ?= 3", "te_pa_is_ma = no", True),
                                   ("has_variable = te_pa_l_akind", "te_pa_is_ma = yes", True),
                                   ("NOT = { has_variable = te_pa_l_akind }", "NOT = { te_pa_is_ma = yes } "
                                                                              "NOT = { te_pa_is_ca = yes }", False)):
            with self.subTest(line=line, other=other):
                self.assertEqual(bool(self.pair(walk.replace("LINE", line).replace("OTHER", other))), finds)

    # The container page's Recent count as the GUI branch wrote it (pa-container-host-gui, te_pa_window_values.txt): the
    # row's actor tested te_pa_is_ca = yes inside var:te_pa_r_firm ?= { } in the if's limit, the line te_pa_l_akind 3.
    CA_RECENT = ("te_pa_page_ca_recent_n = {\n\tvalue = 0\n\tif = {\n\t\tlimit = {\n\t\t\tvar:te_pa_r_firm ?= {\n"
                 "\t\t\t\tte_pa_is_ca = yes\n\t\t\t\tparent ?= { has_variable_list = te_pa_ledger_view }\n\t\t\t}\n"
                 "\t\t}\n\t\tvar:te_pa_r_firm = {\n\t\t\tparent = {\n\t\t\t\tevery_in_list = {\n"
                 "\t\t\t\t\tvariable = te_pa_ledger_view\n\t\t\t\t\tlimit = {\n\t\t\t\t\t\tvar:te_pa_l_known ?= 1\n"
                 "\t\t\t\t\t\tNOT = { has_variable = te_pa_l_gone }\n\t\t\t\t\t\tvar:te_pa_l_akind ?= 3\n"
                 "\t\t\t\t\t\tvar:te_pa_l_actor ?= root.var:te_pa_r_firm\n\t\t\t\t\t}\n\t\t\t\t\tadd = 1\n"
                 "\t\t\t\t}\n\t\t\t}\n\t\t}\n\t}\n}\n")

    def test_the_container_pages_recent_count_passes_and_fails_without_either_test(self):
        def pair(text):
            return reach.ledger_pair_findings(ROOT, REF_KINDS, {"common/script_values/planted.txt": text})
        self.assertEqual(pair(self.CA_RECENT), [])
        for cut in ("\t\t\t\tte_pa_is_ca = yes\n", "\t\t\t\t\t\tvar:te_pa_l_akind ?= 3\n"):
            with self.subTest(without=cut.strip()):
                self.assertIn(cut, self.CA_RECENT)
                self.assertEqual([(f.kind, f.where) for f in pair(self.CA_RECENT.replace(cut, ""))],
                                 [("kind_pair", "te_pa_page_ca_recent_n")])


class ClassifierTest(unittest.TestCase):
    """The classifier's own regression: the inventory's twenty definitions checked by hand
    (/home/jakef/src/.vic3te-wave/scratch/pa6/inventory/report.md, outside the repository), and a finding of each kind
    from a root in the firm's code that is known to hold it."""

    @classmethod
    def setUpClass(cls):
        cls.m, _ = build()

    HAND = {
        "te_pa_cmv_clear_one": "neutral", "te_pa_debug_early_arm": "neutral", "te_pa_camp_to_petition": "neutral",
        "te_pa_debug_momentum_arm": "neutral", "te_pa_view_keep": "neutral", "te_pa_gen_ver_stale": "neutral",
        "te_pa_case_pressable": "neutral", "te_pa_sa_half": "neutral", "te_pa_sc_mom_min": "neutral",
        "te_pa_clear_before_removal": "transitive", "te_pa_pr_defy_verdict": "transitive",
        "te_pa_ex_end": "transitive", "te_pa_lab_quarter": "transitive", "te_pa_ch_ai_keeps": "walker",
        "te_pa_ch_fv_paying_value": "walker", "te_pa_rival_firm": "direct", "te_pa_p_survival_value": "direct",
        "te_pa_gen_seat_levels_company_tycho_manufacturing": "direct", "te_pa_answer_suit_stand": "loc",
        "te_pa_fv_refused": "loc",
    }

    def test_the_twenty_definitions_checked_by_hand(self):
        for name, want in self.HAND.items():
            with self.subTest(name=name):
                self.assertEqual(self.m.get(name).cls, want)

    def test_each_kind_of_finding_is_found_where_it_is(self):
        cases = {
            "direct": "te_pa_funds_year_firm",          # the firm's rate reads a company's prosperity
            "walker": "te_pa_press_total_value",        # walks the country's firms
            "timed": "te_pa_case_begin",                # te_pa_case_press_fresh, a day, on the firm sued
            "databound": "te_pa_v_power",               # Market Power, written by the firm's turn alone
        }
        for kind, root in cases.items():
            with self.subTest(kind=kind, root=root):
                found = reach.reach_findings(self.m, {root: PM})
                self.assertIn(kind, {f.kind for f in found}, [str(f) for f in found][:5])
                self.assertTrue(all(f.chain[0] == root for f in found if f.kind == kind))


if __name__ == "__main__":
    unittest.main()
