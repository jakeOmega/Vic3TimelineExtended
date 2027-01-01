# International Organizations: Emblems

**Status (2027-01-01): prepared, not rendered.** 84 subjects wait in `scripts/image_pipeline/icon_prompts.py` (`org_defense` to `org_fund`, seed None). The game still draws the 21 borrowed emblems of `te_io_emblem` in `gui/te_organizations.gui`.

**Why.** An organization's emblem defaults to its purpose's, so nearly every defense has the same swords, and the discs are the United Nations panel's blue ones. The owner asked (2027-01-01) for emblems that read very clearly, with enough of them that repeats are rare.

## The set

One painted symbol on an enamel disc, shown at 40 and 48 px. The disc's color says what the organization is for, the symbol which one it is. Files go to `gfx/interface/icons/organization_icons/<key>.dds`.

| Category | Disc | Symbols |
|---|---|---|
| `org_defense` | red | 12 |
| `org_trade` | green | 12 |
| `org_council` (consultation) | violet | 12 |
| `org_standards` | teal | 8 |
| `org_region` (any purpose, by part of the world) | burnt orange | 10 |
| `org_league` | plum | 11 |
| `org_relief` | cream | 2 |
| `org_joint` | slate | 7, one for each work and a general one |
| `org_intel` | charcoal | 3 |
| `org_space` | midnight blue | 4 |
| `org_fund` (the rescue fund) | olive | 3 |

- The Catholic Church keeps the base game's Catholic icon.
- No subject copies a real body's emblem. The red cross itself is protected by law, so the Red Cross gets a nurse's lamp or a doctor's bag.
- **Another look from the same renders:** `subject_tint="gold"` in the categories' spec turns every symbol into gold relief. Move the category's finals aside and compose again; nothing is rendered twice. With no disc, use `mode="cutout"`. Flat one-color symbols, as on the base game's power bloc emblems, need `SILHOUETTE` prompts and a new render.

## The render session

Needs the owner's yes, the game closed and the graphics card free. About 190 images with the borrowed icons below (two candidates each), some 90 minutes; the emblems alone are 152.

```
CATS="$(for c in defense trade council standards region league relief joint intel space fund; do echo --category org_$c; done) \
  --category journal_entry --category treaty_article --category diplomatic_action --category principle"
KEYS="$(cd scripts/image_pipeline && python3 -c "from icon_prompts import ICONS
print(*(k for e in ICONS.values() for k, v in e.items() if v.get('seed', 0) is None))")"
FLUX_MODEL_DIR=~/models/FLUX.1-schnell HF_HUB_OFFLINE=1 VIC3_BASE_GAME=<game install> \
  timeout 10800 .venv-img/bin/python scripts/image_pipeline/generate_icons.py --stage render --seeds 2 $CATS --only $KEYS
```

`--only` keeps the four shared categories from rendering the icons they already have. Then `--stage compose`, `--stage sheet`, a look at every pick at 40 px, seeds into the registry, `--stage write`, and `--stage wire` for the four categories with entity files.

## Wiring the emblems (after the render)

1. Codes 1 to 21 are in players' saves: keep each meaning what it shows, pointed at the nearest new symbol. New ones start at 23 (the rescue fund takes 22).
2. `te_io_emblem` gets one `icon` a code, and the founding page's picker shows the symbols of the chosen purpose and `org_region`'s, not all 84.
3. **Repeats.** `te_io_name_parts` picks at random among the purpose's symbols that no living organization has, and any of them once all are taken. A founder's own pick (`te_io_qe`) still wins. So a repeat needs a thirteenth defense.
4. Leagues by cause: crown (monarchs), urn (republics), candle (a faith), book (free conscience), three crowns (Holy Alliance), plow (peace), cogwheel and wheat (socialism), market stall (free enterprise), open padlock (abolition), raised hand (the vote), open gate (free trade). Joint projects by work.
5. The starts set `te_io_em` themselves (`companions/`): give each of theirs its own.
6. `test_te_organizations.py` holds the emblem list to its art. In `te_io_name_sgui` every op above 50 is an emblem, 50 + its code, so new codes need no new op.

## Borrowed icons for the same session

These have a subject waiting in their own category, seed None. All but the vote are for systems that show a base game stand-in.

| Category | Entries |
|---|---|
| `journal_entry` | superpowers, one party, government loans, foreign property, cease-fire line, occupied land, occupying power, map room, frontier AI |
| `treaty_article` | Lend-Lease, Arms Shipment, Government Loan, Economic Aid, War Aid (its payment shares it), AI safety accord |
| `diplomatic_action` | armistice, recognition request, asking for a vote against |
| `principle` | Corpocratic (one for all five tiers) |

Weak ones already in the game, worth another try if there is time. Set the seed to None and use these subjects: `te_neutrality` "a white dove standing on a round grey stone boundary post", `te_stationed_forces` "a green army tent with a wide open flap and a yellow flag on top", `decree_te_arm_guerrillas` "two crossed brown rifles over a green cloth cap", `je_te_air_war` "a fat dark green bomber airplane seen from above at an angle, its wings filling the frame".
