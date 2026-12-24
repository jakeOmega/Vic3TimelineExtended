# Movements: the long-run probe (TE_MV_LONG)

The probe gathers evidence for an actor hosted on a political movement (organized labor on vanilla's labor
movement). It answers three questions that only a long game can:

- how long movements live and how they end;
- how many form and disband each year;
- what a civil war's winner keeps of the nation's movements.

It writes `debug.log` lines and variables that nothing else reads. Nothing in play changes.

**The code:**
- `common/on_actions/te_mv_probe_on_actions.txt`, the hooks;
- `common/script_values/te_mv_probe_values.txt`, which holds the switch `te_mv_probe_on` and the type codes.

**The switch.** The probe is **off since 2026-12-01** (`te_mv_probe_on = 0`): the 1900 run answered what it was
built to find (§ Results). To run it again, set `te_mv_probe_on = 1` in `te_mv_probe_values.txt` and deploy; every
hook reads the switch, so nothing else changes. To remove the probe, delete both files; nothing else refers to them.

**Intended run.** An unattended AI-only game, `python3 -m game_qa fixture --until 1900`, on a build that has the
probe deployed. A dated fixture loads only the deployed mod, so the probe has to be in the mod rather than in a
variant folder.

## Results

Read on 2026-12-01 from the `TE_MV_LONG` lines of the overnight AI-only run, 1836 to 1900 (main at `02aea1d20`),
with the greps of § Getting answers from a run, and from its 1900 save loaded in a new session (§ Save and reload).

- **A movement holds variables for its whole life and through a save.** All 1,097 movements that disbanded in the
  64 years had a readable stamp at disbanding (`marker=1`), the oldest 764 months old. On the 1900 save, reloaded,
  every British movement still carried its stamp.
- **A civil war's winner keeps everything or nothing.** Where the original country won, it kept 465 of its 478
  movements (370 of 380 after a revolution, 95 of 98 after a secession), stamps and all. Where the uprising won, it
  kept 0 of 196 (0 of 110, 0 of 86). An actor hosted on a movement must keep its state on the country, as the firms
  do, and rebuild it on the winner's own movement.
- **How many.** 1,090 movements in 291 countries in 1836; 1,329 in 194 countries in 1900, a mean of 6.85 a
  country, the most 15 (Britain), 24 countries with 10 or more. A labor movement in 1 country in 1836, in 48 in
  1900.
- **How long they live.** A median of 89 months; a quarter under 13 months, a quarter over 296. 126 of the 1,097
  ended inside their first year.
- **Formation and disbanding.** About 35 formed and 17 disbanded a year in the world (3,350 formed, 1,090 of them
  at the start, and 1,097 disbanded in 64 years).

## The lines

Each line starts `TE_MV_LONG <kind>`, followed by `key=value` fields.

Fields that recur:

| Field | Meaning |
|---|---|
| `tag` | The country's tag. In a civil war, both objects share one tag, so `side` tells them apart. |
| `type` | The movement type as a number. The codes are in the table at the end. |
| `m` | The month as `year × 12 + month`, with January = 0 (`te_history_month_index`). |
| `date` | The game date as text. |
| `serial` | The movement's running number. `-1` means it could not be read. |
| `born` | The month the movement was stamped. `-1` means it could not be read. |
| `marker` | `0`: no stamp could be read. `1`: stamped at formation. `2`: stamped by a yearly sweep, so `born` is the month it was first seen and `age` is a lower bound. |
| `sup`, `act` | Support and activism, each 0 to 1. |
| `cw` | The civil war's number, counted from the start of the game. |
| `side` | `orig` is the government; `rebel` is the uprising. On `war_won`, `1` means the original government won, `2` means the uprising won, and `0` means the war was not marked. |

