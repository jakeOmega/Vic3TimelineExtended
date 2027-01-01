# The Catholic Church

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

## What the Church Is

An international organization ([organizations.md](organizations.md)) that nobody founds and that exists from the first
month of every game with `te_organizations_rule` on, 1836 included, and in an older save from the month after loading. It uses the same container,
window, votes and yearly log line, with purpose 5, basis 7, name 501 and emblem 17 (vanilla's Catholic icon). Those numbers
are taken. `global_var:te_io_church` is it, and `te_io_is_church = yes` asks an organization.

**Built so far (2026-12-30):** seats by faith, votes by believers, Standing with Rome, concordats, missions and condemning an
attacker; since 2026-12-31 popes, cardinals and conclaves (below; seen in game the same day, February 1836 to January 1837). Since 2027-01-01 councils settle the questions of the age (below). Every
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
year). A Catholic country that turns to State Atheism or another faith keeps its Standing and what is held against it if that many of its people are Catholic. It starts at its target and moves toward it by a point a month. The target is a sum, each part a line on hover:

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
| What the pope's temper asks (`te_io_why_chtemper`) | -15 to +15 | the same |

**What it does**, by degree (`te_io_ch_grace` above 50, `te_io_ch_gall` below): up to 5 legitimacy and 3 Devout approval either way, for Catholic
countries. For every country with a Standing, vanilla's `movement_radicalism_poor_papal_relations` (Catholic, Carlist, Legitimist
and Miguelist movements) reads it: a quarter more radical at 0, a quarter less at 100. Vanilla's own reading, relations with `c:PAP`,
stops the day the Papal States fall; it stays for a country without a Standing.

- **Concordat** (`te_io_ch_co`, the year it was signed): a button on the Church's page, not a treaty article, because the pope may hold no country to
  sign with. It needs State Religion or Religious Schools and takes 50 authority. It binds for ten years. Giving up both laws ends it and
  costs 20, ending it early 15. Once a council has said that a state can be separate from the Church (`te_io_ch_hold_council`, a global flag, until another says otherwise) it stands under any law but State Atheism, as after the
  Second Vatican Council, and takes 10 authority and gives 5 Standing instead of 50 and 10 (`te_io_ch_pact_cost`, `te_io_ch_pact_gain`); 50 is still the least. A later start calls the effect in its set-up.
- **Missions** (`te_io_ch_gf`): a thousandth of GDP a year, until stopped. In the budget's Breakdown
  it is part of Cultural Hegemony's spending.
- **The AI** signs where its Standing is below 45 or it holds Rome, with 100 authority free (2% a month), and gives to the missions with two years'
  cost in reserve (1% a month), stopping when its reserves run out. A gift out of
  savings, so it asks for gold, where a member's share of a bill goes by debt (`te_io_sa_means`).
- **Modifiers are sized in `te_io_events.7`**, a hidden event of the country's own, because `add_modifier` reads its multiplier
  against ROOT. The page's buttons fire `te_io_events.8`, the same without the month's step.

## Condemning an Attacker

Whoever opens a play against a Catholic country can be condemned for two years after (`te_io_ch_ag`): motion 5, which for the Church may name a member,
who has no vote on it. For five years it has 5% less prestige, 20 less Standing, and lost battles cost it 20% more war support. An AI member
leans by its relations with the attacker, and 30 further toward it. In an idle month, 25% of the time, one with relations below 0 moves it.

## The Pope, His Cardinals and the Conclave

**Files:** `te_io_pope_*` in `common/` (effects, triggers, values, scripted_guis, custom loc), `events/te_io_pope_events.txt`, two hooks at the end
of `te_io_on_actions.txt`, and `test_te_io_pope.py`. The header of the effects file lists every variable.

- **The pope is written on the Church, a cardinal is a container** (tag `te_io_cardinal`, list `te_io_cas`). Both carry a temper `te_io_ca_t` (1 to 11), a home
  `te_io_ca_c`, a year of birth `te_io_ca_b` and a month of death `te_io_ca_d`, drawn once. A cardinal is no character: twenty more
  characters would do nothing for the game. A home country that is gone passes him to whoever holds its old capital (`te_io_ca_mend`).
- **First pope:** Gregory XVI, vanilla's own character, in 1836; Pius XII in a start of 1939 to 1957; otherwise somebody is drawn, as in a save from before this.
- **Appointments** (`te_io_ca_name_one`): half a chance a month for each month a seat is empty. The home is drawn by weight (`te_io_ca_weight`): Catholics, Standing, the
  pope's country, and three times as much for Italians before 1950. `random_country` can't take a script value as a weight, so countries roll in turn (`te_io_ca_draw`).
- **Names** carry their number (`te_io_pn_209` is Pius IX), because the game would count only popes who rule. Each of twelve names can go up by eight.

**Tempers** move a country's Standing (`te_io_why_chtemper`, each value also written in `te_io_pt_<n>_asks`; a test compares them). Besides, an Ultramontane makes
every other part count 25% more, a Missionary halves the cost of the missions, a Mystic gives the Devout 10% political strength and a Liberationist moves three interest groups' approval.

