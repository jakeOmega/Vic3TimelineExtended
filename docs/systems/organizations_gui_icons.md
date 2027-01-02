# International Organizations: Emblems

**Status (2027-01-02): rendered and in the game files, not seen in game.** 75 of 84 subjects have art. Nine emblems and one borrowed icon need another try (§ Still to Draw).

**Why.** An organization's emblem defaulted to its purpose's, so nearly every defense had the same swords, and the discs were the United Nations panel's blue ones. The owner asked (2027-01-01) for emblems that read very clearly, with enough of them that repeats are rare.

## The set

One painted symbol on an enamel disc, shown at 40 and 48 px. The disc's color says what the organization is for, the symbol which one it is. Files go to `gfx/interface/icons/organization_icons/<key>.dds`.

| Category | Disc | Symbols |
|---|---|---|
| `org_defense` | red | 12 |
| `org_trade` | green | 11 |
| `org_council` (consultation) | violet | 12 |
| `org_standards` | teal | 7 |
| `org_region` (any purpose, by part of the world) | burnt orange | 10 |
| `org_league` | plum | 7 |
| `org_relief` | cream | 2 |
| `org_joint` | slate | 4: tunnel, station, collider and a general one |
| `org_intel` | charcoal | 3 |
| `org_space` | midnight blue | 4 |
| `org_fund` (the rescue fund) | olive | 3 |

- The Catholic Church keeps the base game's Catholic icon.
- No subject copies a real body's emblem. The red cross itself is protected by law, so the Red Cross gets a nurse's lamp or a doctor's bag.
- **Another look from the same renders:** `subject_tint="gold"` in the categories' spec turns every symbol into gold relief. Move the category's finals aside and compose again; nothing is rendered twice. With no disc, use `mode="cutout"`. Flat one-color symbols, as on the base game's power bloc emblems, need `SILHOUETTE` prompts and a new render.

## A render session

Needs the owner's yes, the game closed and the graphics card free. The command renders every subject that has no seed.

```
CATS="$(for c in defense trade council standards region league relief joint intel space fund; do echo --category org_$c; done) \
  --category journal_entry --category treaty_article --category diplomatic_action --category principle"
KEYS="$(cd scripts/image_pipeline && python3 -c "from icon_prompts import ICONS
print(*(k for e in ICONS.values() for k, v in e.items() if v.get('seed', 0) is None))")"
FLUX_MODEL_DIR=~/models/FLUX.1-schnell HF_HUB_OFFLINE=1 VIC3_BASE_GAME=<game install> \
  timeout 10800 .venv-img/bin/python scripts/image_pipeline/generate_icons.py --stage render --seeds 2 $CATS --only $KEYS
```

`--only` keeps the four shared categories from rendering the icons they already have. Then `--stage compose`, `--stage sheet`, a look at every pick at 40 px, seeds into the registry, `--stage write`, and `--stage wire` for the four categories with entity files.

## How the game uses them

1. **Codes** (`te_io_em`) are 100 times the purpose (`te_io_k`) and the emblem's place in its group: 101 swords, 1101 lifebuoy. 501 to 510 are the parts of the world, since purpose 5, the Church, needs no group. They are in players' saves: a new emblem goes at its group's end.
2. **Adding one:** an icon in `te_io_emblem` and a button in `te_io_name_picker` (`gui/te_organizations.gui`, op 50 + code), the group's count in `te_io_em_room`, a `te_io_emblem_<code>_tt` text. `test_te_organizations.py` holds them together.
3. **Repeats.** `te_io_em_first` picks one that no living organization has: an AI's by lot (sometimes its region's, for a regional one), a player's the first free, because the page is drawn again at each press. A founder's own pick wins. So a repeat needs a thirteenth defense.
4. **Leagues** go by cause: crown (the old order), urn (the republic), candle (a faith, so two faiths share it), book (separation), dove (peace), cogwheel and wheat (socialism), market stall (free enterprise), open gate (free trade). Joint projects go by work.
5. **Codes below 100** are the art borrowed before. `te_io_em_renew` changes them in older saves within a month. Still in use: 6 (abolition), 14 (the vote), 11 (fusion) and 17 (the Church).
6. **The starts** set their own (`companions/`), no two the same; 2026's are `EMBLEMS` in `build_systems.py`.

## Still to Draw

New subjects wait with seed None: `trade_bridge`, `standards_telegraph`, `league_three_crowns` (the Holy Alliance, which shows the crown until then), `league_plow` (peace), `league_open_lock` (abolition), `league_raised_hand` (the vote), `joint_canal`, `joint_lock`, `joint_fusion`, and the diplomatic action `te_io_ask_vote_against_action`. Abolition and the vote matter most. Weak but used: `defense_helmet`, `defense_knight`, `standards_wheel`, `te_arms_shipment`, `te_war_aid`, `je_te_occ_power`, `je_te_superpowers`.

## Borrowed icons, drawn in the same session

All but the vote against are done.

| Category | Entries |
|---|---|
| `journal_entry` | superpowers, one party, government loans, foreign property, cease-fire line, occupied land, occupying power, map room, frontier AI |
| `treaty_article` | Lend-Lease, Arms Shipment, Government Loan, Economic Aid, War Aid (its payment shares it), AI safety accord |
| `diplomatic_action` | armistice, recognition request, asking for a vote against |
| `principle` | Corpocratic (one for all five tiers) |

Weak ones already in the game, worth another try if there is time. Set the seed to None and use these subjects: `te_neutrality` "a white dove standing on a round grey stone boundary post", `te_stationed_forces` "a green army tent with a wide open flap and a yellow flag on top", `decree_te_arm_guerrillas` "two crossed brown rifles over a green cloth cap", `je_te_air_war` "a fat dark green bomber airplane seen from above at an angle, its wings filling the frame".
