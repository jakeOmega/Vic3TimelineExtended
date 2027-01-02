"""
Event image generation prompts for Vic3TimelineExtended.

Each image definition includes:
- prompt: AI image generation description
- style: Style modifier for the generator (appended to prompt)
- events: the event IDs that show this image
- reframed (optional): "mirror", "shift F" or "mirror, shift F" when the
  texture is the render edited by reframe_event_image.py to bring its subject
  out from under the event window's text panel (#1608). Rendering the entry
  again from its prompt undoes the edit: make it again, or rewrite the prompt
  to place the subject at the left, and check with `contact_sheet.py --window`

The event files are the source of truth, and `events` must agree with them:
for an image whose .dds exists, every listed event shows exactly that texture
(test_event_image_registry.py fails otherwise, because phase 3 of
generate_event_images.py would silently revert the event to the listed image).
When you re-point an event, move its ID to the new image's list, or drop it
if the new picture has no entry here. An image with no .dds yet is *pending*:
its events keep interim art until it is generated, and phase 3 then wires them.

A prompt records what was asked for, not what was drawn. Look at a picture
before reusing it (`contact_sheet.py NAME ...`; add `--window` to see it as
the event window shows it, with the text panel over the right half).

Usage:
    python event_image_prompts.py              # Print summary stats
    python event_image_prompts.py --json       # Output full JSON
    python event_image_prompts.py --validate   # Registry vs event files; exit 1 on errors

PROMPT WRITING GUIDELINES (FLUX.1-schnell, 4 steps):
=====================================================
These rules are derived from analysis of generated images.

DO:
  - Describe a single coherent physical scene (one room, one landscape, one street)
  - Use period-specific physical props (ledgers, inkwells, gas lamps, microscopes)
  - Specify clear lighting (chiaroscuro, warm lamplight, overcast sky, golden hour)
  - Use simple compositions: 1-3 focal subjects, or a crowd at distance
  - Put the subject at the left of the frame and say what fills the right
    ("at the left, a lander descends on its engine flame; the right of the
    frame is open dust and sky"). The event window lays its text panel over
    the right half of the picture, so a centered subject is half hidden and
    one on the right is not seen at all (docs/guides/event_creation_guide.md;
    owner, 2026-11-11). Open the prompt with "At the left of the frame, ..."
    and close it with "The right of the frame is ...": FLUX followed that in
    12 of 12 test renders, against about 2 of 12 for the unplaced prompts
    (#1608, 2026-11-13), and in #1658's batch (2026-11-13) the named subject
    stood in the left half in nearly all of 64 renders. It obeys for the
    subject only, though: a second thing the event turns on ("looking across
    at a factory on the neighbouring land") landed on the right, under the
    panel, in four of four. Put both in the left half, or the second just
    behind the first. The subject lands near 40% of the width, close to
    the panel, and a "politician at a lectern" placed this way came out large
    and face-on, which the rule below on political figures asks to avoid. So
    review every render with `contact_sheet.py --window`, and if the subject
    sits in the middle or on the right, move it with `reframe_event_image.py`
    (`--mirror` for a subject on the right, `--shift 0.2` for a centered one)
    or render again.
    A picture that will be mirrored must hold nothing that reads wrong
    reversed, which the rules below about lettering and flags already ask
  - Describe posture and body language instead of facial expressions
  - Use "oil painting" styles — they produce the most consistent results
  - Anchor scenes with concrete architectural details (marble columns, brick walls)
  - Describe colors and materials explicitly (rust-red, chrome, mahogany)

DO NOT:
  - Mention signs, banners, text, writing, slogans, screens with text, chalkboard
    writing, statistics, charts, projections, or any readable content — FLUX
    generates nonsense text that ruins the image
  - Mention flags at all, or leave a civic scene unpinned. Generic prompts came
    back with real ones: "a flag-raising at a newly independent nation's palace"
    drew India's flag, "a public celebration after a movement's victory" the US
    Capitol and flag, a press conference Austria's and the EU's. Describe the
    architecture yourself (columned stone building, no dome) and leave flags out
  - Show political figures' faces up close. "Two candidates at podiums on a
    debate stage" drew two likenesses of a real politician. Keep them small,
    distant, or seen from behind. A screen counts: "officials examining a
    viral deepfake video" put a real president, before his flag, on the
    screen. Turn the screen away so only its back and its light are seen
  - Use abstract/symbolic compositions ("split screen", "portraits facing each
    other", "clock ticking to midnight") — FLUX renders these as surreal collages
  - Describe animals in close-up with humans in protective gear — they merge into
    hybrid creatures. Prefer aerial/distant views for animal scenes
  - Use "every", "on every", "bristling with" for objects — FLUX interprets
    quantities hyper-literally (100+ cameras, etc.). Use "a few", "several", or
    describe ONE prominent example
  - Describe complex spatial relationships (people on both sides of a fence, one
    person passing another) — perspective and depth ordering often fails
  - Describe walking figures alone (anatomical errors like reversed heads, extra
    limbs). Prefer seated, standing, or crowd poses
  - Request holographic displays, data overlays, or floating UI — they render as
    random blobs or infinity symbols
  - Name a building by its use ("a clinic", "a conference centre") — FLUX writes
    the name on it. Describe its materials instead. Riot police come back with
    POLICE on their vests, and a protest crowd seen up close carries lettered
    placards; a crowd seen from a high rooftop keeps them to specks
  - Leave an official chamber's back wall bare — it grows a seal, a portrait or
    a flag. Fill it (curtained windows). And keep a figure off the furniture:
    a signer bending over a table merged into it in three of four renders;
    a standing figure at the table's corner held up (batch 10, 2026-11-06).
    The same goes for any object at a figure's waist: "a meteorologist
    beside a white instrument box on legs" grew out of the box like a man
    in a crate (#1658). Leave such props off, or set them well apart
  - Count on two figures acting together: "two diplomats shake hands"
    drew one man reaching out to nobody in seven of eight renders over two
    wordings, and in the eighth the two stood apart across the table
    (#1658). Give the scene one standing actor and a seated group
  - Ask for "an orbital mirror array" (flying saucers) or tether "climbers"
    (people climbing the cable); say "a field of ground antennas" and "cargo
    capsules". "Colonies linked by ship traffic" drew no colony: put the
    camera on the surface, among the domes
  - Zoom every pick at full size: FLUX signs paintings in a corner
"""

