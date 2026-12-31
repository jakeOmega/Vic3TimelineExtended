# Hiring, Quitting and Empty Buildings

Why a building that should be full loses staff, and what brings them back. Read this before you explain empty universities, administrations or wonders, and before you build a mechanic on wages, job satisfaction or hiring.

**In short:** government staff who disappear have moved to another state. Low pay makes that much likelier, but it also happens at normal pay. A building refills once people stop leaving, even if pay stays very low.

Studied in December 2026 on game version 1.15.3, mostly on universities, in five test games of the 2026 start. How each claim is marked:

- **Shown**: the game's files, a save or a controlled test shows it directly.
- **Likely**: the evidence fits, but another cause isn't ruled out.
- **Unknown**: looked for and not found.

The rules behind it are in [`vanilla_pops_reference.md`](../vanilla/vanilla_pops_reference.md) § 11 and § 12 and [`vanilla_economy_reference.md`](../vanilla/vanilla_economy_reference.md) § 8.

## A Building Is Empty: What to Check

1. **Is it government-run?** Private buildings lay people off when they lose money. Read the building's Hiring Status first. The rest of this list is about government buildings.
2. **What is government pay now?** The AI changes it by itself (see below), so read it in the save or log, not from what you set at the start.
3. **Which professions are missing?** Small groups go first. Universities lost clerks, soldiers, engineers and officers and kept their academics, whose groups are about three times as large.
4. **Did the state lose people in the same weeks?** If it shrank by about the size of the missing groups, they moved.
5. **Are trained people short?** Check before blaming qualifications. In the test where we counted, each state that lost skilled university staff had over 100 trained people to spare per worker lost.
6. **Is it already refilling?** A building fills at most 10% of a profession's posts a week.

## What Is Known

| Finding | How sure |
|---|---|
| Government staff leave by moving to another state; block moving and they stay, however unhappy | Shown |
| Very low pay puts 94% of university staff at or below zero satisfaction; low pay 20%; normal pay 6% | Shown |
| Pay counts far more in satisfaction than living standard | Shown |
| Staff can also leave with satisfaction above zero | Shown |
| A country at very low pay stays full if few people move between its states (Russia) | Shown |
| Migration laws don't hold staff in their own country's states | Shown for Russia and Italy, one game |
| Buildings refill at unchanged very low pay once people stop leaving | Shown for France |
| Government workers aren't poached by other employers: they never count as jobseekers | Shown (the game's concept text) |
| Small groups leave whole because a move leaves no group under 1,000 behind | Likely |
| Why few people move between Russia's states | Unknown |
| Why France's university staff left while unhappier private workers stayed | Unknown |
| What movers do when they arrive | Unknown |

## Job Satisfaction

Every pop has one score, `job_satisfaction` in a save. At or below zero, a private worker looks for another job, and any worker is much likelier to move to another state. It isn't a hard line for moving: 27 of 698 groups waiting to move scored above zero.

| Part of the score | Points in this mod |
|---|---|
| Base | −130 |
| Having a job, times the building's job attractiveness | +100 |
| Government job | +50 |
| Each percent of pay above or below the country's normal | +1 or −1 |
| Each level of living standard above or below the expected one | +1 or −1 (vanilla 3) |
| Each level above or below its social class in the state | +2 or −2 |
| Each level above or below its social class in the country | +1 or −1 |
| Income covers expenses | 0 (vanilla +1,000) |
| Income doesn't cover expenses | −100 |
| Newly hired, until the pop's next wealth update | +1,000 |

Dividends, losses and being qualified for a better job add smaller parts. The defines are `JOB_SATISFACTION_*`; the mod's two changes are in `common/defines/extra_defines.txt`.

A government job at normal pay should therefore score about 20, and one at very low pay, roughly 40% less, about −20. University groups on May 1 of one test game:

| Pay | Middle score | At or below zero |
|---|---|---|
| Normal | 24 | 6% |
| Low | 12 | 20% |
| Very low | −18 | 94% |

Government Administrations scored the same within a point or two. Art academies, construction and private workers sat around −30 to −50 at any government pay, because they don't get the 50 points.

## Moving to Another State

