# Private Actors, second pass: transparency, money, concessions and balance

**Status:** design. The owner answered its open calls on 2026-11-28 (§ 11 marks what stays the designer's). Written 2026-11-28 from the owner's review of the first
version (#2154) in a Byzantium game at September 1882, and the conversation that followed.
**Builds on:** `docs/superpowers/specs/2026-11-28-actors-firms-design.md` (the first spec; its section numbers are
cited as "spec §") and `docs/systems/mod_systems/private_actors.md` (the system as built).
**Marks:** **owner** = the owner said it or approved it in so many words. **mine** = the designer's call, for the
owner to check; § 11 lists them all.

## 1. Why

The owner played the first version from 1836 to 1882 and found that it runs but a player cannot see it run
(**owner**: "I don't think it is transparent enough to players"). The asks, in the owner's words:

- "We should have an Actor window, similar to the Space Race's Colony and Fleet windows."
- A petition's alert is good, "but within the Private Actors window, it is very easy to miss. Ideally, you should
  be able to address the petition right there."
- "(Non-secret) holdings need to be viewable from the state view and its impacts need to be clearer."
- "You can get concessions in states where the firm does not own anything … it is not clear what a concession
  represents. We should not conflict with existing systems, like building ownership."
- "There is no indication of why a particular firm's Boldness is what it is: we should have a breakdown."
- "I'm not sure the balance is quite right … two of my companies sit at 100 press strength. That seems like it
  should be exceptional, but right now it seems normal."
- Funds are described as a claim on the investment pool, and "it is not clear to a player if this means an
  increase in the investment pool or just in the share the company has a claim to."
- Icons "at some point soonish", and "the UI could generally use some improvement."

## 2. What was found

**In the owner's save** (a scan of every company and script container; data and scripts in
`/mnt/d/vic3te-data/pa-balance-2026-11-28/`). 88 firms in 63 countries, 46 years in:

| Reading | Firms |
|---|---|
| Seek Dominance, all for reason 51 (sector share) | 79 of 88 |
| Hold a cartel (at strength 100) | 71 (25) |
| Hold a monopoly charter | 40 |
| Have a press (at 100) | 46 (24) |
| Have a foundation (at 100) | 28 (6) |
| Have a company town | 14 |
| Have a captured regulator, a laboratory, or any secret holding | 0 |
| Seek Cheaper Inputs, A Protected Market, Security Abroad or A Technical Lead | 0 |
| Sector share 40% or more (exactly 100%) | 77 (32) |
| Boldness at 100 | 24 |
| Standing at exactly 50 | 58 |

93 concessions, 29 at strength 100, Trouble never above 49 (the petition for protection needs 60, so none was
ever made). Patronage lines are 255 of the world's 1,177 ledger lines, up to 65% of a full ledger.

Three causes:

1. **Sector share saturates.** It divides the company's world-wide owned levels by its home country's levels of
   its building types, capped at 1. Read exactly in game, Kouppas owns 16 of Byzantium's 17 tooling workshop
   levels and 4 of 4 motor industry levels: a vanilla company is its sector at home, most of all early (**owner**:
   less so late, when a country takes several companies in one sector). So Dominance scores at its cap, every firm
   forms a cartel, and the other seven goals rarely win.
2. **Strength is a clock.** Every holding gains a fixed amount each year: most while a small upkeep is paid, the
   cartel for nothing, the regulator for Connections. A press reaches 100 twelve years after founding whatever the
   posture; every press at 100 belongs to a firm at least 17 years old.
3. **Some lines are never reached** (Trouble 60), and some scales sit at a bound (Boldness, Standing).

**In the game** (a copy of the save, `te_qa_copy_rome1882_20261128`): all four of the owner's firms read "holds
100% of its sector"; a petition is one grey line at the foot of its firm's row, below the fold in the side panel;
a firm's detail is a column of text lines with nine state-action buttons in a block; the state view shows nothing
of a firm's seat or foundation.

**In the code:** a concession's site rule never reads ownership or any treaty. It opens in any foreign state that
holds a building of the firm's input's maker (Cheaper Inputs) or its own main type (Dominance), or anywhere on a
frontier, and then raises throughput for every building of the firm's types there, whoever owns them. Funds is a
counter: money leaves the investment pool only when the firm spends.

**Engine facts read on the copy** (§ 7): script can find a company's own headquarters, count the levels it owns by
building type, walk its regional headquarters, and read a country's investors' levels in a foreign building. The
first spec had these as unreachable.

## 3. Goals, non-goals, anti-goals

**Goals**

1. A player can see, for any firm, what it wants and why, what it holds and what each holding does and where, what
   it is asking, and where each of its figures comes from, without opening the Help page.
2. A petition cannot be missed and can be answered where it is shown.
3. Every term the system uses has one meaning that does not contradict the engine: Funds is money a firm has, a
   concession is a privilege on top of property and never a second kind of property.
4. A firm goes abroad only where law and treaty let it (**owner**), and can press its government for the right.
5. Strength at 100, a cartel, Dominance and a bold firm are each uncommon, and follow from conditions a player can
   read and change.

**Non-goals**

- No new kind of actor, goal or holding. No attacks on a rival's holding (deferred, § 10).
- No change to the declared-move frame beyond a sixth kind and the early answer.
- The AI's answers to petitions keep their one-axis rule (spec § 12.1).

**Anti-goals**

- A second ledger of who owns what. Property stays the engine's and is read, never mirrored (spec § 4.5).
- A window that restates the Help page. Explanations stay on the Help page (`gui_style_guide.md` rule 1).
- A figure on a button or an alert that lags its effect (`gui_style_guide.md`, "A call to action reads live").
- Money whose source the player cannot see. Every pound a firm gains is named on its page: kept back from the
  pool, paid by a host or the treasury, or, for a trading post's frontier trade alone, new money labeled as such
  (**owner**: "many things in the game already create or destroy money").

## 4. Constraints

- `docs/guides/gui_style_guide.md` is the default for every panel; break a rule only with the reason in a comment.
- The system's rule `te_private_actors_rule` stays default-off; everything here is behind `te_pa_on`.
- Secrecy against the state (spec § 4.6) holds in every new surface: the state card, the window, the keywords. A
  tooltip inside a row reads the row only.
- Engine-silent failures: an unregistered modifier, a missing loc key and a wrong scope log nothing. Each engine
  fact nobody has verified ships with a `TE_SELF_CHECK` line and a named fallback (`CLAUDE.md`, "In-game checks").
- The owner's 1882 game continues on the new build. Records are re-derived at each firm's turn; nothing may log an
  error on a firm made under the first version. No other old-save code.
- Every pull request says which player guide chapters it updates (`docs/player_guide/03-economy.md`, § Private
  actors, at its present depth).

## 5. Approaches

Three ways to build it were put to the owner:

1. **One pull request.** Nothing is shown half-changed, but it is very large and the window waits on the riskiest
   rule changes.
2. **The window first, on today's rules.** The transparency gain comes soonest; its wording for Funds, concessions
   and share is rewritten when the rules land.
3. **Two tracks side by side, four pull requests** (rules, window, concessions, icons).

**The owner picked the third.** The tracks touch different files, each pull request stays reviewable, and the
window is written against the fields the rules pull request defines (§ 8).

## 6. The design

### 6.1 Funds are the firm's own money (**owner**)

Funds stops being a claim on the investment pool and becomes a balance the firm holds.

- **Income**, each quarter:
  - *Retained earnings*: the estimate of today (a tenth a year of the firm's estimated dividends, by its share of
    the country's building levels, the pool's gross income and its prosperity; halved in a downturn and again for a
    failing firm; none under Command Economy or Cooperative Ownership), now **taken out of the home investment pool
    as it accrues**, capped at what the pool holds. What the pool cannot give is not accrued.
  - *Cartel rents*: as today a larger retained share (up to double), from the pool: the rents are already in the
    dividends the engine paid.
  - *Concession privileges*: paid by the host (§ 6.5). *Frontier trade*: a trading post's small sum, new money.
  - *The relief line* and *compensation*: treasury to firm. Their legs through the pool go.
- **The cap** stays at five years of retained earnings at today's rate. At the cap nothing more is retained, so the
  pool keeps it.
- **Spending** lowers Funds and nothing else: `te_pa_spend_funds` loses its debit of the pool. The Levy on Rents
  moves money from the firm to the treasury. Construction a firm starts is still ordinary private construction,
  paid by the pool, and is not a spend.
- **Shown**: the balance; income a year by source; spending over the last year by use (campaigns, holdings bought,
  upkeep, research, welfare, bribes and hired men). The rules track stores the tallies (§ 8).
- **Said**: "the firm's own money, kept back from its dividends." No text calls Funds a claim.
- **For later actors** (spec § 15): Funds is always the actor's own money, and each kind of actor names its own
  sources. A union's or a church's Funds never touch the investment pool.

A balance held under the first version carries over as it is.

### 6.2 Market Power replaces sector share (**owner**: the structure, and Reach's three parts; the scales are **mine**)

The owner's test: a firm with a low trade advantage and a small share of the world market for its good is a price
taker. The owner also took "its share of its market, cut by how much the market imports" as the base, "combined
with other factors". Market Power, 0 to 1 and shown as 0 to 100, is read at each firm's turn:

**Power = Hold × Reach.**

| Part | Reading | The player's lever |
|---|---|---|
| **Hold**: its share of what its market consumes | The firm's owned levels of its building types (from its headquarters, § 6.4) over every level of those types in its whole market, times one minus imports over consumption of its main output good (`market_goods_imports`, `market_goods_consumption`) | More companies in a sector; a customs union; imports |
| **Reach**: its freedom from the world price, the largest of three | | |
| · Protection | The import tariff on its good, as the system reads it today (`te_pa_v_out_tariff`): none 0, low ⅓, high ⅔, maximum 1; 1 under a closed trade policy; 0 where the policy lets none collect | Tariffs, trade policy |
| · World share | Its market's production of the good over the world's (`market_goods_production`, summed over `every_market` once a year into a global cache a good), read as its square root (**owner**, 2026-11-29: 1% reads 0.1, a quarter 0.5, all of it 1; it was full at a quarter, mine) | The size of the country's industry |
| · Trade advantage | Its relative export advantage in the good (`relative_export_advantage`, state goods at the market capital), 0 at −0.3 or below and 1 at 0 or above; from 2026-11-29 0 at −0.10 and 1 at +0.20, par a third (the coordinator's provisional ends, for the **owner**'s "full should be rare") | Whatever moves the engine's Trade Advantage: trade centers, interests, trade privileges |

**The world share is a square root** (**owner**, 2026-11-29: "I do wonder if the World Share maybe should be
nonlinear, with 100 at 100% of global supply, and maybe 50 at 25% of supply - so maybe something like sqrt(global
supply) * 100?"). The designer's line read a quarter of the world's production as full, so a mid-sized producer had
most of its Reach from this part; the root reads that quarter as half. In the owner's 1926 game it took their
Kouppas's Market Power from 0.48 to 0.33 and their steel firm's from 0.69 to 0.40, and left alone those whose Reach
came from the trade advantage or a tariff.

**A good that cannot be traded has no world price to take** (**mine**, found while building): for a firm whose main
output is local or untradeable (electricity, services, transportation: 34 of 326 company types) Reach is 1, so its
Power is its Hold. A utility is the natural monopoly the Regulated Utilities law exists for.

Low on all three is the owner's price taker: an open market, a small producer, no edge in trade. A firm behind a
tariff wall, a world-scale producer, or the holder of the world's best advantage in its good can fix prices.

**Why Reach and not observed imports alone** (a change from what the owner was told in conversation, where the
second part was "Shelter", one minus the import share; the owner has since seen Reach's three parts and approved
them). Read in the owner's 1882 game (§ 7), Byzantium imports no fabric, tools or grain at all, and 19% of its
iron: world trade is thin early (**owner**: "true early-game and less so later"), so nearly every market would
read as fully sheltered and Power would equal Hold, which is the saturated share of § 2 again. Later in a game
the import cut on Hold does more of the work. Imports still cut
Hold, as the owner chose; what frees a firm from the world price is read from the tariff, the world share and the
advantage, which is the owner's own test with protection added.

Market Power replaces `te_pa_share` wherever share stood for power over a market: Dominance's pressure
(Power × 125; × 100 from 2026-11-29, when the owner asked for a tweak and accepted this one), the cartel's forming line (0.5; 0.4 with a patent pool) and its end 0.05 below it, the cartel's ceiling,
the threshold notice (now "Market Power 40"), the AI government's target test, and Boldness's term (§ 6.7). The
firm's weight in the economy (`te_pa_funds_level_share`: relief's 5%, the relief line's size) is another reading
and does not change.

Reason 51 becomes the keyword **Market Power**; its tooltip and the window show Hold and Reach's three parts as
bars. A firm that seeks A Protected Market and wins its tariff raises its own Reach, so protection first and
dominance after is a path the system now has.

### 6.3 Strength is bought, kept and capped (**owner**)

The owner's rule: the cost to rise one point climbs steeply with strength, upkeep climbs less steeply but still
steeply, a ceiling is set by general conditions, and attacks on a rival's holding may come later.

- **A point is bought with Funds.** The price of the next point at strength *s* is the holding's base price ×
  (1 + (*s* / 25)²): ×1 at 0, ×2 at 25, ×5 at 50, ×10 at 75, ×17 at 100 (**owner** saw this table). Taking a
  holding from 0 to 100 costs about five and a half times what 0 to 50 does.
- **Buying** happens in the firm's quarter, after income: for each holding below its ceiling, in order (the holding
  that serves its goal first, then the weakest), it buys points. Three limits: it spends on points no more than
  half of that quarter's income, so the rest gathers for its turn's moves (a founding, a campaign, research, a
  concession) (**owner** agreed); it keeps a reserve of one year's upkeep of everything it holds; and it buys at
  most three points a holding a quarter (**mine**: the reserve and the three).
- **What its moves leave rolls over to points** (**owner**: "if they exhaust the best options for yearly moves,
  they can roll over the rest for points"). At its yearly turn, once it has taken its moves, a firm that was not
  short of Funds for any move open to it in everything but money may spend what it holds above the reserve on
  points, past the half-income limit. The lists' affordability tests set the mark that says it was short.
- **Prices follow the world economy** (**owner**). A point's base price and a holding's base upkeep are sums in
  1836 pounds, multiplied by how many times richer the world is than in 1836: the factor Grand Monuments' grandeur
  uses (`gm_world_gdp_1836` against `global_gdp_script_value`), cached by this system's own yearly pulse so it does
  not wait on the Grand Monuments rule. The owner's reason for the world and not the country: a holding in a
  one-state country covers all of it and in a hundred-state country a hundredth, yet a share of each country's
  own income would price them alike. So a rich firm in a large economy can afford far more than a small country's
  firm, and the steep curve keeps even that from being cheap. Founding costs and the routine verbs' costs stay
  multiples of the firm's own income, as today.
- **The cartel and the regulator join the rule** (**mine**). Today the cartel grows for nothing and the regulator is
  paid in Connections. The cartel's points are bought with Funds and it has an upkeep, like any holding; unpaid it
  loses 5 a year. Its rents can pay for it, and its ceiling (Market Power × 100) and the rising price bound that
  loop. Retrenchment never cuts its upkeep. The regulator is bought and kept with Connections on the same two
  curves, from a base of one Connection a point.
- **Upkeep** each quarter is the holding's base upkeep × (1 + *s* / 25): ×1 at 0 to ×5 at 100. Unpaid, a holding
  loses points at today's unpaid rate. Retrenchment (spec § 11.1) still cuts upkeep in its fixed order.
- **A ceiling** from conditions, 0 to 100. A holding above its ceiling loses 5 a year until it is at it. Every
  ceiling has a term **pressure from rivals**, 0 for now: the slot the deferred attacks will use (§ 10).

First-guess ceilings (**mine**; each term a named value, tuned against the run of § 9 so that a Tolerated firm's
ceilings sit near 40 to 60 and 100 needs a Favored firm under a friendly law):

| Holding | Ceiling |
|---|---|
| Cartel | Market Power × 100, as its share × 100 today; under Regulated Utilities outside its sectors 40, raised toward 80 by the regulator, as today |
| Captured regulator | 40, +20 Favored / −20 Restrained, +20 under Contracted Administration or the Spoils System, + Connections ÷ 5 |
| Press | 40, ± 20 posture, the speech law (+20 Protected Speech, +10 Right of Assembly, −20 Censorship), + its law at stake's weight × 10 |
| Foundation | 40, ± 20 posture, + Paternalism × 20, +20 where the state's literacy is under half |
| Company town | 40, ± 20 posture, the labor laws' caps of today (a harsh town held to 40 under Worker Protections or Right to Associate), +20 where the firm employs most of the seat |
| Laboratory | 40, ± 20 posture, +20 under the Ministry of Science, the Intellectual Property law (+20 Strict, −20 none) |
| Concession | 40, ± 20 posture, its legal basis (§ 6.5: +20 a subject or an investment treaty, +10 Corporate Concessions, 0 the open world), +4 a tier of the home's interest in the region |

**Base prices and upkeeps** (**mine**: the target) are set from the 1882 snapshot, its incomes put back into 1836
pounds by the world factor at that date: a firm with the snapshot's median yearly income can hold two holdings near
30 from income, one with the upper quartile's two near 50, and 100 on any holding needs an income in the top
twentieth. The builder derives the sums from `world_firms.csv` (Funds cap ÷ 5 is a year's income) and states them
in `te_pa_core_values.txt`.

The holding's card shows its strength as a bar with its ceiling as a line, the next point's price and its upkeep;
the ceiling's terms are on the hover.

A holding from the first version that stands above its new ceiling wears down to it at 5 a year.

### 6.4 The real headquarters and real property

- **The real headquarters is read and shown; the seat stays where the firm's works are** (**mine**, changed while
  building). The engine makes a building type for each company type, `building_` plus the type's key
  (`building_company_kouppas` for `company_kouppas`; a regional one is `building_regional_company_kouppas`), and
  script can name it (§ 7), so the firm records its headquarters' state and the window and the state card show it.
  The seat, where its company town, laboratory, foundation, expansion, labor readings and relief works sit, stays
  the home state with the most levels of its building types, as in the first version: a headquarters often stands
  in the capital, away from the mines or mills, and a seat moved there would put a mining firm's company town and
  its expansion in a state with no mine. Where the two are one state the page says so once.
- **Owned levels by type** come from the headquarters: `num_building_assets_of_type` in the building's scope. The
  generator writes Hold's numerator from them. An invalid building type name is a logged script error, so a
  generated name the game does not know is seen in `error.log`.
- **The window's Property section** is GUI alone: `Company.GetBuilding` and `Company.GetRegionalHQs`, each with
  `Building.GetBuildingAssets`, as vanilla's company panel lists them. No script, nothing stored.
- Script still cannot tell which company owns a given building, nor which states a headquarters' levels are in.
  Where a state-level reading is needed (§ 6.5) it is the home country's investors' levels
  (`levels_owned_by_country`), not one firm's.

### 6.5 Concessions: privilege on top of property, behind the law

**What a concession is** (**owner** approved): one firm's operation in one foreign state, inside rights its
country already holds there. Property and dividends stay the engine's. The concession adds what the engine has no
notion of:

1. **A named firm in a named place**, for Trouble, rivalry, expulsion, protection and Involvement to act on.
2. **Privilege**: what a historical concession was, exemptions and exclusive rights. The firm draws Funds from the
   host, and the host's budget shows the cost. A host can resent it and revoke it without nationalizing anything.
3. **A presence where no property is possible**: a right for one company, or a world open by default, exists only
   as the mod's layer. There the concession is the firm's whole presence and its Funds are its return.

**Where one may open** (**owner**: "it needs to be appropriately gated on laws and treaties … the company cannot
invest just anywhere"). A firm's home country needs a legal basis in the host:

| Basis | Read as | Licenses |
|---|---|---|
| The host is a subject of the home | `is_subject_of` | Real investment by the engine, and a concession |
| The host granted the home investment rights | a `foreign_investment_rights` article, source the host (`te_pa_cn_rights` today) | The same |
| Both in a power bloc with Foreign Investment III, the host of lower rank | `principle_foreign_investment_3` | The same |
| A **Corporate Concessions** article naming the firm (**owner**: revive it "for company-specific investment rights") | `corporate_concessions`, `input_company` | That firm's concession only |
| **The open world** (**owner**: "allowing investment by default, if not explicitly forbidden, beyond a certain point (Globalization maybe?)") | the home has researched `globalization` (era 9), and the host is not closed | A concession |
| **The frontier**: a decentralized nation | the home has a colonial affairs law other than No Colonial Affairs and a declared interest in the region (**mine**) | A trading post |

**Closed** (**owner**): a host under Isolationism, the Canton System or Sakoku, or under an economic system without
private ownership; a host that embargoes the firm's home country (`has_diplomatic_pact … type = embargo`). Expel
stays for single firms. Closed takes away the open world's basis and the opening of a new concession under any
basis.

Both countries must keep private ownership (**mine**; the home's is today's rule).

**The site.** Among the states its basis allows, a firm prefers one where it has a regional headquarters, then one
where its country's investors already own levels of its building types, then one that answers its goal as today
(**mine**).

**When the basis ends** (**mine**; the owner raised no objection): the concession is not deleted. It can buy no
points, loses points at the unpaid rate, and its Trouble carries +30, so its firm petitions for protection. A
concession made under the first version with no basis is in this state from its first quarter on the new build;
three of the owner's four are (Middle Egypt, Blue Nile, Virginia; Konya stands in a state where Byzantium's
investors own levels).

**What it yields.** The throughput bonus on buildings it does not own goes, and so does its multiplier on the
firm's retained earnings. In their place, **privilege**: each quarter the host pays and the firm receives a sum
**sized against the concession's own upkeep** (**owner**, 2026-11-29: "Agreed - size against upkeep"; the first
target, a tenth of the firm's retained earnings, came to about a third of the upkeep the strength rules set, so a
concession would have lost most firms money). The sum is the concession's upkeep that quarter at its strength,
times a multiple by what stands behind it (**mine**: the multiples): 0.75 with no real property, rising with the
home investors' levels of the firm's building types in that state to 1.5 at four levels or more, where a basis for
real investment exists. So a concession with property behind it earns somewhat more than it costs, and one that is
only a licence (Corporate Concessions, the open world) costs a little to keep. Without a basis it pays nothing.
It is paid, and its host charged, only for a quarter whose upkeep was paid, the two settling together, so a
concession whose privilege covers its upkeep keeps itself with no Funds and is never the one retrenchment cuts, while
one its firm stops paying for pays nothing.
The host's side is one country modifier, "Concession Privileges" (`country_expenses_add`, with its Budget
Breakdown mirror as the relief line has), sized to all the concessions in its states; each concession's share is
on its card and its Abroad row. Involvement, rivalry, Trouble, the answers, Expel, the protection chain and the
trading post's colony growth are unchanged.