IMAGES = {
    # =========================================================================
    # AUGMENTATION EVENTS
    # =========================================================================
    "augmentation_divide": {
        "prompt": "A split cityscape showing augmented and unaugmented districts.",
        "style": "digital painting, atmospheric, cyberpunk mood",
        "events": ["augmentation_events.1", "augmentation_events.5"],
    },
    "underground_augmentation_clinic": {
        "prompt": "An underground surgical clinic with cybernetic implants.",
        "style": "digital painting, atmospheric, cyberpunk mood",
        "events": ["augmentation_events.2", "extra_law_events.76", "morphological_freedom_events.100"],
    },
    "anti_augmentation_protest": {
        "prompt": "Night, heavy rain: a crowd of protesters in dark hooded raincoats, seen from behind, stands with raised open hands in a wet street before a modern white building with tall brightly lit glass doors, facing a distant line of riot police in plain black armor and helmets. Street lamps reflect in long streaks on the wet asphalt.",
        "style": "oil painting, social realism, dramatic evening light",
        "events": ["augmentation_events.3"],
    },
    "augmented_criminal": {
        "prompt": "A shadowy augmented figure on a rooftop at night.",
        "style": "digital painting, atmospheric, cyberpunk mood",
        "events": ["augmentation_events.4"],
    },
    "unaugmented_underclass": {
        "prompt": "Workers queuing outside a factory.",
        "style": "oil painting, social realism, muted tones",
        "events": ["augmentation_events.100"],
    },
    "augmented_harmony": {
        "prompt": "A community workspace with subtle technological enhancements.",
        "style": "oil painting, impressionist, warm optimistic light",
        "events": ["augmentation_events.200", "morphological_freedom_events.200"],
    },

    # =========================================================================
    # BANKING CYCLE EVENTS — MARKET ECONOMY
    # =========================================================================
    "stock_exchange_frenzy": {
        "prompt": "A bustling 19th-century stock exchange trading floor.",
        "style": "oil painting, chiaroscuro, 19th-century realism",
        "events": [
            "banking_cycle_events.1", "banking_cycle_events.5",
            "banking_cycle_events.9", "banking_cycle_events.14",
            "banking_cycle_events.17", "banking_cycle_events.22",
            "banking_cycle_events.33", "banking_cycle_events.35",
            "banking_cycle_events.43", "banking_cycle_events.46",
            "decolonization_events.50", "minor_events_timelineextended.7",
        ],
    },
    # Rendered again 2026-11-21 (s0): the first render had prominent garbled lettering (lettered plaques beside the
    # doors). Retouched: the lettering on the brass plaque beside the doors painted out.
    "bank_run_crowd": {
        "prompt": "At the left of the frame, a single guard in a dark greatcoat stands with clasped hands before a closed pair of heavy bronze doors at the top of granite steps. A crowd of men and women in overcoats and hats packs the steps below him, several holding up small passbooks. The right of the frame is a wet city street in grey morning light, with more people gathered at the foot of the steps.",
        "style": "oil painting, chiaroscuro, early twentieth-century realism",
        "events": [
            "banking_cycle_events.31",
            "banking_cycle_events.4",
            "banking_cycle_events.47",
            "extra_law_events.38",
        ],
    },
    "banking_boardroom": {
        "prompt": "A mahogany boardroom with bank executives.",
        "style": "oil painting, chiaroscuro, 19th-century realism",
        "events": [
            "banking_cycle_events.7", "banking_cycle_events.21",
            "banking_cycle_events.23", "banking_cycle_events.26",
            "banking_cycle_events.36", "banking_cycle_events.40",
            "banking_cycle_events.48", "banking_cycle_events.68", "te_lolr.1",
            "te_lolr.2", "te_union.1", "un_events.35",
            "te_union.2", "te_union.3", "te_union.4", "te_pa.2",
            "te_jud_docket_events.4",
        ],
    },
    # Rendered again 2026-11-21 (s0): the first render had prominent garbled lettering (a lettered chart board, an
    # eagle crest and US flags).
    "central_bank_policy": {
        "prompt": "At the left of the frame, a grey-haired official in a dark suit stands at the end of a long mahogany table in a high neoclassical chamber, one hand resting on a closed folder, speaking to a row of seated officials in dark suits. The right of the frame is tall curtained windows between marble pilasters under a coffered ceiling.",
        "style": "oil painting, academic art, institutional grandeur",
        "events": [
            "banking_cycle_events.10",
            "banking_cycle_events.15",
            "banking_cycle_events.16",
            "banking_cycle_events.19",
            "banking_cycle_events.25",
            "banking_cycle_events.30",
            "banking_cycle_events.34",
            "banking_cycle_events.39",
            "banking_cycle_events.45",
            "banking_cycle_events.58",
            "banking_cycle_events.69",
            "banking_cycle_events.8",
            "banking_debt_events.2",
            "banking_debt_events.4",
            "te_mandate.1",
            "te_peg.1",
            "te_peg.2",
            "te_peg.3",
        ],
    },
    "financial_distress_street": {
        "prompt": "A distressed businessman on a rain-soaked street.",
        "style": "oil painting, chiaroscuro, 19th-century realism",
        "events": [
            "banking_cycle_events.3", "banking_cycle_events.6",
            "banking_cycle_events.11", "banking_cycle_events.28",
            "banking_cycle_events.37", "banking_cycle_events.41",
            "minor_events_timelineextended.8",
        ],
        "reframed": "shift 0.2",
    },
    "trade_commerce_port": {
        "prompt": "A busy commercial harbor at dawn.",
        "style": "oil painting, chiaroscuro, 19th-century realism",
        "events": [
            "banking_cycle_events.2", "banking_cycle_events.27",
            "banking_cycle_events.29", "banking_cycle_events.38",
            "banking_cycle_events.42",
        ],
    },
    "financial_fraud_exposed": {
        "prompt": "A man caught with falsified ledgers by lamplight.",
        "style": "oil painting, chiaroscuro, 19th-century realism",
        "events": [
            "banking_cycle_events.13", "banking_cycle_events.18",
            "banking_cycle_events.20", "banking_cycle_events.24",
            "banking_cycle_events.32", "banking_cycle_events.44",
            "banking_cycle_events.59",
        ],
        "reframed": "shift 0.2",
    },

    # =========================================================================
    # BANKING CYCLE EVENTS — PLANNED ECONOMY
    # =========================================================================
    "gosplan_factory_hall": {
        "prompt": "A vast Soviet-style factory interior.",
        "style": "oil painting, socialist realism, harsh light",
        "events": [
            "banking_cycle_events.50", "banking_cycle_events.52",
            "banking_cycle_events.57", "banking_cycle_events.101",
            "banking_cycle_events.106",
        ],
    },
    "planning_bureau": {
        "prompt": "A cramped Soviet-era planning office.",
        "style": "oil painting, socialist realism, harsh light",
        "events": [
            "banking_cycle_events.51", "banking_cycle_events.54",
            "banking_cycle_events.56", "banking_cycle_events.104",
            "banking_cycle_events.116",
        ],
    },
    "black_market_underground": {
        "prompt": "A clandestine night market in a back alley.",
        "style": "oil painting, socialist realism, harsh light",
        "events": ["banking_cycle_events.53", "banking_cycle_events.120", "te_demog_wave.7"],
    },
    "state_bank_reserves": {
        "prompt": "At the left of the frame, a bank clerk in a dark waistcoat stands with a closed ledger under his arm just inside the round open door of a great steel vault, the massive door swung back against the left edge, with waist-high stacks of gold bars on the vault floor a step apart from him. The right of the frame is the dim depth of the vault, rows of empty steel shelves fading into shadow.",
        "style": "oil painting, socialist realism, harsh light",
        "events": [
            "banking_cycle_events.55", "banking_cycle_events.110",
            "banking_cycle_events.115", "banking_cycle_events.117",
            "te_inflation.2",
        ],
    },

    # =========================================================================
    # BANKING CYCLE EVENTS — COOPERATIVE ECONOMY
    # =========================================================================
    "cooperative_assembly_hall": {
        "prompt": "Workers voting in a large meeting hall.",
        "style": "oil painting, warm light, community realism",
        "events": [
            "banking_cycle_events.60", "banking_cycle_events.62",
            "banking_cycle_events.66", "banking_cycle_events.67",
            "banking_cycle_events.166",
            "amendment_petition_events.5", "te_legislature_events.2",
        ],
    },
    "cooperative_strain": {
        "prompt": "Exhausted worker-owners in a cooperative workshop.",
        "style": "oil painting, warm light, community realism",
        "events": [
            "banking_cycle_events.61", "banking_cycle_events.63",
            "banking_cycle_events.65", "banking_cycle_events.154",
            "banking_cycle_events.156", "banking_cycle_events.160",
            "banking_cycle_events.165",
        ],
    },
    # Rendered again 2026-11-21 (s2): the first render had prominent garbled lettering (lettered stall signs).
    # Retouched: a faint painted mark on the floor painted out.
    "cooperative_market_success": {
        "prompt": "At the left of the frame, a woman in a canvas apron stands at a long trestle table in a whitewashed warehouse, packing jars of preserves into straw-filled wooden crates, other workers packing crates further along the same table. The right of the frame is the warehouse's open double doors and a sunlit yard beyond.",
        "style": "oil painting, warm light, community realism",
        "events": [
            "banking_cycle_events.151",
            "banking_cycle_events.167",
            "banking_cycle_events.170",
            "banking_cycle_events.64",
        ],
    },

    # =========================================================================
    # COVERT WARFARE EVENTS
    # =========================================================================
    "espionage_dead_drop": {
        "prompt": "A clandestine briefcase exchange at a train station.",
        "style": "oil painting, chiaroscuro, noir atmosphere",
        "events": ["covert_warfare.1", "covert_warfare.2", "international_relations_events.203"],
    },

    # =========================================================================
    # CULTURAL HEGEMONY EVENTS
    # =========================================================================
    "cultural_exhibition_grand": {
        "prompt": "A grand international cultural exhibition in a gallery.",
        "style": "oil painting, impressionist, warm light",
        "events": ["cultural_hegemony.1", "cultural_hegemony.8", "cultural_hegemony.9"],
    },
    "brain_drain_airport": {
        "prompt": "Professionals at an airport departure gate.",
        "style": "oil painting, social realism, golden hour light",
        "events": ["cultural_hegemony.2"],
    },
    "media_broadcast_global": {
        "prompt": "A television broadcasting control room with monitors.",
        "style": "oil painting, impressionist, warm light",
        "events": [
            "cultural_hegemony.3", "cultural_hegemony.10",
            "international_relations_events.202", "repeatable_events.60",
        ],
    },
    "cultural_classroom_influence": {
        "prompt": "A classroom studying a foreign nation's culture.",
        "style": "oil painting, impressionist, warm light",
        "events": ["cultural_hegemony.4", "cultural_hegemony.6"],
    },
    "cultural_backlash_protest": {
        "prompt": "A crowd burning imported goods at night.",
        "style": "oil painting, social realism, dramatic firelight",
        "events": ["cultural_hegemony.5", "cultural_hegemony.12", "cultural_hegemony.14"],
    },
    "tech_innovation_showcase": {
        "prompt": "A technology lab with engineers and prototypes.",
        "style": "oil painting, contemporary realism, bright clinical light",
        "events": ["cultural_hegemony.7", "cultural_hegemony.16"],
    },
    "fashion_diaspora_influence": {
        "prompt": "An expatriate community market influencing a city.",
        "style": "oil painting, impressionist, warm light",
        "events": ["cultural_hegemony.11", "cultural_hegemony.13"],
    },
    "cultural_debate_panel": {
        "prompt": "A heated panel discussion in a conference hall.",
        "style": "oil painting, impressionist, warm light",
        "events": ["cultural_hegemony.15", "amendment_petition_events.3"],
    },

    # =========================================================================
    # DECOLONIZATION EVENTS
    # =========================================================================
    "independence_celebration": {
        # Redrawn 2026-11-06 (#898): "a flag-raising at a newly independent
        # nation's palace" drew India's flag. The square is pinned and no flag named.
        "prompt": (
            "Evening in a wide square before a long colonnaded sandstone government house "
            "with a flat roof and no dome. A vast crowd in light cotton clothes fills the "
            "square, arms raised and children on shoulders, as fireworks burst in the dusky "
            "sky above the roofline. On the broad front steps a row of small distant figures "
            "in dark suits and white uniforms stands looking out over the crowd."
        ),
        "style": "oil painting, social realism, warm golden light",
        "events": ["decolonization_events.1", "decolonization_events.5", "decolonization_events.200"],
    },
    "colonial_resistance_fighters": {
        "prompt": "Independence fighters in a jungle camp.",
        "style": "oil painting, social realism, warm golden light",
        "events": ["decolonization_events.2", "decolonization_events.7"],
    },
    "colonial_departure": {
        "prompt": "A colonial governor packing steamer trunks on a veranda.",
        "style": "oil painting, social realism, warm golden light",
        "events": ["decolonization_events.3", "decolonization_events.19", "te_occ.4"],
    },
    # Rendered again 2026-11-21 (s1): the first render had prominent garbled lettering (a map covered in invented
    # place names). Retouched: a painted signature in the bottom left corner painted out.
    "partition_border_drawing": {
        "prompt": "At the left of the frame, a white-painted stone boundary marker stands on a dry hillside, and a surveyor in a sun hat stands a few paces behind it, looking down the slope along a line of identical markers that runs away into the valley. The right of the frame is a wide valley of terraced fields and distant hills under a hazy sky.",
        "style": "oil painting, social realism, warm golden light",
        "events": ["decolonization_events.16", "decolonization_events.4", "decolonization_events.63", "te_cfl.1"],
    },
    "post_colonial_strongman": {
        "prompt": "A military leader addressing a crowd from a balcony.",
        "style": "oil painting, social realism, warm golden light",
        "events": ["decolonization_events.6", "decolonization_events.14"],
    },
    "post_colonial_nation_building": {
        "prompt": "Delegates in the first session of a new parliament.",
        "style": "oil painting, social realism, warm golden light",
        "events": [
            "decolonization_events.8", "decolonization_events.9",
            "decolonization_events.11", "decolonization_events.13",
            "decolonization_events.300", "decolonization_events.301",
        ],
    },
    "neocolonial_dependency": {
        "prompt": "A leader signing a trade agreement in a European office.",
        "style": "oil painting, social realism, warm golden light",
        "events": [
            "decolonization_events.10", "decolonization_events.15",
            "decolonization_events.18",
        ],
    },
    "cold_war_proxy_competition": {
        "prompt": "At the left of the frame, a foreign envoy in a pale linen suit stands beside stacked wooden crates of rifles just unloaded from a big grey transport plane on a sun-baked airfield, a few local officers in plain khaki uniforms with no badges standing near the crates, looking at them. The right of the frame is the open airfield shimmering in the heat, with a second, smaller plane far off unloading crates of its own.",
        "style": "oil painting, social realism, warm golden light",
        "events": ["decolonization_events.12", "international_relations_events.101"],
    },
    "post_colonial_tensions": {
        "prompt": "A post-colonial city scene with ethnic tension.",
        "style": "oil painting, social realism, warm golden light",
        "events": [
            "decolonization_events.17", "decolonization_events.20",
            "decolonization_events.21", "decolonization_events.203",
        ],
        "reframed": "mirror",
    },
    "failed_state_aftermath": {
        "prompt": "A struggling post-colonial nation's empty market stalls.",
        "style": "oil painting, social realism, warm golden light",
        "events": ["decolonization_events.201", "minor_events_timelineextended.10"],
    },

    # =========================================================================
    # ENVIRONMENTAL EVENTS
    # =========================================================================
    "industrial_smog_victorian": {
        "prompt": "A 19th-century industrial city choked with smog.",
        "style": "oil painting, landscape, dramatic sky",
        "events": ["te_jud_docket_events.13"],
    },
    "climate_flooding_city": {
        "prompt": "A coastal city partially submerged in floodwater.",
        "style": "oil painting, landscape, dramatic sky",
        "events": ["environmentalism_events.15", "te_jud_docket_events.9"],
    },
    "drought_devastation": {
        "prompt": "A cracked, parched landscape under a blazing sun.",
        "style": "oil painting, landscape, dramatic sky",
        "events": ["environmentalism_events.5", "environmentalism_events.14", "environmentalism_events.22"],
    },
    "climate_refugee_exodus": {
        "prompt": "Climate refugees walking along a dusty road.",
        "style": "oil painting, landscape, dramatic sky",
        "events": ["environmentalism_events.6", "environmentalism_events.16"],
        "reframed": "mirror",
    },
    "ecological_collapse_panorama": {
        "prompt": "A panoramic view of ecological collapse.",
        "style": "oil painting, landscape, dramatic sky",
        "events": ["environmentalism_events.19", "environmentalism_events.20"],
    },
    "green_sustainable_city": {
        "prompt": "A sustainable city with vertical gardens and solar panels.",
        "style": "oil painting, impressionist, bright natural light",
        "events": ["environmentalism_events.21"],
    },
    "environmental_catastrophe_final": {
        "prompt": "A panorama of environmental ruin and flooded ruins.",
        "style": "oil painting, landscape, dramatic sky",
        "events": [],
    },

    # =========================================================================
    # ENVIRONMENTALISM EVENTS
    # =========================================================================
    "factory_pollution_protest": {
        "prompt": "Environmental activists protesting a coal power plant.",
        "style": "oil painting, social realism, industrial backdrop",
        "events": ["environmentalism_events.1", "environmentalism_events.2"],
    },
    "oil_spill_disaster": {
        "prompt": "An oil spill coating a coastline seen from above.",
        "style": "oil painting, landscape, dramatic sky",
        "events": ["environmentalism_events.3", "te_seabed.8", "te_jud_docket_events.15"],
    },
    "deforestation_contrast": {
        "prompt": "An aerial view of rainforest next to cleared land.",
        "style": "oil painting, landscape, dramatic sky",
        "events": ["environmentalism_events.4"],
    },
    "anti_nuclear_energy_march": {
        "prompt": "A massive anti-nuclear protest march.",
        "style": "oil painting, social realism, dramatic light",
        "events": ["nuclear_taboo.3"],
    },
    "renewable_energy_installation": {
        "prompt": "Workers installing a solar panel farm.",
        "style": "oil painting, impressionist, bright natural light",
        "events": [],
    },
    "nature_conservation_effort": {
        "prompt": "Volunteers planting trees in a wilderness.",
        "style": "oil painting, landscape, dramatic sky",
        "events": ["environmentalism_events.8", "monument_events.7"],
    },
    "environmental_policy_hearing": {
        "prompt": "A legislative hearing on environmental policy.",
        "style": "oil painting, academic art, warm interior light",
        "events": ["environmentalism_events.9", "environmentalism_events.10"],
    },
    "climate_research_station": {
        "prompt": "Scientists examining ice cores in a polar research station.",
        "style": "oil painting, cool clinical light, scientific",
        "events": ["environmentalism_events.11", "environmentalism_events.12"],
    },
    "water_scarcity_queue": {
        "prompt": "People queueing for municipal water distribution.",
        "style": "oil painting, landscape, dramatic sky",
        "events": ["environmentalism_events.13"],
    },
    "wildfire_inferno": {
        "prompt": "A massive wildfire consuming a hillside.",
        "style": "oil painting, landscape, dramatic sky",
        "events": ["environmentalism_events.17"],
    },
    "green_industry_factory": {
        "prompt": "A modern green factory interior with plants.",
        "style": "oil painting, impressionist, bright natural light",
        "events": ["environmentalism_events.18", "te_jud_docket_events.14"],
    },

    # =========================================================================
    # EXTRA LAW EVENTS
    # =========================================================================
    "parliamentary_debate_heated": {
        "prompt": "A grand parliament chamber in heated session.",
        "style": "oil painting, academic art, warm interior light",
        "events": [
            "cultural_hegemony.19", "te_legislature_events.4",
            "extra_law_events.1", "extra_law_events.2",
            "extra_law_events.3", "extra_law_events.4", "extra_law_events.5",
            "extra_law_events.9", "extra_law_events.10", "extra_law_events.14",
            "extra_law_events.15", "extra_law_events.20", "extra_law_events.21",
            "extra_law_events.25", "extra_law_events.26", "extra_law_events.27",
            "extra_law_events.28", "extra_law_events.30", "extra_law_events.31",
            "extra_law_events.32", "extra_law_events.35", "extra_law_events.36",
            "extra_law_events.37", "extra_law_events.39", "extra_law_events.40",
            "extra_law_events.44", "extra_law_events.45", "extra_law_events.46",
            "extra_law_events.47", "extra_law_events.48", "extra_law_events.50",
            "extra_law_events.51", "extra_law_events.53", "extra_law_events.54",
            "extra_law_events.55", "extra_law_events.57", "extra_law_events.60",
            "extra_law_events.61", "extra_law_events.62", "extra_law_events.63",
            "extra_law_events.64", "extra_law_events.67", "extra_law_events.68",
            "extra_law_events.69",
            "extra_law_events.70", "extra_law_events.71", "extra_law_events.72",
            "extra_law_events.74", "extra_law_events.75", "extra_law_events.77",
            "extra_law_events.78", "extra_law_events.79", "extra_law_events.81",
            "extra_law_events.84", "extra_law_events.86",
        ],
    },
    "surveillance_cameras_cityscape": {
        "prompt": "An urban street corner dominated by a surveillance camera.",
        "style": "oil painting, contemporary realism, desaturated",
        "events": [
            "extra_law_events.6", "extra_law_events.41",
            "extra_law_events.42", "extra_law_events.65", "extra_law_events.66",
            "society_technology_events.12",
            "te_jud_docket_events.10",
        ],
    },
    "genetics_laboratory": {
        "prompt": "A state-of-the-art genetics laboratory interior.",
        "style": "oil painting, cool clinical light, scientific",
        "events": ["extra_law_events.8"],
    },
    "automation_robots_factory": {
        "prompt": "A factory floor with synchronized robotic arms.",
        "style": "oil painting, contemporary realism, cool blue light",
        "events": ["extra_law_events.11", "extra_law_events.12", "te_jud_docket_events.17"],
    },
    "language_reform_classroom": {
        "prompt": "A schoolroom in transition with a teacher and students.",
        "style": "oil painting, academic art, warm interior light",
        "events": [
            "decolonization_events.205", "extra_law_events.13", "extra_law_events.49",
            "extra_law_events.73", "extra_law_events.88",
            "amendment_petition_events.1", "te_culture_merge.1", "te_culture_merge.3",
        ],
    },
    "digital_privacy_screen": {
        "prompt": "A person at a desk surrounded by screens showing encrypted data.",
        "style": "oil painting, contemporary realism, cool screen light",
        "events": ["extra_law_events.16"],
        "reframed": "shift 0.2",
    },
    "immigration_checkpoint": {
        "prompt": "Families waiting at an immigration checkpoint.",
        "style": "oil painting, social realism, institutional light",
        "events": ["extra_law_events.18", "extra_law_events.19"],
    },
    "labor_strike_picket": {
        "prompt": "Workers striking outside a factory gate.",
        "style": "oil painting, social realism, dramatic light",
        "events": [
            "extra_law_events.22", "extra_law_events.23", "extra_law_events.29",
            "extra_law_events.82",
            "amendment_petition_events.15",
        ],
    },
    "media_press_freedom": {
        "prompt": "A printing press being shut down by authorities.",
        "style": "oil painting, dramatic light, press scene",
        "events": ["extra_law_events.24", "extra_law_events.56", "extra_law_events.80"],
    },
    "drug_policy_hearing": {
        "prompt": "At the left of the frame, a witness in a grey suit, seen from behind, stands at a small wooden table in a public hearing room, one hand open as he speaks, facing a raised wooden bench where legislators sit in a row in the distance. The right of the frame is the public gallery, rows of seated citizens seen from behind, and tall curtained windows.",
        "style": "oil painting, academic art, warm interior light",
        "events": ["extra_law_events.33", "extra_law_events.34", "extra_law_events.90"],
    },

    # =========================================================================
    # FEMINIST EVENTS
    # =========================================================================
    "feminist_equal_pay_march": {
        "prompt": "A large group of women marching in solidarity.",
        "style": "oil painting, social realism, warm light",
        "events": [],
    },
    "reproductive_rights_debate": {
        "prompt": "A public forum on reproductive rights with testimonies.",
        "style": "oil painting, social realism, warm light",
        "events": [],
    },
    "women_in_military": {
        "prompt": "Women soldiers standing at attention with male colleagues.",
        "style": "oil painting, social realism, warm light",
        "events": [],
    },
    "anti_feminist_backlash": {
        "prompt": "A counter-protest confronting feminist marchers.",
        "style": "oil painting, social realism, warm light",
        "events": [],
    },
    "feminist_struggle_continues": {
        "prompt": "A tired yet determined woman working late at a desk.",
        "style": "oil painting, social realism, warm light",
        "events": [],
    },
    "gender_equality_achieved": {
        "prompt": "A boardroom meeting with equal gender representation.",
        "style": "oil painting, social realism, warm light",
        "events": [],
    },

    # =========================================================================
    # TE CONSTRUCTION MARKET UPDATE EVENTS (no localization — military/formation updates)
    # =========================================================================
    "military_formation_update": {
        "prompt": "A military command room with officers around a tactical map.",
        "style": "oil painting, dramatic shadows, military interior",
        "events": ["international_relations_events.201"],
    },

    # =========================================================================
    # HEIR EDUCATION EVENTS
    # =========================================================================
    "royal_education_tutoring": {
        "prompt": "A young royal heir being tutored in a palace library.",
        "style": "oil painting, academic art, warm golden light",
        "events": [
            "heir_education_events.1", "heir_education_events.2",
            "heir_education_events.3",
        ],
    },
    "heir_education_outcome": {
        "prompt": "A young ruler taking the throne for the first time.",
        "style": "oil painting, academic art, warm golden light",
        "events": ["heir_education_events.200"],
        "reframed": "shift 0.2",
    },

    # =========================================================================
    # INTERNATIONAL RELATIONS EVENTS
    # =========================================================================
    "arms_race_factories": {
        "prompt": "A massive military-industrial factory producing tanks.",
        "style": "oil painting, dramatic shadows, industrial military",
        "events": ["international_relations_events.1", "international_relations_events.105"],
    },
    "proxy_war_map": {
        "prompt": "A Cold War situation room with advisors around a map.",
        "style": "oil painting, chiaroscuro, Cold War atmosphere",
        "events": ["international_relations_events.2", "social_tensions_events.17"],
    },
    "diplomatic_espionage_scandal": {
        "prompt": "Journalists crowding an embassy during a diplomatic scandal.",
        "style": "oil painting, dramatic light, political tension",
        "events": [
            "international_relations_events.6", "international_relations_events.103",
            "international_relations_events.106",
        ],
    },
    "nuclear_standoff_tension": {
        "prompt": "A Cold War war room with a glowing strategic map.",
        "style": "oil painting, chiaroscuro, Cold War atmosphere",
        "events": [
            "international_relations_events.8", "nuclear_crisis.2", "nuclear_crisis.4",
            "nuclear_crisis.5", "nuclear_crisis.7", "nuclear_custody.1",
            "nuclear_incident.11", "nuclear_incident.50", "nuclear_crisis.21",
            "nuclear_taboo.5",
        ],
    },
    "detente_summit_meeting": {
        "prompt": "At the left of the frame, a grey-haired envoy in a dark suit stands at the corner of a long polished conference table in an elegant palace hall, holding a closed leather folder, while delegates in dark suits sit along both sides of the table facing each other. The right of the frame is the hall's tall curtained windows, gilded mirrors and crystal chandeliers in soft light.",
        "style": "oil painting, dramatic light, political tension",
        "events": ["international_relations_events.3", "nuclear_crisis.3"],
    },
    "space_rivalry_celebration": {
        "prompt": "A 1960s living room where a family watches a rival nation's rocket launch on a black-and-white television set. The father stands with arms crossed, jaw set. The mother watches with concern. Children sit on the floor, mesmerized. Through the window, a suburban neighborhood at dusk. The sting of being second.",
        "style": "oil painting, social realism, mid-century light",
        "events": ["international_relations_events.7"],
        # The mirror brought FLUX's signature from the bottom right (under the
        # panel) to the bottom left; it was painted out with the fabric beside it.
        "reframed": "mirror",
    },
    "trade_war_sanctions": {
        "prompt": "A port with cargo ships being turned away: customs officials stamp DENIED on shipping manifests, crates sit impounded on the docks. Flag-draped containers from the sanctioned nation stack up. The economic warfare of trade embargoes.",
        "style": "oil painting, contemporary realism, industrial port",
        "events": ["amendment_petition_events.34"],
    },
    "cyber_warfare_operations": {
        "prompt": "A military cyber operations center: rows of monitors displaying code, network maps, and intrusion alerts. Uniformed personnel in a dark room lit only by screens. Digital warfare being waged in silence.",
        "style": "oil painting, contemporary realism, cool screen light",
        "events": [],
    },

    # =========================================================================
    # LGBTQ EVENTS
    # =========================================================================
    # Rendered again 2026-11-21 (s0): the first render had prominent garbled lettering (a large lettered shop sign and
    # placards).
    "pride_march_colorful": {
        "prompt": "At the left of the frame, seen from a high rooftop, a joyful march fills a broad city avenue between tall stone buildings, the marchers carrying rainbow-striped pennants and streamers, confetti in the air. The right of the frame is the avenue's far side, more rooftops and a bright summer sky.",
        "style": "oil painting, impressionist, vibrant summer light",
        "events": ["society_technology_events.7", "society_technology_events.8"],
    },
    "lgbtq_religious_backlash": {
        "prompt": "Religious leaders delivering a sermon opposing social change.",
        "style": "oil painting, academic art, dramatic pulpit light",
        "events": ["amendment_petition_events.13", "morphological_freedom_events.5"],
    },
    "hate_crime_vigil": {
        "prompt": "A candlelight vigil mourning victims of a hate crime.",
        "style": "oil painting, social realism, warm light",
        "events": [],
    },
    "lgbtq_military_service": {
        "prompt": "A soldier standing at attention in uniform.",
        "style": "oil painting, social realism, warm light",
        "events": [],
    },
    "lgbtq_marriage_debate": {
        "prompt": "A packed legislative chamber during a tense vote.",
        "style": "oil painting, social realism, warm light",
        "events": [],
    },
    "lgbtq_persecution_dark": {
        "prompt": "A person hiding behind a locked door, fearful.",
        "style": "oil painting, social realism, warm light",
        "events": [],
    },
    "lgbtq_full_equality": {
        "prompt": "A same-sex couple signing a marriage certificate.",
        "style": "oil painting, social realism, warm light",
        "events": [],
    },

    # =========================================================================
    # MENTAL HEALTH EVENTS
    # =========================================================================
    "workplace_burnout": {
        "prompt": "An office worker slumped at a desk late at night.",
        "style": "oil painting, intimate realism, empathetic light",
        "events": ["mental_health_events.1"],
        "reframed": "mirror",
    },
    "youth_mental_health_crisis": {
        "prompt": "A teenager sitting alone on a school corridor bench.",
        "style": "oil painting, intimate realism, empathetic light",
        "events": ["mental_health_events.2", "morphological_freedom_events.4"],
        "reframed": "shift 0.2",
    },
    "addiction_struggle": {
        "prompt": "A support group meeting in a community center.",
        "style": "oil painting, intimate realism, empathetic light",
        "events": ["mental_health_events.3"],
    },
    "ptsd_soldier_returning": {
        "prompt": "A returned soldier sitting on the edge of a bed.",
        "style": "oil painting, intimate realism, empathetic light",
        "events": ["mental_health_events.4"],
    },
    # Rendered again 2026-11-21 (s2): the first render had prominent garbled lettering (newspapers with invented
    # headlines).
    "institutional_abuse_exposed": {
        "prompt": "At the left of the frame, a journalist in a rumpled jacket sits at a kitchen table at night, laying out a row of black-and-white photographs face up under a lamp, holding one close to her eyes. The right of the frame is a dim kitchen with a dark window and a kettle on the stove.",
        "style": "oil painting, intimate realism, empathetic light",
        "events": ["amendment_petition_events.9", "decolonization_events.52", "mental_health_events.5"],
    },
    "mental_health_stigma": {
        "prompt": "A person hesitating at the entrance of a mental health clinic.",
        "style": "oil painting, intimate realism, empathetic light",
        "events": ["mental_health_events.100"],
        "reframed": "shift 0.2",
    },
    "mental_health_supported": {
        "prompt": "A modern mental health center with open doors.",
        "style": "oil painting, intimate realism, empathetic light",
        "events": ["mental_health_events.200"],
    },

    # =========================================================================
    # MINISTRY LAW EVENTS
    # =========================================================================
    "ministry_establishment": {
        "prompt": "A new government ministry being inaugurated: officials cutting a ribbon at the entrance of a grand but slightly austere building. Civil servants carry stacks of files inside. A new bureaucratic empire being born.",
        "style": "oil painting, academic art, institutional interior",
        "events": [
            "cultural_hegemony.17", "ministry_law_events.1", "ministry_law_events.2",
            "ministry_law_events.3", "ministry_law_events.4", "ministry_law_events.5",
            "ministry_law_events.20", "ministry_law_events.21",
            "ministry_law_events.22", "ministry_law_events.23",
            "ministry_law_events.24", "ministry_law_events.25",
            "ministry_law_events.26", "ministry_law_events.27",
            "ministry_law_events.28", "ministry_law_events.29",
            "ministry_law_events.30", "ministry_law_events.31",
            "ministry_law_events.32", "ministry_law_events.33",
            "ministry_law_events.34", "ministry_law_events.35",
            "ministry_law_events.36", "ministry_law_events.37",
            "ministry_law_events.38", "ministry_law_events.39",
            "ministry_law_events.40", "ministry_law_events.41",
            "ministry_law_events.42", "ministry_law_events.43",
            "ministry_law_events.44", "ministry_law_events.45",
            "ministry_law_events.46", "ministry_law_events.47",
            "ministry_law_events.48", "ministry_law_events.49",
            "ministry_law_events.50", "ministry_law_events.51",
            "ministry_law_events.52", "ministry_law_events.53",
            "ministry_law_events.54", "ministry_law_events.55",
            "ministry_law_events.56", "ministry_law_events.57",
        ],
    },
    "bureaucratic_turf_war": {
        "prompt": "Two senior government ministers confronting each other across a conference table, their respective staff aligned behind them like opposing armies. Files and memoranda stacked as barricades. Bureaucratic warfare in pinstripes.",
        "style": "oil painting, academic art, institutional interior",
        "events": [
            "ministry_law_events.6", "ministry_law_events.7", "ministry_law_events.8",
            "ministry_law_events.9", "ministry_law_events.10", "ministry_law_events.58",
            "ministry_law_events.59",
        ],
    },
    "ministry_policy_debate": {
        "prompt": "A ministerial policy meeting: officials around a polished table reviewing thick policy documents, charts projected on a screen, coffee cups and briefing folders. The unglamorous but crucial work of governance.",
        "style": "oil painting, academic art, institutional interior",
        "events": [
            "ministry_law_events.11", "ministry_law_events.12",
            "ministry_law_events.13", "ministry_law_events.14",
            "ministry_law_events.15", "society_technology_events.37", "te_fai_events.6"],
    },
    "ministry_reform": {
        "prompt": "A government office in transition: old furniture being replaced, new organizational charts going up on walls, civil servants looking uncertain in a changing workplace. Reform as experienced by the people inside the machine.",
        "style": "oil painting, academic art, institutional interior",
        "events": [
            "ministry_law_events.16", "ministry_law_events.17",
            "ministry_law_events.18", "ministry_law_events.19",
        ],
    },

    # =========================================================================
    # MINOR EVENTS
    # =========================================================================
    "victorian_gentleman_duel": {
        "prompt": "Two Victorian gentlemen dueling at dawn.",
        "style": "oil painting, academic art, warm golden light",
        "events": ["minor_events_timelineextended.2"],
        "reframed": "shift 0.2",
    },
    "expedition_explorer": {
        "prompt": "An explorer studying a map in a tent at the wilderness edge.",
        "style": "oil painting, academic art, warm golden light",
        "events": ["minor_events_timelineextended.3"],
    },
    "world_exhibition_fair": {
        "prompt": "A grand World's Fair exhibition hall: soaring cast-iron and glass architecture, elaborate national pavilions, crowds marveling at technological wonders — steam engines, electrical displays, exotic goods. Victorian spectacle at its most ambitious.",
        "style": "oil painting, academic art, warm golden light",
        "events": ["monument_events.9"],
    },
    "foreign_investment_opportunity": {
        "prompt": "A foreign investor and a local businessman shaking hands in a colonial-era trading house. Maps, contracts, and commodity samples spread on the desk between them. Ceiling fan turning slowly. The mechanics of international capital.",
        "style": "oil painting, academic art, warm golden light",
        "events": [],
    },
    "minor_event_generic": {
        "prompt": "A 19th-century newspaper office: editors reviewing galley proofs, compositors setting type, a boy running in with a telegram. The smell of ink and the urgency of breaking news in the age before radio.",
        "style": "oil painting, academic art, warm golden light",
        "events": ["minor_events_timelineextended.6", "te_culture_merge.2"],
    },

    # =========================================================================
    # MODERN ELECTION EVENTS
    # =========================================================================
    "election_campaign_rally": {
        "prompt": "A candidate addressing a large crowd from a decorated stage.",
        "style": "oil painting, social realism, dramatic light",
        "events": [
            "modern_election_events.1", "modern_election_events.3",
            "modern_election_events.4", "modern_election_events.5",
            "modern_election_events.11", "modern_election_events.12",
            "modern_election_events.13", "modern_election_events.14",
            "modern_election_events.15",
        ],
        "reframed": "mirror",
    },
    # Rendered again 2026-11-21 (s0): the first render had prominent garbled lettering (a whiteboard of scrawled
    # headings and a US map).
    "social_media_campaign": {
        "prompt": "At the left of the frame, a campaign manager in rolled shirtsleeves stands with arms folded at the head of a long table, watching a row of young staff seated at laptops whose screens face away from the viewer. Takeaway boxes, coffee cups and tangled phone chargers crowd the table. The right of the frame is a dim open office with bare brick walls and a row of tall dark windows.",
        "style": "oil painting, social realism, late-night office light",
        "events": [
            "modern_election_events.10",
            "modern_election_events.6",
            "modern_election_events.7",
            "modern_election_events.8",
            "modern_election_events.9",
            "society_technology_events.32",
        ],
    },
    "election_debate_stage": {
        "prompt": "A television debate stage seen from the back of a darkened studio audience, two small distant figures at wooden podiums under bright stage lights, cameras on tripods in the foreground.",
        "style": "oil painting, social realism, dramatic light",
        "events": ["repeatable_events.10"],
        "reframed": "shift 0.2",
    },
    "voter_registration_queue": {
        "prompt": "Citizens queuing outside a polling station.",
        "style": "oil painting, social realism, dramatic light",
        "events": [
            "modern_election_events.16", "modern_election_events.17",
            "modern_election_events.18",
        ],
    },
    "election_night_results": {
        "prompt": "Campaign staff watching results on a large screen.",
        "style": "oil painting, social realism, dramatic light",
        "events": [
            "modern_election_events.19", "modern_election_events.20",
            "modern_election_events.21", "modern_election_events.22",
        ],
    },
    "political_scandal_expose": {
        "prompt": "A crisis press conference with journalists questioning a politician.",
        "style": "oil painting, social realism, dramatic light",
        "events": [
            "modern_election_events.23", "modern_election_events.24",
            "modern_election_events.25", "modern_election_events.26",
            "nuclear_incident.60", "nuclear_loose.7",
            "international_relations_events.4",
        ],
        "reframed": "shift 0.2",
    },
    "grassroots_canvassing": {
        "prompt": "Volunteers canvassing door-to-door in a neighborhood.",
        "style": "oil painting, social realism, dramatic light",
        "events": [
            "modern_election_events.27", "modern_election_events.28",
            "modern_election_events.29",
            "amendment_petition_events.12",
        ],
    },

    # =========================================================================
    # MOVEMENT EVENTS
    # =========================================================================
    "civil_rights_peaceful_march": {
        "prompt": "A massive peaceful civil rights march.",
        "style": "oil painting, social realism, dramatic light",
        "events": [
            "movement_events_te.1", "movement_events_te.2", "movement_events_te.301",
            "movement_events_te.303", "movement_events_te.304",
            "movement_events_te.305", "movement_events_te.302",
        ],
    },
    "economic_boycott_action": {
        "prompt": "A picket line outside a department store.",
        "style": "oil painting, social realism, dramatic light",
        "events": [
            "movement_events_te.5", "movement_events_te.6",
            "movement_events_te.7", "movement_events_te.8",
        ],
    },
    "draft_resistance_protest": {
        "prompt": "Men burning draft cards in a public square.",
        "style": "oil painting, social realism, dramatic light",
        "events": [
            "decolonization_events.54", "movement_events_te.9", "movement_events_te.10",
            "movement_events_te.11", "movement_events_te.12", "te_demog_wave.5",
        ],
        "reframed": "shift 0.2",
    },
    # Rendered again 2026-11-21 (s0): the first render had prominent garbled lettering (a wall of screens full of
    # posts and captions). Retouched: a painted signature in the bottom right corner painted out.
    "digital_activism_screens": {
        "prompt": "At the left of the frame, a young man in a hooded jacket stands at the end of a kitchen table in a crowded apartment at night, one hand flat on the table, speaking to five people seated around it with phones and an open laptop, every screen turned away from the viewer. Mugs and a teapot crowd the table. The right of the frame is a dark curtained window and a bare plaster wall lit by a single hanging bulb.",
        "style": "oil painting, contemporary realism, warm bulb light",
        "events": ["inheritance_events.7", "movement_events_te.13", "movement_events_te.14"],
    },
    "transhumanist_demonstration": {
        "prompt": "People with visible cybernetic enhancements marching together.",
        "style": "digital painting, atmospheric, near-future protest",
        "events": ["movement_events_te.15", "movement_events_te.16"],
    },
    # Replaces movement_triumph_celebration (2026-11-06, #898), which drew the
    # US Capitol and flag, and a cheering crowd for two events about a quiet
    # signing that nobody celebrates.
    "movement_signing_ceremony": {
        "prompt": (
            "A formal signing ceremony in a high oak-panelled chamber with tall windows hung "
            "with heavy red curtains. At a long table "
            "draped in dark green cloth, an official in a dark suit, seen from behind, bends "
            "to sign with a fountain pen, while a row of men and women in sober suits stands "
            "behind the table with hands clasped. At both sides of the room, press photographers "
            "stand behind large cameras on tripods, their flashes lighting the room in cold white bursts."
        ),
        "style": "oil painting, social realism, cool muted light",
        "events": ["movement_events_te.222", "movement_events_te.223"],
    },
    "movement_crushed_aftermath": {
        "prompt": "Empty rain-soaked streets after a suppressed movement.",
        "style": "oil painting, social realism, dramatic light",
        "events": [
            "movement_events_te.100", "movement_events_te.230",
            "movement_events_te.231", "movement_events_te.232",
            "movement_events_te.240",
        ],
    },

    # =========================================================================
    # NUCLEAR WEAPON EVENTS
    # =========================================================================
    "nuclear_city_destruction": {
        "prompt": "A mushroom cloud rising over a city skyline.",
        "style": "oil painting, dramatic light, apocalyptic tone",
        "events": ["nuclear_loose.2", "nuclear_weapon_events.1", "nuclear_loose.5"],
        "reframed": "shift 0.2",
    },
    "tactical_nuclear_strike": {
        "prompt": "A tactical nuclear blast on a battlefield.",
        "style": "oil painting, dramatic light, apocalyptic tone",
        "events": ["nuclear_crisis.24", "nuclear_weapon_events.2", "nuclear_weapon_events.18"],
    },
    "nuclear_fallout_contamination": {
        "prompt": "An abandoned contaminated exclusion zone with inspectors in hazmat suits.",
        "style": "oil painting, dramatic light, apocalyptic tone",
        "events": [
            "nuclear_weapon_events.3", "nuclear_weapon_events.14",
            "nuclear_weapon_events.15",
        ],
        "reframed": "shift 0.2",
    },
    "nuclear_bunker_life": {
        "prompt": "Families sheltering in a nuclear bunker.",
        "style": "oil painting, dramatic light, apocalyptic tone",
        "events": ["nuclear_weapon_events.4"],
    },
    "nuclear_test_mushroom": {
        "prompt": "A nuclear test mushroom cloud over a desert.",
        "style": "oil painting, dramatic light, apocalyptic tone",
        "events": ["nuclear_weapon_events.5", "nuclear_weapon_events.9", "nuclear_taboo.6"],
        "reframed": "mirror",
    },
    "nuclear_proliferation_threat": {
        "prompt": "Analysts reviewing satellite photos of suspected nuclear sites.",
        "style": "oil painting, dramatic light, apocalyptic tone",
        "events": [
            "international_relations_events.104", "nuclear_custody.3",
            "nuclear_custody.10", "nuclear_incident.5", "nuclear_loose.4",
            "nuclear_weapon_events.6", "nuclear_weapon_events.7",
            "nuclear_weapon_events.16", "nuclear_weapon_events.23", "nuclear_taboo.8",
        ],
    },
    "nuclear_false_alarm_panic": {
        "prompt": "A missile warning center in crisis with red alert lights.",
        "style": "oil painting, dramatic light, apocalyptic tone",
        "events": [
            "nuclear_incident.1", "nuclear_incident.2", "nuclear_weapon_events.8",
            "nuclear_weapon_events.17", "nuclear_weapon_events.20",
        ],
        "reframed": "mirror",
    },
    "anti_nuclear_movement": {
        "prompt": "A massive anti-nuclear demonstration in a city park.",
        "style": "oil painting, social realism, dramatic light",
        "events": ["nuclear_weapon_events.10", "nuclear_taboo.1"],
    },
    "nuclear_diplomacy_talks": {
        # Redrawn 2026-09-27 from this flag-free prompt; the first version showed
        # the EU flag.
        "prompt": "Arms control negotiators seated along both sides of a long polished table in a pale panelled conference room, papers and water carafes between them, tall windows and a plain wall behind them.",
        "style": "oil painting, academic art, diplomatic interior",
        "events": [
            "nuclear_crisis.6", "nuclear_custody.4", "nuclear_custody.6",
            "nuclear_custody.8", "nuclear_custody.12", "nuclear_incident.12",
            "nuclear_loose.8", "nuclear_weapon_events.11", "nuclear_weapon_events.12",
            "nuclear_weapon_events.19", "nuclear_weapon_events.21",
            "amendment_petition_events.10",
            "nuclear_weapon_events.33",
        ],
    },
    "nuclear_defense_shield": {
        "prompt": "A missile defense installation with radar dishes and interceptor rockets.",
        "style": "oil painting, dramatic light, apocalyptic tone",
        "events": ["nuclear_weapon_events.13"],
    },
    "nuclear_power_debate": {
        "prompt": "A tense public hearing on nuclear power.",
        "style": "oil painting, academic art, institutional interior",
        "events": ["nuclear_incident.3", "nuclear_weapon_events.22"],
    },

    # =========================================================================
    # POST-SCARCITY EVENTS
    # =========================================================================
    "post_scarcity_unemployment": {
        "prompt": "A futuristic unemployment office with automated kiosks.",
        "style": "digital painting, clean light, speculative future",
        "events": ["post_scarcity_events.1"],
    },
    "meaning_crisis_abundance": {
        "prompt": "A person in a luxurious apartment staring emptily at a perfect city.",
        "style": "digital painting, clean light, speculative future",
        "events": ["post_scarcity_events.2", "te_demog_wave.10"],
    },
    "ai_governance_system": {
        "prompt": "A government control room where AI systems display policy decisions.",
        "style": "digital painting, clean light, speculative future",
        "events": ["post_scarcity_events.3", "te_fai_events.10", "te_fai_events.32"],
    },
    # Pending (#982): the first render's storefront signs came out as gibberish
    # lettering, so the .dds was deleted and the event shows interim art.
    "neo_luddite_protest": {
        "prompt": "Inside a dim automated warehouse at night, masked figures swing sledgehammers at a row of industrial robot arms. A fire spreads across stacked equipment behind them, sparks scattering over the concrete floor.",
        "style": "oil painting, social realism, dramatic firelight",
        "events": ["post_scarcity_events.4"],
    },
    "art_renaissance_future": {
        "prompt": "A vibrant future art district full of creators and installations.",
        "style": "oil painting, impressionist, vibrant color",
        "events": ["post_scarcity_events.5", "morphological_freedom_events.6"],
    },
    "post_scarcity_achieved": {
        "prompt": "A futuristic city where material needs are fully met.",
        "style": "oil painting, impressionist, bright natural light",
        "events": ["post_scarcity_events.200"],
    },

    # =========================================================================
    # RELIGIOUS REVIVAL EVENTS
    # =========================================================================
    "megachurch_spectacle": {
        "prompt": "A massive megachurch with a preacher and raised hands.",
        "style": "oil painting, academic art, warm interior light",
        "events": ["religious_revival_events.1", "religious_revival_events.2"],
    },
    "liberation_theology_activists": {
        "prompt": "A priest organizing community aid in a poor neighborhood.",
        "style": "oil painting, academic art, warm interior light",
        "events": ["religious_revival_events.3"],
        "reframed": "shift 0.2",
    },
    "religious_culture_war": {
        "prompt": "A polarized town hall meeting over religious and cultural issues.",
        "style": "oil painting, academic art, warm interior light",
        "events": ["religious_revival_events.4", "religious_revival_events.5"],
        "reframed": "shift 0.2",
    },
    "digital_pulpit_streaming": {
        "prompt": "At the left of the frame, an elderly preacher in plain dark robes, seen from the side at a distance, stands with one hand raised before a ring light and a small camera on a tripod in a warm wood-panelled chapel, a few believers seated on pews before him holding up phones whose screens face away from us, glowing. The right of the frame is rows of empty pews and tall arched windows in warm light.",
        "style": "oil painting, academic art, warm interior light",
        "events": ["religious_revival_events.6"],
    },
    "religious_political_power": {
        "prompt": "Religious leaders meeting politicians in a government office.",
        "style": "oil painting, academic art, warm interior light",
        "events": ["extra_law_events.7", "extra_law_events.43", "extra_law_events.52", "religious_revival_events.7"],
    },

    # =========================================================================
    # REPEATABLE EVENTS
    # =========================================================================
    "supply_chain_disruption": {
        "prompt": "A chaotic port with backed-up container ships and empty warehouses.",
        "style": "oil painting, contemporary realism, industrial crisis",
        "events": ["repeatable_events.20"],
    },
    "automation_displacement": {
        "prompt": "A factory floor where robots replace human workers.",
        "style": "oil painting, social realism, industrial contrast",
        "events": ["repeatable_events.30", "modern_election_events.35", "te_jud_docket_events.12"],
    },
    "media_moral_panic": {
        "prompt": "Television studio with an agitated anchor and anxious viewers gathered in a dim living room.",
        "style": "oil painting, contemporary realism, cool screen light",
        "events": ["repeatable_events.40", "morphological_freedom_events.2"],
    },
    "cyber_attack_infrastructure": {
        "prompt": "City infrastructure failing under a cyberattack in a dark control room.",
        "style": "oil painting, contemporary realism, emergency light",
        "events": ["repeatable_events.50", "te_fai_events.3", "te_fai_events.20", "te_fai_events.30"],
    },
    "space_debris_collision": {
        "prompt": "A satellite colliding with space debris, fragmenting in orbit.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["te_orbital_debris.2"],
        "reframed": "mirror",
    },
    "quantum_materials_lab": {
        "prompt": "Researchers examining a levitating quantum sample in a lab.",
        "style": "oil painting, cool clinical light, scientific",
        "events": ["repeatable_events.90", "te_fai_events.31"],
    },
    "ai_ethics_debate": {
        "prompt": "An auditorium debate on AI ethics with a robot panelist.",
        "style": "oil painting, contemporary realism, conference light",
        "events": [],
    },
    "gig_economy_protest": {
        "prompt": "Gig economy workers protesting outside a tech company campus.",
        "style": "oil painting, social realism, dramatic light",
        "events": [],
    },
    "cultural_festival_revival": {
        "prompt": "A colorful cultural festival reviving traditional arts.",
        "style": "oil painting, impressionist, warm festival light",
        "events": [],
    },
    "international_development_project": {
        "prompt": "Engineers from multiple countries collaborating on infrastructure.",
        "style": "oil painting, social realism, warm light",
        "events": ["decolonization_events.202", "te_io_events.18"],
    },

    # =========================================================================
    # SECULAR EVENTS
    # =========================================================================
    "religious_scandal_media": {
        "prompt": "A religious scandal breaking across newspapers and screens.",
        "style": "oil painting, academic art, warm interior light",
        "events": [],
    },
    "social_moral_panic": {
        "prompt": "A heated community meeting over perceived moral decline.",
        "style": "oil painting, social realism, warm interior light",
        "events": [],
    },
    "new_age_spirituality_center": {
        "prompt": "A new age center with crystals and meditation cushions.",
        "style": "oil painting, impressionist, warm diffuse light",
        "events": [],
    },
    "church_state_separation": {
        "prompt": "A courtroom ruling removing religious symbols from a government building.",
        "style": "oil painting, academic art, institutional gravitas",
        "events": [],
    },
    "interfaith_dialogue_table": {
        "prompt": "Religious leaders from different faiths meeting around a table.",
        "style": "oil painting, academic art, warm interior light",
        "events": [],
    },

    # =========================================================================
    # SOCIAL TENSIONS EVENTS
    # =========================================================================
    "terrorist_attack_aftermath": {
        "prompt": "Emergency responders working amid rubble after an attack.",
        "style": "oil painting, chiaroscuro, somber tones",
        "events": [
            "social_tensions_events.1", "social_tensions_events.2",
            "society_technology_events.11",
        ],
    },
    "corporate_lobbying_legislature": {
        "prompt": "Lobbyists and legislators exchanging briefcases in a legislative corridor.",
        "style": "oil painting, chiaroscuro, institutional power",
        "events": [
            "extra_law_events.58", "social_tensions_events.3",
            "social_tensions_events.9", "social_tensions_events.10",
            "amendment_petition_events.8",
        ],
    },
    "monopoly_corporate_tower": {
        "prompt": "A dominant corporate tower casting a shadow over the city.",
        "style": "oil painting, dramatic shadows, corporate power",
        "events": ["social_tensions_events.4"],
        "reframed": "shift 0.2",
    },
    "police_brutality_protest": {
        "prompt": "Riot police confronting civilian protesters amid tear gas.",
        "style": "oil painting, social realism, dramatic light",
        "events": ["social_tensions_events.5", "social_tensions_events.6", "amendment_petition_events.16"],
    },
    "wartime_atrocity_evidence": {
        "prompt": "Forensic investigators documenting wartime atrocities in a ruined village.",
        "style": "oil painting, chiaroscuro, somber tones",
        "events": ["social_tensions_events.7", "social_tensions_events.8"],
    },
    "immigration_wave_crowded": {
        "prompt": "Immigrants arriving at a crowded reception center.",
        "style": "oil painting, social realism, empathetic light",
        "events": ["social_tensions_events.11", "social_tensions_events.12"],
    },
    # Rendered again 2026-11-21 (s2): the first render had prominent garbled lettering (rows of lettered placards and
    # printed jackets).
    "religious_extremism_clash": {
        "prompt": "At the left of the frame, seen from a high rooftop, a robed elder stands on the steps of a columned stone building with both arms raised, addressing a dense crowd that fills the square below him. The right of the frame is the far side of the square, old stone facades and a pale overcast sky.",
        "style": "oil painting, social realism, overcast daylight",
        "events": ["social_tensions_events.13", "social_tensions_events.14"],
    },
    # Pending (#982): the first render's placards came out as gibberish
    # lettering, so the .dds was deleted and both events show interim art.
    "globalization_protest_march": {
        "prompt": "Seen from a high rooftop far above, a vast crowd of marchers fills a wide boulevard between rows of grey stone buildings, flowing toward a curved tower of mirrored glass that reflects the overcast sky. Far ahead, a thin dark line of riot police blocks the road.",
        "style": "oil painting, social realism, dramatic light",
        "events": ["social_tensions_events.15", "social_tensions_events.16"],
    },

    # =========================================================================
    # SOCIETY TECHNOLOGY EVENTS
    # =========================================================================
    # Rendered again 2026-11-21 (s2): the first render had prominent garbled lettering (lettered wartime posters and a
    # US flag).
    "women_workforce_revolution": {
        "prompt": "At the left of the frame, a woman in a plain grey suit sits at a steel desk in a large open-plan office of the nineteen-sixties, writing in a ledger, the only woman among the men at the rows of identical desks behind her. The right of the frame is the long office receding into the distance under rows of fluorescent lights and tall windows.",
        "style": "oil painting, social realism, cool office light",
        "events": ["society_technology_events.1", "society_technology_events.2"],
    },
    "contraception_revolution": {
        "prompt": "A 1960s doctor's office: a female patient receiving a prescription.",
        "style": "oil painting, social realism, warm light",
        "events": ["society_technology_events.3"],
    },
    "social_revolution_sixties": {
        # Redrawn 2026-11-13 (seed 0): the first render's protest placards were
        # nonsense lettering (#1530).
        "prompt": "A city park on a warm 1960s summer afternoon: young couples in bright patterned clothes lounge together on the grass, one pair sitting close in an embrace. In the foreground an elderly woman in a dark coat and hat sits stiffly on a wooden bench, handbag on her knees, turned away from them. Plane trees and a low stone wall behind.",
        "style": "oil painting, social realism, warm light",
        "events": ["society_technology_events.4"],
    },
    "divorce_reform_court": {
        "prompt": "A family court proceeding with a couple and judge.",
        "style": "oil painting, social realism, warm light",
        "events": ["society_technology_events.5"],
    },
    # Rendered again 2026-11-21 (s2): the first render had prominent garbled lettering (lettered cabinet signs and a
    # famous game's name).
    "gaming_industry_arcade": {
        "prompt": "At the left of the frame, a boy and a girl sit cross-legged on a living-room carpet at evening, seen from behind, each holding a corded game controller, leaning toward a boxy television whose screen is a bright blur of color that lights the room blue and pink. The right of the frame is a dim living room with a sofa, a standing lamp and a closed curtain.",
        "style": "oil painting, warm domestic realism, television glow",
        "events": ["society_technology_events.6"],
    },
    # Rendered again 2026-11-21 (s2): the first render had prominent garbled lettering (large painted letters on the
    # factory wall). Not s1, the hand on the wire: the mesh crossed his arm, which read as passing through the fence.
    "factory_outsourced_closed": {
        "prompt": "At the left of the frame, an older worker in a work jacket stands at a closed chain-link gate, one hand on the wire, looking through at an empty factory yard where weeds grow between the paving stones. The right of the frame is the long, clean brick wall of the factory, its windows dark, under a grey sky.",
        "style": "oil painting, social realism, desolate light",
        "events": ["society_technology_events.9"],
    },
    "anti_globalization_riot": {
        "prompt": "Protesters clashing with police at an international summit.",
        "style": "oil painting, social realism, dramatic firelight",
        "events": ["society_technology_events.10"],
    },
    # Rendered again 2026-11-21 (s0): the first render filled the frame with a phone screen of gibberish lettering
    # ("Viral Fabricted Inst News"). The prompt keeps the screen turned away and ties to the event's flavor (a
    # parent who believed a post that the water had been poisoned).
    "misinformation_spreading": {
        "prompt": "At the left of the frame, a woman in a grey cardigan stands at a kitchen counter at evening, seen from the side, reading a phone held close in both hands, its screen turned away from the viewer and lighting her face pale blue. On the counter beside her stand four large clear plastic jugs of water. The right of the frame is a dim plain kitchen wall with a curtained window and a single warm lamp.",
        "style": "oil painting, contemporary realism, cool phone light against warm lamplight",
        "events": ["society_technology_events.13"],
    },
    "election_interference_cyber": {
        "prompt": "Hackers in a dark room targeting election systems.",
        "style": "oil painting, contemporary realism, dark screen light",
        "events": [
            "modern_election_events.30",
            "society_technology_events.14",
            "society_technology_events.33",
        ],
    },
    # Pending (#982): the first render's banners came out as gibberish lettering,
    # so the .dds was deleted and both events show interim art until regenerated.
    "student_protest_campus": {
        "prompt": "A crowd of students seated on a university lawn before a columned stone lecture hall, seen from across the quad. A few students stand on the hall's front steps, one with an arm raised mid-speech. Upper windows are open, students leaning out to listen. At the lawn's edge a small knot of older faculty in tweed jackets stands apart, arms folded.",
        "style": "oil painting, social realism, soft afternoon daylight",
        "events": ["decolonization_events.53", "society_technology_events.15", "te_schooling_events.1"],
    },
    # Schooling amendments (te_schooling_events.2 and .3, #629): pending, on interim art
    # (student_protest_campus and language_reform_classroom).
    "school_leavers_places": {
        "prompt": "At the left of the frame, seen from the side, a handful of seventeen-year-old pupils in plain jackets crowd around a wooden noticeboard in a school corridor, reading rows of pinned blank cards; one girl runs a finger down the cards, a boy beside her looks away toward a window. A teacher stands behind them with a folder under one arm. The right of the frame is the long empty corridor with afternoon light on the floor.",
        "style": "oil painting, social realism, soft afternoon daylight",
        "events": ["te_schooling_events.2"],
    },
    "adult_evening_class": {
        "prompt": "At the left of the frame, working men and women in their forties and fifties sit at school desks too small for them in an evening classroom, in work clothes and coats, bent over exercise books; one woman leans to look at her neighbor's page. A teacher walks between the rows. The windows are dark. The right of the frame is a bare blackboard in lamplight.",
        "style": "oil painting, social realism, warm lamplight against dark windows",
        "events": ["te_schooling_events.3"],
    },
    "neural_interface_consumer": {
        "prompt": "A patient receiving a small neural implant in a clinical chair.",
        "style": "digital painting, clean light, near-future",
        "events": ["society_technology_events.16", "society_technology_events.20", "morphological_freedom_events.1",
                   "morphological_freedom_events.300"],
    },
    "augmented_athlete_arena": {
        "prompt": "An augmented athlete sprinting in a futuristic arena.",
        "style": "digital painting, cinematic light, near-future",
        "events": ["society_technology_events.17", "morphological_freedom_events.3"],
        "reframed": "shift 0.2",
    },
    "space_habitat_future": {
        "prompt": "Interior of a rotating space habitat with parks and farms.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["society_technology_events.18", "society_technology_events.19"],
    },
    "telepathic_diplomacy_link": {
        "prompt": "Two diplomats connected by neural interfaces in a negotiation.",
        "style": "digital painting, ethereal light, speculative future",
        "events": [
            "society_technology_events.21", "society_technology_events.34",
            "society_technology_events.35",
        ],
    },
    "nuclear_reactor_leak": {
        "prompt": "At the left of the frame, a technician in a white protective suit and respirator kneels on wet ground holding a handheld radiation counter toward a puddle, at the foot of a tall concrete cooling tower rising behind him, a red warning lamp glowing on a fence post nearby. The right of the frame is the power plant's low grey buildings under a pale overcast sky.",
        "style": "oil painting, dramatic light, industrial crisis",
        "events": ["society_technology_events.22", "society_technology_events.23"],
    },
    # Pending (#982): the first render's placards came out as gibberish
    # lettering, so the .dds was deleted and the event shows interim art.
    "anti_nuclear_energy_protest": {
        "prompt": "A protest camp of tents and campfires on open ground outside a nuclear power plant at dusk, its cooling towers rising behind a chain-link fence. Small groups sit around the fires; a few police stand at the distant gate.",
        "style": "oil painting, social realism, dusk light",
        "events": ["society_technology_events.24"],
    },
    # Rendered again 2026-11-21 (s0): the first render put a real politician's likeness, before a US flag, on the
    # screen at the center of the frame. The television shows a plain blank screen. Retouched: a faint painted
    # signature on the floor painted out.
    "deepfake_crisis_screen": {
        "prompt": "At the left of the frame, seen from across a dim room at night, three officials in dark suits sit at the near end of a long dark wooden table, leaning forward on their elbows, all turned toward a large television on a wheeled metal stand. The television faces them and away from us, so only its plain black back is seen, and its cold blue glow falls across their shoulders and hands. A fourth official, grey-haired, stands at the corner of the table with his arms folded. A few closed folders and coffee cups lie on the table. The right of the frame is the empty far end of the table and a wall of tall windows hung with heavy grey curtains, in shadow.",
        "style": "oil painting, contemporary realism, cool screen light",
        "events": ["modern_election_events.2", "society_technology_events.25", "te_fai_events.2"],
    },
    "ai_alignment_failure": {
        "prompt": "Engineers scrambling in a server room during an AI failure.",
        "style": "oil painting, contemporary realism, red warning light",
        "events": ["society_technology_events.26", "repeatable_events.100", "te_fai_events.7"],
        "reframed": "shift 0.2",
    },
    # Rendered again 2026-11-21 (s0): the first render had prominent garbled lettering (wall screens full of lettered
    # notices).
    "algorithmic_governance_office": {
        "prompt": "At the left of the frame, a middle-aged clerk in a cardigan sits at a desk in a quiet government office with his hands folded, watching a printer feed out a long sheet of paper, a monitor beside him turned away from the viewer. Behind him a few citizens wait on a row of plastic chairs. The right of the frame is a pale, empty corridor of plain frosted glass doors under fluorescent light.",
        "style": "oil painting, contemporary realism, sterile light",
        "events": ["extra_law_events.59", "extra_law_events.83", "society_technology_events.27", "te_fai_events.21", "te_jud_docket_events.11"],
    },
    "genetic_designer_baby_clinic": {
        "prompt": "Prospective parents reviewing an embryo's genetic profile in clinic.",
        "style": "oil painting, cool clinical light, near-future",
        "events": ["society_technology_events.28", "te_demog_wave.6"],
    },
    "synthetic_food_laboratory": {
        "prompt": "Bioreactors and 3D printers producing synthetic meals.",
        "style": "oil painting, cool clinical light, scientific",
        "events": ["society_technology_events.29"],
    },
    "autonomous_vehicle_street": {
        "prompt": "A city street dominated by autonomous vehicles.",
        "style": "oil painting, contemporary realism, urban daylight",
        "events": ["society_technology_events.30", "society_technology_events.31", "te_jud_docket_events.16"],
        "reframed": "shift 0.2",
    },

    # =========================================================================
    # SPACE RACE COLONY EVENTS — Mars (1-5)
    # =========================================================================
    "colony_valles_marineris": {
        "prompt": "A Mars colony in the Valles Marineris canyon.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_colony_events.1"],
    },
    "colony_olympus_mons": {
        "prompt": "A research station on the slopes of Olympus Mons.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_colony_events.2", "space_race_discovery_events.6"],
    },
    "colony_hellas_planitia": {
        "prompt": "A settlement in Hellas Planitia with greenhouse domes.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_colony_events.3", "space_race_discovery_events.5"],
    },
    "colony_utopia_planitia": {
        "prompt": "An industrial colony on Utopia Planitia with manufacturing domes.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_colony_events.4", "space_race_discovery_events.7"],
    },
    "colony_arcadia_planitia": {
        "prompt": "An agricultural colony exploiting subsurface ice on Arcadia Planitia.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_colony_events.5", "space_race_discovery_events.8"],
        "reframed": "mirror",
    },

    # =========================================================================
    # SPACE RACE COLONY EVENTS — Asteroid Belt (6-10)
    # =========================================================================
    "colony_ceres": {
        "prompt": "A waystation colony on Ceres, the largest body in the asteroid belt. Domed habitats cluster around the bright spot of Occator Crater. Low gravity means soaring interior spaces. Ships dock at an orbital tether above.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_colony_events.6", "space_race_discovery_events.9"],
    },
    "colony_vesta": {
        "prompt": "At the left of the frame, a mining habitat of linked steel modules with lit windows is built into the foot of a towering grey crater wall on the asteroid Vesta, a large yellow excavator and an ore hauler working on the rubble beside it. The right of the frame is the cratered grey floor stretching away under a black starry sky.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_colony_events.7", "space_race_discovery_events.10"],
    },
    "colony_psyche": {
        "prompt": "A colony on the metallic asteroid 16 Psyche — a world made almost entirely of iron and nickel. The landscape gleams like polished metal under the distant sun. Mining lasers cut into the metallic surface.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_colony_events.8", "space_race_discovery_events.11"],
    },
    "colony_pallas": {
        "prompt": "A research station on 2 Pallas, a dark, carbon-rich asteroid. Scientists study ancient organic compounds in pressurized labs built into craters. The surface is dark as charcoal. Solar panels strain to catch weak sunlight.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_colony_events.9", "space_race_discovery_events.12"],
        "reframed": "shift 0.2",
    },
    "colony_hygiea": {
        "prompt": "Remote icy outpost on Hygiea with fuel tanks, drilling rigs, and docked cargo shuttles.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_colony_events.10"],
    },

    # =========================================================================
    # SPACE RACE COLONY EVENTS — Jupiter System (11-16)
    # =========================================================================
    "colony_io": {
        "prompt": "A hardened colony on Io, Jupiter's volcanic moon. Active volcanoes erupt sulfur plumes hundreds of kilometers high in the background. The colony sits on a rare stable plain, heavily shielded from Jupiter's intense radiation belts. Yellow-orange sulfur landscape.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_colony_events.11", "space_race_discovery_events.15"],
    },
    "colony_europa": {
        "prompt": "A colony on Europa's cracked ice surface. The ice shell stretches in all directions, fractured into geometric patterns. A drill station penetrates toward the subsurface ocean below.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_colony_events.12", "space_race_discovery_events.1", "space_race_discovery_events.2"],
    },
    "colony_ganymede": {
        "prompt": "The largest colony in the Jovian system on Ganymede, the biggest moon in the solar system. A proper city under domes: multi-story buildings, parks, a university. The capital of Jupiter's moons, a beacon of civilization at 5 AU.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_colony_events.13", "space_race_discovery_events.16"],
    },
    "colony_callisto": {
        "prompt": "A sleepy colony on Callisto, Jupiter's outermost major moon. Chosen for its low radiation environment. Comfortable, quiet habitats on an ancient, heavily cratered surface. A retirement colony of the outer system — safe, stable, boring.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_colony_events.14", "space_race_discovery_events.17"],
    },
    "colony_himalia": {
        "prompt": "A tiny research outpost on Himalia, one of Jupiter's irregular moons. A handful of pressurized modules on a dark, potato-shaped rock only 170km across. The most remote manned station in the Jovian system. Jupiter a distant bright disc.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_colony_events.15"],
    },
    "colony_amalthea": {
        "prompt": "A small orbital research station near Amalthea, Jupiter's inner moon, deep within the radiation belts. The reddish, elongated moon visible through reinforced viewports. Experiments on extreme radiation environments. Not a place for long stays.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_colony_events.16"],
    },

    # =========================================================================
    # SPACE RACE COLONY EVENTS — Inner Planets (17-18)
    # =========================================================================
    "colony_venus_cloud": {
        "prompt": "A floating cloud city in Venus's upper atmosphere, suspended by buoyancy at 50km altitude where temperature and pressure are Earth-like. Airship habitats connected by sky-bridges, solar panels above, the impenetrable yellow cloud deck below. A fantasy made real.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_colony_events.17", "space_race_discovery_events.13"],
    },
    "colony_mercury": {
        "prompt": "A colony at Mercury's north pole, built inside permanently shadowed craters. Solar collectors on sunlit ridges beam power down. The colony rides the terminator — the boundary between Mercury's blazing day and frozen night.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_colony_events.18", "space_race_discovery_events.14"],
    },

    # =========================================================================
    # SPACE RACE COLONY EVENTS — Saturn System (19-23)
    # =========================================================================
    "colony_titan": {
        "prompt": "A colony on Titan, Saturn's largest moon. Through the thick orange haze, domed habitats sit beside a methane lake. Rain falls — not water, but liquid methane.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_colony_events.19", "space_race_discovery_events.4"],
        "reframed": "mirror",
    },
    "colony_enceladus": {
        "prompt": "A research colony near Enceladus's south pole, where geysers of water ice erupt from tiger-stripe fissures into space. Scientists study the plumes for signs of life from the subsurface ocean. Saturn's rings arc across the sky.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_colony_events.20", "space_race_discovery_events.3"],
    },
    "colony_saturn_icy_moon": {
        "prompt": "A small outpost on one of Saturn's mid-sized icy moons. A cratered, ice-covered landscape stretches under Saturn's magnificent ring system visible edge-on across the sky. Limited facilities, essential science, breathtaking view.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_colony_events.21"],
        "reframed": "mirror",
    },
    # Pending (owner, 2026-12-08): a picture of its own, for a world that shares its founding picture with others. Its colony's banner in the Colonies window is a strip of
    # its founding picture (gen_colony_banners.py), so once phase 3 wires this one,
    # test_colony_banners.py fails until that world's strip is chosen again from it.
    "colony_mimas": {
        "prompt": "At the left of the frame, a cluster of small pressure domes sits on the floor of a vast crater on Mimas, sheltered by the crater's steep icy walls, with the crater's tall central peak rising behind them. Saturn and its rings fill much of the black sky above. The right of the frame is the curving crater wall and grey ice.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_colony_events.22"],
    },
    # Pending (owner, 2026-12-08): a picture of its own, for a world that shares its founding picture with others. Its colony's banner in the Colonies window is a strip of
    # its founding picture (gen_colony_banners.py), so once phase 3 wires this one,
    # test_colony_banners.py fails until that world's strip is chosen again from it.
    "colony_iapetus": {
        "prompt": "At the left of the frame, a small research outpost of linked modules stands on Iapetus exactly where nearly black ground meets bright white ice, the boundary running past it in a sharp line. A colossal ridge runs along the horizon like a wall. The right of the frame is the dark plain fading into the bright ice under a black sky with Saturn small and far off.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_colony_events.23"],
    },

    # =========================================================================
    # SPACE RACE COLONY EVENTS — Uranus System (24-27)
    # =========================================================================
    "colony_uranus_moon": {
        "prompt": "A remote colony on a moon of Uranus. The pale blue-green ice giant hangs sideways in the sky — its extreme axial tilt making it unique among planets. The icy moon's surface is ancient and cold.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_colony_events.24", "space_race_discovery_events.18"],
        "reframed": "mirror",
    },
    # Pending (owner, 2026-12-08): a picture of its own, for a world that shares its founding picture with others. Its colony's banner in the Colonies window is a strip of
    # its founding picture (gen_colony_banners.py), so once phase 3 wires this one,
    # test_colony_banners.py fails until that world's strip is chosen again from it.
    "colony_oberon": {
        "prompt": "At the left of the frame, a lonely outpost on Oberon with a large white relay dish aimed into the black sky, beside a few half-buried habitat modules on old, heavily cratered grey ice. A crater with a dark floor lies just beyond it. The right of the frame is cratered ice under a black sky where the pale blue-green disc of Uranus hangs small and distant.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_colony_events.25"],
    },
    # Pending (owner, 2026-12-08): a picture of its own, for a world that shares its founding picture with others. Its colony's banner in the Colonies window is a strip of
    # its founding picture (gen_colony_banners.py), so once phase 3 wires this one,
    # test_colony_banners.py fails until that world's strip is chosen again from it.
    "colony_miranda": {
        "prompt": "At the left of the frame, a drilling rig and a few pressurized modules stand at the foot of an immense ice cliff on Miranda, the cliff face rising sheer out of sight. Grooved, broken terrain stretches around them. The right of the frame is the base of the cliff fading into shadow and a black sky with the pale blue-green crescent of Uranus.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_colony_events.26"],
    },
    # Pending (owner, 2026-12-08): a picture of its own, for a world that shares its founding picture with others. Its colony's banner in the Colonies window is a strip of
    # its founding picture (gen_colony_banners.py), so once phase 3 wires this one,
    # test_colony_banners.py fails until that world's strip is chosen again from it.
    "colony_ariel": {
        "prompt": "At the left of the frame, a quarry cut into bright, fresh white ice on Ariel, with heavy excavators and a small habitat on its edge. Long straight fault valleys run off toward the horizon across smooth icy plains. The right of the frame is the open bright plain under a black sky with the pale blue-green disc of Uranus low on the horizon.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_colony_events.27"],
    },

    # =========================================================================
    # SPACE RACE COLONY EVENTS — Neptune System (28-29)
    # =========================================================================
    "colony_triton": {
        "prompt": "A colony on Triton, Neptune's captured moon orbiting retrograde. Nitrogen geysers erupt from the cantaloupe-textured surface. Neptune's deep blue sphere dominates the sky. The coldest inhabited place in the solar system at -235°C.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_colony_events.28", "space_race_discovery_events.19"],
    },
    "colony_neptune_outpost": {
        "prompt": "A tiny automated monitoring station on Proteus, an irregularly shaped moon of Neptune. Solar panels are useless this far out — nuclear reactors power everything. Neptune's blue disc hangs in the sky.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_colony_events.29"],
        "reframed": "mirror",
    },

    # =========================================================================
    # SPACE RACE COLONY EVENTS — Kuiper Belt & Beyond (30-34)
    # =========================================================================
    "colony_pluto_charon": {
        "prompt": "On the icy reddish-tan plains of Pluto, a cluster of small domed habitat modules glows warm yellow in the darkness, while the large grey disc of Charon hangs low over the jagged horizon. A small shuttle's engine trail arcs up toward Charon through the black star-filled sky.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_colony_events.30"],
    },
    "colony_deep_kuiper": {
        "prompt": "A deep Kuiper Belt object colony: a small, dark, icy world billions of kilometers from the sun. The colony is entirely enclosed and nuclear-powered. Outside, the surface is so cold that atmospheric gases freeze solid. Stars everywhere, unblinking.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_colony_events.31", "space_race_discovery_events.20"],
    },
    # Pending (owner, 2026-12-08): a picture of its own, for a world that shares its founding picture with others. Its colony's banner in the Colonies window is a strip of
    # its founding picture (gen_colony_banners.py), so once phase 3 wires this one,
    # test_colony_banners.py fails until that world's strip is chosen again from it.
    "colony_makemake": {
        "prompt": "At the left of the frame, a small enclosed laboratory station sits on Makemake's reddish-brown frozen methane plain, its lit windows the only warm color. A tiny dark moon hangs above the horizon and the distant Sun is only a bright star. The right of the frame is the frozen reddish plain and black sky.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_colony_events.32"],
    },
    # Pending (owner, 2026-12-08): a picture of its own, for a world that shares its founding picture with others. Its colony's banner in the Colonies window is a strip of
    # its founding picture (gen_colony_banners.py), so once phase 3 wires this one,
    # test_colony_banners.py fails until that world's strip is chosen again from it.
    "colony_haumea": {
        "prompt": "At the left of the frame, a compact research station anchored to the icy surface of Haumea, a small elongated world, its modules braced with cables against the rapid spin. A thin bright ring arcs across the black sky above it, with two small moons beside it. The right of the frame is the curving icy horizon and the ring fading into the stars.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_colony_events.33"],
    },
    "colony_sedna": {
        "prompt": "The most remote human outpost: a colony on Sedna, which takes 11,000 years to orbit the sun. Currently near perihelion, even the sun is barely a pinpoint.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_colony_events.34"],
    },

    # =========================================================================
    # SPACE RACE EVENTS — Milestones (1-8)
    # =========================================================================
    "rocket_ascending_sky": {
        "prompt": "A rocket ascending through a blue sky on a pillar of flame, trailing a brilliant white exhaust plume. Spectators on the ground shield their eyes against the light. Countdown clocks at zero. The moment humanity reaches for space.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.1", "space_race_events.30"],
        "reframed": "shift 0.2",
    },
    "orbital_earth_view": {
        "prompt": "An astronaut looking out a spacecraft window at Earth below — the thin blue atmosphere line, swirling white clouds, the curvature of the planet. The profound loneliness and beauty of orbit. Earth as a fragile island in blackness.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["modern_election_events.32", "space_race_events.2"],
        "reframed": "mirror",
    },
    "moon_landing_footprint": {
        "prompt": "An astronaut's boot pressing into lunar regolith for the first time. The bootprint is sharp and clear in the grey dust. The lunar module sits nearby, Earth hangs in the black sky.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.3"],
        "reframed": "mirror",
    },
    "deep_space_probe_encounter": {
        "prompt": "A space probe approaching a distant planet or gas giant, its antenna dish pointed back toward a tiny dot of Earth. The planet fills the frame with swirling storms and moons.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": [
            "space_race_events.4",
            "space_race_events.37",
            "space_race_events.45",
            "space_race_events.81",
        ],
    },
    "moon_site_selection": {
        "prompt": "Scientists and engineers gathered around a lunar globe, debating landing site options. Orbital photographs and geological surveys cover the walls. Red pins mark candidate sites. The critical decision of where to plant humanity's flag.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.5", "space_race_events.34"],
        "reframed": "shift 0.2",
    },
    "lunar_base_dome": {
        "prompt": "A permanent lunar base taking shape: inflatable habitat modules connected by pressurized tunnels, a small greenhouse dome, solar panels and communications arrays. Astronauts in suits work outside. Earth visible on the horizon.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.6", "space_race_events.36", "space_race_events.46"],
    },
    # Pending (owner, 2026-12-08): a picture of its own, for a lunar world whose founding event showed another event's picture. Its colony's banner in the Colonies window is a strip of
    # its founding picture (gen_colony_banners.py), so once phase 3 wires this one,
    # test_colony_banners.py fails until that world's strip is chosen again from it.
    "colony_peary": {
        "prompt": "At the left of the frame, rows of solar arrays line the sunlit rim of a crater near the Moon's north pole, catching a Sun that skims along the horizon. Below the rim the crater floor lies in deep black shadow, with a small observatory dome at its edge. The right of the frame is the dark crater floor and the long shadows across grey regolith.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_colony_events.36"],
    },
    # Pending (owner, 2026-12-08): a picture of its own, for a lunar world whose founding event showed another event's picture. Its colony's banner in the Colonies window is a strip of
    # its founding picture (gen_colony_banners.py), so once phase 3 wires this one,
    # test_colony_banners.py fails until that world's strip is chosen again from it.
    "colony_daedalus": {
        "prompt": "At the left of the frame, a large radio telescope dish stands on the floor of a crater on the far side of the Moon, cables running to a small habitat beside it. No Earth in the sky, only dense stars over the crater's ringed walls. The right of the frame is grey crater floor and the distant crater wall under the stars.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_colony_events.39"],
    },
    # Pending (owner, 2026-12-08): a picture of its own, for a lunar world whose founding event showed another event's picture. Its colony's banner in the Colonies window is a strip of
    # its founding picture (gen_colony_banners.py), so once phase 3 wires this one,
    # test_colony_banners.py fails until that world's strip is chosen again from it.
    "colony_imbrium": {
        "prompt": "At the left of the frame, the start of a long electromagnetic launch track, a mass driver, rises gently across the flat grey basalt plain of Mare Imbrium, with a cargo capsule on its rails and a small industrial base beside it. The track runs off toward distant mountains. The right of the frame is the flat plain and the mountains under a black sky with the Earth above the horizon.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_colony_events.40"],
    },
    "mars_dusty_landing": {
        "prompt": "The first crewed Mars landing: a spacecraft touching down in a cloud of red Martian dust, retro-rockets firing. Through the settling dust, the rust-colored landscape of another world emerges. History being made 225 million kilometers from home.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.7", "space_race_events.33"],
        "reframed": "shift 0.2",
    },
    "interstellar_probe_departure": {
        "prompt": "An interstellar probe being released from a space station, its solar sail unfurling like a silver flower. It begins its years-long journey to another star system.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.8"],
        "reframed": "shift 0.2",
    },
    # =========================================================================
    # INTERSTELLAR PROBE RESULTS — 30 unique outcomes (events 601-630)
    # Cat I: Dead Worlds & Data (601-608)
    # =========================================================================
    "probe_scorched_rock": {
        "prompt": "A barren, airless exoplanet scoured by stellar flares. The surface is cracked basalt under a red dwarf's harsh glare, with no atmosphere — just bare stone baked by radiation. Proxima Centauri looms huge and angry in the sky.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.601"],
    },
    "probe_tidally_locked": {
        "prompt": "A tidally locked super-Earth viewed from space: one hemisphere blazing white-hot in permanent daylight, the other in absolute darkness.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.602"],
    },
    "probe_carbon_world": {
        "prompt": "An alien world with a surface of gleaming graphite plains and diamond-studded mountain ranges under a dim, carbon-rich star. The terrain sparkles with silicate-diamond conglomerates. A world made of carbon instead of silicates — utterly unlike Earth.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.603"],
    },
    "probe_iron_world": {
        "prompt": "Bare metallic planet with iron ridges and silver plains reflecting a dim alien star.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.604"],
    },
    "probe_asteroid_belts": {
        "prompt": "Many irregular grey rocks of different sizes float scattered through black space with wide gaps between them, lit hard from one side by a distant small sun, a few large cratered asteroids close in the foreground.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.605"],
    },
    "probe_ice_world": {
        "prompt": "A distant, frozen exoplanet blanketed in exotic nitrogen and carbon monoxide ices, far beyond its star's habitable zone. The surface is smooth and pale, with a tenuous atmosphere that is visibly freezing and falling as snow.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.606"],
    },
    "probe_white_dwarf": {
        "prompt": "The glowing white-hot remnant of a dead star — a white dwarf surrounded by rings of pulverized planetary debris and cooling dust. The shattered remains of worlds that once orbited a living sun.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.607"],
        "reframed": "shift 0.2",
    },
    "probe_superflare": {
        "prompt": "A colossal stellar superflare erupting from a red dwarf star, its plasma arc engulfing the magnetosphere of a nearby planet. The most violent stellar weather event ever recorded at close range — captured by an interstellar probe's instruments.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.608"],
        "reframed": "mirror",
    },

    # Cat II: Astrophysical Wonders (609-615)
    "probe_ringed_planet": {
        "prompt": "A rocky terrestrial planet adorned with a spectacular ring system — the debris of a recently destroyed moon. Backlit by its parent star, the rings shimmer with prismatic beauty.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.609"],
        "reframed": "shift 0.2",
    },
    "probe_volcanic_world": {
        "prompt": "Super-Earth seen from orbit with erupting volcanoes and glowing lava rivers crossing continents.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.610"],
        "reframed": "shift 0.2",
    },
    "probe_magnetic_shield": {
        "prompt": "A small rocky planet orbiting a tempestuous red dwarf, surrounded by brilliant aurora — evidence of an extraordinarily powerful magnetic field deflecting stellar radiation. The magnetosphere glows blue and purple, shielding a thin but precious atmosphere from destruction.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.611"],
        "reframed": "shift 0.2",
    },
    "probe_ocean_world": {
        "prompt": "A planet-wide ocean world seen from orbit — no land, no continents, just a single world-spanning deep blue sea stretching to every horizon under a sky of water vapor clouds.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.612"],
    },
    "probe_geyser_moon": {
        "prompt": "An icy moon orbiting a massive gas giant, venting spectacular geysers of water and ammonia hundreds of kilometers into space. The plumes catch the distant starlight, forming temporary ice crystals that glitter against the gas giant's banded atmosphere.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.613"],
    },
    "probe_hydrocarbon_lakes": {
        "prompt": "A Titan-analog world with thick orange nitrogen-methane atmosphere and dark liquid hydrocarbon lakes reflecting the dim red light of a distant star.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.614"],
    },
    "probe_greenhouse_world": {
        "prompt": "A planet in its star's habitable zone, utterly ruined by runaway greenhouse effect — 450 degrees Celsius under a choking blanket of carbon dioxide. Venus writ large on another world.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.615"],
    },

    # Cat III: Biological Discovery (616-624)
    "probe_biosignatures": {
        "prompt": "A blue-green exoplanet viewed through spectroscopic analysis overlays showing oxygen-methane atmospheric disequilibrium — the unmistakable signature of biological activity. Life confirmed at another star.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.616"],
        "reframed": "shift 0.2",
    },
    "probe_alien_vegetation": {
        "prompt": "False-color imagery from a probe showing an alien continent covered in photosynthetic vegetation — but instead of green, the 'red edge' spectral signature reveals vast plains of dark red and crimson plant-analog organisms harvesting starlight from a red.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.617"],
    },
    "probe_bioluminescence": {
        "prompt": "A tidally locked exoplanet viewed from its night side, with a luminous band of bioluminescent organisms glowing along the terminator — the twilight zone where organisms evolved to create their own light.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.618"],
    },
    "probe_cloud_life": {
        "prompt": "The upper atmosphere of a gas giant, where probe spectroscopy has detected complex organic polymers in impossible ratios — life in the clouds.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.619"],
    },
    "probe_purple_world": {
        "prompt": "An alien world whose continents blaze violet in probe imagery — covered in purple sulfur-metabolizing organisms that blanket the land surface.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.620"],
    },
    "probe_exotic_life": {
        "prompt": "Strange geometric mineral formations near volcanic vents on an alien world, pulsing with thermal gradients — possible non-carbon biochemistry. Life, but not as we know it: silicon-based or sulfur-based organisms that blur the line between geology and biology.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.621"],
    },
    "probe_methane_life": {
        "prompt": "A frigid alien world where liquid methane serves the role of water — and a thriving biosphere has evolved in the cold. Complex organisms breathing, growing, and reproducing at temperatures that would freeze Earth life solid.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.622"],
    },
    "probe_alien_reef": {
        "prompt": "Underwater probe imagery of vast alien reef structures — enormous biological calcium-carbonate formations built by living organisms over geological time.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.623"],
    },
    "probe_alien_mycelium": {
        "prompt": "Overcast planet surface covered by one continuous pale organic mat like giant fungal tissue.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.624"],
    },

    # Cat IV: Intelligence & Tech-signatures (625-630)
    "probe_orbital_debris": {
        "prompt": "A rocky exoplanet surrounded by an unnaturally dense cloud of orbital debris — thousands of artificial objects in decaying orbits. A dead civilization's Kessler syndrome captured by a probe's camera. Satellites, wreckage, and shrapnel choking the sky.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.625"],
        "reframed": "shift 0.2",
    },
    "probe_industrial_atmosphere": {
        "prompt": "Hazy planet wrapped in yellow-gray smog plumes rising from geometric surface industrial complexes.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.626"],
    },
    "probe_nuclear_ruins": {
        "prompt": "Ruined coastal cities on a temperate planet with scorched zones and a faint blue radiation glow.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.627"],
    },
    "probe_radio_signal": {
        "prompt": "A probe's radio antenna array detecting faint, repeating, modulated electromagnetic emissions from a nearby star system — visualized as a signal waveform on the probe's instruments. Not natural. Carrier waves.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.628"],
    },
    "probe_city_lights": {
        "prompt": "High-resolution night-side imagery of an alien planet revealing geometric patterns of artificial light — cities, highways, coastlines traced in the unmistakable signature of electrical illumination. An alien civilization exists, now, at this very moment.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.629"],
    },
    "probe_alien_artifact": {
        "prompt": "At a Lagrange point between two bodies in an alien star system, a probe discovers a small, ancient, manufactured object — an alien artifact of unknown metal alloys, millions of years old.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.630"],
    },

    # =========================================================================
    # SPACE RACE EVENTS — Setbacks & Failures (10-26)
    # =========================================================================
    "launch_pad_explosion": {
        "prompt": "A rocket exploding on the launch pad: a fireball engulfing the launch tower, debris arcing through black smoke. Emergency vehicles racing toward the inferno. Ground crew ducking behind blast shields. The catastrophic price of reaching space.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": [
            "space_race_events.10", "space_race_events.12",
            "space_race_events.16", "space_race_events.70",
        ],
    },
    "mission_delay_hangar": {
        "prompt": "At the left of the frame, a half-built white rocket stands in its steel scaffolding in a vast assembly hall, an open gap in its middle where a stage section is missing, and a small group of engineers in blue work jackets and white hard hats stand at its foot with their backs to us, looking up at it. The right of the frame is the hall's high steel walls and an idle crane hook hanging in hazy light.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": [
            "space_race_events.11", "space_race_events.21",
            "space_race_events.22", "space_race_events.25",
            "space_race_events.75",
        ],
    },
    "deep_space_silence": {
        "prompt": "A mission control room where operators stare at screens showing no signal. A flatlined telemetry display. Coffee cups accumulate. The desperate silence when a distant probe stops talking and billions of dollars of hardware become space junk.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.13"],
    },
    "habitat_breach_alarm": {
        "prompt": "An emergency inside a space habitat: red warning lights flash, crew members rush to seal a hull breach with emergency patches. Air visibly venting. The thin membrane between life and vacuum torn open.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.14"],
        "reframed": "shift 0.2",
    },
    "computer_error_cockpit": {
        "prompt": "A spacecraft cockpit flooded with error messages on every screen. The pilot's hands hover over manual controls, training taking over as automated systems fail. Through the viewport, the wrong trajectory is visible. Minutes to decide.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.15", "space_race_events.23"],
    },
    "crew_medical_crisis": {
        "prompt": "A medical emergency in a spacecraft: a crew member collapsed in microgravity, another performing first aid with the ship's medical kit. Limited supplies, no hospital for millions of kilometers. The vulnerability of humans in space.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.17"],
    },
    # Rendered again 2026-11-21 (s2): the first render had prominent garbled lettering (headlines on the newsroom
    # wall).
    "program_scandal_newsroom": {
        "prompt": "At the left of the frame, a journalist in shirtsleeves sits at a cluttered wooden desk late at night under a green-shaded lamp, leaning over a thick stack of loose papers with a pencil in one hand and a telephone receiver held to his ear with the other. Two colleagues stand just behind his chair, bending to look at the papers. The right of the frame is a dark open office of empty desks and tall windows onto a city at night.",
        "style": "oil painting, contemporary realism, warm lamplight in a dark room",
        "events": ["space_race_events.18", "space_race_events.73", "te_jud_docket_events.7"],
    },
    "sabotage_investigation": {
        "prompt": "Investigators in a rocket assembly building examining a sabotaged component with flashlights and magnifying glasses. Security personnel seal the area. Someone deliberately damaged the spacecraft. Espionage amid the stars.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.19"],
    },
    "rival_space_achievement": {
        "prompt": "A nation's leaders watching a rival country's space achievement broadcast on television screens. Mixed emotions — admiration, envy, urgency, and the sting of being second. The space race as national pride and existential competition.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.20"],
        "reframed": "shift 0.2",
    },
    "budget_hearing_congress": {
        "prompt": "A congressional budget hearing for the space program. An administrator defends the program with models and photographs while skeptical legislators wave cost reports. The perennial battle between the dream of space and the reality of budgets.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.24", "space_race_events.26", "amendment_petition_events.7", "te_demog_wave.4"],
    },

    # =========================================================================
    # SPACE RACE EVENTS — Technical Challenges (31-55)
    # =========================================================================
    "kessler_debris_field": {
        "prompt": "Earth orbit visualized as a deadly debris field: thousands of fragments from destroyed satellites orbiting at lethal velocity. A functioning satellite narrowly dodges debris. The Kessler Syndrome threatening to lock humanity out of orbit.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.31", "space_race_events.47", "repeatable_events.70"],
    },
    "astronaut_candidate_training": {
        "prompt": "Astronaut trainees enduring centrifuge and neutral-buoyancy drills in a bright training complex.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.32", "space_race_events.80"],
    },
    # Rendered again 2026-11-21 (s0): the first render had prominent garbled lettering (wall charts with lettered
    # titles).
    "supply_logistics_planning": {
        "prompt": "At the left of the frame, a logistics officer in a blue work shirt stands in a vast warehouse among towering steel racks of plain white cargo containers, holding a clipboard, while a forklift carries a container toward a loading bay. The right of the frame is the warehouse's far end, an open bay door and a launch tower on a flat plain under a pale sky.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": [
            "space_race_events.105",
            "space_race_events.35",
            "space_race_events.41",
            "space_race_events.49",
            "space_race_events.55",
        ],
    },
    "radiation_hazard_space": {
        "prompt": "At the left of the frame, an astronaut in a white spacesuit floats beside the hull of a small spacecraft, turned toward a blinding white-gold flare of the Sun at the frame's left edge, glowing streams of particles sweeping past them both. The right of the frame is the spacecraft's hull falling into shadow and black space with faint stars.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.40", "space_race_events.44"],
    },
    "mars_communication_room": {
        "prompt": "Mission control waiting for a Mars response: a message sent, twenty minutes of agonizing silence before any reply can arrive. Operators watching clocks, unable to help in real time. The speed of light as a prison wall.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.42"],
    },
    "life_support_biosphere": {
        "prompt": "A closed-loop life support system: plants growing in hydroponic bays, water recyclers humming, algae bioreactors producing oxygen. Engineers monitor every gram of carbon, every liter of water. A miniature Earth, engineered to sustain life indefinitely.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.43"],
    },
    "crew_psychology_isolation": {
        "prompt": "Crew members in a deep-space habitat showing the psychological effects of long isolation: one exercises obsessively, another stares out a viewport, a third reads the same book for the hundredth time. Months from Earth, years from home.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.48"],
    },

    # =========================================================================
    # SPACE RACE EVENTS — Industry & Progress (50-55, 60, 72-76, 83)
    # =========================================================================
    "private_rocket_landing": {
        "prompt": "A private space company's reusable rocket landing on its tail on a drone ship at sea. The company logo prominently displayed. Contrails of steam, perfectly balanced on engine thrust. The commercialization of orbit.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.50"],
    },
    "space_tourism_luxury": {
        "prompt": "Wealthy space tourists floating in a luxury orbital module: champagne in zero-g, Earth visible through panoramic windows. A uniformed crew attends to them. Space travel as the ultimate vacation for the ultra-rich.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.51"],
    },
    "international_station_construction": {
        "prompt": "An international space station under construction: modules from different nations being connected by astronauts from multiple countries. Each nation's flag visible on their module. Cooperation in orbit even as tensions simmer on Earth.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.52", "space_race_events.53", "te_io_events.18"],
    },
    "reentry_fireball": {
        "prompt": "A spacecraft re-entering Earth's atmosphere: surrounded by a sheath of superheated plasma, glowing orange-white against the black of space. The heat shield ablating. The most dangerous phase of any space mission — the burning road home.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.54"],
    },
    "assembly_building_fire": {
        "prompt": "Fire engulfing a rocket assembly building: flames consuming the massive structure, fire trucks surrounding it, personnel evacuating. Months or years of work destroyed in hours. The terrestrial disaster that grounds a space program.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.72"],
        "reframed": "shift 0.2",
    },
    "capsule_seal_failure": {
        "prompt": "At the left of the frame, a conical grey crew capsule sits on a steel test stand in a test hall, its round hatch open and a thin trail of white vapour escaping from a seam in its hull, while engineers in white hard hats stand a few steps back from it, looking at it in silence. The right of the frame is the hall's grey wall, pipes and a large pressure tank in shadow.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.71"],
    },
    "engineering_breakthrough_lab": {
        "prompt": "Engineers celebrating a breakthrough in a lab: a new engine design, a lighter material, a more efficient solar cell. Whiteboards covered in equations, prototypes on benches, the eureka moment that suddenly makes the impossible possible.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["agricultural_diffusion_events.1", "space_race_events.74", "te_fai_events.11", "te_io_events.18"],
    },
    "program_cancelled_empty": {
        "prompt": "An empty space program facility: lights off, equipment covered in dust sheets, a partially built rocket standing alone in a cavernous assembly hall. The dream abandoned, the budget redirected, the engineers scattered.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.76"],
        "reframed": "shift 0.2",
    },
    "mars_orbit_station": {
        # Replaces space_station.dds, a watermarked Creative Commons photograph of
        # the ISS, not a render (#1610). Drawn 2026-11-13 (seed 0).
        "prompt": "At the left of the frame, a crewed station in orbit high above Mars: a few white cylindrical habitat modules joined end to end, two broad dark solar wings, and a small landing craft docked at one end. Below it the rust-red curve of the planet with a thin pale haze along its rim. The right of the frame is open black space with a few faint stars.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.83"],
    },

    # =========================================================================
    # SURVEILLANCE EVENTS
    # =========================================================================
    "whistleblower_documents": {
        "prompt": "A whistleblower in a dimly lit room downloading classified documents onto a USB drive, reflection of screen data visible in their glasses. A decision that will change history — treason or heroism depending on who you ask.",
        "style": "oil painting, chiaroscuro, noir atmosphere",
        "events": ["surveillance_events.1", "society_technology_events.36", "te_fai_events.5"],
    },
    "data_breach_screens": {
        "prompt": "A cybersecurity operations center in crisis: screens flashing red with breach alerts, data flowing out in real time, analysts scrambling to contain the damage. Personal records of millions exposed. The digital Pandora's box opened.",
        "style": "oil painting, chiaroscuro, noir atmosphere",
        "events": ["surveillance_events.2", "surveillance_events.3", "te_fai_events.1"],
    },
    "predictive_policing_ai": {
        "prompt": "A police precinct using predictive algorithms: a wall-mounted screen shows a city map with heat zones of predicted crime. Officers receiving automated patrol assignments. The line between preventing crime and pre-judging citizens.",
        "style": "oil painting, contemporary realism, cool screen light",
        "events": ["surveillance_events.4"],
    },
    "cyber_espionage_network": {
        "prompt": "Dim operations room with analysts at many terminals and a wall of glowing network maps.",
        "style": "oil painting, chiaroscuro, screen glow",
        "events": ["surveillance_events.5", "te_fai_events.4"],
    },
    "surveillance_state_complete": {
        "prompt": "A sterile city street where citizens walk in orderly lines through facial recognition scanning gates. A single large surveillance camera dominates the foreground, its red light glowing. A drone hovers above. Buildings are grey and uniform. Everyone walks with eyes down. Total order, zero privacy.",
        "style": "oil painting, contemporary realism, dystopian",
        "events": ["surveillance_events.100", "te_fai_events.22"],
        "reframed": "shift 0.2",
    },
    # Rendered again 2026-11-21 (s2): the first render had prominent garbled lettering (a held-up sign of near-English
    # words).
    "digital_freedom_secured": {
        "prompt": "At the left of the frame, a young woman stands on the stone steps of a columned building at dusk with both arms raised in celebration, a phone in one hand. Behind her a crowd of young people on the steps embrace and cheer. The right of the frame is the building's pale columns and a warm evening sky.",
        "style": "oil painting, impressionist, bright hopeful light",
        "events": ["surveillance_events.200"],
    },

    # =========================================================================
    # TREATY ARTICLE EVENTS
    # =========================================================================
    "intelligence_sharing_success": {
        "prompt": "At the left of the frame, an intelligence officer in shirtsleeves stands holding up a closed grey folder in a windowless operations room, a few analysts seated at desks under green-shaded lamps turned toward him. The right of the frame is the dim room, rows of grey filing cabinets and reel-to-reel tape machines.",
        "style": "oil painting, academic art, warm interior light",
        "events": ["treaty_article_events.1"],
    },
    "intelligence_dead_drop": {
        "prompt": "A clandestine intelligence exchange: a briefcase left under a park bench at night, a shadowy figure retrieving it while another walks away. Streetlights create pools of light and shadow. The human side of espionage.",
        "style": "oil painting, chiaroscuro, noir atmosphere",
        "events": [
            "international_relations_events.107", "social_tensions_events.18",
            "treaty_article_events.2",
        ],
    },
    "cultural_renaissance_shared": {
        "prompt": "A cultural exchange program in full bloom: an art exhibition featuring works from two allied nations side by side. Visitors from both countries mingling, musicians performing fusion compositions. Culture as the bridge between peoples.",
        "style": "oil painting, impressionist, warm gallery light",
        "events": [
            "treaty_article_events.3",
            "treaty_article_events.11",
            "movement_events_te.3",
        ],
    },
    "nationalist_backlash_flags": {
        "prompt": "A nationalist protest against foreign cultural influence: demonstrators waving national flags and burning foreign goods. Traditional symbols held up against foreign products. The backlash against cultural integration and perceived loss of identity.",
        "style": "oil painting, social realism, dramatic firelight",
        "events": [
            "cultural_hegemony.20", "treaty_article_events.4",
            "treaty_article_events.12", "un_events.34",
        ],
    },
    "military_disarmament_ceremony": {
        "prompt": "At the left of the frame, a long grey missile lies on steel cradles in a bare concrete hangar with its nose cone removed and its panels open, two inspectors in white coats standing beside it and a few officers in plain uniforms with no badges or patches standing stiffly apart with their arms folded. The right of the frame is the empty hangar and a high open door onto grey daylight.",
        "style": "oil painting, academic art, solemn ceremony",
        "events": ["treaty_article_events.5", "treaty_article_events.8"],
    },
    "joint_military_exercises": {
        "prompt": "Joint military exercises between allied nations: troops from different countries training together, their different uniforms and equipment mixing. Camaraderie and professionalism across language barriers. Interoperability as alliance cement.",
        "style": "oil painting, dramatic light, military field",
        "events": ["nuclear_incident.10", "treaty_article_events.6"],
    },
    "education_initiative_school": {
        "prompt": "A school built through international cooperation: children studying from textbooks provided by a foreign ally, a building dedicated with both nations' flags. Education as the long-term investment in peace between peoples.",
        "style": "oil painting, impressionist, warm hopeful light",
        "events": ["treaty_article_events.7"],
    },
    "foreign_security_advisors": {
        "prompt": "Foreign security advisors embedded with local police or military: foreign officers in different uniforms advising local commanders. Maps and communications equipment. The ambiguous presence of foreign handlers — help or control?",
        "style": "oil painting, social realism, military advisory",
        "events": ["treaty_article_events.9"],
    },
    "population_transfer_displacement": {
        "prompt": "A forced population transfer: families being moved across a border with their possessions loaded on carts and trucks. Officials checking names against lists. The bureaucratic machinery of ethnic engineering. Grief and displacement.",
        "style": "oil painting, social realism, somber light",
        "events": ["treaty_article_events.10"],
    },

    # =========================================================================
    # UN EVENTS
    # =========================================================================
    "un_charter_signing": {
        "prompt": "The founding moment of the United Nations: delegates from many nations signing a charter document at a grand ceremony. Flashbulbs pop, flags of the world line the hall.",
        "style": "oil painting, academic art, institutional grandeur",
        "events": ["un_events.1", "un_events.31", "un_events.36"],
    },
    "un_assembly_hall_vote": {
        "prompt": "The UN General Assembly in session: a vast hemispherical hall filled with delegates, voting boards lit up, the Secretary-General at the podium. The theater of international diplomacy where every nation has one voice.",
        "style": "oil painting, academic art, institutional grandeur",
        "events": [
            "un_events.2", "un_events.6", "un_events.11", "un_events.12",
            "un_events.20", "un_mandate.1", "un_mandate.2", "un_vote.1", "un_vote.2",
            "un_vote.3", "nuclear_taboo.2", "un_vote.8", "un_ceasefire.2",
        ],
    },
    "human_rights_declaration": {
        "prompt": "The proclamation of universal human rights: a dignified official reading from a historic document at a podium, delegates from every continent listening. The aspiration that all humans are born free and equal, codified in international law.",
        "style": "oil painting, academic art, institutional grandeur",
        "events": [
            "movement_events_te.4", "movement_events_te.17", "un_events.3",
            "un_events.22", "nuclear_taboo.4",
        ],
        "reframed": "mirror",
    },
    "peacekeeping_deployment": {
        "prompt": "UN peacekeepers in distinctive blue helmets and berets deploying in a conflict zone: armored vehicles painted white, soldiers establishing checkpoints, civilians cautiously emerging. Peace kept at gunpoint by neutral third parties.",
        "style": "oil painting, social realism, conflict zone",
        "events": ["un_events.4", "un_events.102"],
    },
    "sanctions_cargo_inspection": {
        "prompt": "International sanctions enforcement: inspectors boarding a cargo ship at port, customs officers examining manifests against a sanctions list. Containers impounded, shipments blocked. Economic warfare conducted through bureaucracy.",
        "style": "oil painting, contemporary realism, industrial port",
        "events": [
            "international_relations_events.102", "nuclear_loose.3", "nuclear_loose.9",
            "un_events.5", "un_events.15",
        ],
    },
    "humanitarian_camp_tents": {
        "prompt": "A large humanitarian refugee camp: rows of white UNHCR tents stretching to the horizon, aid workers distributing food and medicine, children playing amid the displacement. The massive infrastructure of emergency human compassion.",
        "style": "oil painting, social realism, empathetic light",
        "events": ["un_events.7", "un_events.18", "un_events.101", "un_events.103"],
    },
    "international_court_chamber": {
        "prompt": "The International Court of Justice in session: judges in robes at a raised bench, lawyers presenting arguments with maps and documents. The flags of disputing nations on either side. International law rendered in solemn judicial proceedings.",
        "style": "oil painting, academic art, institutional grandeur",
        "events": ["decolonization_events.61", "resettlement.20", "un_events.8", "un_events.33"],
    },
    "heritage_site_monument": {
        "prompt": "A UNESCO World Heritage Site being preserved: restoration workers carefully cleaning ancient stonework, archaeologists documenting with modern equipment. The intersection of ancient human achievement and modern conservation science.",
        "style": "oil painting, academic art, institutional grandeur",
        "events": ["un_events.9"],
    },
    "nuclear_treaty_signing": {
        # Redrawn 2026-09-27 from this flag-free prompt; the first version showed
        # a US flag.
        "prompt": "Delegates in dark suits signing a treaty at a long table in a wood-panelled hall, pens on paper, photographers with flashbulbs at the edge of the room, a radiation trefoil emblem on the panelled wall behind them.",
        "style": "oil painting, academic art, institutional grandeur",
        "events": ["nuclear_custody.7", "nuclear_custody.11", "un_events.14", "un_events.23"],
    },
    "pandemic_hospital_ward": {
        "prompt": "A global pandemic response: an overwhelmed hospital ward with patients in rows, medical staff in full protective equipment, supply crates from international aid stacked in corridors. The world fighting a common invisible enemy.",
        "style": "oil painting, clinical light, crisis atmosphere",
        "events": ["un_events.16"],
    },
    "climate_assembly_debate": {
        "prompt": "A UN climate change session: delegates debating amid charts showing rising temperatures, sea levels, and emissions. Small island nation representatives plead for their survival. The geopolitics of a warming planet.",
        "style": "oil painting, academic art, institutional urgency",
        "events": ["un_events.17"],
    },
    "space_cooperation_station": {
        "prompt": "Representatives of multiple space agencies gathered around a model of a jointly built space station. Flags of participating nations, technical drawings, handshakes. Space exploration as the cooperative future of humanity.",
        "style": "digital painting, cinematic light, optimistic sci-fi",
        "events": ["un_events.19"],
    },
    "law_of_sea_maritime": {
        "prompt": "A maritime law conference: legal experts examining nautical charts with drawn boundaries, delegations arguing over exclusive economic zones. Ship models on the table. The carving up of the world's oceans by bureaucratic fiat.",
        "style": "oil painting, academic art, institutional grandeur",
        "events": ["un_events.21", "te_seabed.3"],
    },
    # Seabed narrative events (te_seabed.4 to .7): pending, on interim art
    # (a vanilla video, and law_of_sea_maritime for the survey pair).
    "seabed_rich_field": {
        "prompt": "At the left of the frame, engineers in orange work gear on the deck of a mining support ship lean over a steel hopper heaped with black, fist-sized metal nodules, one holding a nodule up to the light. A crane boom and a yellow deep-sea collector hang over the stern. The right of the frame is grey open ocean under low cloud.",
        "style": "oil painting, industrial realism, overcast light",
        "events": ["te_seabed.4"],
    },
    "seabed_tender_lost": {
        "prompt": "At the left of the frame, an empty orange life raft rides a heavy grey swell, still tied to a broken length of ship's rail. A slick of oil spreads on the water around it. The right of the frame is storm cloud and open sea, with a search ship small on the horizon.",
        "style": "oil painting, maritime, dramatic sky",
        "events": ["te_seabed.5"],
    },
    "seabed_survey_ship": {
        "prompt": "At the left of the frame, a white research ship with a tall A-frame on its stern lowers a sampling grab into a calm sea at dawn, a crewman watching the cable. No flag or lettering on the hull. The right of the frame is flat water and a distant mining ship on the horizon.",
        "style": "oil painting, maritime, cool morning light",
        "events": ["te_seabed.6", "te_seabed.7"],
    },
    "seabed_vent_field": {
        "prompt": "At the left of the frame, a deep-sea hydrothermal vent chimney lit by a submersible's floodlight, its black smoke rising, crowded with white crabs, snails and red-tipped tube worms. A furrow cut by a mining collector runs across the sediment toward it. The right of the frame is dark water fading to black.",
        "style": "oil painting, natural history illustration, deep blue darkness",
        "events": ["te_seabed.10"],
    },

    # =========================================================================
    # WONDER EVENTS — Space Elevator (1-7)
    # =========================================================================
    "space_elevator_tether_descending": {
        "prompt": "A space elevator tether descending from the sky: a impossibly thin carbon nanotube cable stretching from ground to geosynchronous orbit, with a climber ascending. The base station is a massive facility.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["wonder_events.1"],
        "reframed": "shift 0.25",
    },
    "space_elevator_structural_alarm": {
        "prompt": "Engineers in the space elevator control room staring at structural stress readings spiking red on their monitors. The tether sways visibly outside the observation deck. Micro-fractures detected. The tallest structure ever built threatening to fail.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["wonder_events.2", "te_orbital_debris.1"],
    },
    "space_elevator_complete": {
        "prompt": "A thin silver ribbon tether rises from a broad offshore platform beside a vast coastal spaceport, climbing straight up into a deep blue sky; several boxy metal cargo capsules are spaced along it, the highest a glinting speck. Seen from above the sea at golden hour.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["wonder_events.3", "wonder_events.4"],
        "reframed": "mirror",
    },
    "kessler_syndrome_threat": {
        "prompt": "The space elevator threatened by Kessler Syndrome: a visualization of orbital debris threatening to sever the tether. Tracking screens show incoming debris clusters. Emergency deflection systems activating. The elevator's greatest vulnerability.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["wonder_events.5"],
    },
    "space_elevator_generation": {
        "prompt": "Children born and raised in the space elevator's orbital station: a school classroom with Earth visible through the floor-window. The first generation that has never lived on the ground. Gravity is something they study, not experience.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["wonder_events.6"],
    },
    "orbital_sovereignty_dispute": {
        "prompt": "Tense diplomatic meeting around a large orbital model while military officers watch from the edges.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["wonder_events.7"],
    },

    # =========================================================================
    # WONDER EVENTS — Orbital Solar Collector (10-15)
    # =========================================================================
    "orbital_solar_first_light": {
        "prompt": "Night over a flat desert: a vast field of dark rectangular receiving antennas spreads across the sand toward a low concrete control building, and a narrow column of pale golden light falls into the center of the field from a single bright star-like point high in the starry sky. A few small figures watch from beside parked trucks.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["wonder_events.10"],
        "reframed": "shift 0.2",
    },
    "solar_beam_misalignment": {
        "prompt": "An orbital solar beam misaligned: the concentrated sunlight striking off-target, scorching a strip of landscape. Fire and smoke where there should be a receiving station. Engineers frantically adjusting orbital mirrors. A weapon disguised as infrastructure.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["wonder_events.11"],
        "reframed": "shift 0.2",
    },
    "solar_power_surplus": {
        "prompt": "Sunlit industrial region powered by giant rectennas, clean factories, and active desalination basins.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["wonder_events.12", "wonder_events.13"],
    },
    "solar_storm_orbital_threat": {
        "prompt": "A coronal mass ejection heading toward the orbital solar collector: the sun erupting, a wall of charged particles racing toward the fragile orbital infrastructure. Operators initiating emergency shutdown procedures. Nature vs. engineering.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["wonder_events.14", "repeatable_events.80"],
    },
    "solar_monopoly_debate": {
        "prompt": "A heated debate about who controls orbital solar power: corporations, governments, and international bodies arguing over the most valuable energy asset ever created. Screens showing power distribution maps. Control of the sun's energy as ultimate power.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["wonder_events.15"],
    },

    # =========================================================================
    # WONDER EVENTS — Orbital Battlestation (20-26)
    # =========================================================================
    "orbital_battlestation_construction": {
        "prompt": "A military orbital platform under construction in Earth orbit: angular, armored, bristling with weapons hardpoints and sensor arrays. Construction crews in military spacecraft work around it. A fortress in the sky. Blue Earth below, black space above.",
        "style": "digital painting, cinematic light, military sci-fi",
        "events": ["wonder_events.20"],
    },
    "orbital_surveillance_earth": {
        "prompt": "Military command deck in orbit viewing Earth below through targeting optics and wide observation windows.",
        "style": "digital painting, cinematic light, military sci-fi",
        "events": ["wonder_events.21"],
    },
    "orbital_peace_deterrence": {
        "prompt": "World leaders in a summit room with a live feed from the orbital battlestation on a large screen. The station's weapons aimed at nothing in particular — the implicit threat sufficient. Peace through the omnipresence of overwhelming force.",
        "style": "oil painting, academic art, diplomatic interior",
        "events": ["wonder_events.22", "wonder_events.25"],
        "reframed": "shift 0.2",
    },
    "orbital_misfire_impact": {
        "prompt": "Fresh impact crater in an urban district with smoke columns and shattered streets.",
        "style": "digital painting, dramatic light, destructive impact",
        "events": ["wonder_events.23"],
        "reframed": "shift 0.2",
    },
    "orbital_arms_race": {
        "prompt": "Seen from high orbit above the curve of the blue Earth, several large boxy armed satellites with long gun barrels and wide solar panels hang far apart from one another, while bright rocket exhaust trails climb up out of the clouds far below.",
        "style": "digital painting, cinematic light, military sci-fi",
        "events": ["wonder_events.24"],
    },
    "asteroid_deflection_heroic": {
        "prompt": "Orbital weapon platform firing at an incoming asteroid, fragments veering away from Earth.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["wonder_events.26"],
    },

    # =========================================================================
    # WONDER EVENTS — Antimatter Facility (30-35)
    # =========================================================================
    "antimatter_containment_glow": {
        "prompt": "An antimatter containment facility: a gleaming, impossibly clean chamber with a tiny glowing speck of antimatter suspended in magnetic fields at the center. The most expensive and dangerous substance ever created. Scientists watch through reinforced windows.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["wonder_events.30", "te_io_events.18"],
        "reframed": "shift 0.2",
    },
    "antimatter_containment_breach": {
        "prompt": "An antimatter containment breach: alarms blaring, magnetic field indicators failing, evacuation in progress. The facility glows ominously. If the containment fails completely, the annihilation will leave a crater. Seconds to prevent catastrophe.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["wonder_events.31", "wonder_events.34"],
        "reframed": "mirror",
    },
    "antimatter_weapons_prototype": {
        "prompt": "Secure lab where officials inspect a tiny containment device inside heavy shielding.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["wonder_events.32"],
        "reframed": "shift 0.2",
    },
    "antimatter_diplomacy_power": {
        "prompt": "A diplomatic summit dominated by the nation that controls antimatter: other nations' delegates deferential, the antimatter nation's representatives confident. A single milligram of antimatter has more energy than a nuclear bomb. Ultimate leverage.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["wonder_events.33"],
    },
    "antimatter_propulsion_drive": {
        "prompt": "An antimatter propulsion drive being tested on a prototype spacecraft: the engine producing a brilliant beam of annihilation energy. The ship accelerates at impossible rates. Interstellar travel suddenly within reach. The ultimate engine.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["wonder_events.35"],
    },

    # =========================================================================
    # WORLD WAR EVENTS
    # =========================================================================
    "ideological_confrontation_speech": {
        "prompt": "A powerful leader delivering a fiery ideological speech to a massive rally. Searchlights cross the sky, banners and flags fill the stadium. The crowd roars. The rhetoric that turns disagreement into existential conflict.",
        "style": "oil painting, dramatic shadows, military painting",
        "events": ["cultural_hegemony.18", "world_war_events.1", "world_war_events.4"],
        "reframed": "shift 0.2",
    },
    "border_skirmish_troops": {
        "prompt": "Infantry trading fire across trenches and barbed wire in cold dawn haze.",
        "style": "oil painting, dramatic shadows, military painting",
        "events": ["world_war_events.2", "world_war_events.31", "te_cfl.3"],
    },
    "diplomatic_crisis_ultimatum": {
        "prompt": "A diplomatic crisis: an ambassador delivering an ultimatum document to a foreign minister. Both men's hands tremble. Behind them, military aides flip through contingency plans. The last moment before the point of no return.",
        "style": "oil painting, dramatic shadows, military painting",
        "events": [
            "irredentism.2", "nuclear_crisis.1", "nuclear_loose.6",
            "world_war_events.3", "nuclear_crisis.23", "te_io_events.2",
        ],
    },
    "world_war_declaration": {
        "prompt": "At the left of the frame, a civilian leader in a dark suit, seen from behind, stands at the head of a long table in a wood-panelled office at night, and a few generals in plain olive uniforms with no badges or patches stand around a large terrain model of hills and rivers on the table, set with small wooden blocks, under a green-shaded lamp. The right of the frame is the dim office, heavy curtained windows and shelves of books.",
        "style": "oil painting, dramatic shadows, military painting",
        "events": ["world_war_events.5"],
    },
    "home_front_factory": {
        "prompt": "Packed wartime factory with workers assembling shells and engines under bright industrial lamps.",
        "style": "oil painting, dramatic shadows, military painting",
        "events": ["world_war_events.10", "te_demog_wave.1", "te_jud_docket_events.5"],
    },
    "strategic_bombing_ruins": {
        "prompt": "A city devastated by strategic bombing: entire blocks reduced to rubble, fires still burning, civilians picking through the ruins. A cathedral standing skeletal against a smoke-filled sky. The deliberate destruction of civilization from the air.",
        "style": "oil painting, dramatic shadows, military painting",
        "events": ["world_war_events.11", "te_aw.1", "te_aw.2"],
    },
    "resistance_underground": {
        "prompt": "An underground resistance cell meeting in a basement: radio transmitter, hidden weapons, forged documents spread on a table. Faces lit by a single bulb. Outside, occupation forces patrol. The secret war behind enemy lines.",
        "style": "oil painting, dramatic shadows, military painting",
        "events": ["world_war_events.12"],
    },
    "war_intervention_decision": {
        "prompt": "At the left of the frame, a civilian minister in a dark suit stands at the corner of a long table in a wood-panelled cabinet room at night, while generals in plain uniforms with no badges or patches sit along the table, turned toward him, under a green-shaded lamp. The right of the frame is the far end of the room, heavy curtained windows and a dark marble fireplace.",
        "style": "oil painting, chiaroscuro, military interior",
        "events": ["world_war_events.20"],
    },
    "war_weariness_homefront": {
        "prompt": "Long ration lines and grieving families in a worn city square during a prolonged war.",
        "style": "oil painting, dramatic shadows, military painting",
        "events": ["decolonization_events.51", "world_war_events.30", "te_demog_wave.3"],
    },
    "peace_conference_grand": {
        "prompt": "A grand peace conference ending a world war: delegations from exhausted nations gathered in an ornate palace. Maps of redrawn borders, terms of surrender, the exhausted relief of peace mixed with the anxiety of what comes next.",
        "style": "oil painting, academic art, grand diplomatic interior",
        "events": ["decolonization_events.62", "te_cfl.12", "world_war_events.100"],
    },
    "regime_change_occupation": {
        "prompt": "Occupation forces overseeing regime change in a defeated nation: new flags being raised, old symbols pulled down, former officials arrested. Citizens watch — some liberated, some defeated. The bitter transformation of a conquered country.",
        "style": "oil painting, dramatic shadows, military painting",
        "events": ["world_war_events.101", "te_occ.1"],
    },
    "reconstruction_aid_delivery": {
        "prompt": "Reconstruction aid arriving in a war-devastated city: trucks loaded with building materials, food, and medicine. Aid workers coordinating with local officials. Rubble being cleared, new foundations poured. Recovery from the ashes of war.",
        "style": "oil painting, social realism, hopeful light",
        "events": ["world_war_events.102"],
    },
    "war_crimes_tribunal": {
        "prompt": "Solemn tribunal chamber with defendants in the dock, judges elevated, and observers packed behind.",
        "style": "oil painting, academic art, institutional gravitas",
        "events": ["world_war_events.103"],
    },
    "post_war_order_map": {
        "prompt": "Diplomats redrawing the map of the world after a great war: new borders, new alliances, new spheres of influence sketched on a giant map. Some nations enlarged, others divided, some erased entirely. The tectonic restructuring of geopolitics.",
        "style": "oil painting, academic art, warm strategic light",
        "events": ["world_war_events.104", "world_war_events.105"],
    },

    # =========================================================================
    # SEPTEMBER 2026 PASS: EVENTS ADDED SINCE THE APRIL PASS
    # Generated and wired 2026-09-27; each picture was chosen from three seeds
    # and checked for flags, lettering and likenesses.
    # =========================================================================
    "missile_launch_crew": {
        "prompt": "Two officers in uniform seated at steel consoles in a cramped underground missile launch control room, banks of toggle switches, dials and indicator lamps, a heavy blast door behind them, red emergency lighting.",
        "style": "oil painting, cold war realism, harsh red light",
        "events": ["nuclear_crisis.100", "nuclear_weapon_events.24"],
    },
    "nuclear_warhead_depot": {
        "prompt": "Soldiers and technicians in white coats standing beside a missile warhead resting on a wheeled steel cradle inside a concrete storage bunker, rows of sealed crates, fluorescent ceiling lights, a heavy vault door.",
        "style": "oil painting, cold war realism, cold fluorescent light",
        "events": ["nuclear_custody.5", "nuclear_taboo.20"],
        "reframed": "shift 0.2",
    },
    "public_observatory_night": {
        "prompt": "Townspeople in coats gathered inside a domed observatory at night, a large brass telescope aimed through the open slit of the dome at a starry sky, an astronomer adjusting the eyepiece.",
        "style": "oil painting, academic art, warm lamplight against deep blue night",
        "events": ["monument_events.8"],
    },
    "stadium_crowd": {
        "prompt": "A packed open-air stadium seen from high in the stands during a football match, tiers of cheering spectators, a green pitch far below, floodlight towers.",
        "style": "oil painting, impressionist, golden late afternoon light",
        "events": ["monument_events.10"],
    },
    "fertilizer_works": {
        "prompt": "An early twentieth-century chemical works, tall riveted steel reaction towers and pipework beside brick sheds and round storage tanks, workers in flat caps and overalls in the foreground.",
        "style": "oil painting, industrial realism, soft grey morning light",
        "events": ["agricultural_diffusion_events.2"],
    },
    "wheat_field_trials": {
        "prompt": "Two agronomists in shirtsleeves kneeling among neat test plots of short-stalked golden wheat heavy with grain, wooden stakes marking the plots, a research station barn in the distance.",
        "style": "oil painting, social realism, warm golden light",
        "events": ["agricultural_diffusion_events.3", "agricultural_diffusion_events.5"],
    },
    "dust_storm_homestead": {
        "prompt": "A towering black dust storm rolling across flat grassland toward a lone wooden farmhouse and windmill, fence posts half-buried in drifted soil, an abandoned plough in the foreground.",
        "style": "oil painting, dramatic realism, ochre and charcoal tones",
        "events": ["resettlement.4"],
    },
    "civil_rights_victory": {
        "prompt": "A jubilant crowd filling the wide stone steps of a low, flat-roofed civic building with a row of square columns, people embracing, hats and scarves thrown in the air.",
        "style": "oil painting, social realism, warm afternoon light",
        "events": ["movement_events_te.200", "movement_events_te.220", "movement_events_te.221"],
    },
    "bomber_base_alert": {
        "prompt": "Ground crews running across a floodlit airfield at night toward a line of parked jet bombers, a siren on a pole and a fuel truck in the foreground, an officer waving them on.",
        "style": "oil painting, cold war realism, harsh floodlight",
        "events": ["nuclear_incident.40"],
    },
    "colonial_flag_lowering": {
        "prompt": "Dusk at a whitewashed colonial governor's residence with a deep veranda, an honour guard standing at attention beside a bare flagpole, a quiet crowd watching from the lawn under palm trees.",
        "style": "oil painting, social realism, fading dusk light",
        "events": [
            "decolonization_events.204", "decolonization_events.206",
            "decolonization_events.400", "decolonization_events.401",
            "te_occ.5",
        ],
    },

    # =========================================================================
    # NOVEMBER 2026: REPLACING THE UNSOURCED PHOTOGRAPHS (#1658)
    # Eighteen pictures added in March 2026 had no entry here and no recorded
    # source; most were stock or press photographs (app logos, the real UN
    # chambers, a real parade, a maker's name on a robot). Events that an
    # existing picture fits were moved to it; these were drawn for the rest.
    # The first eleven keep the old file names, so the events that stay with
    # them need no change.
    # =========================================================================
    "climate_awareness": {
        "prompt": "At the left of the frame, a meteorologist in a cardigan with rolled sleeves stands alone at the low parapet of a weather office's flat roof at dawn, holding a glass thermometer up to the light; a tall wind vane on a thin mast rises behind him. Below the roof a dry brown plain with dead trees stretches away; the right of the frame is the plain fading into an orange heat haze under a pale sky.",
        "style": "oil painting, social realism, hazy dawn light",
        "events": ["environmentalism_events.23"],
    },
    "diplomatic_meeting": {
        "prompt": "At the left of the frame, a trade adviser in a dark suit stands at the end of a long polished mahogany council table, holding up a document bound in plain dark leather as he speaks; ministers in dark suits sit along both sides of the table listening, small down its length. The room has a parquet floor and tall windows hung with heavy cream curtains; the right of the frame is the far end of the table and the curtained windows.",
        "style": "oil painting, academic art, soft afternoon light",
        "events": ["decolonization_events.60", "te_cfl.10", "te_cfl.13", "te_occ.3", "te_sx_events.2"],
    },
    "genetic_engineering": {
        "prompt": "At the left of the frame, a plant scientist in a white coat and rubber gloves kneels in a long glass greenhouse, lifting a young cotton plant from a tray of seedlings to look at its roots. Rows of potted maize and soybean plants on steel benches run into the distance; the right of the frame is the sunlit glass roof and the green rows.",
        "style": "oil painting, realism, bright diffused daylight",
        "events": ["agricultural_diffusion_events.4"],
    },
    "heatwave": {
        "prompt": "At the left of the frame, an old woman farmer in a headscarf and apron stands at the gate of her farmyard, shading her eyes with one hand as she looks up at a sky turning from milky white haze to hard blue, a fierce sun breaking through. The right of the frame is a wide wheat field, its ears pale and drooping in the glare, running to a flat horizon.",
        "style": "oil painting, social realism, harsh white midday light",
        "events": ["environmentalism_events.24"],
    },
    # humanitarian_crisis is retouched (2026-11-18): FLUX drew a second woman
    # cut off at the waist, hanging in the air behind the standpipe. She was
    # painted out (roof, wall and sky rebuilt behind her, a stem put back on the
    # pump), so the picture shows one woman. A render from this prompt undoes it.
    "humanitarian_crisis": {
        "prompt": "At the left of the frame, women in headscarves fill metal pails at a single standpipe on a muddy lane between self-built shacks of brick, timber and corrugated iron, a small child waiting beside them. The right of the frame is the shanty district spreading over low hills toward the distant towers and chimneys of a great city under haze.",
        "style": "oil painting, social realism, hazy afternoon light",
        "events": ["te_demog_wave.9"],
    },
    "industrial_monopoly": {
        "prompt": "At the left of the frame, a heavy-set industrialist in a dark three-piece suit, seen from behind, stands at the tall window of a wood-panelled boardroom with his hands clasped behind his back, looking down on a vast steelworks of blast furnaces, chimneys and rail sidings that stretches to the horizon. The right of the frame is the long boardroom table with empty leather chairs under a brass chandelier.",
        "style": "oil painting, academic art, warm lamplight against a smoky dusk",
        "events": ["amendment_petition_events.4", "extra_law_events.85", "te_pa.1", "te_pa.5", "te_jud_docket_events.3"],
    },
    "industrial_pollution": {
        "prompt": "At the left of the frame, a chemist in a long dark coat crouches on the stony bank below an old stone bridge, filling a glass jar with dark, oily river water. Behind him rise a mining town of soot-blackened brick terraces with grey washing hung between the houses, and colliery headframes and chimneys pouring black smoke. The right of the frame is the black river winding away under a brown sky.",
        "style": "oil painting, industrial realism, smoky overcast light",
        "events": ["environmentalism_events.7"],
    },
    "neural_interface": {
        "prompt": "At the left of the frame, a middle-aged woman sits in an armchair in a quiet apartment at evening, eyes closed and hands resting in her lap, wearing a slim plain white headband with a small soft blue light at the temple. The right of the frame is a tall window onto the lights of the city at dusk and a reading lamp.",
        "style": "digital painting, atmospheric, soft evening light",
        "events": ["modern_election_events.33"],
    },
    "synthetic_crops": {
        "prompt": "At the left of the frame, an old farmer in a flat cap and worn work jacket stands at his wooden fence, seen from the side, looking up at the long, low, windowless white wall of a factory with steel tanks and pipework that stands just across the fence, close behind him. The right of the frame is his ploughed field running away to a pale overcast sky.",
        "style": "oil painting, social realism, cool overcast light",
        "events": ["modern_election_events.34"],
    },
    "trade_embargo": {
        "prompt": "At the left of the frame, a rust-streaked cargo steamer lies idle at anchor outside a harbour, low in the water with its holds closed, gulls on its rail. Inside the breakwater the cranes stand still above empty quays and stacks of unclaimed crates. The right of the frame is grey sea and a low overcast sky.",
        "style": "oil painting, realism, grey overcast light",
        "events": ["international_relations_events.5", "te_sx_events.1"],
    },
    "un_assembly": {
        "prompt": "At the left of the frame, a lone delegate in a dark suit, seen from behind, stands at a plain pale-wood lectern on a low stage, speaking to a vast modern assembly hall that is nearly empty: curved rows of wooden desks sweep away to the right with only a handful of delegates scattered among them. The back wall is tall windows with drawn curtains; soft ceiling lights.",
        "style": "oil painting, academic art, dim institutional light",
        "events": ["un_events.10", "un_events.30", "un_events.32"],
    },
    "enhanced_candidate_rally": {
        "prompt": "At the left of the frame, a tall young woman in a pale grey suit stands at a plain wooden lectern on an outdoor platform, seen from behind and slightly to one side, one hand raised as she speaks. A large crowd fills the town square below her, small with distance; the right of the frame is the crowd and plain stone buildings under a bright spring sky.",
        "style": "oil painting, social realism, bright spring light",
        "events": ["modern_election_events.31"],
    },
    "missile_parade": {
        "prompt": "At the left of the frame, a long olive-green missile lies on a heavy eight-wheeled transporter rolling along a wide grey boulevard, soldiers in plain olive uniforms and steel helmets standing at attention along its sides; more missile transporters follow in a column behind it. The right of the frame is the column receding between plain grey stone buildings under an overcast sky, crowds watching from the pavements.",
        "style": "oil painting, cold war realism, flat grey light",
        "events": ["nuclear_taboo.7", "nuclear_weapon_events.35"],
    },
    "referendum_ballot_count": {
        "prompt": "At the left of the frame, officials in shirtsleeves sort paper ballots into piles on a long trestle table in a school hall, watched closely by two observers in plain blue armbands standing at the table's end; open wooden ballot boxes sit on the floor beside them. The right of the frame is the hall's tall windows and evening light.",
        "style": "oil painting, social realism, warm evening lamplight",
        "events": ["un_referendum.3", "te_culture_merge.4"],
    },
    # Rendered 2026-11-21 (s2): first render (phase 2a review); the missile submarine leg's notice showed
    # missile_launch_crew, a silo's control room, until then.
    "missile_submarine_departure": {
        "prompt": "At the left of the frame, the long black hull of a submarine moves out of a grey harbor before dawn, its tall fin and a few sailors on the deck dark against the water, a small pilot launch pulling away beside it. The right of the frame is the open harbor mouth, a breakwater and a lighthouse under a dim blue sky.",
        "style": "oil painting, cold war realism, cold blue dawn light",
        "events": ["nuclear_weapon_events.36"],
    },
    # A colony at full autonomy rises and our marines hold it (#2064); on a calm Hellas Planitia
    # settlement until now. The event window shows the left half only: a first prompt with the crowd
    # "facing" the marines put the crowd under the text panel on all four seeds, three of them with a
    # lettered sign or plate. This one names both halves. Retouched (the committed DDS is the record; the raw is in
    # ~/flux_runs/originals/): three raised single fingers that read as a rude gesture painted into
    # fists, and faint marks like lettering on the wall at the top left filled.
    "colony_uprising_marines": {
        "prompt": "At the left of the frame, a crowd of colonists in grey work coveralls, shouting and raising their fists, presses up against a short line of armored marines in sand-tan pressure suits with dark visors who hold their rifles across their chests before the sealed doors of the colony council hall, the marines and the crowd face to face, both in the left half of the picture. The right of the frame is the inside of a great pressurized dome, rows of habitat modules and a life-support plant venting steam under the dome's panes, a dusty red Martian sky beyond.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.114"],
    },
    # Colony politics (owner, 2026-12-12): the strike, the breakaway and the retaking had borrowed
    # founding pictures (colony_vesta, colony_olympus_mons, colony_deep_kuiper; offered in #2077).
    # Each is shown on whichever world the event names, so none shows a particular world.
    "colony_workers_strike": {
        "prompt": "At the left of the frame, a group of colony workers in bulky dusty white pressure suits stand idle beside the open outer airlock of a pressure dome, their drills and cutting tools laid down on the grey ground at their feet, a stopped excavator with its scoop resting on the ground behind them. The right of the frame is the curve of the dome's panes and bare grey rocky ground under a black sky.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.96"],
    },
    "colony_council_secession": {
        "prompt": "At the left of the frame, under a great curved transparent dome, a woman in a plain grey colony jumpsuit stands at the end of a long table addressing a council of colonists in the same grey jumpsuits seated along it, seen from behind. The right of the frame is the curved dome panes and, beyond them, a barren rocky plain under a black sky with a few distant habitat modules.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.98"],
    },
    "colony_marines_retake": {
        "prompt": "At the left of the frame, a few armored marines in dark grey pressure suits with rifles stand guard at the open airlock of a colony landing pad, while a small cargo ship settles onto the pad behind them on its landing jets, raising a cloud of grey dust. The right of the frame is the colony's habitat modules with lit windows, silent under a black sky full of stars.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.104"],
    },
    # Drawn 2026-12-18 (owner's go): #2691's events had borrowed pictures. Every site in the system
    # held (.158) showed a station under construction near Earth; the two confederations (.160, .161)
    # showed a colony council voting to secede.
    "solar_system_colonies": {
        "prompt": "At the left of the frame, a mission planner in a plain grey uniform holding a coffee mug stands at a round table, over which floats a glowing blue holographic model of the solar system: the Sun at its centre, thin orbit rings around it, and every planet and many small moons each marked with a bright green point of light. The right of the frame is a dim mission-control room with rows of dark consoles and a wide window onto a night sky.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.158"],
    },
    "colony_lunar_confederation": {
        "prompt": "At the left of the frame, inside a low lunar habitat hall, four colony delegates in work jumpsuits of different plain colours, rust, green, blue and grey, stand around a small round table and join hands over it. The right of the frame is a wide window onto the grey cratered lunar plain with several small domed settlements spread across it, the blue Earth low over the horizon in a black sky.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.160"],
    },
    "colony_mars_confederation": {
        "prompt": "At the left of the frame, delegates of several Martian settlements in dusty pressure suits, helmets under their arms, each suit marked with a different plain coloured band, rust, ochre, green and blue, sit together at a long table in a habitat hall and raise their hands in a vote. The right of the frame is a broad window onto a rust-red plain at dusk with several small domed settlements joined by a long road, a pale blue sunset low on the horizon.",
        "style": "digital painting, cinematic light, hard sci-fi",
        "events": ["space_race_events.161"],
    },
}


