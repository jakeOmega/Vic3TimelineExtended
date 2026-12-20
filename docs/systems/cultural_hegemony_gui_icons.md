# Cultural Hegemony GUI: Icons

The overview at the top of the Cultural Hegemony panels has seven icons of its own and a pie pair. The overview is `te_ch_overview_panel` in `gui/journal_entry_widgets/cultural_hegemony_widget.gui`, shown in the journal entry and in the Society panel's Hegemony tab.

The Specialties section (spec § 11.4) has nineteen more: one per specialty and the Foremost laurel. They are vanilla placeholders until the owner renders them; see [Specialties](#specialties-placeholders-until-rendered).

During the style-guide pass these were vanilla placeholders: the entry's own icon for all six tiers, vanilla's warning mark, and two of the models pie's slice textures. PR #586 replaced them. The icons are in `gfx/interface/icons/ch_icons/`. The pie pair is beside the models pie in `gfx/interface/journal_entry_widgets/ch_model_pie/`.

**Where each is set.** Every one is a literal `texture = "…"` line in `cultural_hegemony_widget.gui`, chosen by a display value's code (`ch_disp_tier_code`) or by a scripted GUI (`ch_benchmark_sgui`). No script reads the paths. `ChIconsTest` in `test_cultural_hegemony_layout.py` holds each code to its file and fails on any placeholder left in the overview.

**Remaking one.** The icons come from the icon pipeline (`scripts/image_pipeline/`). The pie pair comes from `scripts/image_pipeline/gen_ch_model_pie_textures.py` (`PANEL_PIES`). Change the entry, re-render, review, then write. The GUI needs no edit unless a file name changes.

**The rule for the set** is the UN's: simple and easy to recognize at 36 px. The tiers share one emblem, a lyre in a laurel wreath, which grows and takes a richer metal as the tier climbs.

## Overview: influence tier

Codes 0–5 are `ch_tier`, which only `ch_set_display_state` writes. The icon is shown at 36 px in the first cell of the overview's first row, with the tier's short name beneath it.

| Code | Tier | Shows | File |
|---|---|---|---|
| 0 | Negligible | a single laurel sprig, greyed, no lyre | `tier_negligible.dds` |
| 1 | Minor | a plain wooden lyre, a small laurel sprig at its foot | `tier_minor.dds` |
| 2 | Moderate | a bronze lyre, a laurel branch along one side | `tier_moderate.dds` |
| 3 | Significant | a bronze lyre in a full bronze laurel wreath | `tier_significant.dds` |
| 4 | Major | a silver lyre in a full silver laurel wreath | `tier_major.dds` |
| 5 | Hegemon | a gold lyre in a full gold laurel wreath, drawn gold rays behind it | `tier_hegemon.dds` |

Two icons were finished by hand after the render:
- The negligible sprig is greyed, because the icon model drew it green in every seed.
- The hegemon's rays are drawn, because no seed drew them.

## Overview: Foreign Cultural Benchmark

The icon is shown at 36 px only while the country carries `cultural_hegemony_foreign_benchmark`, the legitimacy penalty for trailing the leading cultural power. The red word "Benchmark" sits beneath it.

| Shows | File |
|---|---|
| a grey sceptre inside a gold laurel wreath, a red downward arrow beside it | `benchmark.dds` |

## Overview: our cultural share (pie pair)

Our share of global cultural influence is a framed pie, 62 px inside `round_frame_dec.dds`. It is drawn as two stacked `progresspie`s: a full disc for the rest of the world, with our share on top.

Both textures use the pie format (`gui_modding_guide.md`, "Pie charts of script-held data"): frame 1 fully transparent, frame 2 an antialiased disc. The colours pass the dataviz validator against the dark panel. The share history chart's bars use the same amber.

| Layer | Shows | File |
|---|---|---|
| Our share (fill) | an amber disc, `#d89a2b`. The proposed `#c79a4d` failed the validator's normal-vision floor against the grey. | `ch_share_fill.dds` |
| The rest (disc) | a muted warm grey disc, `#8c8474`, the same grey as the UN's `pie_rest` | `ch_share_rest.dds` |

## Specialties: placeholders until rendered

The section's six slot tiles, the picker's rows and the World Specialties grid draw one icon per specialty, at 36 px on a tile and in the grid and at 34 px in the picker. A Foremost laurel, 20 px, marks a specialty whose Foremost the viewer is. Each is set once, in a template at the top of `cultural_hegemony_widget.gui`: `ch_sp_tex_<key>`, and `ch_sp_tex_foremost` for the laurel. Every tile, row and grid cell reads these templates. Swapping the art means changing one `texture` line per template.

The subjects are in the icon pipeline's `ch` category as `specialty_<key>` and `foremost` (seed `None`: not rendered yet). The owner renders them on the GPU machine, then picks a seed per icon and writes it: `scripts/image_pipeline/generate_icons.py --stage render`, `compose`, `sheet`, `write`. Then point each template at its file. `SpecialtyIconsTest` in `test_cultural_hegemony_specialties.py` holds each template to the texture this table names, so change the row and the template together.

The rule for the set is the overview's: one simple object each, readable at 36 px. No specialty borrows a religion's, a party's or a country's emblem.

| Specialty | Template | Subject | Now (placeholder) | Final file |
|---|---|---|---|---|
| Art | `ch_sp_tex_art` | a painter's palette and brushes | placeholder: the Fine Art good, `gfx/interface/icons/goods_icons/fine_art.dds` | `specialty_art.dds` |
| Language | `ch_sp_tex_language` | an open book and a quill | placeholder: the Romanticism technology, `gfx/interface/icons/invention_icons/romanticism.dds` | `specialty_language.dds` |
| Cuisine | `ch_sp_tex_cuisine` | a wine bottle beside a round loaf | placeholder: the Groceries good, `gfx/interface/icons/goods_icons/groceries.dds` | `specialty_cuisine.dds` |
| Tourism | `ch_sp_tex_tourism` | a travel trunk with luggage labels | placeholder: the Tourism good, `gfx/interface/icons/goods_icons/tourism.dds` | `specialty_tourism.dds` |
| Faith | `ch_sp_tex_faith` | a lit candle in a brass holder, no one religion's emblem | placeholder: the Catholic religion, `gfx/interface/icons/religion_icons/catholic.dds` | `specialty_faith.dds` |
| Science | `ch_sp_tex_science` | a brass microscope | placeholder: the University, `gfx/interface/icons/building_icons/building_university.dds` | `specialty_science.dds` |
| Finance | `ch_sp_tex_finance` | a stack of gold coins on a ledger | placeholder: the Financial District, `gfx/interface/icons/building_icons/building_financial_district.dds` | `specialty_finance.dds` |
| Commerce | `ch_sp_tex_commerce` | a balance scale | placeholder: the Trade Center, `gfx/interface/icons/building_icons/building_trade_center.dds` | `specialty_commerce.dds` |
| Fashion | `ch_sp_tex_fashion` | a tailor's dress form | placeholder: the Luxury Clothes good, `gfx/interface/icons/goods_icons/luxury_clothes.dds` | `specialty_fashion.dds` |
| Industry | `ch_sp_tex_industry` | a large gear and a hammer | placeholder: the Tools good, `gfx/interface/icons/goods_icons/tools.dds` | `specialty_industry.dds` |
| Martial | `ch_sp_tex_martial` | crossed sabres | placeholder: the Small Arms good, `gfx/interface/icons/goods_icons/small_arms.dds` | `specialty_martial.dds` |
| Ideology | `ch_sp_tex_ideology` | a raised flaming torch | placeholder: the Liberal ideology, `gfx/interface/icons/ideology_icons/liberal.dds` | `specialty_ideology.dds` |
| Prosperity | `ch_sp_tex_prosperity` | a cornucopia | placeholder: the Luxury Housing good, `gfx/interface/icons/goods_icons/luxury_housing.dds` | `specialty_prosperity.dds` |
| Sport | `ch_sp_tex_sport` | a round leather soccer ball in a laurel wreath | placeholder: the Athletic production method of the mod's monuments, `gfx/interface/icons/production_method_icons/pm_monument_athletic.dds` | `specialty_sport.dds` |
| Cinema | `ch_sp_tex_cinema` | a film reel and strip | placeholder: the Film technology, `gfx/interface/icons/invention_icons/film.dds` | `specialty_cinema.dds` |
| Music | `ch_sp_tex_music` | a gramophone with a brass horn | placeholder: the Services good, `gfx/interface/icons/goods_icons/services.dds` | `specialty_music.dds` |
| Digital Culture | `ch_sp_tex_digital` | a game controller | placeholder: the Digital Access good, `gfx/interface/icons/goods_icons/digital_access.dds` | `specialty_digital.dds` |
| Space | `ch_sp_tex_space` | a rising rocket | placeholder: the Rocket good, `gfx/interface/icons/goods_icons/rocket.dds` | `specialty_space.dds` |
| Foremost | `ch_sp_tex_foremost` | a closed gold laurel wreath tied with a red ribbon | placeholder: the Hegemon tier's icon, `gfx/interface/icons/ch_icons/tier_hegemon.dds` | `foremost.dds` |

**Not placeholders.** A tile that is still locked shows the technology that opens it: Film, Mass Media, Television, Wireless Internet and Social Media. In an early start the Electric Telegraph opens Mass Media's slot as well, and the tile still shows Mass Media's icon. These are each technology's own icon, kept and dimmed: `gfx/interface/icons/invention_icons/film.dds`, `gfx/interface/icons/invention_icons/mass_media.dds`, `gfx/interface/icons/invention_icons/television.dds`, `gfx/interface/icons/invention_icons/wireless_internet.dds` and `gfx/interface/icons/invention_icons/social_media.dds`. The empty tile's plus and the tiles' × are vanilla's button marks. Our own Foremost in the World grid is ringed with vanilla's `round_frame_dec.dds`, as the overview's pie is framed.

## Not from the icon pipeline

- **The exported model's disc.** The overview shows the leading power's political model as that model's slice texture from the models pie (`ch_pie_<model>.dds`, frame 2), so the colour matches the pie and its legend.
- **The trend arrows** are vanilla's `trend_up` / `trend_down` / `trend_nochange`, as the UN's pillar rows use them.
- **World rank** is a number, with no icon.
- **The leading powers** are vanilla's `flag` widget, drawn from the capitals the viewer holds (`ch_leader_seat_1..3`), as the UN overview draws its Security Council.
- **The programs cell** (CH-9, Banking's `te_banking_ov_cell`) shows the Ministry of Culture's own institution icon, `gfx/interface/icons/institution_icons/institution_ministry_of_culture.dds`, dimmed to 40% while the country lacks the law: every program needs the Ministry. It is the institution's icon, not a placeholder.
- **The Hegemony Bonus cell**, beside the programs, shows the `cultural_hegemony_effect` modifier's own icon, vanilla's `gfx/interface/icons/timed_modifier_icons/modifier_flag_positive.dds`, the one the journal entry's modifier strip draws for it, dimmed to 40% while the entry carries no such modifier (under 1% share). It is the modifier's icon, not a placeholder.
- **The Top Cultural Powers board** (CH-2) draws each country with vanilla's `tiny_flag`, from the capital its row container holds (`ch_board_capital`), its change with the trend arrows above, and its political model as that model's slice texture (`ch_pie_<model>.dds`, frame 2) at 14 px, as the models legend does.