**What the host gets** (**owner**: "making the investment logic favor locations with concessions might make
sense. So the host gains in the sense that the company is likely to invest more in their country"). The
concession itself pays the host nothing; it draws investment to its state. Script cannot place a foreign country's
levels (§ 10), so the draw is a state modifier on the concession's state, scaled by its strength, that the
engine's own investment reads: first choice the construction efficiency of the building groups the firm's types
belong to (`building_group_bg_<group>_construction_efficiency_add`), second the same groups' self-investment
chance (**mine**: the lever; § 7, fact 7). It is on the state card with its figure. Beyond that a host keeps a
concession because expelling costs relations with the firm's home and can bring a petition for protection, a play
or a redress. An AI host's lean to expel (`te_pa_ex_lean_value`) gains a term for what the concession costs it.

**The pull on the investment AI** (**owner**, 2026-11-29). The construction bonus pulls only weakly (the
Concessions track's C4, reading vanilla's investment logic): where to build is decided by predicted profit and a base
value, and cost barely enters. A building type's `ai_value`, a script value
the engine evaluates in the state the building would stand in, is that base value, for the government's construction
and for private and foreign investors alike. The owner: "I do prefer not to overwrite vanilla when we can avoid it,
especially for large sections (there are real maintainability and compatibility tradeoffs doing so) but I think it
may be worth it here, if we can do it in a way that will be relatively easy to handle vanilla updates for. For
example, could we read/parse the vanilla ai value section, add our section, and write that automatically, so a patch
just requires running the script again? ... I think we can exclude [company unique buildings], as they can only be
built by the government and privatized. I would lean towards doing all though, for consistency, and then measuring
the impact." So every building type a firm's sector runs but the flagships (93) ends its `ai_value` with its building
group's pull, which the state pulse writes where a concession draws: its modifier multiplier times 2000 at strength
100 (**mine**: the size, two of the engine's base values). Vanilla's buildings get theirs from a generated INJECT that
restates vanilla's field from the parse, so a patch is a rerun; the mod's own definitions name it.
`docs/systems/mod_systems/ai.md` § "Building `ai_value`" has the rule and the two engine facts it rests on, unread in
game. The construction bonus stays beside it.

**A trading post pays its firm a small sum of new money** (**owner**), its frontier trade, sized well under a
concession's privilege at the same strength and named as new money on the firm's page. Its other yields stay: its
home's colony growth, Involvement and the claim a Back stakes.

**The petition for investment rights** (**owner**: "a great idea"). A sixth kind on the declared-move frame
(`rights`, code 6): a firm seeking Cheaper Inputs or Dominance whose best site has no basis asks its government to
obtain one in that host. Grant is a pledge, kept or broken as a law pledge is: the government has three years to
hold any basis there (an investment treaty, a Corporate Concessions article naming the firm, the host as a
subject); kept, the firm opens its concession at once and gains Connections; broken, it counts as a refusal.
Stand aside and Refuse as every kind's. An AI government that grants tries to make the treaty from script
(`create_treaty`), which needs an in-game check (§ 7); its fallback is that an AI's Grant is weighed only where it
already holds leverage or rank over the host, and makes the article directly.

**Corporate Concessions, revived.** The article (`common/treaty_articles/104_corporate_concessions.txt`, hidden as
unfinished) becomes visible. It names a company of the target country and licenses that firm's concession in the
source country. Its present country-wide modifiers go, since the privilege is now the concession's own (**mine**);
it keeps its cost, its hostile flag and its enforcement. `docs/vanilla/treaty_articles_reference.md` has its
section, which is rewritten.

### 6.6 The window, the tab and the state card (**owner** approved the sketches)

**The window** (`te_pa_actor_popup`, a `te_ui_popup` on the Colonies window's plan, on a key of its own if any of
its buttons opens a picker; `gui_modding_guide.md`, "A window that opens pickers"). The country's firms at the
left, one a button, with a mark on a firm whose petition is under way; the shown firm's page at the right.

```
┌ Private Actors ──────────────────────────────────────────────────────────┐
│ Firms: 4       │ [icon] Kouppas           Favored [Favor][Tolerate][Restrain]
│ ▸ Kouppas      │ Executive · Headquarters: Stereá Elláda
│   E.R. Plant.  │ Goal: Dominance · Market Power
│   Thessaly F.  │ ┌ PETITION (only while one runs) ─────────────────────────┐
│ ! Pelop. Metals│ │ Asks for a monopoly charter · 6 months left             │
│                │ │ Left alone: granted (Favored)  [Grant][Stand aside][Refuse]
│                │ └─────────────────────────────────────────────────────────┘
│                │ Currencies                    Holdings, a card each
│                │  Funds £13.1K  income by      Cartel 100 · output −20%
│                │   source, spending by use     Press 100 · exposure −30
│                │  Connections 26 · why         Foundation 64 · Stereá Elláda →
│                │  Standing 55 · why            [Show All]
│                │ Market Power 62, its parts    Property: levels by type and state
│                │ Boldness 74, a bar per term   State actions, grouped by holding
│                │ Goals, eight bars             Recent: this firm's ledger lines
└────────────────┴──────────────────────────────────────────────────────────┘
```

- **Reasons are keywords** (**owner**): one keyword of one or two words for each reason, each a game concept whose
  tooltip explains it and gives the figure. One a reason code: Input Prices (11), Cheap Imports (21), Trouble
  Abroad (31), Hostile Law (41, 42, 45, 46), Friendly Law (43, 44), No Tariff (47), Market Power (51), Rival
  Abroad (52), Unrest (61), Labor Law (62), Strike (63), Harsh Town (64), Technology Gap (71), Failing (81, 82,
  85), Slump (83), Ownership Law (84) (**mine**: the wording).
- **Holdings** (**owner**): the few that matter most first, with Show All for the rest. Order: under a suit, an
  expulsion or a state action; Trouble 50 or more; above its ceiling or unpaid; then by strength. Three shown
  before Show All (**mine**).
- **Boldness** as a bar a term (`gui_style_guide.md`, "the parts of a total are bars"), with the three lines of the
  ladder marked.
- **Currencies**: each with its sources on the page, not only on hover: Funds as § 6.1; Connections and Standing
  with what moved them last year.
- **State actions** grouped under the holding each acts on, each button with its own reasons (`IsValidTooltip`).
- **Another country's firm** opens the same page without the buttons (**mine**; the tab is public already, spec
  § 12.2 rule 4).

**The petition can be answered where it is shown** (**owner** approved in the sketch). Grant, Stand aside and
Refuse run the same effects as the end event's options, at any point in the countdown, and end the countdown there
and then. A petition left alone still ends in its event with the posture's default. The box says what each answer
does and what the default will be, read live. Where an answer opens a second choice today (a rescue's term), the
button opens that event.

**The tab** keeps its overview and gains the petition box directly under it, with the same three buttons. A
roster row shrinks to one line (icon, name, goal and keyword, the three currencies as short bars, holding chips, a
petition mark) with an arrow that opens the window on that firm. Show Details and the detail under a row go: the
window is the detail. Politics, Abroad and the ledger stay.

**The state card** (`te_state_pa_card`, with the other cards at the foot of the state's Overview; shown only when
the state holds something; never a secret holding):

```
┌ Private Actors ──────────────────────────────────────────────────┐
│ [icon] Kouppas · Headquarters                                  → │
│    Foundation 64 ▓▓▓░   Education access +6% · Mortality −3%     │
│ [icon] East Roman Plantations                                  → │
│    Company Town (Harsh) 100 ▓▓▓▓   Plantation throughput +10%    │
│ [flag] Krupp · Concession 45 ▓▓░   Trouble 12 · costs us £40/wk  │
│                                              [Inquire] [Expel]   │
└──────────────────────────────────────────────────────────────────┘
```

Each line gives the holding's effect on this state in figures. The arrow opens the window on the firm. A foreign
firm's concession carries the host's two buttons where the state is the player's.

**Icons** (track 4): the seven holding chips, the two alerts, the four overview boxes, the three postures, the
eight goals, the petition mark and the card's headquarters mark are vanilla placeholders today or new. The window
track lists every placeholder in `docs/systems/private_actors_gui_icons.md` (`gui_style_guide.md` rule 10) with
its subject and path, and the icons track paints them through the icon pipeline, with the owner's review of the
annotated sheets.

### 6.7 Scales and noise (**mine**, first guesses the run of § 9 checks)

- **Boldness** stops saturating: its share term (+50 at full share) becomes Market Power × 20; base 40;
  temperament ± 25; Grievance +8 each; Funds against the treasury up to +10; Attachment ∓ 15; the concessions' and
  reach terms as today. The ladder's lines stay at 30, 55 and 75.
- **Standing** gains two sources a player can see: its anchor falls by a fifth of its cartel's strength (the public
  pays the cartel's prices) and by 10 for a harsh company town, and rises by 5 for a mild one. The foundation's
  term is unchanged.
- **Standing's four more sources** (**owner**, 2026-11-29: "All four sound good! Price is a nice idea."; the sizes
  are first guesses). The overnight run left 43% of firms at exactly 50, since only a cartel or a company town moved
  the neutral value. Each is its own term, written to the firm and its row:
  - *the political climate*, ±10: in the home country the clout of the interest groups friendly to business (the
    Industrialists, the Petite Bourgeoisie, and any other group led by a market liberal) less that of those hostile
    to it (the Trade Unions, and any other group led by a socialist), ×20; a marginalized group counts nothing;
  - *employment*, 0 to +10: its building types' levels in its seat state over that state's building levels, full
    at a quarter;
  - *wages*, ±5: the wage share at its works, 1 less profit over value added (`earnings` × its staff, against
    `weekly_profit` × 52), 0 at a half, +5 at three quarters, −5 at a quarter; the owner: "We'll have to see how good
    the wage proxy is", so it ships with the `wage_share` self-check and a fallback of 0;
  - *the price of its good*, −10 to +5: its main output's price against base, −10 at 40% or more above, +5 at 20%
    or more below; a local good counts at its seat's price, since people pay for dear electricity too.
- **Grievance fades** (**owner**, 2026-11-29: "I might say X%/year, so if you accumulate a ton of grievance, it isn't stuck at high boldness for many decades - a generation or two should be enough to wipe the slate clean, more or less"). Each year at its turn, before anything that turn reads it, a
  firm's Grievance loses 5% of itself (`te_pa_griev_fade`, a first guess, the coordinator's, for the owner's X): half
  is gone in about 14 years, a quarter is left after a generation of 27, under a tenth after two. It becomes a
  fraction; a remainder under 0.05 becomes 0, and a rescue's point never takes it below 0.
- **The ledger** stops filling with routine money: a firm's new patronage or campaign line replaces its last line
  of the same verb (the size summed over the year) instead of adding one.
- **Trouble's line** for the petition for protection stays at 60. A concession without a basis (+30) and a closed
  host now reach it.

## 7. Engine facts

**Read on 2026-11-28 in a copy of the owner's save** (`game_qa` run `20261129T055416Z`, setups in the session's
scratch folder; each is to be written into `scripting_best_practices.md` by the rules track, correcting the
section "no link leads from a company to its own headquarters' state"):

