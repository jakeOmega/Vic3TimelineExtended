# Private Actors GUI: Icons

The Private Actors tab, the Private Actors window, the state card and the top-bar alerts draw icons of their own, all in
`gfx/interface/icons/private_actors_icons/`. They started on vanilla textures, as `gui_style_guide.md` rule 10 allows
(the second pass, plan `docs/superpowers/plans/2026-11-28-private-actors-second-pass.md`, Tasks W1 to W3); this doc was
rule 10's list of those placeholders, and now records the finished set: where each icon is drawn, at what size, what it
shows and the vanilla texture it replaced.

**The art.** Each icon is an entry of the icon pipeline's `pa` category (`scripts/image_pipeline/icon_prompts.py`, folder
`private_actors_icons`, 150 px, cut out and graded toward vanilla's alert icons). An entry's key names its file: key
`hold_cartel` is `gfx/interface/icons/private_actors_icons/hold_cartel.dds`. The Shows column paraphrases its subject,
which the registry holds in full. Thirty-three were painted on 2026-11-29 (the owner's sheets of that day, from
`~/flux_runs/for_owner/pa_icons_1128/`) and wired on 2026-12-02 (the three alerts since #2197); the Condition box,
Favor and an organization's holdings and first two stages were painted on 2026-12-02, the two organization alerts
came with #2255, the grant picker's first fourteen were painted on 2026-12-08, and its other fifty grants and the
overview's Organizations and Regional Blocs boxes on 2026-12-13 (§ The grant picker, § The tab's overview).