- **Blocking moves keeps staff (shown).** With `state_migration_quota_mult` at −1 in every state of Italy and Spain, their universities stayed at 99% to 100% for four months at very low pay. Without it they fell to 79% and 78%. Satisfaction was just as low both times.
- **Countries with one state keep unhappy staff (shown).** Only 2 of 524 unhappy government groups disappeared there between two saves. In countries with five or more states it was 211 of 1,275 groups under 2,000 people.
- **The save names who is about to go (shown).** Each state's `migration_buckets` list the waiting groups and their target state. Of the 16 waiting groups that worked at a university or administration, 14 were gone by the next save.
- **Small groups go whole (likely).** A bucket moves at `BUCKET_MIGRATION_THRESHOLD` (1,000 people), and `BUCKET_MIGRATION_MIN_LEFTOVER_THRESHOLD` (1,000) limits how few may stay. Unhappy government groups gone by the next save: 42% of those under 500 people, 17% at 2,000 to 3,000, and 1% over 5,000.
- **Movement can come at normal pay (shown).** In January, 18 French university groups left at normal pay with scores of 8 to 48. They held about 31,000 people, and the French states that shrank lost about 36,000 in the same three weeks. Only Île-de-France gained many, about 40,000 a week, so it is the likely destination.

**Russia** shows both halves. Its staff were as unhappy as Italy's, yet its universities stood at 98% on May 1. With five times the usual number allowed to move, they fell to 78% in February. Its migration law isn't the reason. Without Migration Controls Russia stayed at 98%, while Italy with them fell to 75%.

## Hiring and Refilling

These are vanilla defines, unchanged by the mod.

- **Hiring:** 1% to 10% of a profession's posts a week (`DEFAULT_MIN_HIRING_RATE`, `DEFAULT_MAX_HIRING_RATE`).
- **After a failed try:** four weeks' wait, unless the building raises pay or changes its rate (`BUILDING_FAILED_HIRE_COOLDOWN_WEEKS_WITHOUT_WAGE_RAISE`).
- **Balance:** no hiring while two professions differ by more than 10 points in how full they are, and layoffs of the fuller ones past a further 20 points (`EMPLOYMENT_PROPORTIONALITY_*`). Officers, soldiers and peasants are exempt.
- **Changing jobs:** a worker needs 10% more pay (`MIN_RAISE_TO_HIRE`).
- **Layoffs:** 5% at a time, then no hiring for four weeks (`BUILDING_LAYOFFS_DECREASE_BY`, `BUILDING_LAYOFF_HIRING_COOLDOWN_WEEKS`).

France went from 85% in February to 99% in May at very low pay, with all its staff still at or below zero. By then clerks and soldiers had left most French states once, and nearly all the newly hired groups stayed. Why they stayed isn't known.

## The AI Changes Government Pay by Itself

The AI cuts government pay one level when income is under 1.05 times spending, or debt is over a quarter of the limit. It restores it at 1.25 times (`WAGE_*` in vanilla's `common/defines/00_ai.txt`; look in the mod's defines for a later change). A test that sets pay once is therefore not a test of that pay: ours reset it weekly and still found it cut in between. American staff left in the weeks around those cuts, which makes them the likely cause.

## What This Means for Mechanics

- **Pay moves people.** Very low government pay empties the weaker states, but only where people move easily.
- **More graduates won't fill these posts.** The people who leave are already trained.
- **Lower living standards alone won't empty a building.** A level costs at most about 4 points; 10% less pay costs 10.
- **Anything that lets more people move also reaches staffing.** That includes `state_migration_quota_mult` and whatever raises one state's migration attraction above the rest.
- **To keep one kind of building staffed,** give its production method `building_job_attractiveness_mult`. Each +1 adds 100 points. The mod's air bases and grid stations have +5, and their middle groups scored 494 and 471.
- **`JOB_SATISFACTION_GOVERNMENT` at 100 instead of 50 keeps staff at any pay.** Universities stayed full in all seven countries we followed. It also makes underpaying staff nearly free, in every start, so it isn't used.

## How to Check It in a Save

This needs a **plain-text** save, which debug mode writes. Two saves a week apart are best: over months, a group may also have merged with another.

