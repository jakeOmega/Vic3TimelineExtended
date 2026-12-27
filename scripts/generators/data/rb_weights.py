"""Regional Blocs' weights (Private Actors Phase 2, slice a): the one source for the offline model
(scripts/analysis/rb_bloc_model.py) and the script values the refresh reads (scripts/generators/gen_rb_weights.py
writes common/script_values/te_rb_weights_generated.txt from this table). Plan:
docs/superpowers/plans/2026-12-10-pa-regional-blocs.md, Decisions; system doc: docs/systems/mod_systems/
private_actors.md § Regional Blocs.

Each entry: (value, the reason). The script value is `te_rb_<key>`. Every figure is a first guess the model set
against the 1836 starts (`rb_bloc_model.py --check`) and the observer soak is to confirm.
"""

WEIGHTS = {
    # --- how many blocs ---
    "min_states": (14, "a country forms blocs from this many incorporated states (BRZ 14 forms two, PRU 13 none)"),
    "per_bloc": (7, "one bloc for each this many incorporated states"),
    "cap_max": (5, "never more blocs than this (the five slots te_rb_b1 to te_rb_b5)"),
    # --- weight: a state's share of its country's population and GDP, half each ---
    "unincorporated_weight": (0.5, "an unincorporated state's weight is halved; it never seeds or anchors"),
    # --- geography (soft: never a wall) ---
    "ring_max": (4, "the ring fill's passes: a state farther than this from a bloc is out of its reach"),
    "geo_contig": (40, "a state in the bloc's core (its members joined to the anchor through members) or touching it"),
    "geo_ring_step": (10, "lost for each ring beyond the first"),
    "geo_none": (-40, "a state out of the core's reach"),
    "sea_step": (2, "geography lost, by a state no ring of a bloc's reaches, for each degree the bloc's anchor lies beyond "
                    "the nearest such bloc's (Iberia joined a bloc on the Danube; owner, 2026-12-27)"),
    "sea_max": (40, "the most a farther anchor costs such a state"),
    "core_max": (10, "the core fill's passes out from the anchor through members"),
    "geo_ease": (0.85, "the geographic terms are multiplied by this at each of the two communications techs"),
    # --- profile: the class shares, each read against its spread in the country ---
    "prof": (14, "lost for each unit of profile distance (the mean of the four shares' gaps over their spread)"),
    "prof_spread_floor": (0.03, "a share's spread is read as at least this, so a uniform share weighs little"),
    "prof_dist_max": (4, "the profile distance is held to this"),
    # --- culture (generic: the share of the anchor's own culture, never a named culture) ---
    "cult_major": (15, "a state's heritage pull for its culture, in full where its kin share of the bloc's culture is cult_major_share"),
    "cult_major_share": (0.4, "the plurality's stand-in; less pulls in proportion"),
    # --- faith, heritage's second part (generic: the share of the faith that sets the bloc apart, never a named one) ---
    "rel_major": (8, "a state's heritage pull for its faith, in full where its kin share of the bloc's faith is rel_major_share"),
    "rel_major_share": (0.4, "the plurality's stand-in; less pulls in proportion"),
    "rel_minor_share": (0.2, "a bloc's faith is held by this share of its people or more"),
    "rel_cand_share": (0.05, "a religion of the anchor's is weighed for the bloc's faith from this share of its people"),
    # --- kinship: how alike two cultures or faiths are, from their traits (heritage credit scales with it) ---
    "kin_heritage": (0.15, "two cultures that share a heritage trait are this alike"),
    "kin_heritage_group": (0, "else a heritage trait group"),
    "kin_language": (0.15, "and a language trait"),
    "kin_language_group": (0.05, "else a language trait group"),
    "kin_tradition": (0.05, "and a tradition"),
    "kin_max": (0.35, "two different cultures or faiths are at most this alike"),
    "kin_rel_heritage": (0.25, "two faiths that share a heritage trait are this alike (Catholic and Protestant)"),
    "kin_rel_heritage_group": (0, "else a heritage trait group (the Abrahamic faiths)"),
    # --- stickiness ---
    "stick": (10, "a member's bonus for staying in its bloc"),
    # --- forming ---
    "form_passes": (4, "assignment passes at a refresh that seeded a bloc, so the new blocs grow out to their edges"),
    "seed_ring_cap": (4, "a seed's ring distance from an existing anchor is counted to this"),
    "seed_min_ring": (2, "a later seed (or a challenger) must lie at least this many rings from every anchor"),
    "seed_min_share": (0.01, "a seed (or a challenger) must weigh at least this share of its country: the 1836 Russian "
                       "Dobrudja, 0.02%, seeded a bloc that held nothing but itself and Sakhalin (owner, 2026-12-11)"),
    "form_min": (0.05, "a bloc seeded this refresh forms only if its first assignment gives it this share of its "
                 "country's weight; else it ends unannounced and its seat waits seed_wait (owner, 2026-12-13: "
                 "above the floor, so a new bloc never forms straight into dissolving)"),
    # --- anchor, floor, displacement ---
    "anchor_ratio": (1.25, "a member at this times the anchor's weight challenges it"),
    "anchor_ratio_hist": (2, "a member at this times a historical seat's weight challenges it (HISTORIC_SEEDS)"),
    "anchor_checks": (2, "refreshes running a challenger must lead to take the anchor"),
    # --- the politics view (slice a2: read-only) ---
    "cohesion_full": (60, "a bloc whose members' mean margin over their next-best bloc reaches this reads Cohesion 100"),
    "swing_margin": (10, "a member whose margin over its next-best bloc is under this is a swing state"),
    "trait_min": (0.5, "a profile share is a defining trait where the bloc's mean departs this many spreads from the nation's"),
    "heritage_min": (0.4, "a bloc's people or faith is named on its page where it holds this share of the bloc's people"),
    "heritage_gap": (0.15, "and this much more of them than of the rest of the country's"),
    # --- slice b: Regional Diversity, the unitary drag and the federal relief ---
    "div_min_states": (4, "a country with this many incorporated states reads its Regional Diversity, blocs or not"),
    "div_prof_full": (0.4, "a state whose four shares differ from the nation's by this much in sum is a full profile outlier"),
    "div_prof_w": (0.6, "the profile's part of a state's divergence"),
    "div_cult_w": (0.4, "the part of a state's divergence where its primary cultures are under half its people"),
    "div_rel_w": (0.2, "the part where its people of the state religion are under half, half the culture term (owner, "
                       "2026-12-11)"),
    "div_cult_multilingual": (0.5, "the share of the culture term a state keeps under Multilingual Federalism: its "
                                   "regions run in their own languages, so other cultures weigh half as much (owner, "
                                   "2026-12-12); faith and the economic profile are untouched"),
    "div_prof_cap": (1.5, "a state's profile part counts to this many full outliers at most (so a state reads 0 to 150)"),
    "div_neutral": (50, "the Regional Diversity that costs and gives nothing: below it a cohesion bonus, above it a drag "
                        "that keeps growing past 100 (owner, 2026-12-11)"),
    "outlier_min": (0.5, "a state more divergent than this bears the outlier modifier, by how far past it it is (the "
                         "state's own neutral point, as div_neutral is the country's)"),
    "law_unitary": (1, "the law's share of the drag or the cohesion bonus under Unitary State"),
    "law_federal": (0.5, "under Federal System"),
    "law_devolution": (0.35, "under Devolution"),
    "law_feudal": (0, "under Feudal Contracts: neither drag nor cohesion, the regions run by their own lords (owner, 2026-12-11, replacing the full drag of 2026-12-10); the law's other effects keep it the worst of the four"),
    "relief_max": (0.8, "the most a federal or devolved country's cooperative blocs relieve of the drag"),
    "coop_base": (0.3, "a bloc's base cooperation, whatever its posture (the owner, 2026-12-19: posture moves its "
                         "holding ceilings instead)"),
    "coop_stand": (0.25, "from Standing of 50 or more"),
    "coop_griev": (0.2, "from Grievance under 2"),
    "coop_adm": (0.25, "from its Regional Administration, in proportion to its strength (slice c1)"),
    "coop_giveback": (0.5, "a bloc this cooperative gives bureaucracy back and relieves its states' taxes"),
    "giveback_share": (0.15, "the share of an institution level's bureaucracy a fully cooperative bloc gives back"),
    "floor": (0.04, "a bloc under this share of its country's weight (or holding one state) is under the floor "
              "(6% until the owner's hysteresis of 2026-12-13: dissolve under 4%, form only at 5%, form_min)"),
    "floor_checks": (2, "refreshes running under the floor before a bloc dissolves"),
    "seed_wait": (10, "refreshes before the anchor of a bloc that dissolved or was displaced may seed again"),
    "disp_ratio": (1.25, "a challenger seed at this times the weakest bloc's anchor weight displaces it"),
    "disp_checks": (2, "refreshes running the challenger must lead"),
    "disp_tenure": (4, "refreshes the weakest bloc must have stood before it can be displaced"),
    # --- splitting an oversized bloc (owner, 2026-12-27: his Italy's fifth bloc held 57 of its 99 states) ---
    "split_over": (2, "a bloc of this many times the mean bloc's states is oversized"),
    "split_ratio": (1.25, "its far region (the members nearer a new seat than its anchor) splits off at this times the "
                          "weakest bloc's weight, taking that bloc's slot"),
    "split_checks": (2, "refreshes running the far region must lead"),
    "split_wait": (15, "refreshes after a split before the country's next"),
    "split_cands": (10, "its heaviest members that may seed, weighed as the new seat"),
    # --- slice c1: holdings (the strength module's step and buying, on the bloc) ---
    "h_floor": (5, "an open holding is held at least at this strength (open by default, as an organization's body)"),
    "h_base_rba": (60, "Regional Administration's ceiling before the law"),
    "h_base_rbd": (50, "the Development Board's ceiling before the law"),
    "h_base_rbc": (60, "the Regional Caucus's ceiling before the law"),
    "h_base_rbg": (40, "the State Guard's ceiling before the law"),
    "h_unitary": (0.34, "a unitary lobby's ceiling factor, on its Caucus alone (owner, 2026-12-10: a third of the ceilings)"),
    "h_decay_year": (5, "the strength a holding loses a year while its upkeep goes unpaid"),
    "dev_pull": (0.25, "the migration pull in a member state of a Development Board at full strength"),
    "grd_turmoil": (-0.3, "the turmoil's effects in a member state of a cooperative State Guard at full strength"),
    # --- slice c1: Leverage (0-100) ---
    "lev_griev": (8, "Leverage for each point of Grievance"),
    "lev_griev_max": (40, "the most Grievance adds"),
    "lev_drag": (60, "Leverage at a full drag on its states (the country's drag times its members' mean divergence, x2)"),
    "lev_aim": (20, "Leverage while its aim is unmet, at its aim's pressure of 100"),
    "lev_cau": (0.25, "Leverage for each point of its Regional Caucus"),
    "lev_devolution": (5, "Leverage's rest under Devolution"),
    "lev_feudal": (15, "Leverage's rest under Feudal Contracts (owner, 2026-12-10)"),
    "lev_unitary_max": (33, "a unitary lobby's Leverage is held under this (a third of the range)"),
    # --- slice c1: aims ---
    "aim_held": (15, "the aim held keeps this bonus while its pressure is above 0, as a firm's goal"),
    "aim_fiscal": (200, "Fiscal Share's pressure for each unit of the drag on its states"),
    "aim_dev": (150, "Regional Development's pressure for each unit its GDP share falls short of its weight share, over its weight share"),
    "aim_auto": (100, "Jurisdictional Autonomy's pressure for each unit of its members' mean divergence"),
    "aim_auto_unitary": (1.5, "Jurisdictional Autonomy's pressure is multiplied by this under Unitary State"),
    "aim_policy": (50, "Policy Alignment's pressure while the law its first trait asks for is not in force"),
    # --- slice c2: the bloc's verbs and the state's actions ---
    "mr_lev": (50, "a bloc of this Leverage that does not cooperate and presses an aim begins Non-Compliance at its turn"),
    "mr_months": (24, "Non-Compliance lasts this many months, unless Federal Enforcement ends it"),
    "mr_tax": (-0.15, "tax capacity in a state under Non-Compliance (te_rb_noncompliance)"),
    "cmp_lev": (10, "Leverage of a bloc whose Policy Alignment another of its country's blocs shares (an Interstate Compact)"),
    "audit_months": (24, "months before a bloc may be audited again"),
    "audit_hold": (10, "points an audit takes off its Regional Administration and Development Board"),
    "audit_auth": (25, "the authority an audit costs, for six months"),
    "fc_months": (60, "a fiscal compact's months: its aim's pressure adds no Leverage, and its states keep more tax"),
    "fc_lev_min": (30, "a bloc needs this Leverage to be offered a fiscal compact (below it, it has nothing to trade)"),
    "fc_griev": (2, "Grievance a fiscal compact settles"),
    "fc_stand": (10, "Standing a fiscal compact adds"),
    "fc_tax": (-0.1, "tax capacity a member state of a compact keeps for itself (te_rb_fiscal_compact)"),
    "enf_auth": (100, "the authority Federal Enforcement costs for a year, raised by the bloc's State Guard"),
    "enf_griev": (2, "Grievance Federal Enforcement adds"),
    "ai_fc_lev": (60, "an AI government offers a fiscal compact to a bloc of this Leverage"),
    # --- slice c3a: the bloc's privileges (PV_GRANTS kind "bloc") ---
    "lev_entr": (4, "Leverage for each point of its privileges' Entrenchment"),
    "pv_fis_tax": (-0.1, "tax capacity in a member state of a bloc with Fiscal Autonomy (te_rb_pv_fis_states)"),
    "pv_fis_ceil": (15, "Regional Administration's ceiling under Fiscal Autonomy"),
    "pv_blk_share": (0.01, "Block Grants' yearly cost as a share of the bloc's member states' GDP"),
    "pv_blk_ceil": (20, "Development Board's ceiling under Block Grants"),
    "pv_rco_ceil": (10, "Regional Administration's ceiling under a Regulatory Carve-Out"),
    "pv_veto_ceil": (20, "Regional Caucus's ceiling under the Regional Veto"),
    "pv_veto_lev": (10, "Leverage the Regional Veto adds"),
    "pv_lpc_ceil": (20, "State Guard's ceiling under Local Police Control"),
    "pv_lpc_calm": (0.5, "a cooperative State Guard's calm is this share stronger under Local Police Control"),
    "lb_icp_ceil": (15, "Development Board's ceiling lost under Interstate Commerce Preemption"),
    "lb_rcl_tax": (0.05, "tax capacity in a member state of a bloc under a Revenue Clawback (te_rb_lb_rcl_states)"),
    "lb_rcl_ceil": (15, "Regional Administration's ceiling lost under a Revenue Clawback"),
    "lb_cgr_lev": (10, "Leverage lost under Conditional Grants"),
    # --- the eight-a-side grants (2026-12-11, docs/superpowers/specs/2026-12-11-rb-grants-eight-design.md) ---
    "pv_hrc_ceil": (10, "Regional Administration's ceiling under a Home Rule Charter, outside a unitary country"),
    "pv_sez_ceil": (10, "Development Board's ceiling under a Special Economic Zone"),
    "pv_sez_build": (0.1, "construction in a member state of a bloc with a Special Economic Zone (te_rb_pv_sez_states)"),
    "pv_min_coop": (0.15, "cooperation a Regional Affairs Ministry adds"),
    "pv_min_stand": (10, "where the Standing of a bloc with a Regional Affairs Ministry rests"),
    "pv_min_ceil": (5, "Regional Caucus's ceiling under a Regional Affairs Ministry"),
    "lb_rap_ceil": (20, "Regional Caucus's ceiling lost under Reapportionment"),
    "lb_rap_lev": (5, "Regional Leverage lost under Reapportionment"),
    "lb_apg_ceil": (15, "Regional Administration's ceiling lost under Appointed Governors"),
    "lb_apg_lev": (10, "Regional Leverage lost under Appointed Governors (the spending thread's Commissioner may stack)"),
    "lb_gfd_ceil": (20, "State Guard's ceiling lost under Guard Federalization"),
    "lb_ufm_income": (0.5, "a bloc's income under Unfunded Mandates, as a share of its usual"),
    # --- the page's "What It Does to Us" card (2026-12-11): the modifiers' figures it reads, held equal by test ---
    "rel_tax": (0.1, "tax capacity in a member state of a bloc that gives back, x its cooperation (te_rb_member_relief)"),
    "ent_law": (-0.05, "law enactment success under an Entitled bloc's Caucus at full strength (te_rb_entitled_caucus)"),
    "ent_ask_years": (10, "years between an Entitled bloc's demands for a permanent fiscal settlement"),
    "ent_refuse_griev": (2, "Grievance a refused fiscal settlement adds"),
    "ent_refuse_favor": (20, "Favor a refused fiscal settlement costs (te_pa_fv_by_rb_ent_refuse)"),
    "ent_ai_lev": (60, "an AI government concedes a permanent settlement to an Entitled bloc of this Leverage or more"),
    "ai_pv_lev": (40, "an AI government grants a bloc of this Leverage the privilege that answers its aim"),
    "ai_pv_years": (10, "years between an AI government's grants to one bloc"),
    # --- public money (2026-12-11, step 1 of the agreed design https://claude.ai/artifact/3GFhzEiztR82iK75U3GAdW,
    # te_rb_pm_*): what a bloc's states pay in against what national spending puts back. Measured and shown only. ---
    "pm_w_gov": (1.0, "a staffed level of a government building (Administration, University) counts this much public spending"),
    "pm_w_other": (0.75, "a staffed level of any other government-funded building (military, public infrastructure)"),
    "pm_w_monument": (0.5, "a staffed level of a monument, mostly prestige"),
    "pm_decay": (0.8, "recent construction keeps this much of each earlier year's growth (about five years' worth)"),
    "pm_stock": (0.7, "spending share = this x its share of the public stock + the rest x its share of recent construction"),
    "pm_fis_mult": (0.9, "what a bloc with Fiscal Autonomy or a fiscal compact pays in, as a share of its GDP share"),
    "pm_rcl_mult": (1.05, "what a bloc under a Revenue Clawback or Unfunded Mandates pays in, as a share of its GDP share"),
    "pm_blk_add": (0.25, "Block Grants add this much of what a bloc pays in to its share of spending"),
    "pm_min_share": (0.05, "a bloc with less than this share of national GDP reads its fiscal balance as too small to count"),
    # --- public money, step 2: what it does (Regional Leverage, Favor, Grievance, aims) ---
    "pm_lev_contrib": (20, "Regional Leverage for each unit a net contributor's ratio falls below 1 (+15 at 0.25)"),
    "pm_lev_dep": (15, "Regional Leverage lost for each unit a dependent bloc's ratio rises above 1 (-15 at 2)"),
    "pm_lev_max": (15, "the Fiscal Balance term is held to this either way"),
    "pm_favor_per": (100, "Favor for each unit of growth in a bloc's public stock and owned levels in a year (5% gives 5)"),
    "pm_favor_max": (15, "the most Favor a year's public building earns"),
    "pm_favor_min_g": (0.01, "growth under this (1%) earns nothing and writes no line"),
    "pm_cut_line": (0.05, "a year's loss of this share of a bloc's public stock and owned levels or more costs Grievance"),
    "pm_cut_griev_per": (5, "Grievance for each unit lost (0.25 for each 5%)"),
    "pm_cut_griev_max": (1, "the most Grievance a year's cuts cost"),
    "pm_neglect_nat": (0.1, "neglect counts only while the nation's recent building is this share of what stands or more"),
    "pm_neglect_share": (0.5, "a bloc whose recent building rate is under this share of the nation's is passed over"),
    "pm_neglect_griev": (0.5, "Grievance a year for a bloc passed over"),
    "pm_aim_fiscal": (100, "Fiscal Share's pressure for each unit a net contributor's ratio falls below 1"),
    "pm_aim_dev_full": (0.2, "recent building of this share of what stands answers Regional Development in full"),
    # --- the directives (te_rb_dir_*, issued from the bloc's page, Authority their price via te_rb_dir_auth): one a bloc ---
    "dir_pat_cost": (50, "Federal Patronage's Authority, flat at every rank (te_rb_dir_auth_total)"),
    "dir_dev_cost": (75, "Development Priority's Authority"),
    "dir_com_cost": (100, "Regional Commissioner's Authority"),
    "dir_gar_cost": (100, "Federal Garrison's Authority"),
    "dir_pat_rest": (10, "Federal Patronage raises the bloc's Favor resting level by this, and it drifts toward it"),
    "dir_pat_fade": (0.05, "Federal Patronage adds this to Grievance's yearly fade (10% a year in all)"),
    "dir_pat_lev": (5, "Regional Leverage Federal Patronage takes"),
    "dir_dev_build": (0.1, "Development Priority's construction in the bloc's states (+10%)"),
    "dir_dev_favor": (1.5, "Development Priority counts the bloc's public building this many times for Favor"),
    "dir_dev_aim": (0.5, "Development Priority leaves this share of Regional Development's pressure"),
    "dir_dev_rival": (0.25, "Grievance a year for each other bloc that pays in more than it gets, while one is favored"),
    "dir_com_lev": (15, "Regional Leverage a Regional Commissioner takes"),
    "dir_com_rba": (20, "the Regional Administration ceiling a Regional Commissioner takes"),
    "dir_com_tax": (0.05, "a Regional Commissioner's tax capacity in the bloc's states (+5%)"),
    "dir_com_griev": (0.25, "Grievance a year a Regional Commissioner costs where the bloc has home rule (not a unitary lobby)"),
    "dir_gar_rbg": (30, "the State Guard ceiling a Federal Garrison takes"),
    "dir_gar_calm": (0.25, "a Federal Garrison's cut to turmoil's effects in the bloc's states (-25%)"),
    "dir_gar_mr": (0.5, "what is left of a running Non-Compliance's tax loss under a Federal Garrison"),
    "dir_gar_griev": (0.5, "Grievance a year a Federal Garrison costs"),
    "dir_gar_lev": (30, "a Federal Garrison stands only while the bloc holds this much Regional Leverage or defies"),
    "dir_ai_pat_griev": (3, "an AI government places a bloc of this much Grievance under Federal Patronage"),
    "dir_ai_pat_keep": (1.5, "and withdraws it once Grievance is under this"),
    "dir_ai_com_lev": (50, "an AI government sends a Regional Commissioner to a bloc of this much Regional Leverage"),
    "dir_ai_com_keep": (35, "and recalls it once Regional Leverage is under this"),
    "dir_ai_spare": (25, "an AI government keeps this much Authority free beyond a directive's cost"),
    # --- the name (te_rb_name_all): what most holds a bloc together names it ---
    "nm_central": (2.5, "a bloc whose people's centre lies within this many degrees of its country's is named Central"),
    "nm_diag": (2.414, "a bloc is named for a diagonal (Northeastern) unless one axis is this many times the other"),
    "nm_lean": (2, "a diagonal bloc takes north or south before east or west, up to this many times as far east or west"),
    # --- the actor ---
    "income_share": (0.0002, "a bloc's income a year as a share of its member states' GDP (under the Funds cap)"),
}


