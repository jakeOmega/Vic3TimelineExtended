# Proxy and Asymmetric Warfare: Design

2026-12-24. The owner's ask: "Proxy and asymmetric warfare". Built overnight without the owner, so every number and
ruling here is a first proposal; § 7 lists the choices to confirm. Two reviewers read the first draft independently (one
for the engine, one for the game) and this is the version after their findings; § 8 says what they changed.

## 1. What it adds

Two things a war can't do today:

1. **Proxy war.** A country that stays out of a war can arm a side in it: another country's war, revolution or
   secession. Today a country either joins or watches. Only a colony's rebels can be armed (`decolonization_events.74`),
   by an anti-colonial great power, once, in an event.
2. **Insurgency.** A country whose land is occupied by a stronger enemy can fight on irregularly, and the occupier has to
   answer it. Today occupation only drains the occupied side.

They meet: foreign arms feed an insurgency, and an insurgency is what makes a weak client worth arming.

**What it leaves alone.**

| Neighbor | Its part | The line |
|---|---|---|
| Covert Warfare | secret operations, at peace (destabilization, regime change, funding an organization) or by an enemy at war | We act only on a country that is at war, openly: pacts are public |
| Wars of independence (`decol_iw_*`) | a colony's rebels: their fighters' package, their foreign arms, the backer's stake | Arms sent to such rebels feed that system's own arms sum, never a second bonus. The colonial power can't be armed here (`.79` is its way), and Resistance is closed to the rebels, whose fighters' package is already it |
| World War entry | Lend-Lease, a modifier on ourselves | Untouched |
| Private Actors' organizations, and the terrorism thread | armed movements inside a country, at peace or war | We hold nothing after a war ends except the arms left behind (`decol_arms_leak`, which `te_crim` already reads) |
| Vanilla's treaty articles (money or goods transfer, military assistance) | a bargain between two governments | Those need the other side's signature and give no combat bonus; ours is a gift the client can refuse, ends with the war, and can stack with them |
| Covert "decisive actions" | deferred by the owner | None here |

**One switch:** `te_proxy_war_on = { always = no }` (`common/scripted_triggers/te_proxy_war_triggers.txt`). Every action,
entry, event and pulse tests it. Turned off in a later version, the pacts fail their requirement and the entries end.

## 2. Arming a side

**One diplomatic action, Send Arms** (`te_px_arms_action`): a one-sided pact from the backer to a country at war. The pact
is the switch; a short record on the backer (`te_px_client`, `_enemy`, `_state`, `_months`, `_weight`) is what the monthly
pulse and the settlement read. **One client at a time**, so the record needs no list and nobody arms the whole world.

