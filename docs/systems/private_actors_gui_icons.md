# Private Actors GUI: Icons

The Private Actors tab, the Private Actors window and the state card (the second pass, plan
`docs/superpowers/plans/2026-11-28-private-actors-second-pass.md`, Tasks W1 to W3) draw every icon of their own on a
vanilla texture for now, as `gui_style_guide.md` rule 10 allows, so the layout can be judged in game before the art
exists. This is rule 10's list: where each is set, what it stands for, the size it is drawn at, and the icon that
replaces it.

**Where each is set.** Every placeholder is a literal `texture = "…"` line: the tab's and the window's in
`gui/te_pa_widgets.gui`, the state card's in `gui/te_state_panel_widgets.gui` (`te_state_pa_card`, `te_state_pa_line`),
the alerts' in `common/alert_types/te_pa_alerts.txt`. No script reads the paths. One vanilla texture can stand for two
things (`privately_owned_building_icon.dds` is both the overview's Market Power box and the headquarters mark;
`foreign_investment_agreement_treaties.dds` both the concession and the trading post), so swapping in the new art means
changing each line below, not each texture.

**The new art.** Each icon is an entry of the icon pipeline's `pa` category (`scripts/image_pipeline/icon_prompts.py`,
folder `private_actors_icons`), registered with its subject on the `pa-icons` branch (2026-11-29) and rendered there,
for the owner's review of the annotated sheets (spec § 6.6, track 4). An entry's key names its file: key `hold_cartel`
is `gfx/interface/icons/private_actors_icons/hold_cartel.dds`. The Key column gives the entry; the Shows column
paraphrases its subject, which the registry holds in full. Wiring the files in is a later task, which changes the
texture lines and adds a test holding each line to its file (as `UnIconsTest` does).

**The rule for the set** is the UN's and Banking's: one bold object an icon, readable at the size drawn. The chips are
16 px and the marks 18 to 20, where only a simple silhouette reads; the overview boxes are 44 px inside a 52 px box.

## The tab's overview

The four boxes of `te_pa_overview_panel`, each a `te_pa_ov_cell` (its `icon` block, 44 px; the Condition box overrides its `icons` block with three), two to a row.

| Box | Placeholder now | Key | Shows |
|---|---|---|---|
| Firms | `gfx/interface/main_hud/companies_btn.dds` | `ov_firms` | three small office buildings side by side, brick, tan and grey stone |
| Condition | `gfx/interface/icons/generic_icons/trend_up.dds`, `trend_down.dds`, `trend_nochange.dds` | none yet: `ov_condition` (below) | up while more firms prosper than fail, down while more fail, level otherwise |
| Market Power (the overview's box) | `gfx/interface/icons/generic_icons/privately_owned_building_icon.dds` | `ov_largest` | one tall brick office tower over two low grey buildings |
| Common Goal | `gfx/interface/icons/generic_icons/mandate.dds` | `ov_goal` | an archery target of tan straw, one arrow in its red center |

The Condition box shows how many firms prosper and how many fail, and its arrow follows the two counts
(`te_pa_tab_prospering` against `te_pa_tab_failing`). It could get an icon of its own like the other three, its word
and figure carrying the direction.

## The holdings: chips, cards and the state card

One icon a holding, drawn in three places: its chip on the roster's row (`te_pa_holding_chips`, one
`te_pa_holding_chip` a holding, 16 px, in two rows), its card's head on the firm's page in the window (`te_pa_card_<h>`,
the `card_icon` block of `te_pa_holding_card`, 24 px), and on the state card where no firm is named (`te_state_pa_line`'s
header, 26 px). Each place has its own texture line, so all three change together.