# =============================================================================
# Utility Functions
# =============================================================================

def get_event_image(event_id: str) -> tuple:
    """Look up which image key an event uses. Returns (key, image_dict) or (None, None)."""
    for key, img in IMAGES.items():
        if event_id in img["events"]:
            return key, img
    return None, None


def get_all_mapped_events() -> set:
    """Return set of all event IDs that have an image mapping."""
    mapped = set()
    for img in IMAGES.values():
        mapped.update(img["events"])
    return mapped


UNSOURCED_ALLOWLIST = "unsourced_event_pictures.txt"


def load_unsourced_allowlist(path=None) -> set:
    """The picture stems ``check()`` lets stand without a prompt entry: one a
    line in ``unsourced_event_pictures.txt`` beside this file, ``#`` starting a
    comment. Each is a file awaiting the owner's call to delete it (#1773);
    the list is meant to empty out, and a stale line is an error."""
    import os
    if path is None:
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), UNSOURCED_ALLOWLIST)
    if not os.path.isfile(path):
        return set()
    with open(path, encoding="utf-8") as fh:
        return {line.split("#", 1)[0].strip() for line in fh} - {""}


def check(arts=None, on_disk=None, allowlist=None) -> dict:
    """Compare the registry with what the event files actually show.

    ``arts`` is ``event_image_inventory.load(mod_root)`` and ``on_disk`` the set
    of ``gfx/event_pictures/*.dds`` stems; both default to this checkout's
    (git's list of pictures when ``gfx/`` is not checked out). ``allowlist``
    defaults to ``load_unsourced_allowlist()``.

    Errors (the registry is wrong; ``generate_event_images.py --phase update``
    would act on them):
      duplicates  an event listed under two images
      dead        a listed event that is gone, hidden, or a console-only test event
      drift       a listed event whose image exists but which shows something else;
                  phase 3 would silently change the event to the listed image. Fix
                  by moving the ID if the event was re-pointed by hand, or by
                  running phase 3 if the image was just generated
      unregistered["unregistered_picture"]
                  a visible event showing a mod picture that has no entry here, so
                  nothing records where the picture came from. Most of the
                  eighteen found in #1658 looked like stock or press photographs:
                  draw the picture through the pipeline, or point the event at
                  one that has an entry. A plain texture outside
                  gfx/event_pictures/ lands here too, listed by its path, and
                  so does each texture of an event's conditional art (#1773)
      unsourced   a file in gfx/event_pictures/ with no entry here, whether or
                  not anything shows it (#1773: sixty such files shipped, most
                  of them stock or press photographs, some with real flags).
                  Delete it, or give it an entry if the pipeline drew it. The
                  allowlist exempts files awaiting the owner's call
      stale_allowlist
                  an allowlisted stem that has an entry now, or no file: drop
                  the line
    Information:
      pending       images with no .dds yet, and the events waiting for them
      unregistered  the other visible events the registry does not list, by what
                    they show (a registered picture, a vanilla video, conditional art)
    """
    import os
    import event_image_inventory as inv

    mod_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    if arts is None:
        arts = inv.load(mod_root)
    if on_disk is None:
        on_disk = inv.known_pictures(mod_root)
    if allowlist is None:
        allowlist = load_unsourced_allowlist()

    seen: dict[str, str] = {}
    report: dict = {"duplicates": [], "dead": [], "drift": [], "pending": {},
                    "unsourced": sorted(s for s in on_disk if s not in IMAGES and s not in allowlist),
                    "stale_allowlist": sorted(s for s in allowlist if s in IMAGES or s not in on_disk),
                    "unregistered": {"registered_picture": [], "unregistered_picture": [],
                                     "video": [], "conditional": []}}
    for key, img in IMAGES.items():
        if key not in on_disk and img["events"]:
            report["pending"][key] = list(img["events"])
        for eid in img["events"]:
            if eid in seen:
                report["duplicates"].append((eid, seen[eid], key))
            seen[eid] = key
            art = arts.get(eid)
            if art is None or art.hidden or art.debug:
                reason = "missing" if art is None else "hidden" if art.hidden else "debug"
                report["dead"].append((eid, key, reason))
            elif key in on_disk and art.picture != key:
                shows = art.picture or art.kind
                report["drift"].append((eid, key, shows))

    for eid, art in sorted(arts.items()):
        if eid in seen or art.hidden or art.debug or art.kind == "none":
            continue
        if art.kind == "conditional":
            report["unregistered"]["conditional"].append(eid)
            for block in art.blocks:
                texture = block.get("texture")
                if texture is None:
                    continue
                m = inv._PICTURE_RE.match(texture)
                if not (m and m.group(1) in IMAGES):
                    report["unregistered"]["unregistered_picture"].append((eid, texture))
        elif art.kind == "video":
            report["unregistered"]["video"].append(eid)
        elif art.picture in IMAGES:
            report["unregistered"]["registered_picture"].append((eid, art.picture))
        else:
            report["unregistered"]["unregistered_picture"].append(
                (eid, art.picture or art.blocks[0]["texture"]))
    return report


