# International Organizations play-test checklist

What only the game can show of international organizations (2026-12-25,
[`organizations.md`](../systems/mod_systems/organizations.md)). None of it gates a merge. On by default
since 2026-12-30. Search `debug.log` for `te_io` and
`TE_ORGANIZATIONS`: `census` gives each organization's purpose, basis and size every January, and `war` how many countries are in
a war against a member and how many of those are its fellow members.

## Played so far

Four games of the new systems from the 1946 start, 2026-12-25: a staged one to April 1948 and three AI ones to January
1956. In the first two every relations figure read 0 (`scope:X.relations:this` is X with itself), so their quiet AI says
little: one organization founded, no call answered.

The third, with relations counted:

- **Founding works:** AI countries founded nine in ten years, of all three purposes, with 3 to 23 members, and five reached the
  charter's second level. Ten members left over the ten years; none ended. That is about as many as there should be.
- **Calls are answered:** when Argentina attacked Paraguay (staged), Brazil, Peru, Cuba, Haiti and Guatemala stood with it
  and eleven refused.
- **Camps:** the Soviet Union's defense and France's kept apart, and both sat in Britain's council. Meant so.
- **Fixed since:** six of sixteen failed foundings had the willing and the influence, but the founder already sat in one for
  the purpose, or led a bloc and was gathering the unaligned. It now picks again another month, without a draft. A willing
  country also stays out if it would want to leave again beside those seated before it.
- **The fourth game agrees:** eight founded, and Cuba, America and Nicaragua stood with Paraguay while twelve refused. Twelve
  of its 22 failed foundings were of the kind fixed since; most of the rest had fewer than two willing, and America had
  spent its influence. A call with neither an answer nor a refusal after it (France in 1947) is from a country
  attacked while it sits in no common defense: nobody is asked.
- **To watch in the next game:** the numbers above shouldn't fall much. A country let in later writes
  `TE_ORGANIZATIONS joined country= date=`; a founding that comes to nothing writes `TE_ORGANIZATIONS not_founded country=
  purpose= basis= willing= influence= price=`, now only for want of two willing countries or of influence.

Popes and conclaves, the Papal States from February 1836 to January 1837 (2026-12-31, the desktop): the page, four conclaves,
the pope as ruler (`te_io_pope_rules` OK), a locked conclave and its compromise, a pope killed otherwise, a new cardinal and
the loss of Rome all worked, with no script or page errors. Fixed since: an answer given after the election counted in the next
conclave, "Take the roof off?" could come with the election, the page's age was the birth year's, a new cardinal wasn't counted
until the next month, and three of four conclaves ended on the first ballot. Not tried: the doors, the roof, the message.

## Self-checks

| Name | What it checks | If BROKEN |
|---|---|---|
| `te_io_pope_rules` | A week after a conclave the pope's country is ruled by him, a character script made (`te_io_po_make`). `create_character` might refuse `age`, or the seat go to another | In `te_io_po_born`, leave out `age`; if the seat is lost, create him with `ruler = yes` |
| `te_io_joint_built` | Two days after a joint project is finished, the building stands in the host's land. `create_building` might honor a building's `possible`, which the organizations rule closes | In `te_io_jp_alone`, let a host with `te_io_jpc` through and set that before `te_io_jp_raise` |
| `canal_tolls` | A month or more after a finished canal's first toll treaty was signed, the base game reads it: the member is exempt. The engine might heed only its own articles | In `te_io_jp_tolls`, sign the base game's `toll_exemption` instead, which asks that the host control a strait |
| `te_io_agency_repaid` | A month after members first pay a space agency, its host's repayments are what they were billed, within 5% | `te_io_apply` rounds or drops the sum: read `ratio`, and set the modifier from `te_io_sa_split` instead |
| `io_fund_accounts` | The first month a monetary fund has lent, its members' accounts come to its cash and loans, within 10% | Money is paid twice or not at all: compare `has`, `accounts` and `lent` with the `fund_rescue` line before it |
| `io_fund_rights` | The month after a rescue with investment rights is agreed, the treaty stands | `create_treaty` refused it: have the borrower propose it, or give the term a modifier on foreign investment instead |
| `te_io_congress` | Two days after both sides came to a peace congress, the play is gone and the two are not at war. OK in game 2027-01-01 (France and Denmark, 1836) | In `te_io_pm_come`, end it with `resolve_play_for` for the side attacked, after taking its demands away |
| `te_io_backers` | A day after a member answered a call, it stands on the target's side of the play. Once a game for one with no part in the play (`undecided=0`), once for a neighbor that was still undecided in it (`undecided=1`) | `add_target_backers` refuses it: have `te_io_answer` wait and use `join_war` when the war starts |

