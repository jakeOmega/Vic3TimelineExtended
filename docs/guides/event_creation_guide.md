# Event Creation Guide

Reference for creating events in the Vic3TimelineExtended mod. Covers boilerplate, style conventions, design principles, and available assets.

## Event Boilerplate

```
namespace_name.N = {
	type = country_event
	placement = ROOT

	title = namespace_name.N.t
	desc = namespace_name.N.d
	flavor = namespace_name.N.f

	event_image = { video = "video_name" }
	on_created_soundeffect = "event:/SFX/UI/Alerts/event_appear"
	icon = "gfx/interface/icons/event_icons/event_default.dds"

	duration = 3
	cooldown = { days = long_modifier_time }

	trigger = { ... }
	immediate = { ... }

	option = {
		name = namespace_name.N.a
		default_option = yes
		...
		ai_chance = { base = 5 }
	}
}
```

**There is no `is_triggered_only` in Victoria 3.** It is a CK3/Imperator keyword; vanilla Vic3 uses it in zero event files, and the engine silently ignores it. A Vic3 event with neither `mean_time_to_happen` nor a `random_events` registration is reachable only through `trigger_event`, so nothing needs to declare it. (`effect_trigger_validity_audit` flags the keyword as an unresolved helper call if you write it anyway. `orphaned_event_audit`'s docstring still says it keys on `is_triggered_only`; the code actually keys on the absence of `mean_time_to_happen`.)

**One `default_option` per event, on an option with no `trigger`.** The default is what a country gets when the event times out, so put it where every recipient can take it. Two defaults that can both be valid for one country leave the choice to a rule nobody has read: `nuclear_weapon_events.18` gave both "Stay the course" (programme countries only) and "Lobby" (everyone) the flag until #806, and now only the lobby has it. A default on a triggered option, alone or as one of a mutually exclusive pair (`nuclear_weapon_events.2`'s `.a` / `.a_incident`), is unverified in game too: nobody has seen whether the engine honors it or falls back to another option (`docs/testing/nuclear-playtest.md`, `docs/testing/un-tooltips-playtest.md`). About thirty older events still carry such pairs. The options' triggers must still cover every recipient between them (`scripting_best_practices.md` § "Event Option Triggers Must Cover the Event's Trigger Surface").

## Available Event Videos

**Mod events overwhelmingly use a still texture, not a video** — 415 mod-authored `.dds` pictures under `gfx/event_pictures/` against about two dozen events on a vanilla video. Prefer reusing an existing picture; the inventory is `git ls-files 'gfx/event_pictures/*'`, and `scripts/image_pipeline/event_image_prompts.py` records the prompt each was generated from.

**A prompt is what was asked for, not what was drawn — look at a picture before reusing it.** `python3 scripts/image_pipeline/contact_sheet.py <name> …` renders a labelled grid (`--event <id> …` shows what events display now). A September 2026 review found generic prompts that came back with India's flag, the US Capitol, Austria's and the EU's flags and two likenesses of a real politician, and about 40 events whose art contradicted their text because it was picked by name or prompt: an abandoned rocket hangar for the UN's dissolution, children in a shelter for a missile crew, a treaty signing for "our protégé was just nuked". Look at the people as well: FLUX can draw a broken figure, and "The Overspill" (`te_demog_wave.9`) shipped a woman cut off at the waist, hanging in the air behind a standpipe, until she was painted out (2026-11-18). Zoom the hands of a crowd too: colonists "raising their fists" (`colony_uprising_marines`, 2026-11-26) drew three hands with one finger up, one plainly a middle finger, and they were painted into fists. Region-prefixed vanilla videos are usually fine anywhere (vanilla itself uses `africa_diplomats_negotiating` and `middleeast_courtroom_upheaval` in global events), but check vanilla's own usage: `europenorthamerica_native_american` appears only in Native American events.

**The player sees the left half of a picture, so its subject goes there** (owner, 2026-11-11). The default event window stretches the picture across its whole frame and lays the text panel over the right side: the left 51% of the picture is seen clear, and the rest fades out behind the description and the options. Measured on a screenshot of `space_race_events.7`, whose lander sits in the middle of `mars_dusty_landing` and is half hidden. The frame is also wider than the picture (about 1120 × 609 against 1700 × 1200), so everything is drawn about 30% wider than it was painted. Where the scene allows, put what the event is about (the lander, the speaker, the burning building) in the left 45% or so, clear of the panel's edge, and let the right half hold sky, crowd or background nobody will miss. The rule holds for a picture you reuse as much as for a new one: one whose subject sits on the right shows the player its background. `python3 scripts/image_pipeline/contact_sheet.py --window <name> …` draws each picture as the window shows it, panel included.

Ways to get the subject there, cheapest first (mirroring and extend-then-crop are the owner's, 2026-11-11):

1. **Say it in the prompt:** open with where the subject stands and close with what fills the right ("At the left of the frame, a rocket ascends on a pillar of flame. The right of the frame is open sky above the crowd."). FLUX follows it: tried on four subjects at three seeds each (#1608, 2026-11-13), the left-placed prompt put the subject clear of the panel in all 12 renders, the original prompt in about 2, and in #1658's batch the subject stood in the left half in nearly all of 64. It lands near 40% of the width, close to the panel's edge, so still check each render with `--window`. It does not carry a second subject along: a factory "across" from the farmer landed under the panel every time, so put everything the event turns on in the left half. Saying so works for one subject: the crowd and the marines of `space_race_events.114`, written as two groups "facing" each other, put the crowd under the panel on all four seeds; written as one group, "face to face, both in the left half of the picture", put the crowd there on all four and the marines too on one (2026-11-26). Render four seeds and expect one.
2. **Mirror it** when the subject came out on the right and nothing in the picture reads wrong reversed (lettering, a flag or emblem, a map or a coastline anyone would know, a clock face, a written page): `python3 scripts/image_pipeline/reframe_event_image.py <name> --mirror`. The astronaut of `orbital_earth_view`, wholly hidden on the right, comes clear this way.
3. **Shift it** when the subject is centered, or cannot be mirrored: `--shift 0.2` extends the picture on the right and crops the same width off the left, so a centered subject lands at 30%. The extension is the picture's right edge reflected, and it lies under the text panel (the tool caps the shift at 0.45 for that reason). The cost is the leftmost strip of the picture. A subject that touches the right edge is doubled by the reflection: mirror that one instead.
4. **Render it again,** or point the event at a picture that already fits.

Both edits work on a picture already in `gfx/event_pictures/` as well as on a fresh render. They write a PNG to look at with `--window` first; naming a `.dds` output replaces the texture (texconv, and a checkout that has `gfx/`). Make each edit once, from the committed picture: a second `--mirror` undoes the first and a second `--shift` adds to it. Then record it on the picture's entry in `event_image_prompts.py` (`"reframed": "mirror"` or `"shift 0.2"`), because rendering the entry again from its prompt brings the subject back where FLUX put it. The sweep of the pictures in use (#1608, 2026-11-13) mirrored 19 and shifted 44.

**Keep the prompt registry in step.** Each entry's `events` list names the events showing that picture. When you point an event at a picture, move its ID to that picture's list (`event_image_prompts.py --validate` lists what's missing); `test_event_image_registry.py` fails when a listed event shows a different picture, because `generate_event_images.py --phase update` would revert it, and when an event shows a picture that has no entry at all, in plain or conditional art. It also fails on a file in `gfx/event_pictures/` that has no entry, whether or not anything shows it: sixty such files once shipped, most of them stock or press photographs (#1773). `scripts/image_pipeline/unsourced_event_pictures.txt` exempts a file awaiting the owner's call to delete it, and fails on a stale line. **Every event picture comes from the pipeline, with its prompt recorded:** most of the eighteen pictures added without one looked like stock and press photographs, with app logos, the real UN chambers and a maker's name on a robot (#1658). New pictures come from `generate_event_images.py`, which needs a local FLUX install — not available on every machine. Add an entry listing its events; it is *pending* until the `.dds` exists, and the events keep interim art meanwhile. Run `--only <key>` with `--phase generate` and then `--phase convert`, look at the result, and only then `--phase update` to wire it.

```
event_image = { texture = "gfx/event_pictures/<name>.dds" }
```

Vanilla videos (`gfx/event_pictures/*.bk2`), usable as `event_image = { video = "<name>" }` — verified against the 1.14.3 install, which carries 74 (`placeholder_event scene` and `public_assasination_test` are engine test assets, excluded):

`africa_animism`, `africa_city_center`, `africa_construction_colony`, `africa_desert_expedition`, `africa_diplomats_negotiating`, `africa_leader_arguing`, `africa_prosperous_farm`, `africa_public_protest`, `africa_soldiers_breaking_protest`, `asia_buddhism`, `asia_confucianism_shinto`, `asia_dead_cattle_poor_harvest`, `asia_factory_accident`, `asia_farmers_market`, `asia_hinduism_sikhism`, `asia_politician_parliament_motion`, `asia_poor_people_moving`, `asia_sepoy_mutiny`, `asia_union_leader`, `asia_westerners_arriving`, `europenorthamerica_american_civil_war`, `europenorthamerica_antarctica`, `europenorthamerica_art_gallery`, `europenorthamerica_before_the_battle`, `europenorthamerica_capitalists_meeting`, `europenorthamerica_gold_prospectors`, `europenorthamerica_judaism`, `europenorthamerica_london_center`, `europenorthamerica_native_american`, `europenorthamerica_opium_smoker`, `europenorthamerica_political_extremism`, `europenorthamerica_rich_and_poor`, `europenorthamerica_russian_serfs`, `europenorthamerica_springtime_of_nations`, `europenorthamerica_sufferage`, `middleeast_battlefield_trenches`, `middleeast_courtroom_upheaval`, `middleeast_engineer_blueprint`, `middleeast_islam`, `middleeast_jungle_expedition`, `middleeast_middleclass_cafe`, `middleeast_oil_derricks`, `middleeast_police_breaking_door`, `middleeast_upperclass_party`, `southamerica_aristocrats`, `southamerica_child_labor`, `southamerica_christianity`, `southamerica_election`, `southamerica_factory_opening`, `southamerica_public_figure_assassination`, `southamerica_slave_chains`, `southamerica_slaves_night`, `southamerica_war_civilians`, `unspecific_airPlane`, `unspecific_airship`, `unspecific_armored_train`, `unspecific_automobile`, `unspecific_devastation`, `unspecific_factory_closed`, `unspecific_fire`, `unspecific_gears_pistons`, `unspecific_iceberg`, `unspecific_military_parade`, `unspecific_naval_battle`, `unspecific_politicians_arguing`, `unspecific_ruler_speaking_to_people`, `unspecific_sick_in_hospital`, `unspecific_signed_contract`, `unspecific_steam_ship`, `unspecific_temperance_movement`, `unspecific_trains`, `unspecific_vandalized_storefront`, `unspecific_whaling`, `unspecific_world_fair`

The name is a media alias from vanilla's `gfx/media_aliases/media_aliases.txt`, not a file name: `ip3_village_school` plays `ip3_villageschool.bk2`, and falls back to another alias for a player without the DLC. `texture_reference_audit` fails CI on a `video` that names no alias and on a `texture` path that names no file.

`event_image` accepts **multiple blocks, each with its own `trigger`** — the first match wins, and an untriggered block at the end is the fallback. Vanilla uses this for religion-gated art (see the seven-way ladder in `ig_petitions.txt`, mirrored by `monument_events.4`); it is the only clean way to picture something whose look depends on game state.

**Every visible event needs one.** The default event window has no fallback art, and the engine emits no warning — an event with no `event_image` renders a magenta missing-texture blob. The only supported alternative is a `gui_window` layout with no image panel plus `left_icon` / `right_icon` portraits (vanilla's `event_window_1char_tabloid`). `event_image_audit` enforces this; see `docs/engine/event_image_report.md`.

## Available Event Icons

Vanilla (1.14.3): `bicorne_hat.dds`, `event_carlist_beret.dds`, `event_default.dds`, `event_election.dds`, `event_fire.dds`, `event_industry.dds`, `event_map.dds`, `event_military.dds`, `event_newspaper.dds`, `event_portrait.dds`, `event_protest.dds`, `event_raiding.dds`, `event_scales.dds`, `event_skull.dds`, `event_trade.dds`, `tutorial_icon.dds`, `waving_flag.dds` (all under `gfx/interface/icons/event_icons/`).

Mod-added: `mushroom_cloud.dds`.

There is **no** `event_diplomacy`, `event_money`, `event_urbanization` or `stock_bag` icon. An earlier version of this list named them, and a missing icon only shows up as a `VFSOpen Error: … not found` line in `debug.log`. Before using an icon not listed here, check it exists with `ls "<vanilla>/game/gfx/interface/icons/event_icons/"`. For city/construction events vanilla uses `event_map.dds` (e.g. `skyscraper_events.txt`).

## IG Approval Modifiers (mod-defined)

For IG reactions to events:
- `ig_approval_positive_modifier` (+3 IG approval) — apply to specific IGs with `every_interest_group { limit = { is_interest_group_type = ig_X } add_modifier = { name = ig_approval_positive_modifier ... } }`
- `ig_approval_negative_modifier` (-3 IG approval)
- `ig_approval_very_negative_modifier` (-5 IG approval)

## On_Actions Wiring for Repeatable Events

To make events fire as part of the yearly event cycle, create a file in `common/on_actions/` with:
```
on_yearly_events = {
	random_events = {
		chance_to_happen = 65
		10 = namespace.N
		12 = namespace.M
	}
}
```
The number before `=` is the relative weight. Higher weight = more likely to be picked when the event pool fires. `chance_to_happen = 65` means 65% chance each year.

## Making an Event Open at Once (Popups)

A player does not see a plain `trigger_event` open. It arrives as a small card in the notification list and waits to be clicked, which is right for flavour and wrong for the answer to something the player just did (a button, a decision) or a milestone. Two switches make an event open as a window straight away. Both need a human recipient to mean anything: an AI answers either way, and a hidden event shows nothing.

- **On the call:** `trigger_event = { id = ns.N popup = yes }`. Vanilla's formation events use it, and it is the idiom most of the mod's popups use (the nuclear events, the banking crash events, `decisions`' `when_taken`, a journal entry outcome's `effect`). It combines with a delay: `trigger_event = { id = ns.N popup = yes days = 7 }`. Guard it with `is_player = yes` or `is_ai = no` where only a human should be asked (`te_monetary_union_effects.txt`).
- **On the event:** `is_popup = yes`, beside `duration`, so the event asks for a window whoever fires it. `minor_events_timelineextended.2` (the Forceful Legislation offer) relies on it alone: `on_law_enactment_started` fires it from an `events = { }` list, which has no place for `popup = yes`. `.6` and `.7` set both switches; `.8` is fired by an effect without `popup = yes`. No note in the repo records an in-game check that the flag alone is enough, so a system that must not drop to a card sets both.

An on_action that has to open an event from its `events = { }` list can instead use `effect = { trigger_event = { id = ns.N popup = yes } }`, as `te_bespoke_formation_dispatcher` does.

**A chain sets it on every link.** An option that fires the next event (the dedication ceremony's style, form and name events) passes its own `popup = yes`; nothing here relies on a popup carrying over to the event its option fires. The Grand Monument dedication chain (`monument_events.2`, `.11`, `.24`, `.25`, `.28`) sets both switches on all five, so a future caller that forgets `popup = yes` still gets a window.

**Spend it sparingly.** A popup interrupts play. Use it for the result of the player's own click, a decision they must make now or a world-historical moment, and leave recurring flavour (the monument anniversaries) and offers they can take up later as cards.

Only the game shows which one a recipient got, so a new popup belongs on the system's play-test list. The state events of the monument chain were the first to rely on `popup = yes` from a state scope (`docs/testing/grand-monuments-ageing-playtest.md`, § Dedicate).

## Localization for Events

- Create a separate file per namespace: `localization/english/<namespace>_l_english.yml`
- Must have `l_english:` header line, UTF-8 BOM encoding, one leading space before each key.
- Required keys per event: `.t` (title), `.d` (description), `.f` (flavor text), `.a`/`.b`/`.c` (option button text).
- **An event's fourth option is `.e`, not `.d`.** `.d`, `.f` and `.t` are the description, flavor and title, so a fourth option named `<event>.d` shares the description's key: the button reads the description, and the second definition of the key is silently dropped. Letter options a, b, c, e, g… (`decolonization_events.13.e`, `.74.e`, `.75.e`). The bare `.d` or `.f` that ends a `first_valid` desc or flavor counts too: `arch_events.2`'s options were `.d` and `.f`. `test_event_option_keys.py` checks every event.
- Conditional descriptions use `_variant` suffix (e.g. `.d_modern`, `.d_tv`, `.d_cyber`).
- Required keys per modifier: `modifier_name:0 "Display Name"`, `modifier_name_desc:0 "Tooltip description."`

## Event Localization Style Guide (Based on Vanilla Conventions)

**`loc_style_guide.md` governs the voice** (plain and particular, no closing kicker, no detail a game could contradict, varied flavor forms). Where this section and that guide differ, that guide wins; this section keeps the per-key conventions.

The following patterns are derived from analysis of 40+ vanilla events across `events_l_english.yml`, `ip2`/`ip3`/`ip4` DLC packs, and `sphere_of_influence` content. **Follow these conventions** so mod events feel consistent with the base game.

### Titles (`.t`)
- **Short and evocative** — typically 2–5 words. Titles are noun phrases, metaphors, or pithy labels, not full sentences.
- **Flavor over mechanics.** Titles hint at the theme without naming specific gameplay effects. "Eye of the Needle" (religion vs industry), "These Dark Satanic Mills" (rural vs industrial), "Pie in the Sky" (devout vs unions).
- **Literary or idiomatic references** are common: biblical phrases, proverbs, famous quotes, cultural allusions. "All Hitherto Existing Society", "Workers of the World", "If You Want Peace".
- **Dynamic titles** using scope interpolation are acceptable for country-specific or character-specific events: `"The [SCOPE.sCountry('owner_country_scope').GetAdjective] Dream"`, `"[SCOPE.gsInterestGroup('ig_on_the_edge').GetName] Have Demands!"`.
- **No trailing punctuation** unless it's an exclamation for dramatic effect ("Gold Rush!", "Bring our Boys Home!").
- **Capitalization:** Title Case for all significant words.

### Descriptions (`.d`)
- **Concise, factual, and in-world.** Descriptions present the situation to the player in 1–3 sentences. They explain *what is happening* and *who is involved* — never reveal mechanical effects or tell the player what to think.
- **Third-person narration** from the government's perspective. The player is the government; NPCs "approach", "petition", "demand", "express concern", etc.
- **Heavy use of scope references** to name IGs, characters, states, countries, and laws dynamically: `[SCOPE.gsInterestGroup('landowners_ig').GetName]`, `[SCOPE.sCharacter('leader').GetFullName]`, `[ROOT.GetCountry.GetAdjectiveNoFormatting]`.
- **Gender-neutral character references** use the engine's pronoun functions: `[SCOPE.sCharacter('X').GetSheHe]`, `[SCOPE.sCharacter('X').GetHerHis]`, `[SCOPE.sCharacter('X').GetHerselfHimself]`.
- **No formatting codes** in descriptions (no `#bold`, `#italic`, `#R`, etc.). Descriptions are plain text with scope interpolation only.
- **Exceptions:**
  - `#N` (newline with emphasis) for mechanical warnings in DLC events.
  - `#G`/`#R`/`#b` for **mechanical thresholds or required actions** — e.g. `#G 2/3 supermajority#!` to highlight a vote threshold, or `#b [concept_migration_pull]#!` to flag a required setup action. Reference: `un_vote.*.d_expulsion*`. Use only when the highlighted text names a number, threshold, or action the player must understand to choose between options — not for decorative emphasis.
  - `#v` is the engine's **value-formatting convention** (e.g. `#v [SCOPE.…ScriptValue('temperature_anomaly_display')]#! °C`) and is NOT a `#bold`-style color code. It is always permitted where a live numeric value is displayed inside a description. Reference: `environmentalism_events.*.d`.
- **Typical length:** 1–3 sentences (30–80 words). Shorter is better. Let the flavor text carry the literary weight.

### Flavor Text (`.f`)
- **Literary, atmospheric, and character-driven.** Flavor text is the creative writing showcase of the event. It sets mood and humanizes the situation. It is not a place to summarize what happened — the description (.d) is where the player learns the facts. Flavor text exists to give that situation texture and a human grain.
- **Typical length:** 3–8 sentences, roughly 50–150 words. Shorter is not better. Flavor text below this range reads as a news ticker and wastes the slot.
- **Choose the form each time; the two-voice exchange is not the default** (owner, 2026-11-09). 44% of the mod's flavor texts are a back-and-forth between two unnamed voices ending on a dry last line, and whole chains are nothing else, so they read as one text. `loc_style_guide.md` § "Flavor text: vary the form" lists the forms (one voice, a document, a scene without speech, several voices, a real quotation, a list, an exchange) and the rule: no form takes more than a third of a chain. `python3 scripts/analysis/flavor_forms.py <namespace>` prints a chain's mix.
- **Dialogue conventions:**
  - Multiple speakers are separated by `\n\n` (paragraph breaks).
  - Speakers are almost never named — they are anonymous voices (a farmer, a politician, a soldier, a shopkeeper). This lets the text feel universal rather than character-specific.
  - Dialogue captures the *emotional tone* of the affected faction — arrogant industrialists, pious clergy, cynical soldiers, earnest workers.
- **Narrative vignettes** are the second common form: short prose scenes anchored in a specific perspective — what a participant or witness sees, hears, or feels in a particular place at a particular moment. A vignette needs a viewpoint, not just an account of events. Written in present or past tense with vivid sensory detail.
- **Famous quotes or literary epigraphs** are occasionally used, attributed with `— Author Name` (em-dash). A genuine, historically attributed quote may stand alone as the entire flavor text without satisfying the 50–150 word guideline — the quote *is* the flavor. This is the only sanctioned single-line flavor form; invented aphorisms do not qualify. Reference: `nuclear_weapon_events.10.f_world_first` ("Now I am become Death, the destroyer of worlds." — Oppenheimer). Use sparingly; if you cannot name the historical author, write dialogue or vignette instead.
- **Anti-patterns to avoid:**
  - **Two-line reportage.** "X happened. Then Y happened." compressed to a single visual line is the most common failure mode. It can technically clear the length minimum if the sentences are long enough, but it reads as a wire summary, not flavor. If the prose could appear unchanged in a newspaper headline rundown, it isn't doing the job of flavor text.
  - **Subject-less observation.** Sentences that describe events from no one's vantage point ("The march filled six city blocks. The police stopped counting heads.") read as sterile reportage. Anchor in a perspective — even an unnamed bystander, organiser, officer, journalist, or letter-writer. This is the "show, don't tell" principle from the General Tone section, applied to flavor specifically.
  - **Formulaic repetition across a chain.** Even if individual entries pass on their own, a chain whose events share one form reads as monotonous. Vary the forms across a chain (`loc_style_guide.md` § "Flavor text: vary the form"), and vary how they end: a closing line built to land, on every event, is the commonest sameness of all (§ "No kicker").
  - **One faith's scene in an event any country gets.** A priest, a pew, a sermon or "Father" read wrong in Singapore ("The Old Rules", `society_technology_events.4`, 2026-11-08). Write the scene with no named faith (a family elder, a matchmaker, a house of worship), or gate the faith's version in a `first_valid` on `religion = { has_discrimination_trait = heritage_christian }` (or `heritage_islamic`, `heritage_dharmic`, …) with a neutral default last. `religious_revival_events.1` shows the ladder. A heritage trait covers a family of faiths, and `heritage_dharmic` is not Hindu: it also holds the Buddhist faiths and Sikhism, so a scene of one faith (gurus and caste, a bishop) is gated on that faith, `country_has_state_religion = rel:hindu`, and the trait is kept for a scene the whole family shares (2026-11-12). The cases #1531 listed were written without a named faith or gated in the rewrite of #1539. `faith_scene_audit` (in CI) now holds events to this: it flags a text with a faith's word in it wherever the gates around its key leave a state religion the word does not fit. It reads the event's `trigger`, an option's `trigger`, a `triggered_desc`'s `trigger` and the `limit` of an `if`, in the country's scope (`owner = { }` in a state event), and a scripted trigger made of religion tests. A culture, a country tag or a variable is not a religion gate, and neither is a gate on whatever fires the event: such a text takes `# REVIEWED YYYY-MM-DD (faith_scene): why` trailing on its loc line. `python3 faith_scene_audit.py --explain <key>` shows the gate it read.
- **Attributed fictional quotes with random character names:** For events where dialogue is attributed to a role (scientist, commander, engineer), use `create_character` in `immediate` to generate a culturally-appropriate character name, then `kill_character` in `after` to clean up. This gives each event a unique, culture-matching name without reusing existing game characters. Pattern:
  - **Script:**
    ```
    immediate = {
        create_character = {
            save_scope_as = flavor_speaker
            on_created = {
                place_character_in_void = 6
            }
        }
    }
    after = {
        hidden_effect = {
            if = {
                limit = { exists = scope:flavor_speaker }
                scope:flavor_speaker = { kill_character = { hidden = yes } }
            }
        }
    }
    ```
  - **Loc:** `"\"Quoted dialogue text.\"\n\n— [SCOPE.sCharacter('flavor_speaker').GetFullNameNoFormatting], Role Title"`
  - Example: `"\"The geysers are how we found the ocean.\"\n\n— [SCOPE.sCharacter('flavor_speaker').GetFullNameNoFormatting], Subsurface Exploration Lead"`
  - Use `GetFullNameNoFormatting` instead of `GetFullName` so the character name is plain text (not a tooltipable link to a throwaway character).
  - **CRITICAL: `place_character_in_void = 6`** — Without this, the engine's periodic character pruning (~monthly) garbage-collects roleless characters while the event is still open. The flavor text name disappears after ~20-25 days. `place_character_in_void = N` moves the character to a protected pool for N months, keeping it accessible via `scope:flavor_speaker` and exempt from pruning. The `kill_character` in `after` still cleans up immediately when the player picks an option.
  - **Guard with `exists = scope:flavor_speaker`** — If the player never responds (auto-resolved at `duration`), or if the character is somehow already gone, the guard prevents "Event target link 'scope' returned an invalid object" errors.
  - The em-dash (`—`) followed by the scoped name and role title matches vanilla's attributed-quote convention while adding cultural authenticity.
  - **Do NOT use `random_scope_character`** — countries have few characters (generals, politicians), so the same name would appear across many events.
- **Formatting in flavor text:** `#bold text#!` for emphasis, `#italic text#!` for italics, `\n` / `\n\n` for line/paragraph breaks. Used sparingly.
- **Tone:** varied. Dry and ironic is one register; a text can as well be angry, proud, frightened, tired or formal. Most events are not funny, and their flavor is not either.

### Option Text (`.a`, `.b`, `.c`, etc.)
- **Short, punchy, and in the voice of the player/ruler.** Option text is what the player "says" when choosing. This is the one slot where a light or exclaiming tone belongs, as in the base game's "Thank goodness for quick-thinking engineers!"; lean flat before quippy, and give a grave event grave options (owner, 2026-11-09; `loc_style_guide.md` § Events).
- **Typical length:** 5–15 words. One sentence or a short phrase. Never more than two sentences.
- **Common patterns:**
  - Declarative statements of policy: "Capital drives progress." / "Workers deserve the fruits of their labor."
  - Commands or directives: "Spread the word!" / "Crack down hard!"
  - Concessive or diplomatic: "We shall address their grievances."
  - Dismissive or defiant: "What an utterly ludicrous idea." / "Not our business."
  - Resigned reactions (for forced events): "Unfortunate." / "Blast!" / "A terrible shame."
- **NO mechanical language.** Option text never says things like "Gain +5 prestige".
- **Dynamic references** to IGs, characters, and countries are common.
- **Each option should have a distinct voice** — one aggressive, one moderate, one cautious, etc.
- **Tooltip text** (`.a.tt`, `.b.tt`) is used sparingly for extra mechanical clarification.
- **An option that sounds like it does something must say what it does — and what it doesn't.** `un_vote.3`'s "Refuse to comply." read as a way out of a passed resolution; for a mandate, sanctions or a condemnation it was a denunciation with costs that changed nothing about the decision. When one option means different things by case, give it a name per case (`name = { trigger = { … } text = … }`, first match wins) and lead its effects with a one-line `custom_tooltip` saying what it does and doesn't change.
- **A variable change is invisible unless you say it.** `change_variable` / `set_variable` render nothing in the option tooltip, so an option that moves a number the UI shows (a journal entry's command reliability, crew strain, credibility) reads as doing less than it does. `nuclear_incident.40`'s "fix the procedure" showed a 60-day expense and nothing else; its +3 command reliability was silent. Wrap the write and name the change in the words the UI uses: `custom_tooltip = { text = nd_tt_reliability_up_3 change_variable = { … } clamp_variable = { … } }` → "#v Command reliability#! rises by #G 3#! …". If the variable drifts back (reliability returns a quarter of the way to its target each month), say so rather than imply permanence. `silent_variable_audit` (`docs/engine/silent_variable_report.md`, `--strict` in CI) flags a displayed variable written outside any tooltip.
- **Show a blocked option greyed, not hidden, when the player should know the road exists, and mark it `highlighted_option = yes`.** An option's `trigger` alone hides it when false; add `show_as_unavailable = { always = yes }` and it shows greyed. The engine prints an option's conditions only on a highlighted option (vanilla highlights 25 of its 31 greyed options, and 43 of the 44 options that put a `custom_tooltip` in their trigger). Seen in game in `monument_events.2` and `.11` (2026-10-18):
  - **Greyed and highlighted:** "This option is unavailable because:" with the failing conditions crossed.
  - **Available and highlighted:** "This option is available because:" followed by the option's effects, not its conditions.
  - **Plain:** no conditions at all, greyed or not.
  - **Bare scripted triggers:** a gate written as `owner = { <scripted trigger> = yes }` draws nothing even when greyed. Whether a native trigger inside `owner = { }` draws its own line is untested.

  So write each gate as a `custom_tooltip = { text = <reason> <trigger> }`, outside any scope change (the greyed case). Repeat the reason as the option's first effect (the offered case): `owner = { custom_tooltip = <reason> }`, behind `if = { limit = { <the same gates> } … }` when the option can be greyed, so a greyed option never claims a reason it doesn't meet. In a state event, effect lines in the state's scope are listed under the state's name once there are two of them. A reason there read as an effect of the state ("Tunisia • One of our primary cultures speaks…"), hence the owner's scope. That this keeps the reason out from under the state's name is untested as of 2026-10-18 (`docs/testing/grand-monuments-signatures-playtest.md`, Event text). Splice names into the reason (`$law_monarchy$`, `$romanticism$`, `$language_group_romance$`). Vanilla `balkan_wars.9.c` (plain) gives its reason only as an effect. `test_grand_monument_registry.OptionReasonTests` holds the monument events to all of this.

### General Tone and Voice
- **Formal but not archaic.** The writing should feel polished and professional, suitable for a game spanning 1836 to the 2030s. Use language that is timeless where possible.
- **Modern language is preferred over archaic language** to avoid immersion-breaking anachronisms. For example, use "scientists" not "natural philosophers", since the mod's events often fire in the 20th–21st century. When referencing specific technologies, use the appropriate era's terminology.
- **Political and class-conscious.** Events frequently frame situations through the lens of class conflict, political ideology, national identity, and institutional power — the core themes of Victoria 3.
- **Show, don't tell.** Events present situations and let the player interpret them. Descriptions don't editorialize, and flavor text grounds events in a perspective rather than narrating them from nowhere.
- **Dark humor and irony** are staples.
- **No modern anachronisms in tone** (no slang, no internet-speak), but the writing should be accessible to modern readers.
- **Avoid dichotomous and epigrammatic styles.** Two common failure modes that read as authored rather than observed:
  - **Dichotomous framing** sets up a clean "on the one hand X, on the other hand Y" or "some say A, others B" structure. It reads as a debate-club summary rather than a situation. People living through an event don't experience it as a balanced two-sided dilemma — they experience it from inside one perspective with the other side as an obstacle, irritant, or absence. If you find yourself writing a balanced pro/con paragraph in flavor or description, rewrite from one specific viewpoint (a worker, a clerk, a soldier) and let the other side appear only as it intrudes on that perspective.
  - **Epigrammatic writing** packs every sentence into a pithy, aphoristic, quotable form ("Bread today, freedom tomorrow." / "Capital flows where conscience cannot follow."). Occasional epigrams are fine — vanilla uses attributed historical quotes as flavor — but stringing them back-to-back reads as a slogan generator rather than text. Aphorisms work because of contrast with surrounding ordinary prose; without the contrast they wear thin within two sentences. If multiple sentences in a row sound like they could be embroidered on a banner, rewrite the connective tissue as plain observation or dialogue.

## Event Design Guidelines

### Option Tradeoff Principles
- **The one rule is non-domination.** Across the options available in a given situation, no option may be *strictly dominated* by another. Equivalently: every option must be the best choice for *some* plausible player — some situation, goal, or resource state. If an option is never anyone's best choice (another option beats it on every axis a player could care about), it is not a real option; cut it or buff it into its own niche. This is NOT "force every option to have a tradeoff" and NOT "every passive option must have a benefit" — those are the two common misreadings.
- **Domination is about the whole outcome vs. player goals — not "mixed vs. pure" or "upside vs. downside."** A pure-downside option can be correct; a mixed option can be dominated. Worked example: option A loses an *enormous* amount of money and grants a *tiny* amount of authority; option B loses a *tiny* amount of money and nothing else. B dominates A — nobody who can take B would prefer A — even though B is pure-downside and A is "mixed," because A's authority sliver is far too small to justify its cost. So "A has a benefit and B doesn't" is irrelevant; what matters is whether each option wins for *somebody*.
- **A pure-upside or pure-downside option is fine** as long as it isn't dominated. To test a pair of options, ask whether there is a player state (high vs. low radicals, flush vs. broke treasury, particular laws/goals) under which *each* would be chosen. If both directions have a winner, neither dominates — keep both. Conditional options (gated by `trigger = { has_law/has_variable/... }`) are not "always available," so they neither dominate nor are dominated by the ungated default; only compare options actually offered together.
- **Outcome direction must match the setup.** The pop direction (loyalists vs radicals) and modifier direction (beneficial vs costly) of an option should match the in-fiction reception of that choice given the event's premise. An option that nets loyalists in the strata most aggrieved by the event's premise is a *coherence* bug even if it's competitive on balance — e.g., during an unpopular war, "let the peace rally proceed" giving lower-strata loyalists implies the underlying anger was satisfied by being heard, when nothing about the war actually changed. Re-anchor the trigger (gate on `is_at_war = yes`?) or flip the offending pop direction.
- **An accident's options each pay a loss; none pays out legitimacy.** In an event about a disaster the government caused (a misfire, a breach, a beam off target), every answer should leave the country worse off than if it had never happened, and the options differ in *which* loss they take: treasury and prestige for owning it, legitimacy for covering it up, military strength or officers' trust for blaming the command. A +10 or +15 `country_legitimacy_base_add` on the "responsible" option made three such events net gains (Misfire from Orbit, The Annihilation Incident, When the Magnets Failed, plus Off Target; fixed 2026-12-08). Pay a one-off bill with `add_treasury = { value = sv_treasury_event_small multiply = -1 }`, not a `country_expenses_add` modifier. A text that promises a cost ("at the cost of public trust") needs a field that charges it. A natural hazard whose safe answer costs real output (`wonder_events.14`) is not this case.
- **A passive "do nothing" option may be pure-downside** (e.g. a legitimacy hit with no offset) and still be legitimate — it is the "pay nothing else, accept this consequence" lane, chosen by players who cannot afford the alternatives' costs (radicalization, treasury drain, IG anger). It is a bug only when a strictly-better *always-available* option exists. Likewise, an ambitious option needs no explicit cost unless its absence would let it dominate the alternatives.
- **Single-option events** (forced crises) are acceptable.
- **Option text does NOT need to spell out the tradeoff.** Keep button text thematic and concise.

### Tell Every Country the Event Affects
Before writing an event, decision, button or journal entry outcome, list every country it changes, not only the one that decides, and give each a way to hear of it (owner, 2026-11-10, widened 2026-12-30). The tooltip the deciding country reads reaches nobody else, and most effects on another country post nothing themselves.
- **A major change gets an event of its own.** Major means the country is founded, released, merged or renamed, changes government, has its laws replaced, gains or loses land, is drawn into a war, loses buildings, or carries a penalty for years. Send it to the country that exists afterward, so a player whose country has become another one is told what it now is and why. The miss that widened this rule: in the 1946 start a player became West Germany and nothing said so.
- **A smaller change gets a `post_notification`** that says who acted and what changed: a small or welcome modifier, a one-off payment, a claim pressed or given to a third party. `decolonization_events.17` is the pattern: the neighbor hears of a pressed claim and of each mediation ruling (`decol_border_*_notice`).
- **What needs neither:** a relations change alone, and anything the country isn't meant to know, such as a covert operation it hasn't discovered.

How to write one (a single option that runs nothing, naming the actor, not telling a country twice): `docs/guides/scripting_best_practices.md` § "An Effect That Changes Another Country Tells That Country". No audit looks for a missing one, so check by hand.

### Agency and System Coherence
Two rules that `event_context_audit` (`docs/engine/event_context_report.md`) checks for on every `/reload` and in CI:
- **Never tell a country it did something it did not choose.** An event that reaches country R from a pulse, a journal-entry tick or *another country's* option must not say "our campaign", "our agents", "our military expansion". Either R chose it (the event follows R's own option, decision, button or law), or the premise is true in game state (e.g. R really runs a covert operation against the other country), or the text describes the *other* country's action: "[A] accuses us of…", "[A] has launched…". The canonical bug was `international_relations_events.4` → `.106`: A's random event claimed rival B was running a disinformation campaign, and if A retaliated, B was told "[A] has answered **our** information campaign" and fined for it.
- **Don't let an event pick another country, say that country acted, and then punish it.** When the event itself chooses X in `immediate` (`random_country`, `random_rival_country`, …), a follow-up event, relation hit or modifier landing on X is fine only if it follows from the *recipient's* choice, narrated as the recipient's action (we embargo them → "[A] has embargoed us"). If the premise is X's action, tie it to real state or give X the choice first.
- **An event about a mod system must read that system.** A spy caught, a bank run, a space milestone, a nuclear standoff, a UN vote: if a mod system models it, the event either gates on the system's state (its JE, variables, game rule), or it is the explicit *disabled-rule fallback* (`has_game_rule = <system>_disabled`, as `international_relations_events.6`/`.7` are). A free-running flavour event that narrates the system's outcome can contradict it.

Suppress an intentional flag with a check-tagged comment anywhere inside the event block (conventionally its own line under the opening brace): `# REVIEWED YYYY-MM-DD (unchosen_self_action): rationale`. A tag that stops matching a flag — the event got fixed — fails `--strict` until it is deleted.

**The precursor pattern ("the actor chooses first").** When a story needs country X to have acted against country A, fire a *precursor* event on X that offers the act, and fire A's event only from X's "act" option. The mod's worked examples are the rival-choice chains of the event-agency work (#427), for instance `international_relations_events.202` → `.4` → `.106`, `banking_cycle_events.68` → `.45` → `.69`, `movement_events_te.17` → `.4` and `decolonization_events.61` → `.6`. The mechanics:
- **Pool slot.** The precursor takes the pool slot the victim's event used. One shared scripted trigger picks the victim for both the pool entry and the precursor's `immediate`: the victim event's old trigger, rewritten from the actor's side. Scale the pool weight by the AI's chance of acting (old weight ÷ P(act)), so the chain keeps its frequency.
- **Saved scopes.** The precursor saves both countries under the names the follow-up loc already reads. Saved scopes survive a delayed `trigger_event` (`days = 3`), and a chain may carry them through several events (pulse → `.68` → `.45` → `.69`).
- **The victim event.** It becomes triggered-only. Its trigger is `exists = scope:<actor>` plus any system gate, and it no longer does its own `random_country` pick.
- **Cooldowns become variables.** An event `cooldown` on the victim event becomes a timed variable, because the precursor's pick can read a variable but not a cooldown. Set it in the precursor's `immediate` (as the decolonization chains do), so it holds from the moment the actor is asked, whatever they answer. Setting it in the victim event's `immediate` lets two actors pick the same victim inside the delay. "Decline" sets a short variable of its own, so the precursor doesn't re-ask next month.
- **Decline is the default.** Events auto-resolve to `default_option` at `duration`, so a human who lets a precursor lapse must not end up taking the aggressive act. Keep the AI weights on the act.
- **Real decisions.** The "act" option carries a real cost or benefit for the actor; the decline option is always available.
- **Covert-shaped stories.** With covert warfare enabled, the actor's choice *is* launching the covert operation, and the defender hears of it only through `covert_warfare.3` (caught, when it runs a covert service of its own) and `covert_warfare.2` (exposed). Never gate a defender-side event on a *live* covert pact: that reveals an operation the detection system exists to hide. These chains are covert-disabled fallbacks (`has_game_rule = covert_warfare_disabled` on the precursor, the victim event and the pool entry).
- **Tagging answer events.** `event_context_audit` still flags an answer event such as `.106` ("[A] has answered our campaign") as `unchosen_self_action`: its dispatch sits inside a `scope:` switch, so the graph can't see that the actor chose. Tag it with a rationale naming the precursor.

### Verifying Option Balance

`dominated_option_audit` (CI and every reload) fails on an option that another option of the same event matches or beats on every count: loyalists, radicals, space race progress, relations, infamy, plain treasury sums and modifier fields. It compares only options whose remaining effects are identical, so it misses anything subtler. An option left worse on purpose takes `# REVIEWED YYYY-MM-DD (dominated_option): why` inside it.

For the subtler cases the mod state server has an `/event-balance` family of endpoints. They run only when asked, and count the signs of modifier fields, never amounts, loyalists or progress.

**What it does.** Walks each option's body (descending into `if`/`else_if`, `random_list`, `every_*`/`ordered_*`/`random_*` scope iterators, scope-change keys like `je:je_X` / `ig:ig_X` / `s:STATE_X`, `custom_tooltip`, `hidden_effect`). For every `add_modifier` and `add_enactment_modifier` it finds, it looks up the static modifier in `common/static_modifiers/`, reads each numeric field's `color` from the modifier-type definition, and computes a player-perspective `polarity` from value-sign × color:

| color | value > 0 | value < 0 |
|-------|-----------|-----------|
| good  | positive  | negative  |
| bad   | negative  | positive  |
| neutral | neutral | neutral   |

It then aggregates `polarity_totals = {positive, negative, neutral, unknown}` per option.

**Inspection (single event or batch).**

```bash
# One event, human-readable
curl -s 'http://localhost:8950/event-balance/banking_cycle_events.10?format=text' | python3 -c "import json,sys;print(json.load(sys.stdin)['text'])"

# All events in a file
curl -s 'http://localhost:8950/event-balance?file=events/banking_cycle_events.txt&format=text' | …

# Every event in a namespace
curl -s 'http://localhost:8950/event-balance?prefix=banking_cycle_events&format=text' | …
```

**Audit (find dominated options across the mod).** Two modes:

```bash
# Strict — flag events where one option is pure-positive on modifiers
# (≥1 positive, 0 negatives) and another is pure-negative (0 positives, ≥1 negative).
# NOTE: pure-positive-vs-pure-negative is a domination *candidate*, not a defect —
# a pure-downside option is fine if it wins for some player (see non-domination test above).
curl -s 'http://localhost:8950/event-balance/issues?format=text' | …

# Soft — flag events where one option has ≥ as many positive fields AND ≤ as many
# negative fields as another, with combined gap ≥ threshold (default 2). Catches
# mixed-vs-mixed dominance the strict check misses.
curl -s 'http://localhost:8950/event-balance/issues?mode=soft&threshold=3&format=text' | …
```

Both modes accept `?prefix=<namespace>` / `?file=events/foo.txt` filters.

**Always verify each flag against the source `.txt` before editing.** The audit only sees `add_modifier` / `add_enactment_modifier` field polarity. Common false-positive sources:

- **Non-modifier compensation** — `add_treasury`, `add_radicals` / `add_loyalists`, `add_momentum` (party momentum is the actual point of most election-event choices), `change_variable` (mod-defined journal-entry pressures), `change_relations` / `change_infamy`, `set_ideology`.
- **Modifiers applied to other actors** — `scope:detected_by_country = { add_modifier = ... }` boosts a rival; the audit counts that as a positive on the player's option.
- **Choice-routing via `set_variable`** — space race events use this to gate downstream events with different rewards; the *immediate* modifier is just the cost.
- **Trigger-gated alternatives** — options with `trigger = { has_variable = X }` or `has_law = Y` are visible only in specific scenarios, not actually competing.
- **Scripted effects** (e.g. `sr_apply_milestone_reward_base = { MILESTONE = moon_base }`) and **`activate_law`** — the structural payoff is invisible to the audit.
- **Conditional `if` branches** — modifier applications inside disjoint `if`/`else_if` siblings are all counted, even though only one fires per playthrough.
- **Durations** — the audit counts modifier *fields* not `days = …`. An option with a 2-field modifier at `long_modifier_time` may be much stronger than one with a 5-field modifier at `short_modifier_time`.

**Intentional asymmetries are fine** — regressive options gated by `law_active_persecution` / `law_no_womens_rights` / `country_is_fascist`, ministry-investment payoffs gated by `has_intelligence_ministry_3`, and isolationist/sovereigntist refusal options are deliberate roleplay choices.

After editing modifier or event files, `POST /reload` to refresh the server's view before re-running.

### How Often a Recurring Event Fires

Before an event that fires by chance ships, count how often a player sees it in one game. A monthly chance of p% is about 12p% a year; multiply by the years it can fire (a late-game system runs 50 to 80 years), and for a yearly pool by `chance_to_happen` times the event's share of the weights. A flavour event with two or three options that a player sees more than four or five times a game reads as noise and breaks immersion (owner, 2026-10-26).

- **A "first" moment fires once**: once per nation (a country flag), not once per colony, state or building. The tenth "first child born" is no longer a first.
- **A "first" that should take years needs a clock, not only a size.** A bar on a number the player feeds at a rate they choose counts months of that rate, and the top rate reaches any bar several times sooner than the lowest. The first child at 2,000 colonists came one to four months after the settlers (Low emigration 500 a month, High 2,000), and a bar high enough to slow High was out of reach on the smallest worlds. Start a country variable at the month index when the system first holds something (`te_history_month_index`), and gate the event on the months since as well as the size (`sr_life_first_child_from`, owner, 2026-11-20).
- **Give a family of events one shared cooldown**: a country variable with `days`, set when any of them fires and tested in every roll's `limit`, so a strike doesn't land the month after a disaster.
- **Keep one open at a time** where the events share a variable that names their subject.
- **`random`'s `chance` takes whole percents here.** Neither the mod nor vanilla uses a fractional chance, so get below 1% by nesting (`chance = 1`, then `chance = 50` inside it) rather than writing `chance = 0.5`.

The solar colony life events were drafted at 2% and 1% a month with no cooldown and a first child at every colony: about twenty in a 60-year late game. Once per nation for the first child, a ten-year shared cooldown and 1% / 0.5% a month bring it to about four (`sr_life_month`, `common/scripted_effects/sr_colony_autonomy_effects.txt`).

### Toggle vs Cooldown Design Preference
- **For policy choices reflecting long-term strategic orientations, prefer toggles over one-shot actions with cooldowns.**
- **Toggle pattern:** Two button pairs — "Enable X" (visible when NOT active) and "Disable X" (visible when active). The "Enable" button adds a permanent modifier. The "Disable" button removes it. Ongoing effects are processed in the relevant pulse.
- **Cooldown pattern is appropriate for discrete actions** — things that happen once and resolve.

### Interest Group Reactions as Balancing Tool
- Use strata-based `add_radicals` / `add_loyalists` to create faction-based tradeoffs:
  - **Upper strata (industrialists):** Generally oppose government spending on social/environmental programs; approve of laissez-faire.
  - **Academics (intelligentsia):** Generally support progressive, scientific, or diplomatic approaches.
  - **Lower strata (workers/peasants):** React to standard-of-living impacts; oppose austerity; approve of relief spending.
- For IG leader ideology changes (`set_ideology`), always pair with some cost — these are powerful effects.
- **Find a stance's party or IG from law stances, not from who governs.** An option that takes a side on an issue ("Champion equal rights", "Secure our borders") must reward the party or IG that holds that side. A random governing party, or a random opposition party, holds no particular view. Fifteen `modern_election_events` did this and cast a multiculturalist government as the defender of tradition. For party momentum, call `me_save_issue_parties = { ISSUE = <issue> FOR = <scope> AGAINST = <scope> }` (`common/scripted_effects/me_election_issue_effects.txt`), defining a new issue's laws in `common/script_values/me_election_issue_values.txt`. For a single IG, select with `law_stance` (the `opposing_ig` pattern in `extra_law_events.txt`). Government membership still fits options about the incumbent's own record: taking credit for a boom, or defending its own surveillance program.

### Modifier Design
- **Modifiers in `common/static_modifiers/extra_modifiers.txt`** — every new modifier needs an `icon`, gameplay fields, and two loc keys.
- **Differentiate options mechanically**, not just by magnitude. Each option should apply a different modifier with distinct effects.
- **Duration tiers** (days, from vanilla `common/script_values/event_values.txt`): `very_short_modifier_time` (365, 1 year), `short_modifier_time` (913, 2.5 years), `normal_modifier_time` (1825, 5 years), `long_modifier_time` (3650, 10 years), `very_long_modifier_time` (7300, 20 years). Pass them as `days =`, never `months =`. Use `is_decaying = yes` for most event modifiers.
- **Icon convention:** `modifier_coins_negative.dds` for economic costs, `modifier_lightbulb_positive.dds` for research/innovation, `modifier_flag_positive/negative.dds` for political/prestige, `modifier_gear_positive/negative.dds` for production/throughput, `modifier_rifle_positive/negative.dds` for military. Vanilla has nine pairs in `gfx/interface/icons/timed_modifier_icons/` (coins, documents, fire, fist, flag, gear, lightbulb, rifle, statue); a name outside them logs `VFSOpen Error` once per render and shows no icon (`modifier_military_negative.dds`, 2026-10-25). Write the full path, `gfx/interface/icons/timed_modifier_icons/<name>.dds`: a bare file name doesn't resolve. `texture_reference_audit` fails CI on either.

### Localization Scope References
- **In event loc strings**, use typed scope syntax: `[SCOPE.sCountry('scope_name').GetName]` — not `[scope:scope_name.GetName]`.
- Common patterns: `[SCOPE.sCountry('X').GetName]` for countries, `[SCOPE.sState('X').GetName]` for states.

### Event Scoping Patterns
- **For rival countries:** Use `random_country` with `limit = { has_diplomatic_pact = { who = ROOT type = rivalry } }` — not `random_rival_country` (which doesn't resolve properly for loc).
- **For former colonies:** Use `was_formed_from = ROOT` in limits.
- **For colonial states:** Use the `is_overseas_colonial_state` scripted trigger.
- **Always `save_scope_as`** in the `immediate` block when an option needs to reference the scoped entity later.

### AI Weights in Events
- **`ai_chance` blocks in events use MTTH (Mean Time To Happen) syntax**, NOT script value syntax.
- **Correct:** `ai_chance = { base = 5 modifier = { trigger = { <condition> } add = 3 } }`
- **WRONG:** `ai_chance = { base = 5 if = { limit = { <condition> } add = 3 } }` — causes silent failures.
- **An option that costs 15% of a year's income or more, starts a war or orders a strike gives the AI the test its
  sister options have** (2026-12-25 review: some twenty had none). For money: `in_default = yes` factor 0 and
  `scaled_debt > 0.5` factor 0.2, leaving another option above 0. `gold_reserves` is an amount of money; a share of
  the reserve limit is `scaled_gold_reserves`. `test_ai_choice_guards.py` checks both.
- **`add` and `factor` take numbers only.** `add = <script value>` is a `Malformed token` at load, so
  don't count on the term; ladder it with one `modifier = { trigger = { <script value> >= N } add = 1 }` per
  step (`scripting_best_practices.md` § Event `ai_chance` Uses MTTH Syntax).
- **Nested conditions:** Use AND inside `trigger = { }`, or `OR = { }` inside `trigger`.
- **Don't drop the `trigger = { }` wrapper.** Script values accept bare conditions inside a
  `modifier` block; event `ai_chance` blocks are written the other way in vanilla by 501 uses to 9.
  Use the wrapper.
- **Never hand out a scarce reward first-come-first-served from an event sent to many countries
  at once.** The AI picks an option as soon as the event fires; a human answers a popup when they
  get to it, so the human loses every such race. The UN's permanent seats went to "the first four
  great powers to sign" the charter, and a player who was the top great power and signed at once
  still got none. Hold the reward open for a fixed period and allocate it on a merit the player can
  see (prestige, rank, score), as `common/scripted_effects/un_seat_effects.txt` now does.

### Showing a Production Method's Effects in an Option Tooltip
There is **no `GetProductionMethod('key')` global promote** — nothing in loc can reach a PM you
name by key, so `[ProductionMethod.GetTooltip(...)]` (the accessor the building panel uses) is out
of reach from an event. An option that calls `activate_production_method` therefore has to state
the PM's effects in prose, wrapped around the effect:

```
option = {
	name = my_event.1.a
	custom_tooltip = {
		text = my_event.1.a.tt
		activate_production_method = { building_type = building_x production_method = pm_y }
	}
}
```

In the `.tt` string, write the modifier **names** as `$<modifier_key>$` (e.g.
`$state_conversion_mult$`) rather than typing them out — every modifier type has a loc key of
exactly its own name, so the label follows any rename. Two-level `$...$` nesting is safe and
vanilla relies on it (`$state_fortification_bombardment_resistance_add$` expands to a string that
itself contains `$building_naval_fortification$`). The **numbers** have to be hardcoded, so leave a
comment in the PM file pointing at the `.tt` keys — see the TOOLTIP MIRROR note in
`common/production_methods/grand_monument_pms.txt` and the ceremony in `events/monument_events.txt`.

#### Authority-Spending Options (and Other "Spend a Resource" Choices)
When an option costs authority (or any resource), AI weights need three pieces of care that aren't obvious:

1. **Gate on free authority, not produced authority.** `produced_authority` is total generated and is essentially always above any cost threshold late-game; the AI will pick options it can't actually pay for, and end up authority-negative. Use `authority > <cost>` instead. (See `docs/guides/scripting_best_practices.md` § Authority Triggers.)
2. **Don't put all the weight on a single threshold modifier.** A single `modifier = { trigger = { authority > 750 } add = 6 }` flips from 0 to 6 the moment the country has *just* enough — the AI will spend its last 750 authority on the largest tier. Stack incremental bumps (`+1` at the threshold, `+1` at 2× threshold, `+1` at 3× threshold) so the AI prefers the largest tier only when it has comfortable surplus.
3. **Bump the default option's `base` weight.** A `base = 1` default versus three `+0…+6` paid options means the paid options dominate the random pick. Default should usually win for routine plays — set its `base` to 2–3 and tune the paid-option ramps so they only overcome it when the country has obvious surplus.

**Reference pattern** — `events/minor_events.txt:34-187` (Forceful Legislation event, options B/C/E). Each tier's weight starts at 0, gains +1 at the cost threshold, and gains another +1 at each surplus band above. Authority below cost → weight 0 → AI never goes negative.

### Law Enactment Mechanics — Modifiers That Actually Push a Law Through
When designing events that interact with an in-progress law enactment, distinguish "make IGs willing to talk" from "make the law actually pass". The mechanics:

- **`country_amenability_add`** — bumps IG amenability. This is *willingness to negotiate*, not active push. By itself it does little to fight a hostile enactment.
- **`country_law_enactment_success_add`** — flat **percentage points** added to the success roll each tick. Powerful: a +25 here is "+25% chance per check that the law passes". Bypasses opposition-driven failure odds.
- **`country_law_enactment_stall_mult`** — multiplier on the chance the enactment stalls due to opposition. **Negative reduces stalls** (e.g., `-0.50` = half as likely to stall).
- **`country_law_enactment_max_setbacks_add`** — how many enactment setbacks the country can absorb before the law fails. `+1` is meaningfully more resilience.
- **`country_law_enactment_time_mult`** — affects total enactment duration. **Negative is faster** (e.g., `-0.20` = 20% faster passage).
- **`add_enactment_phase = N`** — *one-shot effect, not a modifier.* Directly advances the enacting law N phases toward `NPolitics::LAW_ENACTMENT_MAX_PHASES` (which is the pass condition). The most direct way to "force a law through" mechanically.
- **`add_enactment_setback = N`** — inverse: pushes toward failure.

**`add_enactment_modifier`** scopes a static modifier to *the current enactment only* — it clears when the enactment ends, however it ends. Apply enactment-passage modifiers via `add_enactment_modifier`, not via `add_modifier` with a `years = N` duration. Apply lasting consequences (legitimacy hits, IG approval drops) via regular `add_modifier`.

**Reference:** `common/static_modifiers/extra_modifiers.txt` (`forced_law_through_event_enactment_*`) for stacked-passage modifiers; `events/minor_events.txt:144-186` (option E of the Forceful Legislation event) for an `add_enactment_phase = 1` one-shot.

**Pick the checkpoint pool by what the options do, not by the story.** `common/on_actions/law_events_on_actions.txt` fires enactment events from `on_law_checkpoint_advance` / `_debate` / `_stall`, and the event window labels each event with its checkpoint, so an event sits in one pool. In an advance event every option pushes the law (an `_advance` or `_cautious` modifier). In a debate event one option pushes it at a cost (an `_advance` modifier, accepting an amendment, a +0.03 policy direction) and another is a concession that slows it (a −0.05 `_concession` modifier, `amendment_purist_modifier`, the other direction) in return for a benefit; give the push `ai_chance = { base = 3 }` and the concession `base = 1`, since the AI enacting a law wants it through. In a stall event every option slows the law (`add_enactment_setback = 1`, gated on `enactment_setback_count < max_setbacks_minus_one`, or a `_stall` modifier). An opposition-pushback story whose options push the law (overrule vs accommodate) is a debate event. Fourteen such events sat in the stall pool until 2026-10-16, so a stall roll on Universal Basic Income gave "The Automation Question" and +10% success, and until then every debate option pushed the law too. `test_law_checkpoint_pools.py` checks each pool's rule.