What to read, by section:

| Section | Fields |
|---|---|
| `pops` | `type`, `workforce`, `dependents`, `location` (state id), `workplace` (building id), `job_satisfaction` |
| `building_manager` | `building`, `levels`, `staffing` (in levels), `state` |
| `states` | `country`, `region`, `migration_buckets` (pop ids and `target_state`) |
| `country_manager` | `definition` (the tag), `salaries` (government pay; missing means normal) |

A pop id that is gone, or holds almost nobody, in the later save has left. The script below prints, for the 25 countries with the most levels, how full a building type is, its satisfaction, and what left from one save to the next. Save it outside the repo and run `python3 staffing.py university before.v3 after.v3`.

```python
import re, statistics, sys
from collections import Counter, defaultdict

def load(path):
    text = open(path, encoding="utf-8", errors="replace").read()
    heads = [(m.start(), m[1]) for m in re.finditer(r"\n([a-z_]+)=\{\n\tdatabase=", text)]
    ends = [start for start, _ in heads[1:]] + [len(text)]
    want = ("pops", "building_manager", "states", "country_manager")
    out = {}
    for (start, name), end in zip(heads, ends):
        if name in want:
            out[name] = {
                int(m[1]): dict(re.findall(r"(?:^|\n)\t([a-z_]+)=([^{\n]+)", m[2]))
                for m in re.finditer(r"\n(\d+)=\{\n(.*?)\n\}(?=\n)", text[start:end], re.S)
            }
    return [out[name] for name in want]

def people(pop):
    return int(pop.get("workforce", 0)) + int(pop.get("dependents", 0))

def owner(state_id, states, countries):
    country = countries.get(int(states.get(int(state_id), {}).get("country", -1)), {})
    return country.get("definition", "?").strip('"')

kind = "building_" + sys.argv[1]
pops, buildings, states, countries = load(sys.argv[2])
later = load(sys.argv[3])[0]
size, size_later = Counter(), Counter()
for table, total in ((pops, size), (later, size_later)):
    for pop in table.values():
        total[pop.get("location")] += people(pop)

levels, staffed, scores, left = Counter(), Counter(), defaultdict(list), defaultdict(list)
for b in buildings.values():
    if b.get("building") == kind:
        tag = owner(b["state"], states, countries)
        levels[tag] += float(b.get("levels", 0))
        staffed[tag] += float(b.get("staffing", 0))
for i, pop in pops.items():
    work = buildings.get(int(pop.get("workplace", -1)), {})
    if work.get("building") != kind or int(pop.get("workforce", 0)) < 30:
        continue
    tag, score = owner(pop["location"], states, countries), float(pop.get("job_satisfaction", 0))
    scores[tag].append(score)
    if people(later.get(i, {})) < 0.2 * people(pop):
        state = pop["location"]
        left[tag].append((pop["type"], people(pop), round(score), "state change", size_later[state] - size[state]))
for tag, _ in levels.most_common(25):
    if scores[tag]:
        low = sum(s <= 0 for s in scores[tag]) / len(scores[tag])
        print(f"{tag} staffed {staffed[tag] / levels[tag]:.0%}, middle score {statistics.median(scores[tag]):.0f}, "
              f"at or below zero {low:.0%}, left {len(left[tag])} of {len(scores[tag])}")
        for row in left[tag][:5]:
            print("   ", *row)
```

Two traps:

- `pop_migration_statistics` covers only the last tick, so it can't say where people went over a week.
- A save doesn't store migration attraction. Work it out from the `MIGRATION_PULL_*` defines, or read it in the game.

## How to Check It in a Log

Script can count staff by profession and log the count each week. Compare it with the last count; a drop of more than half in a week is a group that left.

```
# State scope, from a hidden event fired every seven days
set_local_variable = { name = te_staff value = 0 }
every_scope_pop = {
	limit = {
		is_pop_type = clerks
		pop_employment_building = building_university
	}
	change_local_variable = { name = te_staff add = workforce }
}
set_variable = { name = te_staff_log value = local_var:te_staff }
debug_log = "TE_STAFF date=[TimeKeeper.GetCurrentDate.GetString] state=[THIS.GetState.GetNameNoFormatting] clerks=[THIS.Var('te_staff_log').GetValue|0]"
```