| Holding | Placeholder now | Where | Key | Shows |
|---|---|---|---|---|
| Cartel | `gfx/interface/icons/generic_icons/goods_shortage.dds` | chip, `te_pa_card_cartel` | `hold_cartel` | a dark crimson octopus with its tentacles round a closed crate of goods |
| Captured regulator | `gfx/interface/icons/institution_icons/institution_ministry_of_consumer_protection.dds` | chip, `te_pa_card_reg` | `hold_regulator` | a brass hand stamp standing on a heap of gold coins |
| Press | `gfx/interface/icons/institution_icons/institution_ministry_of_propaganda.dds` | chip, `te_pa_card_press` | `hold_press` | a small cast-iron hand press painted dark green, its bed bare |
| Company town (mild) | `gfx/interface/icons/institution_icons/institution_ministry_of_urban_planning.dds` | chip, `te_pa_card_town` (both kinds draw it) | `hold_town` | a red-brick worker's cottage with a green door and window boxes, on a patch of lawn |
| Laboratory | `gfx/interface/icons/institution_icons/institution_ministry_of_science.dds` | chip, `te_pa_card_lab` | `hold_lab` | a round flask of green liquid and a retort of blue on a brass stand |
| Foundation | `gfx/interface/icons/diplomatic_treaties_articles_icons/education_aid.dds` | chip, `te_pa_card_found`, the state card's line of a foundation no firm keeps (`te_pa_k_kind` 2) | `hold_foundation` | a small honey-stone classical building with a green copper dome |
| Concession | `gfx/interface/icons/diplomatic_treaties_articles_icons/foreign_investment_agreement_treaties.dds` | chip (one for all a firm's concessions), `te_pa_card_cn`, the state card's line of a concession kept quietly (`te_pa_k_kind` 6, no firm) | `hold_concession` | a small globe with a dark red pennant planted in its top |
| Trading post | the concession's texture, on the same state card line | the state card's line of a trading post whose firm is gone (`te_pa_k_kind` 7, no firm): the one icon line serves kinds 6 and 7 today | `hold_post` | a small log cabin with a barrel and a bundle of furs at its door |
| Headquarters | `gfx/interface/icons/generic_icons/privately_owned_building_icon.dds` (the Market Power box's) | the state card's headquarters mark, 20 px, on a firm's line where it is run from (`te_pa_k_kind` 8, a line only once the rules track reads the headquarters) | `hold_hq` | a grey stone office building with a short clock tower |

The `pa-icons` registry gives `hold_hq` the placeholder `home_hq.dds`, which no line here draws: its slot is the one
above, on the Market Power box's texture. Wiring `hold_post` in means splitting the state card's no-firm icon into one
line for a concession and one for a trading post.

## Marks

| Mark | Placeholder now | Where | Size | Key |
|---|---|---|---|---|
| A petition under way | `gfx/interface/icons/alert_icons/can_establish_company.dds` | the roster's row (`te_pa_firm_row`) and the window's list (`te_pa_actor_switch_row`), beside the firm whose petition runs | 18 px | `petition` (a rolled parchment petition with a red ribbon and a red wax seal) |
| The goal held | `gfx/interface/icons/generic_icons/green_checkmark.dds` | `te_pa_goal_held_icon`, the page's goal list | 20 px | kept: vanilla's tick says "this one", as everywhere in vanilla |
| Reach's largest part | `gfx/interface/icons/generic_icons/trend_up.dds` | `te_pa_page_power`, the `bar_flag` block of each of Reach's three part rows | 18 px | kept vanilla, but not this mark: below |

Reach's largest part is the part that sets Reach, not a part that is rising, which is what a trend arrow says
elsewhere (rule 5). The tick the goal list uses for the goal held says "the one that counts" and needs no new art: a
one-path change at the wiring task (`green_checkmark.dds` in the three `bar_flag` blocks).

## Top-bar alerts

Set in `common/alert_types/te_pa_alerts.txt` (§ Declared Moves), drawn at the top bar's alert size.

| Alert | Picture | Key | Shows |
|---|---|---|---|
| `te_pa_move_pending` (yellow): a firm's petition before the government | `gfx/interface/icons/private_actors_icons/move_pending.dds` (painted; until 2026-11-30 vanilla's `gfx/interface/icons/alert_icons/can_establish_company.dds`) | `move_pending` | the petition on a small closed brass-bound ledger |
| `te_pa_move_due` (red): the petition falls due with no posture set by hand | `gfx/interface/icons/private_actors_icons/move_due.dds` (painted; until 2026-11-30 vanilla's `gfx/interface/icons/alert_icons/company_losing_prosperity.dds`) | `move_due` | the petition against an hourglass almost run out |
| `te_pa_move_abroad`: a move abroad that concerns us | `gfx/interface/icons/private_actors_icons/move_abroad.dds` (painted; until 2026-11-30 vanilla's `gfx/interface/icons/alert_icons/can_establish_company.dds`) | `move_abroad` | the petition before a small steamship with one red funnel |
| `te_pa_org_armed` (red): an organization of ours keeps an armed wing (organizations A1b) | `gfx/interface/icons/private_actors_icons/org_armed.dds` (painted 2026-12-02; the owner's review pending) | `org_armed` | two crossed rifles, a red armband knotted where they cross |
| `te_pa_org_underground` (yellow): an organization of ours went underground in the last three months | `gfx/interface/icons/private_actors_icons/org_underground.dds` (painted 2026-12-02; the owner's review pending) | `org_underground` | a shuttered oil lantern on a tied bundle of brown paper |

## Not placeholders

- **A firm's company icon** (`[Company.GetCompanyType.GetIcon]`) on the roster's row, the petition box, the window's list
  and the page's head, and on the state card's line of a firm, with vanilla's company tooltip, and **a foreign firm's
  home flag** (`tiny_flag`) on the state card. They are the engine's, kept as they are.
- **A building's own icon** (`[BuildingOwnership.GetOwnedBuilding.GetIcon]`) in the page's Property list, as vanilla's
  company panel draws it.
- **Bar parts and lines**: `gfx/interface/backgrounds/white.dds` and `gfx/interface/icons/generic_icons/transparent.dds`
  in `te_pa_page_signed_row` (Boldness's terms) and `te_pa_page_mark` (a ceiling or a step of the ladder on a bar), tinted
  by `color`. They draw shapes, not pictures, and are kept.
- **The Help page's "?"**, the window's frame and close button and the arrows (`button_icon_goto`) are vanilla's widgets.

## Not yet registered

Keys the GUI needs that the `pa` registry does not hold yet.

| Key | Slot | Subject |
|---|---|---|
| `ov_condition` | the overview's Condition box, 44 px, in place of its three trend arrows | a round brass barometer with a white face and a black needle |

## Registered, not yet placed

Keys the `pa-icons` branch registered that no texture line draws yet, with where each would go. Placing them is a GUI
change for the wiring task; the registry's `now` field names a vanilla icon for each, which no line here draws.

| Key | Where it would go |
|---|---|
| `hold_town_harsh` | the company town's chip, card head and state card line while the town is harsh (`te_pa_r_town_harsh` 1 on the row, `te_pa_k_kind` 4 on the line), in place of the mild town's; today both kinds draw one texture |
| `posture_favored`, `posture_tolerated`, `posture_restrained` | before the posture's word in the page's head (`te_pa_page_header`, the 192 cell beside the three buttons), the one in force |
| `goal_inputs`, `goal_market`, `goal_abroad`, `goal_law`, `goal_dominance`, `goal_labor`, `goal_tech`, `goal_survival` | before each goal's name in the page's goal list (`te_pa_page_goal_row`, which draws a goal as a text bar beside the held tick), and before the goal on the roster's row (its 150 goal cell, where it would cost width) |
| `cur_funds`, `cur_conn`, `cur_stand` | before each currency's figure on the page (`te_pa_page_meter`, the 192 text cell); the roster's three short bars (40 by 12) have no room |
| `power`, `boldness` | in the page's Market Power and Boldness headings (`te_pa_page_power`, `te_pa_page_boldness`, each a `te_pa_heading`) |