| Fact | Evidence |
|---|---|
| `is_building_group = bg_company_headquarter` finds a country's headquarters | 4 found for Byzantium's 4 companies |
| `is_building_type = building_company_kouppas` (`building_` + the type key `company_kouppas`) resolves and finds that company's own | found, in Stereá Elláda |
| `num_building_assets_of_type` on a headquarters counts its levels of a type | Kouppas: 16 tooling workshops of the country's 17, 4 motor industry of 4; 33 levels in all, equal to the building's `level` |
| An invalid building type in it is a script error in `error.log` | `building_textile_mills`: "Invalid building type" |
| `any_scope_regional_hqs` reaches regional headquarters buildings with a state and countable assets | 12 companies, 42 buildings, 478 levels |
| `levels_owned_by_country` reads a foreign building's levels owned by a country's investors | Byzantium: 32 levels in 17 buildings in 9 states |
| The GUI lists a headquarters' assets | vanilla's `company_hq_assets_item` (`Company.GetBuilding`, `Company.GetRegionalHQs`, `Building.GetBuildingAssets`) |
| `export_advantage` and `relative_export_advantage` read per good at a capital's state goods; `market_goods_*` per good at the market (run `20261129T062301Z`) | 16 country-goods read. Export advantage 103 to 271. Relative export advantage −0.58 to +0.19: Russia grain +0.19, Britain tools −0.11, Byzantium fabric −0.11, tools −0.32, iron −0.58 |
| World trade is thin | Byzantium: imports 0 of fabric, tools and grain, 165 of 880 iron consumed; exports 90 of 2,203 fabric and 315 of 1,488 tools produced. Britain holds 89% of world tool exports with 1,833 of 8,985 produced |