**Passed, twice in each of three games** (read from the full logs on 2026-12-28; staged attack on Paraguay, March 1947): a day
after answering, Guatemala, Nicaragua and Haiti (`undecided=0`) and Peru and the United States twice (`undecided=1`) stood on
the victim's side of the play. It reads the play alone. That they fight when the play becomes a war was
seen in the 2026 start's first game (Russia against Estonia): 26 members were at war beside Estonia. Not seen yet: an answer
given after the war has begun (`join_war`), which only a player can give.

**Changed after that game and not seen since** (2026-12-28): an ally by treaty is asked too, and an embargo keeps two countries
out of one organization. In that game America wasn't asked, and it sat with Cuba in a trade organization.

## To look at

1. An observer game from 1836 to about 1950: how many organizations there are each decade, of which purposes, and that no
   country sits in more than about four. None before Multilateral Alliances. No two rivals in one defense.
2. Influence: a member's breakdown shows Seats in Organizations at the sum of its seats' prices, not at 1. The multiplier
   is read in a hidden event for this reason, and a wrong one logs nothing.
3. The window: the list, a page's rows and the founding page draw with no line in `error.log`, and a press redraws them. At its
   new size (2026-12-28), Show All on a council of a hundred draws every member without a hitch.
   A container as the item of a player's list is proven elsewhere; an organization's own lists of countries are not.
4. The rule switched off mid-game: within a month the window is empty and no country holds a `te_io_mod_*` modifier.
5. A revolution wins in a member: the new government keeps the seat, once, with its modifiers.
6. An AI attacks a member of a common defense: whether it backs down once the others have joined, and how often a play
   ends with most of a continent on one side.