def value(key):
    return WEIGHTS[key][0]


# The 1836 starts' historical seats (owner, 2026-12-10): on a country's first refresh, its blocs seed at these states
# first, in this order, each only where it may seed (incorporated, owned, te_rb_seed_min_ring from every seat before
# it) and only up to the country's cap; the rest of the cap seeds by score. After that the seats move by the usual
# rule (anchor_ratio, anchor_checks). gen_rb_weights.py writes te_rb_seed_historic from this table; the offline
# model reads it too.
HISTORIC_SEEDS = {
    "USA": ("STATE_NEW_YORK", "STATE_VIRGINIA", "STATE_OHIO"),  # the North, the South, the West
    "FRA": ("STATE_ILE_DE_FRANCE", "STATE_LANGUEDOC"),  # Paris, the Midi (Provence lost its slot to Brittany)
    "AUS": ("STATE_AUSTRIA", "STATE_LOMBARDY"),  # the hereditary lands, Lombardy-Venetia
    # Moscow, Little Russia, the Volga; the rest by score. Ingria alone is a one-state bloc, under the floor at once.
    "RUS": ("STATE_MOSCOW", "STATE_KIEV", "STATE_KAZAN"),
    "SPA": ("STATE_NEW_CASTILE", "STATE_CATALONIA"),  # Madrid, Barcelona
    "BRZ": ("STATE_RIO_DE_JANEIRO", "STATE_PERNAMBUCO"),  # the Court, the Northeast
    "MEX": ("STATE_MEXICO", "STATE_YUCATAN"),  # the capital, Yucatan
    "CHI": ("STATE_BEIJING", "STATE_NANJING", "STATE_GUANGDONG", "STATE_SICHUAN"),  # north, Jiangnan, south, west
    "TUR": ("STATE_EASTERN_THRACE", "STATE_BOSNIA", "STATE_ANKARA", "STATE_BAGHDAD"),  # Rumelia, Bosnia, Anatolia, Iraq
    "EGY": ("STATE_LOWER_EGYPT", "STATE_SYRIA"),  # the Delta, Syria
}