- Nothing in script reads moves alone. A state's change in people is births less deaths plus net moves.
- `government_wage_level_value` reads pay as 0 very low, 1 low, 2 normal.
- `debug.log` rolls over at 512 KB, so keep every generation.

## The Test Games

Each ran unattended on the same build of the 2026 start, with a small test-only mod loaded last. Figures are university staff divided by posts, for the whole country. Each is one game, so small differences may be chance.

**Pay held for six months** (January to July). On July 1, with pay held at normal, the United States stood at 99% and Germany at 100%, against 78% and 82% in the game before, where the AI had cut both to very low. At very low pay, Britain stood at 90%, Italy at 77% and Spain at 94% after a low of 78%. All three had been at 100% at normal pay.

**Government bonus at 100** (January to July). `JOB_SATISFACTION_GOVERNMENT` was doubled and pay held as above. Universities were at 100% on July 1 in all seven countries, and none of their groups disappeared.

**Closed doors** (January to May). Moving was switched off in Italy and Spain and allowed five times over in Russia.

| Country | Change | February 2 | May 2 |
|---|---|---|---|
| Italy, Spain | Very low pay, nobody moves in or out of any state | 100% | 100% |
| Russia | Very low pay, quota +4 | 79% | 85% |
| France | Very low pay | 86% | 99% |
| Britain | Very low pay | 100% | 96% |
| United States | Normal pay, found cut to low at three weekly checks | 100% | 95% |
| Germany | Normal pay, found cut to low at three weekly checks | 100% | 100% |
| Japan | Left to the AI, which cut pay to very low by March | 100% | 90% |

**Migration laws** (January to April), with a save each week in January.

| Country | Change | February 2 | April 2 |
|---|---|---|---|
| Russia | No Migration Controls, very low pay | 98% | 98% |
| Italy | Migration Controls, very low pay | 86% | 75% |
| Spain | Very low pay, its own law (Selective Immigration) | 85% | 80% |
| France | Left to the AI: normal pay until March, then low | 86% | 96% |
| Britain | Very low pay | 100% | 98% |
| United States | Normal pay, found cut once | 100% | 99% |
| Germany | Normal pay, found cut twice | 100% | 100% |
| Japan | Left to the AI, which cut pay to very low by March | 100% | 95% |

### The Test Mod's Script

To hold pay, run this on a country every week:

```
te_test_hold_pay = {
	if = {
		limit = { NOT = { government_wage_level = $LEVEL$ } }
		debug_log = "TE_TEST reset date=[TimeKeeper.GetCurrentDate.GetString] tag=[THIS.GetCountry.GetTagName] to=$LEVEL$"
		set_government_wage_level = $LEVEL$	# very_low, low, medium
	}
}
```

To open or close a state, add a static modifier with `state_migration_quota_mult = 1` and scale it, −1 to close and 4 for five times as many. Every other quota line adds to the same sum, so aim for a total and correct it weekly. A multiplier's `var:` is read on ROOT, so apply it from a hidden event on the state:

```
# Country scope
every_scope_state = {
	if = {
		limit = { NOT = { has_variable = te_test_door } }
		set_variable = { name = te_test_door value = 0 }
	}
	change_variable = {
		name = te_test_door
		add = {
			value = $TARGET$
			subtract = modifier:state_migration_quota_mult
		}
	}
	trigger_event = { id = te_test.1 }
}

# te_test.1: type = state_event, hidden = yes
immediate = {
	remove_modifier = te_test_door_modifier
	add_modifier = {
		name = te_test_door_modifier
		multiplier = var:te_test_door
	}
}
```

Log the total a week later rather than at once, because a modifier added in an effect can't be read in the same one.

## Limits

- All of this is from the 2026 start. The 1836 and 1946 starts use the same rules, but pay, group sizes and markets differ.
- Between saves two to five months apart, a few groups counted as gone may have merged with others. With the government bonus at 100, no university group in the seven countries disappeared, so merging is rare.
- Closing Italy and Spain also took away destinations for France's staff, which may be part of why France recovered in that game.