def validate() -> bool:
    """Print ``check()``'s report; True when the registry has no errors."""
    r = check()
    for title, rows in (("DUPLICATE EVENT ASSIGNMENTS", r["duplicates"]),
                        ("LISTED EVENTS THAT ARE GONE, HIDDEN OR DEBUG-ONLY", r["dead"]),
                        ("DRIFT: LISTED UNDER AN IMAGE BUT SHOWING ANOTHER (re-pointed by hand: "
                         "move the ID; image just generated: run --phase update)", r["drift"]),
                        ("FILES IN gfx/event_pictures/ WITH NO PROMPT ENTRY (#1773: delete the file, "
                         "or add its entry if the pipeline drew it)", [(x,) for x in r["unsourced"]]),
                        (f"STALE LINES IN {UNSOURCED_ALLOWLIST} (the picture has an entry now, or no "
                         "file: drop the line)", [(x,) for x in r["stale_allowlist"]])):
        if rows:
            print(f"{title} ({len(rows)}):")
            for row in rows:
                print("  " + " | ".join(str(x) for x in row))
            print()
    if r["pending"]:
        print(f"PENDING IMAGES, no .dds yet ({len(r['pending'])}):")
        for key, events in sorted(r["pending"].items()):
            print(f"  {key}: {', '.join(events)}")
        print()
    un = r["unregistered"]
    print("VISIBLE EVENTS NOT IN THE REGISTRY:")
    print(f"  showing a registered image (add them to its list): {len(un['registered_picture'])}")
    for eid, pic in un["registered_picture"]:
        print(f"    {eid} -> {pic}")
    print(f"  showing a picture with no prompt entry (an error, #1658): "
          f"{len(un['unregistered_picture'])}")
    for eid, pic in un["unregistered_picture"]:
        print(f"    {eid} -> {pic}")
    print(f"  showing a vanilla video: {len(un['video'])}")
    print(f"  with conditional art (phase 3 never touches these): {len(un['conditional'])}")
    allowed = load_unsourced_allowlist()
    if allowed:
        print(f"\nPicture files allowlisted without an entry ({UNSOURCED_ALLOWLIST}, awaiting the "
              f"owner's call to delete them): {len(allowed)}")
    errors = (len(r["duplicates"]) + len(r["dead"]) + len(r["drift"])
              + len(un["unregistered_picture"]) + len(r["unsourced"]) + len(r["stale_allowlist"]))
    print(f"\nImages: {len(IMAGES)}  Listed events: {len(get_all_mapped_events())}  Errors: {errors}")
    return errors == 0


if __name__ == "__main__":
    import sys
    import json

    if "--json" in sys.argv:
        print(json.dumps(IMAGES, indent=2))
    elif "--validate" in sys.argv:
        sys.exit(0 if validate() else 1)
    else:
        print(f"Images defined: {len(IMAGES)}")
        print(f"Events mapped: {len(get_all_mapped_events())}")
        print("\nUse --json for full output, --validate for the registry-vs-files check")