**Where each is set.** Every icon is a literal `texture = "…"` line: the tab's and the window's in the Private Actors
GUI library (the `gui/te_pa_*.gui` files, mapped in `gui/te_pa_widgets.gui`'s header), the state card's in
`gui/te_state_panel_widgets.gui` (`te_state_pa_line`), the alerts' in `common/alert_types/te_pa_alerts.txt`. No script reads the paths. `test_private_actors_icons.py` holds each slot to its
file, every path to a tracked file with a pick in the registry, and no replaced vanilla texture left.

**The rule for the set** is the UN's and Banking's: one bold object an icon, readable at the size drawn. The chips are
16 px and the marks 18 to 20, where only a simple silhouette reads; the overview boxes are 44 px inside a 52 px box.

## The tab's overview

The four boxes of `te_pa_overview_panel`, each a `te_pa_ov_cell` (its `icon` block, 44 px), two to a row.

| Box | Key | Shows | Replaced |
|---|---|---|---|
| Firms | `ov_firms` | three small office buildings side by side, brick, tan and grey stone | `gfx/interface/main_hud/companies_btn.dds` |
| Condition | `ov_condition` | a brass barometer, its face half sun and half storm | vanilla's `trend_up.dds`, `trend_down.dds` and `trend_nochange.dds` by the two counts; the box's word and figure (Prospering, Failing) carry the direction |
| Market Power | `ov_largest` | one tall brick office tower over two low grey buildings | `gfx/interface/icons/generic_icons/privately_owned_building_icon.dds` |
| Common Goal | `ov_goal` | an archery target of tan straw, one arrow in its red center | `gfx/interface/icons/generic_icons/mandate.dds` |
| Organizations | `ov_orgs` | a brass speaking trumpet, its flared mouth up to the right, a red ribbon on its grip | `ohold_org`, the open body's hall (2026-12-13) |
| Regional Blocs | `ov_blocs` | jigsaw pieces fitted together, dark green, tan and dark blue | `pv_seat`, the Council Seat grant's chair (2026-12-13) |

Since the final polish of 2026-12-13 the four boxes are one an actor type: Firms (`ov_firms`, with Prospering and Failing), Firm Power & Goal (`ov_largest`), Organizations (`ov_orgs`) and Regional Blocs (`ov_blocs`). The two last were painted the same day: a movement's voice, not a banner or a placard (a render letters those), and a bloc as states fitted together. `ov_blocs` also heads a bloc's line in What Our Actors Want (`te_pa_aw_name_line`, 24 px). `ov_condition` and `ov_goal` are drawn nowhere now; a later pass can reuse or drop them.

## A firm's holdings: chips, cards and the state card

One icon a holding, drawn in three places: its chip on the roster's row (`te_pa_holding_chips`, 16 px, in two rows), its
chip on the expanded row (`te_pa_rx_chips`, 20 px) and its card's head on the firm's page (`te_pa_card_<h>`, 24 px). The
state card draws one where no firm is named (`te_state_pa_line`'s header, 26 px). A harsh company town
(`te_pa_r_town_harsh`) draws its own icon in all three of the window's places: one chip still, whose two child icons
take turns (the chip's own texture is `transparent.dds`), and a wrapper block (`chip_icons`, `card_icons`) holding the
two on the expanded chip and the card, as the overview box's `icons` block once held the Condition box's arrows.

| Holding | Key | Shows | Replaced |
|---|---|---|---|
| Cartel | `hold_cartel` | a dark crimson octopus with its tentacles round a closed crate of goods | `generic_icons/goods_shortage.dds` |
| Captured regulator | `hold_regulator` | a brass hand stamp standing on a heap of gold coins | `institution_icons/institution_ministry_of_consumer_protection.dds` |
| Press | `hold_press` | a small cast-iron hand press painted dark green, its bed bare | `institution_icons/institution_ministry_of_propaganda.dds` |
| Company town (mild) | `hold_town` | a red-brick worker's cottage with a green door and window boxes, on a patch of lawn | `institution_icons/institution_ministry_of_urban_planning.dds` |
| Company town (harsh) | `hold_town_harsh` | a grey stone barracks block before a smoking chimney, behind a spiked fence | the mild town's placeholder (both kinds drew one) |
| Laboratory | `hold_lab` | a round flask of green liquid and a retort of blue on a brass stand | `institution_icons/institution_ministry_of_science.dds` |
| Foundation | `hold_foundation` | a small honey-stone classical building with a green copper dome; also the state card's line of a foundation no firm keeps (`te_pa_k_kind` 2) | `diplomatic_treaties_articles_icons/education_aid.dds` |
| Concession | `hold_concession` | a small globe with a dark red pennant planted in its top; one chip for all a firm's concessions, and the state card's line of a concession kept quietly (kind 6) | `diplomatic_treaties_articles_icons/foreign_investment_agreement_treaties.dds` |
| Trading post | `hold_post` | a small log cabin with a barrel, four fox furs hung on a rail beside it; the state card's line of a trading post whose firm is gone (kind 7) | the concession's placeholder, on one line for kinds 6 and 7 |
| Headquarters | `hold_hq` | a grey stone office building with a short clock tower; the state card's mark on a firm's line where it is run from (kind 8), 20 px | `generic_icons/privately_owned_building_icon.dds` |
| Launch Provider (late era) | `hold_launch` | a silver rocket with orange bands on a red wheeled transporter; its card's icon, 22 px (2026-12-20) | `goods_icons/rocket.dds` |
| Security Contractor (late era) | `hold_security` | a sand-tan armoured vest with a gold shield badge and a radio; its card's icon (2026-12-20) | `private_actors_icons/ohold_arm.dds`, the armed wing's |
| Data Platform (late era) | `hold_data` | a dark blue server cabinet of green and blue lights; its card's icon (2026-12-20) | `private_actors_icons/goal_dominance.dds` |
| Late-era holdings, together | `hold_late` | a glass and steel office tower with a satellite dish; the one chip on the tab's row for all five (`te_pa_chip_late_tt`) (2026-12-20) | `private_actors_icons/ov_largest.dds`, the Market Power box's |
| Lobbying Office (late era) | `hold_lobby` | a brown leather briefcase with brass clasps before a small sandstone domed capitol; its card's icon (2026-12-20) | `private_actors_icons/goal_law.dds` |
| Offshore Subsidiary (late era) | `hold_offshore` | a brass-cornered steel strongbox on a patch of sand under a short palm; its card's icon (2026-12-20) | `private_actors_icons/goal_survival.dds` |

## A firm's page

| Slot | Key | Size | Replaced |
|---|---|---|---|
| The posture in force, before its word in the page's head (`te_pa_page_header`: icon 24, 4, "Posture: X" 164, which shrinks toward 15 before it elides) | `posture_favored` (a gold star in a laurel wreath), `posture_tolerated` (a brass balance scale, level), `posture_restrained` (closed rust-brown manacles) | 24 px | nothing: the word alone |
| Each goal, after the held tick in the goal list (`te_pa_page_goal_row`: tick 20, icon 20, name 150, bar 216, score 58) | `goal_inputs` (a crate of rust-red ore), `goal_market` (a striped barrier between gateposts), `goal_abroad` (a strongbox before a steamship), `goal_law` (a gavel on its block), `goal_dominance` (a crown on a cogwheel), `goal_labor` (a worker's cap with an olive sprig), `goal_tech` (a light bulb), `goal_survival` (a life buoy) | 20 px | nothing: the name alone |
| Each currency, before its meter's text on the firm's page and a movement's (`te_pa_page_meter`: icon 20, 4, text 168, in the old 192) | `cur_funds` (a leather pouch and coins), `cur_conn` (a handshake), `cur_stand` (a gold medal on a blue ribbon), `cur_favor` (a gift box in green paper with a red bow) | 20 px | nothing |
| Market Power's and Boldness's headings (`te_pa_heading`'s `heading_icon` block, the name moved 30 right) | `power` (a gauntlet gripping a gold coin), `boldness` (a roaring lion's head) | 24 px | nothing |

## Marks

| Mark | Where | Size | Key or texture |
|---|---|---|---|
| A petition under way | the roster's row (`te_pa_firm_row`), the expanded row and the window's list (`te_pa_actor_switch_row`), beside the firm whose petition runs; an organization's tab row (`te_pa_ma_row`) and list row (`te_pa_ma_switch_row`), beside the organization whose petition runs | 18 px | `petition` (a rolled parchment petition with a red ribbon and a red wax seal), in place of `alert_icons/can_establish_company.dds` |
| The goal held | `te_pa_goal_held_icon`, the page's goal list | 20 px | vanilla's `generic_icons/green_checkmark.dds`: the tick says "this one", as everywhere in vanilla |
| Reach's largest part | `te_pa_page_power`, the `bar_flag` block of each of Reach's three part rows | 18 px | vanilla's `generic_icons/green_checkmark.dds`, the goal list's "the one that counts", in place of `trend_up.dds`, which says rising (rule 5) |

## Top-bar alerts

Set in `common/alert_types/te_pa_alerts.txt`, 150 by 150 like vanilla's alert icons: the petitions' three since #2197 (§ Declared Moves), the organizations' two since #2255, an organization's petition's two (organizations A2b), and the attack on civilians' window (organizations B2).

| Alert | Key | Shows | Replaced |
|---|---|---|---|
| `te_pa_move_pending` (yellow): a firm's petition before the government | `move_pending` | the petition on a small closed brass-bound ledger | `alert_icons/can_establish_company.dds` |
| `te_pa_move_due` (red): the petition falls due with no posture set by hand | `move_due` | the petition across the foot of an hourglass | `alert_icons/company_losing_prosperity.dds` |
| `te_pa_move_abroad`: a move abroad that concerns us | `move_abroad` | the petition before a small steamship with one red funnel | `alert_icons/can_establish_company.dds` |
| `te_pa_org_armed` (red): an organization of ours keeps an armed wing (organizations A1b, #2255) | `org_armed` | two crossed rifles, a red armband knotted where they cross | `alert_icons/revolution.dds` |
| `te_pa_org_underground` (yellow): an organization of ours went underground in the last three months | `org_underground` | a black oil lantern, its shutter half closed, on a bundle of plain papers | `alert_icons/radicalized.dds` |
| `te_pa_org_pt_pending` (yellow): an organization's petition before the government (organizations A2b) | `org_pt_pending` | derived, no render of its own: the open body's hall (`ohold_org`) with the firms' petition (`petition`) before it; the builder's interim picture, for the next icon review | `alert_icons/can_establish_company.dds` |
| `te_pa_org_pt_due` (red): the organization's petition falls due with no posture set by hand | `org_pt_due` | derived: the hall with the firms' due hourglass (`move_due`) before it; interim, as above | `alert_icons/company_losing_prosperity.dds` |
| `te_pa_org_deed` (red): an organization of ours attacked civilians, the six-month window running with nothing done (organizations B2) | `org_deed` | derived: the Under Arms alert's crossed rifles (`org_armed`) with the firms' due hourglass (`move_due`) before them, the clock running; no picture of the attack itself (the design's § 13.3 condition 5); interim, as above | `alert_icons/revolution.dds` |

## An organization's page

An organization (`private_actors.md` § Organizations) is a movement actor with a stage and three holdings. Its holdings'
names follow its archetype (the Union's are Union locals, Secret cells and Workers' militia), so each icon shows the
body in the open, in hiding and under arms, whatever it is called.

| Slot | Key | Shows | Size |
|---|---|---|---|
| The open body (`org`), its line in the Holdings section (`te_pa_org_holding_line`: icon 22, 6, the line 452) | `ohold_org` | a red-brick meeting hall, its arched doors open on a warm light, a red pennant on its roof | 22 px |
| The secret network (`cell`) | `ohold_cell` | worn stone steps down to an arched cellar doorway lit by a candle | 22 px |
| The armed wing (`arm`) | `ohold_arm` | a rifle rack of three rifles with the red armband of the Under Arms alert (`org_armed`, #2255) | 22 px |

**The stages**: the page's Stage cell draws the stage's icon before its colored word (icon 22, 6, the cell 208:
the 236 of a cell; `te_pa_r_stage` 1 to 4). A set of four, lawful politics, direct action, hiding and arms:
`stage_moderate` (a ballot box, a folded ballot in its slot), `stage_militant` (a raised clenched fist), and for
Underground and Armed the two organization alerts' own pictures, `org_underground` (a shuttered lantern) and
`org_armed` (crossed rifles with a red armband), so a stage and its alert say one thing. The row's stage slot (88, the
word over its militancy) has no room for one.

## The grant picker

The grant picker (`docs/superpowers/specs/2026-12-08-pa-grant-picker-design.md`) draws one icon a grant: on its tile in
the Privileges and Liabilities card (`te_pa_pv_tile`, 44 px in a 52 px box) and at the head of its popup
(`te_pa_pv_head`, 64 px in a 72 px box). Unlike the rest of the set, the paths are not literal lines in a hand-written
`.gui`: each is `private_actors_config.PV_PICKER`'s `icon`, written by `gen_private_actors.py` into
`gui/te_pa_grants_generated.gui`, and `test_private_actors_icons.py` (`GrantPickerIconsTest`) holds each grant to its
`pv_<id>` file. Painted on 2026-12-08 and checked on the GUI with vanilla placeholders first, as the owner asked; the
owner's sheet of that night is `~/flux_runs/for_owner/pa_grant_picker_1208/`. A tile not held draws its icon at 45%
(`tile_alpha`), where the darkest (the money box, the padlock, the chair) read weakest; seen in game the same morning. A
firm's privileges are its first rows and its liabilities the next, four tiles a row; an organization's the same, its
eight privileges two rows since 2026-12-09 and its three liabilities one.

| Grant | Key | Shows | Replaced (`gfx/interface/icons/…`) |
|---|---|---|---|
| Monopoly Charter | `pv_charter` | an ornate gold key, a red silk tassel through its bow | `company_charter_icons/monopoly_charter.dds` |
| National Champion | `pv_champ` | a two-handled gold trophy cup on a dark wooden plinth | `law_icons/state_capitalism.dds` |
| Council Seat | `pv_seat` | a tall-backed council chair in tufted red leather | `law_icons/corporate_state.dds` |
| Procurement Contract | `pv_proc` | a wooden supply crate with a stack of gold coins on its lid | `law_icons/interventionism.dds` |
| Regulatory Autonomy | `pv_rsg` | a closed green rulebook with brass corners, a hand bell on top | a copy of `private_actors_icons/hold_regulator.dds` |
| Overseas Charter | `pv_ext` | a striped company flag over a wooden stockade fort on a sandy island | a copy of `private_actors_icons/hold_concession.dds` |
| Tax Exemption | `pv_tax` | a stack of star-stamped gold coins, a tax stamp lying upside down beside it | a copy of `private_actors_icons/cur_funds.dds` |
| Limited Liability | `pv_llc` | a round bronze shield with a raised boss before a small dark iron strongbox | a copy of `private_actors_icons/boldness.dds` |
| Special Oversight (a firm's) | `pv_ovs` | a magnifying glass with a dark iron rim, a pale blue glint on its lens | `law_icons/regulatory_bodies.dds` |
| Golden Share | `pv_gold` | a gold coin cut like a pie, one slice pulled out | `company_charter_icons/investment_charter.dds` |
| Compulsory IP Licensing | `pv_ip` | a dark iron padlock with its shackle broken open, a brass cogwheel before it | `company_charter_icons/industry_charter.dds` |
| Cartel Rent Levy | `pv_levy` | a dark iron money box, two gold coins dropping into its slot | `law_icons/graduated_taxation.dds` |
| Investment Screening | `pv_scr` | a crate of gold coins on a dock under a brass magnifying glass | a copy of `private_actors_icons/move_abroad.dds` |
| Public Utility | `pv_util` | a steel electricity pylon with a brass price tag hanging from an arm | a copy of `private_actors_icons/power.dds` |
| Labor Consent Decree | `pv_lcd` | a worker's grey cloth cap on a clipboard with a checklist | a copy of `private_actors_icons/goal_labor.dds` |
| Political Activity Bar | `pv_pol` | a ballot box sealed with red wax and tape, a purse of coins beside it | a copy of `private_actors_icons/goal_law.dds` |
| Legal Recognition | `pv_recog` | a green knight's shield with a gold band and a bronze rim | `law_icons/right_to_associate.dds` |
| Patronage Appointments | `pv_pat` | a gold chain of office with a red enamel medallion | `law_icons/appointed_bureaucrats.dds` |
| State Media Access | `pv_media` | a chrome broadcast microphone on a short stand | `law_icons/protected_speech.dds` |
| Exclusive Representation | `pv_excl` | a brass speaking trumpet upright on a lectern draped with a green sash | a copy of `private_actors_icons/ohold_org.dds` |
| Public Funding | `pv_fund` | a leather purse tied with green ribbon on a treasury step, coins spilling out | a copy of `private_actors_icons/cur_funds.dds` |
| Auxiliary Deputization | `pv_dep` | a dark blue coat sleeve with a white armband and a brass badge, a wooden baton in its hand | a copy of `private_actors_icons/ohold_arm.dds` |
| Delegated Administration | `pv_adm` | a brass rubber stamp on a stack of forms beside a green ledger | a copy of `private_actors_icons/hold_post.dds` |
| Guaranteed Representation | `pv_rsv` | a wooden parliamentary bench seat with a green cushion and a brass plate | a copy of `private_actors_icons/petition.dds` |
| Fiscal Autonomy (a bloc's) | `pv_fis` | an open iron treasury strongbox with a provincial seal, tax ledgers beside it | a copy of `private_actors_icons/hold_post.dds` |
| Block Grants (a bloc's) | `pv_blk` | a canvas money sack stamped with a crowned gold dollar sign, held out on an open hand | a copy of `private_actors_icons/cur_funds.dds` |
| Regulatory Carve-Out (a bloc's) | `pv_rco` | a thick plain bound book, scissors beside it (the render lettered LAW on its cover, painted out) | a copy of `private_actors_icons/goal_law.dds` |
| Regional Veto (a bloc's) | `pv_veto` | a red wax VETO stamp on a rolled bill (lettered by its brief: the word reads the same in German, Spanish and Russian) | a copy of `private_actors_icons/petition.dds` |
| Local Police Control (a bloc's) | `pv_lpc` | a provincial police helmet with a silver star on a truncheon | a copy of `private_actors_icons/ohold_arm.dds` |
| Interstate Commerce Preemption (a bloc's) | `pv_icp` | a wooden toll gate across a road, a national seal on its crossbeam | a copy of `private_actors_icons/goal_market.dds` |
| Revenue Clawback (a bloc's) | `pv_rcl` | a brass hook over a stack of coins, a capital's seal stamped on a coin beside them | a copy of `private_actors_icons/cur_funds.dds` |
| Conditional Grants (a bloc's) | `pv_cgr` | a bank draft held down by a padlocked law book | a copy of `private_actors_icons/goal_law.dds` |
| Federal Receivership (a bloc's) | `pv_rcv` | a provincial governor's armchair with a red cloth draped over its back and a sealed order on the seat | a copy of `private_actors_icons/posture_restrained.dds` |
| Home Rule Charter (a bloc's) | `pv_hrc` | a rolled parchment charter with a regional seal of green wax, a small assembly bell beside it | a copy of `private_actors_icons/petition.dds` |
| Special Economic Zone (a bloc's) | `pv_sez` | a harbor crane over stacked crates behind an open customs gate with a striped barrier raised | a copy of `private_actors_icons/goal_market.dds` |
| Regional Affairs Ministry (a bloc's) | `pv_min` | a cabinet table's leather chair with a brass nameplate, a ministry portfolio case on the seat | a copy of `private_actors_icons/hold_post.dds` |
| Reapportionment (a bloc's) | `pv_rap` | a map of electoral districts with a red pencil redrawing one boundary line | a copy of `private_actors_icons/goal_law.dds` |
| Appointed Governors (a bloc's) | `pv_apg` | a governor's commission scroll sealed with the national crest, a quill laid across it | a copy of `private_actors_icons/posture_restrained.dds` |
| Guard Federalization (a bloc's) | `pv_gfd` | a dark blue state militia cap with two gold star badges | a copy of `private_actors_icons/ohold_arm.dds` |
| Unfunded Mandates (a bloc's) | `pv_ufm` | a stack of thick decrees weighing down an open, empty purse | a copy of `private_actors_icons/cur_funds.dds` |
| Informal Truce (a criminal network's) | `pv_trc` | a police officer's cap set face down on a café table beside two glasses of wine | a copy of `private_actors_icons/posture_tolerated.dds` |
| Protected Smuggling Corridor (a criminal network's) | `pv_cor` | a customs officer's peaked cap on an unopened crate on a dock under a full moon, gold coins at its foot | a copy of `private_actors_icons/goal_market.dds` |
| Informant Network (a criminal network's) | `pv_inf` | a folded note and a gold coin under a plain blue door beneath a blue glass lamp | a copy of `private_actors_icons/ohold_cell.dds` |
| Political Machine Deal (a criminal network's) | `pv_mch` | a plain wooden ballot box, a bundle of green banknotes tied with string tucked behind it | a copy of `private_actors_icons/goal_law.dds` |
| Tolerated Vice Districts (a criminal network's) | `pv_vic` | a red lantern hanging over a cobbled alley doorway, a tax receipt pinned beside it | a copy of `private_actors_icons/hold_town.dds` |
| Leniency for Cooperation (a criminal network's) | `pv_len` | a judge's gavel on a blank sheet, a key beside it (the render's 'Confession' painted out) | a copy of `private_actors_icons/petition.dds` |
| Hired Muscle (a criminal network's) | `pv_mus` | a brass knuckle duster beside a snapped wooden pole and a trampled grey cloth cap | a copy of `private_actors_icons/ohold_arm.dds` |
| Deniable Asset (a criminal network's) | `pv_dna` | a sealed diplomatic pouch on a smuggler's coil of rope, no markings on it | a copy of `private_actors_icons/org_underground.dds` |
| Special Task Force (a criminal network's liability) | `pv_stf` | a reel-to-reel wiretap recorder with headphones on a plain desk under a lamp | a copy of `private_actors_icons/posture_restrained.dds` |
| Asset Forfeiture (a criminal network's liability) | `pv_afo` | banknotes and a gold watch in an evidence tray, a blank tag tied on (its lettering painted out) | a copy of `private_actors_icons/cur_funds.dds` |
| Witness Protection (a criminal network's liability) | `pv_wit` | an empty witness chair behind a pane of glass, a folded new identity card on its seat | a copy of `private_actors_icons/org_deed.dds` |
| Militarized Crackdown (a criminal network's liability) | `pv_mcr` | an armored police vehicle at the mouth of a narrow tenement street at dusk | a copy of `private_actors_icons/org_armed.dds` |
| Anti-Money-Laundering Mandate (a criminal network's liability) | `pv_aml` | a bank ledger with one column of entries circled in red ink beside a rubber stamp | a copy of `private_actors_icons/hold_regulator.dds` |
| Customs Inspection Regime (a criminal network's liability) | `pv_cus` | an opened shipping crate on a dock, its straw packing pulled out, a customs officer's lantern beside it | a copy of `private_actors_icons/hold_post.dds` |
| Conspiracy Statute (a criminal network's liability) | `pv_csp` | a thick dark red leather book with brass corners, a chain round it fastened with a steel padlock | a copy of `private_actors_icons/org_pt_pending.dds` |
| Anti-Corruption Commission (a criminal network's liability) | `pv_acc` | a magnifying glass over a row of official seals on a sheet of documents | a copy of `private_actors_icons/posture_restrained.dds` |
| Special Oversight (an organization's) | `pv_ovo` | a watching eye behind an ornate brass keyhole plate | `law_icons/secret_police.dds` |
| Targeted Throttling | `pv_thr` | a dark iron megaphone bound shut with barbed wire | `law_icons/censorship.dds` |
| Public-Office Ban | `pv_pob` | a dark wooden office door with a blank brass nameplate, a strip of red tape across it | a copy of `private_actors_icons/posture_restrained.dds` |
| Assembly and Uniform Restrictions | `pv_asm` | a furled banner on a wooden pole tied with red cord, a folded brown uniform cap beside it | a copy of `private_actors_icons/stage_militant.dds` |
| Asset Freeze | `pv_frz` | a dark iron strongbox wrapped in a heavy chain, a red wax court seal on its lock | a copy of `private_actors_icons/cur_funds.dds` |
| Direct-Action Injunction | `pv_inj` | a rolled court writ tied with red ribbon lying across a plain wooden picket sign | a copy of `private_actors_icons/goal_labor.dds` |
| Political Neutrality Covenant | `pv_neu` | a plain white cloth draped over a wooden ballot box, a small brass plate on its front | a copy of `private_actors_icons/goal_law.dds` |
| Proscription | `pv_ban` | wooden double doors, a chain across them and a black padlock | `law_icons/outlawed_dissent.dds` |

**Painted 2026-12-13.** The image pipeline runs on the owner's machine, so a grant added between paint runs draws a
byte copy of the Private Actors icon of its theme at its own `pv_<id>` path, its registry entry with no seed
(`"seed": None`, the copy as `"now"`), and `test_private_actors_icons.py`'s `AWAITING_PAINT` names it until its painted
pick is committed. The fifty that drew copies (the firm, organization and regional bloc grants of 2026-12-08 to 12, and
the criminal networks') were painted on 2026-12-13; the last column above names the copy each replaced, and the owner's
sheets are `~/flux_runs/for_owner/art_1212/icons_4_pa_*.png`. Most subjects with a book, a stamp, a tag, a sign or a
plate came back lettered in every seed: the pick's lettering was painted out where the column says so, and six
subjects (`pv_dep`, `pv_cor`, `pv_inf`, `pv_mch`, `pv_mus`, `pv_csp`) were rewritten and rendered again. A plain light
area left by painting out lettering can be taken for ground by the cut-out: the statute book's tan cover came out half
transparent, lettered or not, and its entry's `solid` could not help (the cover's outline has gaps at full size), so it
became a dark red book. Check the composed icon, not only the render.

The two Special Oversights differ on purpose: a firm's is an audit (the glass), an organization's is watching (the eye).
Proscription's doors are the open meeting hall of an organization's holdings (`ohold_org`) shut.

## Not placeholders

- **A firm's company icon** (`[Company.GetCompanyType.GetIcon]`) on the roster's row, the petition box, the window's list
  and the page's head, and on the state card's line of a firm, with vanilla's company tooltip, and **a foreign firm's
  home flag** (`tiny_flag`) on the state card. They are the engine's, kept as they are.
- **A movement's own icon** (`[PoliticalMovement.GetTexture]`) on a movement actor's row, the window's list and its
  page's head: vanilla's, as the company icon is.
- **A building's own icon** (`[BuildingOwnership.GetOwnedBuilding.GetIcon]`) in the page's Property list, as vanilla's
  company panel draws it.
- **Bar parts and lines**: `gfx/interface/backgrounds/white.dds` and `gfx/interface/icons/generic_icons/transparent.dds`
  in `te_pa_page_signed_row` (Boldness's terms) and `te_pa_page_mark` (a ceiling or a step of the ladder on a bar), tinted
  by `color`, and the town chip's blank texture. They draw shapes, not pictures, and are kept.
- **The Help page's "?"**, the window's frame and close button and the arrows (`button_icon_goto`) are vanilla's widgets.

## Not placed

- The roster's row has no room for a goal's icon (its 150 goal cell) or the currencies' (three short bars, 40 by 12):
  the row's word and bars stand alone, and the page shows each icon.
- An organization's row: its stage slot is 88 wide, about the width of "Underground" alone.