| Kind | When | Fields |
|---|---|---|
| `formed` | `on_political_movement_formed` (root: the movement) | `tag type serial marker sup m date`. Stamps `te_mvp_serial` and `te_mvp_born` on the movement. |
| `disbanded` | `on_political_movement_disbanded` (root: the movement) | `tag type serial born age marker sup act m date`. `age` is in months. `tag=none` means the owner could not be reached. |
| `seen` | At a new game's start and each year, for a movement with no stamp | `tag type serial m`. The movement is stamped then. At game start, this covers every movement the history made, unless `formed` already fired for it. |
| `year` | At a new game's start and at vanilla's global yearly pulse (`on_yearly_pulse`, once for the world) | `m world countries_with max max_tag labor_countries insurrectionary formed disbanded stamped seen civil_wars date`. `formed` and `disbanded` count since the previous `year` line. `stamped` counts movements whose stamp survived from before this line. `civil_wars` is a running total. |
| `rev_start head`, `sec_start head` | `on_revolution_start`, `on_secession_start` (root: the original country; `scope:target`: the uprising) | `tag cw orig_movements rebel_movements m date`. Gives both countries `te_mvp_cw_id` and `te_mvp_side`. |
| `rev_start cause`, `sec_start cause` | the same hooks | `tag cw type serial born marker m`. One line for each of the original's civil wars, giving the movement that started it, when the war has one. |
| `rev_start mv`, `sec_start mv` | the same hooks | `side tag cw type serial born marker sup m`. One line for each movement of each side. |
| `rev_end head`, `sec_end head` | `on_revolution_end`, `on_secession_end` (root and `scope:target` as at the start) | `side alive tag cw movements m date`. A side that is no longer alive is printed without `tag` or `date` (see below). |
| `rev_end mv`, `sec_end mv` | the same hooks, for each side still alive | `side tag cw type serial born marker sup m` |
| `war_won head`, `war_won mv` | `on_civil_war_won` (root: the winner, after the merge) | `tag side cw movements m date`, then one `mv` line per movement |

**Left out.** Each of these could have produced an error line on every event:

- **The movement's name and the type's name.** No accessor that has been tested prints them, so the type is printed as a number.
- **Any `THIS` accessor on a country that may be dead.** In the 2026-09-26 civil-war probe, such accessors printed blanks. A dead side's head line therefore carries only global figures, and its `cw` number pairs it with the start lines.

Every read of a marker is behind `has_variable`.

If movements cannot hold variables, every `marker` is 0 and `serial` and `born` are `-1`. The lines still pair up:

- `formed` and `disbanded`, by `type` and `tag`;
- civil wars, by `cw` and by the `type` lists.

## Getting answers from a run

The fixture's log is `<backup root>/fixtures/<key>/` or the run folder's `fixture_debug.log`. Use `grep -a`. The
backup root is `/mnt/d/vic3_qa_backups`. The game rolls `debug.log` at 512 KB, but the fixture run keeps its own
log; check that its first `year` line is dated 1836.

```sh
L=<path to the run's debug log>
grep -a "TE_MV_LONG" "$L" > mv_long.txt; wc -l mv_long.txt
```

**Do movements hold a variable, and for how long?**

```sh
grep -a "TE_MV_LONG year " mv_long.txt | sed -E 's/.*m=([0-9]+).*world=([0-9]+).*stamped=([0-9]+) seen=([0-9]+).*/\1 world=\2 stamped=\3 seen=\4/'
```

- `stamped` close to `world` and `seen` small, year after year: the stamp lasts.
- `stamped=0` and `seen` equal to `world` every year: the stamp does not last.
- In the `disbanded` lines, `marker=0` against `marker=1` answers whether the stamp can be read at disbanding.

**Lifetimes by type, in months, for movements stamped at formation:**

```sh
grep -a "TE_MV_LONG disbanded " mv_long.txt | grep -a "marker=1" \
 | sed -E 's/.* type=([0-9]+) .* age=(-?[0-9]+) .*/\1 \2/' \
 | awk '{n[$1]++; s[$1]+=$2; if($2<12) u[$1]++} END {for (t in n) printf "type %s: %d disbanded, mean age %.1f months, %d under 12\n", t, n[t], s[t]/n[t], u[t]}' | sort -n -k2
```

- A large count under 12 months for a type contradicts the define (no disbanding for low support in the first
  year, `MOVEMENT_MIN_SUPPORT_GRACE_MONTHS`). Those movements were ended by the type's `disband_trigger`; vanilla's
  `movement_labor` has no `disband_trigger`.
- A `sup` under 0.025 at disbanding points to low support; a higher `sup` points to the type's `disband_trigger`.
- Labor is type 5. For the labor movement alone, add `grep -a " type=5 "`.

