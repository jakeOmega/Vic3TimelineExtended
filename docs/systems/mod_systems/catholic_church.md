# The Catholic Church

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

## What the Church Is

An international organization ([organizations.md](organizations.md)) that nobody founds and that exists from the first
month of every game with `te_organizations_rule` on, 1836 included, and in an older save from the month after loading. It uses the same container,
window, votes and yearly log line, with purpose 5, basis 7, name 501 and emblem 17 (vanilla's Catholic icon). Those numbers
are taken. `global_var:te_io_church` is it, and `te_io_is_church = yes` asks an organization.

**Built so far (2026-12-30):** seats by faith, votes by believers, Standing with Rome, concordats, missions and condemning an
attacker. **Still to come, both agreed by the owner:** popes as characters with conclaves and cardinals, and the questions of the age. Every
figure is a first proposal. Seen in game on 2026-12-30 (February 1836): the page, Standing, missions and a concordat. Not yet: condemning.

**Files:** `te_io_church_*` in `common/` (`script_values`, `scripted_triggers`, `scripted_effects`, `scripted_guis`),
`zz_te_io_church_movements.txt`, the modifiers at the end of `te_io_modifiers.txt`, `te_io_events.7` and `test_te_io_church.py`.

## Seats and Votes

- **A seat is the state religion** (`te_io_ch_faithful`). `te_io_ch_sync` writes the member list anew every month in place of
  `te_io_prune`, subjects included, each with its own seat and vote. State Atheism changes the state religion, so such a country is out.
- **A vote weighs the Catholics who live there** (`te_io_ch_n`, thousands, counted once a year by `te_io_ch_census` because it walks
  every pop), by 0.75 under Freedom of Conscience and 0.5 under Total Separation (`te_io_ch_raw`). They are shared out to 100, as under rule 3's population.
- **The pope's country** (`te_io_ch_leads`) is a Catholic theocracy that holds a state in Lazio, whatever its tag. It may be nobody:
  `global_var:te_io_ch_lead` is then unset and the Church goes on.
- **Left out for the Church:** applying, leaving, admitting and expelling, Support for Entry, joint embargoes, the rules and the
  strength line, and the end of an organization with one member. `te_io_ch_month` stands in for `te_io_org_month`.

## Standing with Rome

`te_io_ch_st`, 0 to 100, on every member and on any other country with at least a tenth of its people Catholic (`te_io_ch_mn`, once a
year). It starts at its target and moves toward it by a point a month. The target is a sum, each part a line on hover:

| Part (`te_io_why_ch*`) | Catholic country | Another faith's |
|---|---|---|
| Base | 50 | 45 |
| Church and state | State Religion +10, Total Separation -15 | State Religion -10, Freedom of Conscience +5, State Atheism -40 |
| Religious Schools | +10 | none |
| The pope's country, or a tenth of relations with it | +20, or -10 to +10 | -10 to +10 |
| Holds Rome, isn't the pope's and has no concordat | -20 | -20 |
| Held against it (`te_io_ch_sn`, to 40, fading by 3 a year) | attacking a Catholic country 15, breaking a concordat 15 or 20 | the same |
| Condemned | -20 | -20 |
| Supports the missions | +10 | +10 |
| Has a concordat | +10, and never below 50 | the same |

**What it does**, by degree (`te_io_ch_grace` above 50, `te_io_ch_gall` below): up to 5 legitimacy and 3 Devout approval either way, for Catholic
countries. For every country with a Standing, vanilla's `movement_radicalism_poor_papal_relations` (Catholic, Carlist, Legitimist
and Miguelist movements) reads it: a quarter more radical at 0, a quarter less at 100. Vanilla's own reading, relations with `c:PAP`,
stops the day the Papal States fall; it stays for a country without a Standing.

- **Concordat** (`te_io_ch_co`, the year it was signed): a button on the Church's page, not a treaty article, because the pope may hold no country to
  sign with. It needs State Religion or Religious Schools and takes 50 authority. It binds for ten years. Giving up both laws ends it and
  costs 20, ending it early 15.
- **Missions** (`te_io_ch_gf`): a thousandth of GDP a year, until stopped. In the budget's Breakdown
  it is part of Cultural Hegemony's spending.
- **The AI** signs where its Standing is below 45 or it holds Rome, with 100 authority free (2% a month), and gives to the missions with two years'
  cost in reserve (1% a month), stopping when its reserves run out.
- **Modifiers are sized in `te_io_events.7`**, a hidden event of the country's own, because `add_modifier` reads its multiplier
  against ROOT. The page's buttons fire `te_io_events.8`, the same without the month's step.

## Condemning an Attacker

Whoever opens a play against a Catholic country can be condemned for two years after (`te_io_ch_ag`): motion 5, which for the Church may name a member,
who has no vote on it. For five years it has 5% less prestige, 20 less Standing, and lost battles cost it 20% more war support. An AI member
leans by its relations with the attacker, and 30 further toward it. In an idle month, 25% of the time, one with relations below 0 moves it.