# What a country calls the units its blocs are made of (te_rb_nm_u; owner, 2026-12-11: "USA always uses States,
# France uses Departments"). A country not listed takes its state-power law's word: Federal System "State",
# Devolution "Region", Feudal Contracts "Domain", any other "Province". A tag here keeps its word whatever its law,
# except BRZ, an empire of provinces that became a republic of states: its word follows the law (FEDERAL_STATES).
# The codes are the unit's loc key, te_rb_nm_u_<code>.
UNIT_CODES = {"state": 1, "province": 2, "department": 3, "canton": 4, "prefecture": 5, "governorate": 6,
              "county": 7, "region": 8, "crown_land": 9, "vilayet": 10, "domain": 11}
UNIT_TERMS = {
    "USA": "state", "CSA": "state", "MEX": "state", "VNZ": "state", "AST": "state",
    "GER": "state", "NGF": "state", "SGF": "state",
    "FRA": "department", "CLM": "department", "GCO": "department", "PEU": "department", "BOL": "department",
    "URU": "department",
    "SWI": "canton",
    "JAP": "prefecture",
    "RUS": "governorate",
    "GBR": "county", "SWE": "county", "NOR": "county", "HUN": "county",
    "AUS": "crown_land",
    "TUR": "vilayet",
    "CAN": "province", "ARG": "province", "CHI": "province", "SPA": "province", "ITA": "province",
    "SAR": "province", "NET": "province", "BEL": "province", "PRU": "province", "CHL": "province",
    "PER": "province",
}
FEDERAL_STATES = ("BRZ",)