**The conclave.** It opens with the month after a death (`te_io_po_v` counts months). Three candidates of three tempers; each cardinal likes a candidate for his temper (30, or 15 in the same
camp), his country (30, or a fifth of relations) and by chance (0 to 40). Ballots are hidden events, `.7`, four a month on some member. After the first the last man drops out; each week 15% of the
others go to the leader and 5% leave him. Two thirds win. In a simulation about 1 in 6 ends on
the first ballot and about 1 in 13 is still open after two months (`test_te_io_pope.py`). With 40, 20 and a narrower chance, 3 of 4 ended on the first ballot in the game: a College is mostly
of one temper, and only one candidate shares it.

| Month | What happens (`te_io_po_locked_month`) |
|---|---|
| 2 | The pull to the leader falls to 5%. Whoever holds Rome may lock the doors (+10, 5 Standing) |
| 3 | Every country with cardinals: ask for somebody new, press its own man, or smuggle a message (35% found out, 10 Standing) |
| 4 | Whoever holds Rome may take the roof off (+25, 10 Standing). Each country that asked adds 12% a month to a compromise |
| 5 | Radicals among Catholics in every member |
| 6 | The cardinals settle on somebody old or of a rare temper |

A pope elected after four months or more has an even chance of letting a majority elect once four ballots have failed (`te_io_po_maj`, for good).

**The pope as ruler** (`te_io_po_seat`, monthly and two days after any other ruler takes the seat). Only in `te_io_ch_lead`. His character can't die by himself (`set_character_immortal`); `te_io_po_dies`
kills him on his date. Any other death comes in through `on_character_death`. During a conclave whoever the game seats governs. If his country loses Rome he stays its ruler until he dies, and his
successor doesn't follow him there. With the rule switched off he stays, mortal.

**Not built from the ideas doc:** paying for votes with an obligation, scholars improving schools, extra weight for a Mystic after a great war, a list of past popes.

## Questions of the Age

**Files:** `te_io_question_*` in `common/` (effects, triggers, values, scripted_guis, custom loc, ideologies, static modifiers), `te_io_pope_events.11` and `.12`, `test_te_io_questions.py`.
The header of the effects file lists every variable.

A council settles one question, and the answer, yes or no, holds in every Catholic country until a council under a later pope gives another.

| | Question | Comes up with | Yes | No |
|---|---|---|---|---|
| 1 | Is slavery a sin? | a Catholic country with slavery | Keeping slaves costs 15 Standing | The Devout accept Legacy Slavery |
| 2 | Can a state be separate from the Church? | Nationalism | Total Separation stops costing Standing, Freedom of Conscience earns 5, the concordat is the lighter one | Both cost more (10 and 5), a concordat needs its laws again |
| 3 | Do workers have rights the Church defends? | Socialism | No Workers' Rights costs 10, any other earns 5; the Devout draw people from the Trade Unions | The reverse pull |
| 4 | May a couple plan its family? | Contraceptive Pill | Births down about 5% | Births up about 5%; family planning laws cost 10 |
| 5 | Can a nuclear war be just? | Nuclear Weapons | The nuclear taboo's target -2.5 at most | +5 at most, and an armed country on a doctrine of compellence or warfighting loses 10 |
| 6 | May we remake the human body? | Human Augmentation | The Devout stop fighting augmentation | Augmentation beyond healing costs 10 |

- **What an answer is:** an ideology on the Devout (`ideology_te_qu_<q>_<yes|no>`, priority 210, above the group's own), a modifier (`te_io_mod_qu_<q>_<yes|no>`) and a part of
  Standing (`te_io_qu_st_<q>`, summed in `te_io_why_chcouncil`). `te_io_qu_hold` puts them right each month from what the globals say, so a new Devout, a converted country or a revolution's winner needs nothing of its own.
- **The taboo** hears question 5 through `nd_taboo_part_church_value`: `nd_taboo_rank_weight` of the Catholic countries, 5 at most, halved and negative for a yes. It is a part of the monthly target, so it moves the score over years.
- **Calling one** (`te_io_qu_month`): 3% a month, two years after the start at the earliest and eight after the last council. Six times in ten the pope takes the question his temper holds dear, if it is open
  (`te_io_qu_row_dear`). He doesn't call one to hear the answer there already is. A player whom the pope rules calls them himself, from the question's line on the page.
- **The vote** takes a year. A cardinal says yes with a chance of 25, 50 or 75 by his camp (turned round for question 5), moved by his country's laws (`te_io_qu_home_<q>`) and 15 by the pope's word.
  Three in four of a country's cardinals follow it; the pope's own country, if no player has it, says what he thinks; Soft Power wins 15% of the others. A country tells its cardinals once a month, in councils and conclaves alike, and the pope's change of answer sways others once a council (owner, 2027-01-01). An empty chair stops the clock. A tie goes to the pope.
- **Starts:** answers are globals, so a start sets `te_io_qu_a_<q>` (1 yes, 2 no) and, if it likes, `te_io_qu_y_<q>` (the year) before there is a Church. Without a year any pope may reopen it, and with one any pope elected in a later year; after a council it goes by the pope himself (`te_io_qu_rp`).
  `te_io_ch_hold_council` sets the answer to question 2.

**Adding a question:** give it the next number, add `te_io_qu_watch = { Q = 7 }` to `te_io_qu_month`, and run `test_te_io_questions.py`. It names each piece still missing: when the question comes up, what countries
want, what the answers do to Standing, the two ideologies and modifiers, and five texts. The page, the events, the vote and the teardown need nothing.

Every figure is Claude's, not confirmed by the owner.