**To read in game before the piece that rests on each** (each ships with its self-check and fallback):

| # | Question | Needed for | Fallback |
|---|---|---|---|
| 1 | What `relative_export_advantage` is relative to (the best in the world, or a mean), and whether −0.3 to 0 is the right span for "an edge in trade" across goods and eras | § 6.2 Reach | Trade advantage leaves Reach; protection and world share remain |
| 2 | Does `create_treaty` from script make an in-force investment-rights or Corporate Concessions treaty between two AI countries, and does the host need to accept? | § 6.5, an AI's pledge | An AI grants only where it holds leverage or rank, and the article is made directly; or the AI never grants this kind |
| 3 | Does a treaty article with a `company` input show and work in the treaty window once visible? | § 6.5, Corporate Concessions | The basis is given by a button on the Abroad section instead |
| 4 | Can the GUI list a state's own list of script containers (`State.MakeScope.GetList`), as it lists a country's? | § 6.6, the state card | The card filters the owner's firm rows by state |
| 5 | Do the petition's answer buttons, run from a scripted GUI, leave the frame sound (the move cleared before the answer, no event at the old deadline)? | § 6.6 | The buttons set the answer and the event at the end applies it |
| 6 | Does debiting the investment pool each quarter for every firm show in the pool's own figures as the player expects? | § 6.1 | The debit moves to the firm's turn, once a year |
| 7 | Does a state modifier with a building group's construction efficiency, or its self-investment chance, reach that state's buildings, and does the engine's investment then choose the state more often? | § 6.5, what the host gets | The other lever; with neither, the host's gain is the engine's alone and the card says nothing of a draw |