**Disbandings and formations by year.** Take `formed=` and `disbanded=` from the `year` lines, as above. For
labor alone:

```sh
grep -a "TE_MV_LONG \(formed\|disbanded\) " mv_long.txt | grep -a " type=5 " \
 | sed -E 's/TE_MV_LONG ([a-z]+) .* m=([0-9]+).*/\1 \2/' | awk '{y=int($2/12); c[$1" "y]++} END {for (k in c) print k, c[k]}' | sort -k2n
```

**Without stamps, pair the lines by type and tag.** For each `disbanded tag=X type=T`, take the latest earlier
`formed tag=X type=T` (or `seen`) and subtract `m`.

**What survived each civil war:**

```sh
grep -a "TE_MV_LONG \(rev\|sec\)_start\|TE_MV_LONG \(rev\|sec\)_end\|TE_MV_LONG war_won" mv_long.txt \
 | grep -a " cw=4 "      # one war at a time; head lines first
```

- Compare the `serial` list of `rev_start mv side=orig` with that of `war_won mv`.
- On a winner with `side=2` (the uprising won), a serial from the original's list means the movement, or its
  markers, passed to the winner.
- A movement on the winner with `marker=0` is a new movement, or one whose variables were dropped.
- If a type the original had is missing on the winner, the merge did not carry that movement.
- The same comparison, with `rev_end mv side=orig` against `side=rebel`, shows where each movement was when the
  war ended.
- A winner whose `cw` differs from the war in question took part in another uprising at the same time. The
  markers hold only the latest war.
- `on_civil_war_won` may not fire for a secession, so read `sec_end` lines for those.

## Save and reload

A fixture run plays unattended without reloading, so it does not test save-and-reload survival. Its save does.

1. Load the fixture's dated save in a session (`start --fixture 1900` or `--save te_qa_fixture_<key>_d19000101`).
2. Read:
   ```sh
   python3 -m game_qa read "any_political_movement = { has_variable = te_mvp_born }" \
     "any_political_movement = { has_variable = te_mvp_serial }"
   ```

Yes to both means a movement's variables are written to the save and read back. Before the reload, the last
`year` line's `stamped` figure says how many movements carried the stamp.

## Movement type codes

From `te_mvp_type_code`. Change this table and the script value together.

| Code | Type | Code | Type | Code | Type |
|---|---|---|---|---|---|
| 1 | movement_anti_slavery | 16 | movement_feminist | 31 | movement_orleanist |
| 2 | movement_pro_slavery | 17 | movement_reactionary | 32 | movement_bonapartist |
| 3 | movement_royalist_absolutist | 18 | movement_modernizer | 33 | movement_legitimist |
| 4 | movement_royalist_constitutional | 19 | movement_anti_communist | 34 | movement_carlist |
| 5 | movement_labor | 20 | movement_religious_majority | 35 | movement_miguelist |
| 6 | movement_socialist | 21 | movement_religious_minority | 36 | movement_meiji_restorationist |
| 7 | movement_anarchist | 22 | movement_cultural_majority | 37 | movement_tokugawa_loyalist |
| 8 | movement_communist | 23 | movement_cultural_minority | 38 | movement_cossack |
| 9 | movement_fascist | 24 | movement_minority_rights | 39 | movement_hindu_nationalist |
| 10 | movement_corporatist | 25 | movement_india_pan_national | 40 | movement_muslim_nationalist |
| 11 | movement_liberal | 26 | movement_german_national | 41 | movement_slave_revolt |
| 12 | movement_radical | 27 | movement_italian_national | 42 | movement_environmental (mod) |
| 13 | movement_nihilist | 28 | movement_yugoslav_national | 43 | movement_civil_rights (mod) |
| 14 | movement_positivist | 29 | movement_dominican_national | 44 | movement_anti_war (mod) |
| 15 | movement_land_reform | 30 | movement_utilitarian | 45 | movement_transhumanist (mod) |
|  |  |  |  | 46 | movement_technocratic (mod) |
|  |  |  |  | 47 | movement_pan_religious (mod) |
|  |  |  |  | 48 | movement_corpocratic (mod) |

Code 0 is a type the table does not know: a vanilla type added later, or another mod's type.
