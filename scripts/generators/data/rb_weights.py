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
    "core_max": (10, "the core fill's passes out from the anchor through members"),
    "geo_ease": (0.85, "the geographic terms are multiplied by this at each of the two communications techs"),
    # --- profile: the class shares, each read against its spread in the country ---
    "prof": (14, "lost for each unit of profile distance (the mean of the four shares' gaps over their spread)"),
    "prof_spread_floor": (0.03, "a share's spread is read as at least this, so a uniform share weighs little"),
    "prof_dist_max": (4, "the profile distance is held to this"),
    # --- culture (generic: the share of the anchor's own culture, never a named culture) ---
    "cult_major": (15, "the state's share of the anchor's culture is at least cult_major_share"),
    "cult_major_share": (0.4, "the plurality's stand-in"),
    "cult_minor": (8, "the share is at least cult_minor_share (a sizable minority)"),
    "cult_minor_share": (0.2, "a sizable minority"),
    # --- stickiness ---
    "stick": (10, "a member's bonus for staying in its bloc"),
    # --- forming ---
    "form_passes": (4, "assignment passes at a refresh that seeded a bloc, so the new blocs grow out to their edges"),
    "seed_ring_cap": (4, "a seed's ring distance from an existing anchor is counted to this"),
    "seed_min_ring": (2, "a later seed (or a challenger) must lie at least this many rings from every anchor"),
    # --- anchor, floor, displacement ---
    "anchor_ratio": (1.25, "a member at this times the anchor's weight challenges it"),
    "anchor_checks": (2, "refreshes running a challenger must lead to take the anchor"),
    # --- the politics view (slice a2: read-only) ---
    "cohesion_full": (60, "a bloc whose members' mean margin over their next-best bloc reaches this reads Cohesion 100"),
    "swing_margin": (10, "a member whose margin over its next-best bloc is under this is a swing state"),
    "trait_min": (0.5, "a profile share is a defining trait where the bloc's mean departs this many spreads from the nation's"),
    # --- slice b: Regional Diversity, the unitary drag and the federal relief ---
    "div_min_states": (4, "a country with this many incorporated states reads its Regional Diversity, blocs or not"),
    "div_prof_full": (0.4, "a state whose four shares differ from the nation's by this much in sum is a full profile outlier"),
    "div_prof_w": (0.6, "the profile's part of a state's divergence"),
    "div_cult_w": (0.4, "the part of a state's divergence where its primary cultures are under half its people"),
    "outlier_min": (0.25, "a state this divergent bears the outlier modifier"),
    "law_unitary": (1, "the drag's factor under Unitary State"),
    "law_federal": (0.5, "under Federal System"),
    "law_devolution": (0.35, "under Devolution"),
    "law_feudal": (1, "under Feudal Contracts: the full drag and no relief (owner, 2026-12-10)"),
    "relief_max": (0.8, "the most a federal or devolved country's cooperative blocs relieve of the drag"),
    "coop_post": (0.4, "a bloc's cooperation from a posture other than Restrained"),
    "coop_stand": (0.3, "from Standing of 50 or more"),
    "coop_griev": (0.3, "from Grievance under 2"),
    "coop_giveback": (0.5, "a bloc this cooperative gives bureaucracy back and relieves its states' taxes"),
    "giveback_share": (0.15, "the share of an institution level's bureaucracy a fully cooperative bloc gives back"),
    "floor": (0.06, "a bloc under this share of its country's weight (or holding one state) is under the floor"),
    "floor_checks": (2, "refreshes running under the floor before a bloc dissolves"),
    "seed_wait": (10, "refreshes before the anchor of a bloc that dissolved or was displaced may seed again"),
    "disp_ratio": (1.25, "a challenger seed at this times the weakest bloc's anchor weight displaces it"),
    "disp_checks": (2, "refreshes running the challenger must lead"),
    "disp_tenure": (4, "refreshes the weakest bloc must have stood before it can be displaced"),
    # --- the actor ---
    "income_share": (0.0002, "a bloc's income a year as a share of its member states' GDP (under the Funds cap)"),
}


def value(key):
    return WEIGHTS[key][0]