## 8. The tracks

| Track | Holds | Files it mostly touches |
|---|---|---|
| **1. Rules** | § 6.1 Funds, § 6.2 Market Power, § 6.3 strength, § 6.4 headquarters and owned levels, § 6.7 scales and ledger; the save scanner as a repo tool (#2159) | `te_pa_core_*`, `te_pa_goals_*`, `te_pa_trust_*`, `te_pa_politics_*`, `te_pa_tech_*`, `te_pa_workforce_*`, `te_pa_relief_*`, the generator and its config |
| **2. Window** | § 6.6: the window, the tab, the petition's answers, the state card, the keywords, the icon list | `gui/te_pa_widgets.gui`, `gui/te_popups.gui`, `gui/te_state_panel_widgets.gui`, `te_pa_sguis.txt`, concepts, loc |
| **3. Concessions** | § 6.5: bases, closure, the site, a basis ending, privilege, the petition for rights, Corporate Concessions, the open world | `te_pa_abroad_*`, `te_pa_protect_*`, `te_pa_moves_*`, `104_corporate_concessions.txt`, the generator's concession modifiers |
| **4. Icons** | the placeholders the window track lists | `gfx/interface/icons/private_actors_icons/`, `icon_prompts.py` |

**Order.** Rules and Window are built side by side; Rules merges first, Window after it. Concessions starts once
Rules has fixed the fields and merges third, adding its own lines to the concession card and Abroad rows. Icons
last. Each is its own pull request to `main`.

**The seam between Rules and Window.** The window reads the firm's row container, as the tab does. The rules track
adds to `te_pa_row_sync`, and the window reads, these (names the builder may adjust, the list fixed before either
track writes code): Market Power with Hold and Reach's three parts; for each holding its ceiling, next point's price, upkeep and
whether it is above its ceiling or unpaid; Funds income a year by source and spending a year by use; what moved
Connections and Standing over the last year; each Boldness term. A figure the window shows that only describes is
read from the row; the petition box, its buttons and its marks read the country's move variables live.

Shared rules for every track: build in a sparse worktree; one test file a concern beside the existing
`test_private_actors_*.py`; `private_actors.md`, the play-test list, the Help page and the player guide's
subsection updated in the pull request that changes what they say; the generator's outputs regenerated, never
hand-edited.

## 9. Verification

- **Offline**, each track: its tests, `scripts/preflight.py` (`--changed` while working, the full run before the
  push), the GUI lint and the reference audit for the window.
- **The window in game**: `game_qa gui-show` on the copy of the owner's 1882 save, with the branch's `.gui` files
  given at the session's start; the owner looks at the result before the window pull request merges.
- **The balance run** (**owner** agreed to an overnight run): an AI-only game from 1836 to September 1882 on the
  rules build, scanned with the same scanner as § 2, and again once Concessions has landed. The first-version
  figures of § 2 are the baseline. What a pass looks like (**mine**, first guesses):

| Reading | First version | Wanted |
|---|---|---|
| Firms seeking Dominance | 90% | under half |
| Goals held by at least 5% of firms | 1 | 4 or more |
| Firms with a cartel | 81% | under 40% |
| Presses at 100, of all presses | 52% | under 10% |
| Firms with Boldness 100 | 27% | under 5% |
| Firms with Standing exactly 50 | 66% | under a third |
| Petitions for protection made | 0 | some |

  One run is one draw; the readings are steady counts over 88 firms, which is why they and not any one country's
  story are the test. **A miss does not hold the pull request back from being opened** (**mine**): its body
  carries the table under an "intended balance" heading (the repo's rule for balance changes), the builder may
  retune any named number and run again on a later night, one run a night within the owner's grant, and a change
  to how Market Power or the strength rule is worked out goes back to the owner. Merging is the owner's.
- **Self-checks** for § 7's open facts, and rows in `docs/testing/private-actors-playtest.md` for what only a
  played game shows (the petition box under a real petition, the state card on a foreign concession, a basis
  ending).

## 10. Deferred

- **Attacks on a rival's holding** (**owner**: record it as a future task). A verb for each kind of holding, the
  AI's use of it and its ledger lines. The ceiling's "pressure from rivals" term is its slot. Issue #2160; the
  rules track lists it in `private_actors.md`'s later work.
- **A concession that brings real investment**: whether script can place a country's or a company's levels in a
  foreign state (`create_building` with ownership at run time) is unread. `start_privately_funded_building_
  construction` cannot: its levels are the state owner's.
- **A firm's petitions to a protector** it has passed to, and offering a foreign firm a concession (spec § 12.2
  rule 6), as before.
- **Other actors** (spec § 15). § 6.1's definition of Funds is written for them.

## 11. Calls made by the designer, for the owner to check

1. Market Power's scales: world share full at a quarter of the world's production (the owner made it a square root, 2026-11-29), trade advantage from −0.3 to 0 (−0.10 to +0.20 from 2026-11-29, provisional, the owner asking that full be rare),
   the tariff's thirds (§ 6.2). The owner approved Hold × Reach and Reach's three parts.
2. Buying: a reserve of one year's upkeep, at most three points a holding a quarter, the goal's holding first
   (§ 6.3).
3. Every ceiling's terms and sizes (§ 6.3's table), and 5 a year down to a lowered ceiling.
4. The frontier's gate: a colonial affairs law and a declared interest (§ 6.5).
5. A concession whose basis ends decays and carries +30 Trouble, and concessions from the first version with no
   basis start in that state (§ 6.5).