7. A start that has organizations of its own ([the recipe](../systems/mod_systems/organizations.md#organizations-a-start-date-has)),
   after a year: every founding member still sits in each, a seat takes `te_io_sp` from great and small alike, the names and the
   countries it is for read right on the page, and playing a member that isn't the founder brings no invitation on the first day.
8. An embargo laid on a fellow member: the one it was laid on leaves within some months, and the one that laid it stays. The
   script reads the pact from the country that made it (`is_initiator = yes`); if both leave or neither does, that reading is wrong.
9. Votes with a player in it: the AI members vote in the motion's last month and not before, roughly as the page's forecast
   said, and the motion settles at the third month even if you voted at once. After six motions the page keeps five, and
   nothing in `error.log` names a `te_io_past` container.
10. The founding page: a country left out stays out when the month turns, and isn't a member once it is founded.
11. Rules a founder picks (2026-12-28): the organization has them once it is founded, and a new founding page starts from the
    defaults again. With votes by population or GDP the members' votes add up to about 100.
12. The later calls: under "Land or Independence" a play that demands a state calls the members a day after it opens and one
    that demands money never does; under "Attack on Home Soil" (2026-12-31) a member with no other land has them called the day the play
    opens, and one with colonies a day after a war for a home state begins, and never over a colony.
13. Under "Relations, Prestige, Vote", a member that stayed out comes up for expulsion once the motion before it is settled.
14. An organization with two purposes: a member's influence cost is the sum of both prices and it holds both `te_io_mod_*`
    modifiers, at the strength the page shows for each.
15. Names built from parts, above all with "Our Capital" and "Our Culture": the same in the list, on the page and in a notice, and
    unchanged once the founder's capital has moved.
16. Under "With Overlord" (2026-12-28), a great power with subjects: within a month they are members without a vote, its influence cost has
    risen by 20 for each and theirs hasn't, and all of them are out when it leaves. One freed meanwhile keeps its seat and pays for it.
17. A save where a country already sits in two defense organizations (2026-12-28): after a month it still sits in both, and each costs it
    a quarter more than before. Over ten years the AI's second seats for one purpose stay few, and no country leaves and rejoins one
    again and again.
18. A save whose organizations had charters (2026-12-28): after a month each shows Shared Authority at 25 or 50 where the charter was at
    level 2 or 3, Attacking a Member still reads Lose the Seat, and members' authority hasn't jumped.
19. Under Tariffs "Halved" and "None", a member with Protectionism: the highest rate in its market panel falls to 25% and then 0, and its
    tariff income with it. One that leaves has its old rates back within a month.
20. A joint embargo (2026-12-28): the week it is carried, every member that voted for it has the embargo in its Diplomacy tab and its seat's
    influence falls by half of what the pact costs. When it is lifted, or a member leaves, those pacts go and one a member
    laid for itself stays. AI members do lift one within a few years, and a member without the relations for the pact isn't blamed for it.
21. Support for Entry (2026-12-28): the AI's vote, and yours, is cast the day the motion opens. A country that a founder promised
    can press Apply where only the founder invites. In an observer game, how many of these treaties the AI signs a decade.
22. Ask for a Vote (2026-12-28): the reasons add up in the diplomatic action and are named, and the row's button is shut for a member that would
    refuse there. The obligation is owed by you to it, not the other way round.
23. Neutrality (2026-12-28): a neutral country is refused an alliance and a defensive pact with a third country, with the reason shown. Forced
    on an allied country in a war, its alliances are gone within a week or so and nobody is charged for it.
24. Most Favored Nation (2026-12-28) beside standing Trade Privileges: the first can't be signed in a second treaty, and the ordinary ones end if
    both ever stand. One that leaves the organization loses the members' version and the rest of the treaty stays.
25. Stationed Forces (2026-12-28): the country they stand in can call the one that sent them when a play opens against it, as with a guarantee.
26. Embargoing a Member (2026-12-28): with Expulsion Vote, a member's embargo on another opens one vote and no second while it stands.
27. Parts of continents (2026-12-28): the AI's own organizations and those of an older save still name and admit by whole continent.
28. Support for Entry's worth (2026-12-29): offered by a member of a large organization, the AI's acceptance shows a point or two, not 25.
29. Smaller defense organizations (2026-12-29): in an observer game or an old save, new ones start with a handful of members and few pass
    about 20 (a guess, not measured), but the AI still founds some. If none appear, lower `te_io_worst_at` (30). One of 50 in an old save shrinks over the years.
30. Standards unions (2026-12-30): in an observer game from 1836 the AI has founded at least one by about 1880 and no more than four stand, and
    adopts a first standard within a few years (`debug.log`: `TE_ORGANIZATIONS standard_adopted`). If every motion fails, lower the -25 of `te_io_op_base`.
31. A member that joins one with three standards has -15% bureaucracy for two years, not -5% (three copies of one timed modifier).
32. The Catholic Church (2026-12-30), a new 1836 game run by the AI for 20 years: `debug.log` has one `TE_ORGANIZATIONS church_made` with some thirty members
    (44 on 2026-12-30) and a few `concordat` lines a decade, not one from every country. Italy signs one within some years of taking Rome.
33. As a Catholic country: legitimacy and Devout approval in their own breakdowns match the Church page's hover, once each after a year.
34. A Catholic country with a concordat that turns to State Atheism: within a month the concordat is gone, 20 is held against it and it keeps its
    Standing (none is left where under a tenth are Catholic). Organizations rule switched off mid-game: no Standing, concordat or missions modifier is left.
35. A play against a Catholic country: the attacker is listed on the Church's page, and once condemned the modifier is on it, also where it is a member.
36. Leagues for a Cause (2026-12-30), a new 1836 game run by the AI for 20 years: the Holy Alliance is on the list in February with three members, and
    `debug.log` has a yearly `TE_ORGANIZATIONS cause=` line for each league. The AI has founded one or two more, and not one of every cause within a year.
37. A campaign: the target's enactment and movement support show the modifier, each member's budget the dues, and both are gone the month it takes the
    law (`campaign_won`) or five years are up. If the AI campaigns without pause, lower the +15 of `te_io_lg_view` or the weight in `te_io_ai_move`.
38. A member that passes the rival's law, and the winner of a revolution that does: the seat, the legitimacy and the year it joined are gone in a month.
39. The organizations rule switched off mid-game: within a month no country has a World Tide modifier left.
40. The Red Cross (2026-12-30), AI game from about 1860: it is founded within some years of Modern Nursing, and `debug.log` has `TE_ORGANIZATIONS appeal` lines
    with `met` above 0. If `met` is nearly always 1 or below 0.1, change `te_io_rc_need`.
41. An appeal for a player's country: the struck states show Red Cross Relief at the figure on the page, and it is gone the month the appeal ends.
    On 2026-12-31 its size read as none; mended since, not seen: `error.log` has no `te_io_relief_effects.txt` line after an appeal's first month.
42. The host goes to war: next month another member has the 15 prestige and the old host doesn't. A member that turns to Total War in a war is voted on once a year.
43. The page with 60 or more members: it opens and scrolls without a stutter (every outsider is a possible member, more than any organization before it).
44. Dues for poorer members (2026-12-30, in the budget since 2027-01-01): a year on the page is 52 times the week in the budget's Breakdown, International Organizations, for what we pay and for what we
    get, and both are gone the month after the dues are voted down. In a save from before, the first month's pulse moves no money at once.
45. The fund for members under attack: `te_io_fu` falls by what an attacked member gets, stops rising at five years of dues, and comes back to the members when
    the dues are voted down and when the organization ends.
46. The chair: a year apart, `debug.log` shows `TE_ORGANIZATIONS chair` with another country each time and none twice before all have had a turn. When the country in the chair is
    annexed or has a revolution, somebody holds it within a month.
47. Vetoes in an observer game: `TE_ORGANIZATIONS veto` appears now and then. If most big decisions die of one, lower the 1.5 in `te_io_veto_chance`.
48. AI founders' sets: over an observer game not all new organizations have the same rules, and some with dues still find members. If those with dues empty out,
    lower the 12 in `te_io_dues_view` and its copy.
49. Joint projects (2026-12-31), AI game to about 1900: `debug.log` has `project_begun`, and some years later `project_done`. (The self-check
    `te_io_joint_built` was OK for the tunnel and the station on 2026-12-31; a canal hasn't been seen.) If nothing begins, the holder of Sinai or Panama never sits down: raise its +40 in `te_io_why_joint`.
50. A project in progress: the members' weekly payments (budget, International Organizations) add up to what the page's paid sum grows by, and they stop the month it is finished.
    With its page open, `error.log` stays quiet: the page wrote 12,000 lines a second on 2026-12-31, mended since, not seen.
51. The host leaves after the work is finished: the rewards are gone within a month, it has the 10 infamy once and not each month, and both sides of it are back if it rejoins.
54. Shared intelligence (2026-12-31), AI game past Intergovernmental Organizations: some are founded, `network_found` lines come, and `spy_expelled` is rare. A pool that founds and
    closes over and over means the stance swings with the bonus.
55. Popes (2026-12-31), a new 1836 game run by the AI for 40 years: `debug.log` has a `pope_dead`, `conclave_open` and `pope_elected` every 5 to 20 years. `conclave_locked` in more
    than about one in eight means the 15 of `te_io_po_pull` is too low; `ballots=1` in more than about one in four, that a cardinal's temper (`te_io_ca_liking`) weighs too much.
56. The pope's age on the Church's page is his age as a ruler, also after an election, and `error.log` stays the same size with the page open (`var:te_io_po_ch.age`, new since the game below).
58. A Papal States that gives up Theocracy, or has a revolution won against it: its ruler isn't replaced by the pope again, and the old pope isn't left immortal once he has died on the page.
59. The organizations rule switched off mid-conclave: no `te_io_cardinal` container and no `te_io_pe_*` variable is left within a month.
60. Sanctions with a cause (2026-12-31), an AI game past International Trade: `debug.log` has `TE_SANCTIONS land_taken` with `cause=1` after a conquest from a recognized country
    (never 1: the play can't be read as the goal is enforced; fall back to `on_diplo_play_war_start`), and later some `laid`. Few `lost` lines.
61. The influence: a country with sanctions shows an embargo at 100 or more and Sanctions with a Cause giving back three quarters of it, no more, also after its rank changed.
62. A cause that ends (peace gives the land back, a program frozen): within two months the AI's embargoes on it are gone (`cause_gone`), an organization's too, and so is Sanctioned.
63. With the Sanctions Act on a player's trade law, the embargo's break button is shut with the reason, and an organization's lifting vote leaves ours standing.
64. Loyalty (2026-12-31), an AI game of 30 years or more: the January `census` lines have `years` rising by about one a year in an organization whose members stay, and `danger` above 0 for some defense
    when a strong neighbor is at war near it, falling to 0 within five years of peace. `danger` always 0: `te_io_events.13` doesn't get the organization's scope.
65. The same game against the earlier ones: organizations for defense still lose members now and then, and don't all grow past 30 members. If nobody ever leaves, lower `te_io_years_full`.
66. A war of aggression (2026-12-31), an AI game: `debug.log` has `TE_SANCTIONS attacked` a day after a war on a recognized country opens, naming who opened the play, and none for a unification,
    an independence war or a country that only joined. Two years after such a war `cause_gone` follows. If great powers live under sanctions most of the time, shorten `te_sx_war_days`.
67. Sanctions beside a treaty (2026-12-31): a start whose country holds investment rights or a trade privilege and is under `te_sx_lay` from the same partner still has the embargo two months on
    (no `lost` line). If it is gone, the engine ends embargoes by a rule script can't waive: end the treaty in the start instead.
68. Motions to expel (2027-01-01), an AI game of 20 years or more: `debug.log` has some `TE_ORGANIZATIONS expel_moved`, never the same member of the same organization twice within five years of a refusal.
    None at all means the AI weighs the cost too heavily: raise the 0 in `te_io_ai_move`'s `te_io_ai_expel`.
69. Shared space agencies (2027-01-01), an AI game past Guided Missiles: `debug.log` has some `founded` of purpose 10 and, years later, `agency_milestone`. None founded: raise the 40 in `te_io_ai_found`.
    Nobody but great powers alone in the race: lower the 15 in `te_io_why_agency`.
70. The host is annexed (leaving was seen 2027-01-01) with a milestone half done: `agency_host` names another member, which has a Space Program the same month and the same progress within two (`sr_progress_<m>` against
    `te_io_sap_<m>`). Progress back at 0: its entry opened after the copy was given, so give it again in `te_io_sa_count`.
71. A country taken whole (2027-01-01), an AI game: `debug.log` has `TE_SANCTIONS swallowed` five days after one is annexed by war, none after a revolution or a unification, and with the UN standing some `laid` on the taker
    in the next years. `friends=0` every time: the friends can't be read as the goal is enforced, so note them when the war opens (`te_sx_war_opened`). Most of the world on one taker: lower `te_sx_ai_claim_share`.
71. A revolution in a member that has part of a milestone's reward (`te_io_saq_<m>`): the winner has its modifier once, with the same part.
72. A joint project begun early (2027-01-01), an AI game past Directed Energy Defenses, or the 2026 start once it has ITER: `debug.log` has `project_research` with quarters 1 to 4, and the members'
    Fusion Power research jumps by about 2.5% each time. `project_done` comes only after the host has the technology, and a fully paid project is not given up after ten years.
73. Questions of the age (2027-01-01), a new 1836 game run by the AI for 40 years: `debug.log` has a `council_open` and, twelve months later, a `council_closed` every ten to fifteen years, with both
    answers among them. After one, a Catholic country's Devout show the answer among their ideologies once, and its modifier is in the list once.
74. The organizations rule switched off after an answer: within a month no `te_io_mod_qu_*` modifier, no `ideology_te_qu_*` on a Devout and no `te_io_qu_*` global is left.
75. The league for peace (2027-01-01), a new 1836 game run by the AI for 40 years: some AI countries found one, mostly lesser powers (`census` lines with cause 5), no member opens a play, and
    it has a few dozen members at most. None in 40 years: raise the 0 in `te_io_pm_view` to 5 (at 10, 102 joined in three months).
    `debug.log` has a few `congress_called` with both `congress_kept` and `congress_refused` after them. More than half kept means the AI comes too readily: lower the 50 in `te_io_pm_yes`.
76. A campaign of the league for peace in an attacker: its war support breakdown has a line The League for Peace in the war it opened and not in others, and both are gone the month after the war. Not seen on 2027-01-01: the members voted the
    campaign down, most for want of gold in reserve (#3489 has them go by debt), and now lean 15 more toward one.
77. Embargoes between fellow members (2027-01-01), a 2026 game run by the AI for a year: `debug.log` has `TE_ORGANIZATIONS left country=` for each AI member that gives a seat up, with its influence and stance, or
    `left_embargoed` where a member's embargo stands against it. China is still in the RCEP in January 2027, whoever embargoes it. Many `left_embargoed` lines: lower `te_io_embargo_most` (100).
78. Sanctions in a customs union (2027-01-01), a 2026 game run by the AI: each `TE_SANCTIONS lost` is followed by `lost_why`. Where members with half the union want them, `for_members` names the leader, which then keeps them, and the members'
    influence shows Share of the Union’s Sanctions. An AI with `union=0` has `laid` again within months, unless its influence stays short. `lost` and `laid` for one pair every month: raise what `te_sx_ai_can` asks.
79. The price of founding (2027-01-01), a 1936 or later game run by the AI for ten years: AI countries still found organizations, defense, trade or consultation among them, at near the nine in ten years of the game of 2026-12-25
    (`census` lines). `TE_ORGANIZATIONS cant_afford` and `not_founded` with `influence` under `price` say who couldn't pay. Many of them and few foundings: lower 500 and 250 in `te_io_founding`,
    `te_io_founding_small`, `te_io_found_cost` and `te_io_ai_can_found`.
80. Automatic votes (2027-01-01), as a member with a player's seat in an organization that votes on entry: Newcomers set to All but Foes, still asked about great powers. A minor power's motion
    lights no alert, and its result says we voted automatically; a great power's lights it. An AI's request for our vote on the first says what the choice would do with it.
81. The new causes (2027-01-01), a new 1836 game run by the AI for 60 years: the yearly `TE_ORGANIZATIONS cause=` lines show one for abolition (8) within about twenty years, with `share` rising from some 65, and in time free
    trade (10) and free enterprise (7); socialism (6) only once some country has one of its laws. None for abolition: its government test (`te_io_lg_liked_8`) is too narrow. Over 100 members in any: too wide.
82. The abolition league wins (`cause_won cause=8`, at 95): no AI founds another one afterward.
83. The League for Peace against warheads (2027-01-01), an AI game past 1950 with such a league: the monthly `TE_TABOO: score` line has `league` above 0 and never above 5. `act_begun` lines name armed countries
    too, and the `act_over` for one at peace comes five years later, not within the month.
84. A monetary fund (2027-01-01), a 1936 or later game run by the AI for twenty years: funds are founded (`census`, purpose 11), and each `TE_ORGANIZATIONS fund_rescue` ends in `fund_done`, `fund_failed` or `fund_refused`.
    Fewer than half `fund_done`: read `debt` in those lines, and raise `te_io_rf_borrow_most` or the part. No rescue though members default: a guarantor or the five days of `te_io_events.17` come first, or the cash was short.
85. A rescue repaid in full by an AI, ten years after its program (2027-01-02; the rest was seen on the laptop): `fund_repaid`, and no treaty of investment rights from it is left.
86. A canal's owner (2027-01-02), an 1836 game run by the AI for 40 years, or Suez founded as Britain: `debug.log` has `canal_tolls signed` the month after `project_done`, and no `canal_tolls refused`. With Payment on Top, what the members pay
    beside their share comes to what the owner has (Payments for a Canal’s Land in its budget). With Nobody Pays and an AI host, `forts removed` comes at most once,
    not every month, so the AI doesn't keep building them. The organizations rule switched off: the treaties are gone within a month, and the region can have Naval Fortifications again.
