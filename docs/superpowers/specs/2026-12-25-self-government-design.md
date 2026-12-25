# The road to self-government: design

Status: a proposal (system candidate 8 of the 1946 start), built and switched off. Jake hasn't picked it. A reviewer that hadn't seen the reasoning read the first version, and a second one read the script; section 8 says what changed. How it works today: `docs/systems/mod_systems/decolonization.md`, "The Road to Self-Government".

## 1. The problem

The Colonial Empire entry lets a territory go in one day: a release, a Round Table, home rule, or a stage every 90 days. Nothing leads up to it.

- **The AI can't let go slowly.** It presses a release button or it doesn't. In the 1946 test games Belgium gave up its whole empire in two months and France lost colonies too early, so the 1946 companion forbids an AI to free a whole empire before 1956.
- **History is written by hand.** The Gold Coast, the Sudan, Libya, Malaya, Burma and Ceylon each have their own dates and events in the companion.

## 2. The idea

One decision: we **promise a territory or a colonial subject its independence in 5, 10 or 15 years.** The rest runs on the clock.

| | Council years | Its own ministers |
|---|---|---|
| When | until the last five years | the last five years |
| Declarations of independence, uprisings, the collapse's wave | pass it over | pass it over |
| The movement of its people | 10% less activism | the same |
| Its weight on stability for badly accepted people | stays | gone |

On the day an event asks us to keep the promise (the default), put it off two years (once, −5 stability) or refuse (−10 stability at once, radicals, a movement 15% more active for five years, no new promise to anyone for five years and none here for ten).

So a short road calms sooner and costs the territory sooner. A long one keeps the territory longer, buys less, and leaves a better prepared government: +5 legitimacy for each five years, fading over ten.

A subject has its ministers already. A promise lowers its liberty desire by 0.1 a week.

**Under the United Nations:** a member with an active seat can promise ten years under trusteeship. Its ministers govern from the first day, and the promise can't be put off or withdrawn (Somalia, 1950 to 1960).

## 3. What it uses, and what it adds

| Question | Who answers it already | What this adds |
|---|---|---|
| What is a colony, what leaves together | the colony test, the release preview | nothing |
| How the country forms, its laws, relations, settlers | `form_decolonized_country`, `decol_free_offered_subject` | the legitimacy above |
| Where the player finds it | the Release button's event on a territory or a subject | one option in each; a line in the row's hover |
| The stability bar | 26 terms | no new term: a territory with ministers leaves the badly accepted count |
| Declarations (`.70`, `.77`), uprisings (`.9`, `.13`), restless subjects (`.1`, `.3`), the AI's review | | they pass over a promise |
| The UN's declaration on decolonization | 0.3 stability a month from every colonial power | less by the share of its colonies with a promise |
| Rebellions, independence organizations | stages of the people's political movement | nothing of their own: both live on the movement's activism, which a promise lowers and a broken one raises |

No journal entry, meter, panel or yearly popup: one decision at the start and one on the day.

## 4. The AI

An AI empire that isn't illiberal, runs the entry and isn't a player's subject **takes the road instead of the three release buttons**, which weigh 0 for it. While it feels pressure (bar under 65, a condemning great power, or the UN's declaration) it promises one country or territory at a time, so spaced that it has promised every territory within about eight years (2 to 12 months apart). Once it has begun it goes on when the pressure ends, at a third of the pace. The most literate go first and the lands its own people settled go last, with 15 years; the rest get 10. With the bar under 40 those ten are a UN trusteeship, whose ministers govern at once, or a five-year road for an empire outside the UN. A subject gets its date at 60 liberty desire if no dominion is open to it.

From 1946 that gives independence between 1956 and 1964, and to about 1969 for settler lands. Britain and France did most of theirs from 1956 to 1968. Illiberal empires (Portugal, Spain) keep today's behavior, and their colonies leave by war or collapse.

## 5. What a promise doesn't do

- It doesn't stop a rebellion or a secession a movement is angry enough for; it only calms the movement.
- It doesn't stop vanilla's own ways out: an independence war of a subject, or its overlord's grant.
- Another territory's release can take a promised neighbor of the same people with it. That keeps the promise early.
- Conquest, a treaty or a UN ruling can take the land. The next month clears what is left of the promise.

## 6. For a companion mod

Save the territory as `scope:te_sg_place` on the empire and call `te_sg_promise_territory = { MONTHS = 120 }` (60, 120 or 180), or a subject as `scope:te_sg_land` and `te_sg_promise_subject`. `te_sg_trust_asked` on the territory first makes it a trusteeship. The next monthly pulse counts it. The 1946 start could give its League mandates their trusteeships this way and move the Gold Coast, Sudan and Libya over. The territories it still tells by script (`te_state_awaits_scripted_settlement`) should be left out of `te_sg_state_can_be_promised`. Its ban on freeing whole empires before 1956 stays until a 1946 game has shown this pace.

## 7. Off by default

`te_sg_on = { always = no }`. With it off no option shows, no hook changes a figure, and a save's promises end at the next pulse. It works from the technology that opens the entry and has no dates or list of places.

## 8. What the review changed

| Raised | Done |
|---|---|
| Promise everything, reach 100, and the empire is Secured before the first date | the months at 100 stand still while any promise is open |
| Each step paid stability, and the tax cost fell on states that pay none | no stability before independence; the steps are the clock's, not decisions |
| Breaking fifteen promises cost the same as one | a cut to the bar for each, and none believed for five years |
| Settler lands never got a road while the buttons weighed 0 | they come last, with 15 years |
| The AI's timetable ran to about 1980 | the spacing follows the size of the empire |
| Promising subjects at 40 liberty desire pre-empted dominions | 60, after the dominion |
| States left behind when their territory was lost stayed protected | cleared monthly |
| Home rule wiped a promise | closed for a promised territory |
| The count of badly accepted colonies was the wrong place for the exemption | a trigger of its own, for the bar and the panel |
| An empire that had promised everything could still collapse and be locked out | its bar no longer falls |
| Sixty popups for fifteen territories | thirty at most |
| Round Table terms for every road | only where the Round Table's own test passes on the day |

The second review read the script. Fixed: a promised colony could be annexed in peace; every promise added its own interest group approval; a civil war could erase promises or adopt another empire's; home rule for a neighbor could take a promised territory with it; old marks on conquered land started a clock of their own; and the renewed modifiers could stack when an AI answered on the day.

The first game (1946 to January 1956) changed two rules of the AI. Britain stopped promising in 1948 with 45 colonies left, since nothing pressed it, so a begun empire now goes on at a third of the pace. France, with the bar low, gave five-year roads and had freed twelve colonies by 1955, so a shaken empire now uses the UN's trusteeship. The pace also ran a month or two slow and was mended.