| | |
|---|---|
| Client gets | Foreign Arms: offense and defense +5% x sqrt(the backers' weights summed, at most 4). Money each month: 0.05% of the backer's GDP, at most 1% of the client's |
| Backer pays | that money, and 50 influence |
| Enemy feels | relations with the backer fall 6 a month until they reach -40 |

A **weight** is the backer's GDP over the client's enemy's, at most 4, and halved where supplies can't reach well (no
strategic adjacency, and either side without a port). There is no rank gate and no floor: a small backer counts for little.
The **enemy** is the client's largest enemy by GDP on the day the arms begin.

### 2.1 Who may

- The backer isn't at war with the client, with it, or against the same enemy. It isn't the enemy's subject, overlord,
  ally, defensive-pact partner or bloc partner, nor any participant's subject, and has no truce with the client.
- The client is at war and not decentralized. Both sides of a revolution or secession count.
- Not while arming someone else, here or through `decolonization_events.74`; and `.74`'s arming is closed to a country with
  this pact on the same rebels.
- Breaking the pact bars the backer from arming anyone for a year, so it isn't switched on and off.
- The client can send the arms back (it can break the pact).

### 2.2 A civil war offers itself

A month after a revolution or secession begins, if the two are at war, each great power with diplomatic relevance there
that is a rival, ally or bloc partner of the government, or opposed to it in ideology, gets **"Whose War Is It?"**
(`te_px.1`): arm the government, arm the rebels, or stay out. The options create the same pact. Wars of independence are
left out: `.74` and `.79` ask there.

### 2.3 The enemy answers

A month after the arms begin the enemy gets **"Foreign Arms"** (`te_px.2`), at most once a year:

- **Protest.** Relations -15, and 1 infamy for the backer. Default.
- **Demand they stop.** The backer gets `te_px.3`: stop (the pact ends, prestige -2% for a year) or refuse (relations -30;
  for six months our war support +0.25 a beat, but prestige -3% for a year: we were defied).
- **Hunt the convoys.** For a year this client's Foreign Arms count for 60%, and we pay 0.02% of our GDP a month.

### 2.4 When the war ends

The stake is measured in months, full at 24, so a token payment to a sure winner buys little:

- **Arms left behind** on the client's capital and its neighbors: `decolonization_events.24`'s leak, moved into a shared
  effect that takes the scale.
- **Gratitude,** if the client is alive and not the enemy's subject: relations +40 x scale (+15 opposed politics), and an
  obligation from 12 months. The blowback chain stays with former colonies.

The monthly pulse settles it (the client no longer at war with the recorded enemy). The pact's own end does the same
earlier if the engine runs it.

**Later:** volunteers and advisers. Both reviewers found them undefined in the first draft; they need a cost in units.

## 3. Resistance

One number on an occupied country, 0 to 100, stepped monthly toward a target whose terms its entry prints one by one.

**Entry "The Resistance"** (`je_te_resistance`): at war with `enemy_occupation` at 0.1 or more. It ends when the war does, or
when the land is clear and Resistance is 0. Closed to a country in a war of independence.

| Term of the target | Points |
|---|---|
| Occupation | 40 x min(1, 2 x enemy_occupation) |
| Outmatched | 0 at army parity with the occupier, up to 20 at four to one |
| Foreign arms | 20 x the arms multiplier, at most 30 |
| The government's standing | -10 at legitimacy 0 to +10 at 100 |
| People's War | x 1.5 |
| The occupier's answer | Garrison 0, Pacification -25, Reprisals -35 |

It climbs up to 6 points a month and falls up to 3.

**The occupier** is the enemy with the largest army; only its answer counts and only it pays. Script can't read cheaply who
holds which province. What Resistance costs it, all x Resistance / 100:

- war support -0.75 a beat, flat: that is what a small country does to a large one;
- supply consumption +25% and morale recovery -15%, x our people over its own (0.25 to 1), since those reach its whole army.

**People's War** (our button). Without it Resistance only wears on the occupier. With it, also x Resistance / 100: provinces
lost -40%, defense in our own provinces +20%, and "Fighting on", +2 x enemy_occupation war support a beat (full occupation
still nets about -3, so conquest stays possible). It costs tax collection -10% and turmoil effects +20% everywhere, and
leaves arms behind after the war as a backer's do. It holds for a year before it can be changed, either way.

**Entry "Occupied Land"** (`je_te_occupation`): for the occupier, from Resistance 20. Three postures, each held six months:

- **Garrison.** Free.
- **Pacification.** 0.05% of GDP a month and 100 authority.
- **Reprisals.** 1 infamy a month (2 under Humanitarian Regulations or Limited War), and every six months held raises
  Resistance's floor by 5. It works fastest and sours.

**After a conquest.** States taken from a country at Resistance 40 or more carry **Bitter Peace**: turmoil and lower tax,
x Resistance / 100, fading over five years. Nothing else outlives the war.

## 4. AI

- **Send Arms:** the enemy is its rival, or it is hostile to the enemy; not hostile to the client; weight 0.5 or more;
  fewer than two backers already; the client isn't the stronger army by half; not in default, a year's payment in
  reserve. Likelier with shared politics.
- **People's War:** occupied at 0.25 or more and outmatched 1.5 to one.
- **Posture:** Reprisals under Total War or an authoritarian government that is losing; Pacification when it can pay;
  otherwise Garrison.

## 5. Build

| PR | Holds |
|---|---|
| 1 | The switch, Send Arms, its monthly pulse and settlement, events `te_px.1`-`.3`, tests, docs |
| 2 | Both entries, their bars and buttons, Resistance, Bitter Peace, the war-support lines, tests, docs |

One system doc, `docs/systems/mod_systems/proxy_war.md`; one play-test list. The guide change is a patch, for when the
switch goes on.

## 6. Engine facts nobody has read, and the fallback

| Self-check | Question | Fallback |
|---|---|---|
| `px_pact_on_rebels` | Does a pact made by script to a revolutionary country stand the month after? | Keep the record alone and drop the pact, as `decol_iw_arming` |
| `px_client_paid` | Does the client's treasury get the payment? | The pact's `income_transfer`, a share of income |
| `px_settles` | Does the pulse see the war end with the record intact? | Settle from `on_war_end` |
| `ins_occupation_reads` | Is Resistance above 0 three months into an occupation? | Count provinces, as `gm_state_tr_who_province_share` |

## 7. For the owner

1. Arming is public, never deniable: a secret version belongs to Covert Warfare.
2. No date or technology gate: 1836 Britain can arm a side in Spain's war.
3. No rank gate (weight does the work), but one client at a time.
4. Resistance lives only inside a war. After it, Private Actors' organizations are the armed resistance.
5. All numbers.

## 8. What the reviews changed

From the engine review: the record on the backer (a pact holds no months or enemy), no weight floor for small states, both
halves of the decolonization double count, consent, the one-year bar, relations moved by the pulse (a pact's drift works
only between its own two parties), one named occupier, a real modifier for People's War's cost. From the game review: a flat
war-support line (the first draft's share of population made a Vietnam cost a superpower almost nothing), "Fighting on", the
combat bonuses only under People's War, Reprisals as a posture rather than a click, the stake in months, a price on a refused
demand, limits on the AI, Bitter Peace. Cut: volunteers, and arming the backer's own enemy (the action already does it).
Not taken: a one-off offer for civil wars already running in 1836, which the action covers.