6. Privilege's two multiples of upkeep, 0.75 and 1.5 at four owned levels; the host's cost as one budget line
   (§ 6.5). The owner set the rule (sized against upkeep).
7. Corporate Concessions loses its country-wide modifiers (§ 6.5).
8. The pledge for investment rights runs three years (§ 6.5).
9. The keywords' wording, three holdings before Show All, and their order (§ 6.6).
10. Another country's firm opens the window read-only (§ 6.6).
11. The roster's Show Details goes; the window is the detail (§ 6.6).
12. Boldness, Standing and the ledger's changes (§ 6.7).
13. The pass marks of § 9.
14. The scanner joins the repo in the rules track (#2159).
15. Base prices' target: the median firm of 1882 holds two holdings near 30, the upper quartile two near 50, and
    100 needs the top twentieth (§ 6.3). The owner set the rule (1836 pounds times the world's growth).
16. The cartel's unpaid loss of 5 a year, the regulator's base of one Connection a point, and that retrenchment
    never cuts the cartel's upkeep (§ 6.3). The owner agreed both join the rule.
17. The lever that draws investment to a concession's state: a building group's construction efficiency, then its
    self-investment chance (§ 6.5). The owner asked for the draw.
18. A trading post's sum: well under a concession's privilege at the same strength (§ 6.5). The owner allowed new
    money.
19. What "short of Funds for a move" means for the roll-over to points (§ 6.3). The owner agreed a missed run
    leads to retuning, not a held pull request, and that first-version concessions without a basis decay.
