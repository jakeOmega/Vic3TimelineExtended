# Landmark cases, wave 2: cases the courts decide, and a docket to read them in

Asked for by the owner on 2026-12-24 ("Judiciary Landmark Cases wave 2, associated UI?") and designed without the owner,
overnight. Every choice below is Claude's unless it says otherwise; § 9 lists the ones worth a look. It extends
`docs/superpowers/archive/specs/2026-10-17-judiciary-design.md` (§ 14.3 is wave 1). Climate and automation cases were left
"for later" by its § 15.3.

## 1. What is new

In wave 1 a case is one popup and **the player picks the ruling**. In wave 2 **the court decides**:

1. A case is **filed**. The government chooses its brief: argue one side, stay out, or lean on the judges.
2. For **twelve months** it is before the court. The National Politics tab shows the case, the time left, and which way the
   court leans and why.
3. The court **rules** by that lean, with no roll. The government answers the ruling.
4. The ruling is a **precedent** for twenty years: a standing modifier, listed on the tab with the years left.

**One switch.** `te_jud_landmark_docket_on` (`te_judiciary_docket_triggers.txt`), `always = no` for now, as
`te_corpocratic_model_on` works. Off: no case is filed, the section isn't drawn, and the monthly pulse takes away any
precedent modifier a save holds. The month a country last had metal money is recorded even while the switch is off, or
a country that left gold earlier could never hear The Gold Clause Case. Wave 1 is untouched either way.

## 2. Which court hears a case

A court hears landmark cases (`te_jud_lc_court_hears`) under Statutory Courts, Constitutional Review, Judicial Supremacy or
Algorithmic Jurisprudence, unless it is a paper or packed court. **Statutory Courts matter here:** wave 1 gave them almost
nothing, and Taff Vale and Urgenda were both decided by courts that can't strike down a statute.

Filing (`te_jud_lc_can_file`): the score is 30 or more, no case is before the court, no forced law's challenge is, and three
years have passed since the last ruling. A yearly roll of 15% then picks one eligible case. The Gold Clause Case and The Seized
Mills come only in a short window, so they weigh four times the others. Each case comes once per country. The score is read
at filing only, so leaning on the judges can't end the case it was meant to sway.

## 3. The cases

"State" cases are claims against the government. The others are between private parties. Precedents last 20 years.

| # | Key | Case (after) | Comes when | For / against the claim | Claim upheld | Claim refused |
|---|---|---|---|---|---|---|
| 1 | strike | The Strike Fund Case (Taff Vale, 1901): a union must pay for a strike's losses | railways; Right to Associate or Sectoral Bargaining | Industrialists / Trade Unions | Trade Unions strength −10%, labor movement support +20% | Trade Unions strength +5%, Industrialists approval −1 |
| 2 | dossier | The Secret Dossier (Dreyfus, 1894–1906): an officer convicted on evidence the defense never saw | Armed Forces not marginal | Intelligentsia / Armed Forces; state | legitimacy +5, Armed Forces approval −1 | Armed Forces approval +1, Intelligentsia approval −1 |
| 3 | trust | The Trust on Trial (Standard Oil, 1911), the government's own suit | Trust-Busting | Petty Bourgeoisie / Industrialists | Industrialists strength −10%, light industry throughput +3% | Industrialists strength +5%, heavy industry throughput +3% |
| 4 | gold | The Gold Clause Case (1935): bonds that promised gold, paid in paper | Fiat Currency, and Commodity Money or the Gold Standard within the last ten years | Industrialists / Rural Folk; state | risk premium −0.5pp, minting −10% | risk premium +0.5pp, minting +10% |
| 5 | seizure | The Seized Mills (Youngstown, 1952) | at war, a Steel Mill, not Command Economy or Cooperative Ownership | Industrialists / Armed Forces; state | capitalists' investment efficiency +5%, military goods cost +5% | military goods cost −5%, capitalists' investment efficiency −5% |
| 6 | schools | The Separate Schools Case (Brown, 1954) | a court that can strike laws; civil rights movement technology; Public Schools; Racial Segregation, or minority rights of Discrimination or Ghettoization | Intelligentsia / Petty Bourgeoisie; state, rights | education access +2 points, Minority Rights Protection enactment +15%, cultural majority movement support +20% | Petty Bourgeoisie approval +1, civil rights movement support +25%, movement radicals +5% |
| 7 | archive | The Secret History (Pentagon Papers, 1971): may a newspaper print a stolen file? | mass media; Protected Speech or Right of Assembly; State Secrets or Informal Secrecy | Intelligentsia / Armed Forces; state, rights | Intelligentsia approval +1, Judicial Independence growth +1, anti-war movement support +20% | Armed Forces approval +1, anti-war movement support −10%, legitimacy −3 |
| 8 | title | The Native Title Case (Mabo, 1992) | civil rights movement technology; an incorporated state with pops of a people whose homeland it is, not a primary culture and below the fourth acceptance status | Intelligentsia / Industrialists; state, rights | homeland acceptance +5, mining throughput −3% | cultural minority movement support +20%, mining throughput +2% |
| 9 | climate | The Duty of Care Case (Urgenda, 2019) | Global Warming rule; environmental movement technology; 1.0 °C or more | Intelligentsia / Industrialists; state | greenhouse gas emissions −5%, heavy industry throughput −3% | environmental movement support +25%, heavy industry throughput +2% |
| 10 | warrant | The Warrant Case (Katz, 1967; Carpenter, 2018) | cellular networks; Minimal Privacy or Intrusive Surveillance | Intelligentsia / Armed Forces; state, rights | suppression cost +10%, legitimacy +3 | suppression cost −10%, Judicial Independence growth −1 |
| 11 | formula | The Sealed Formula (Loomis, 2016) | Algorithmic Jurisprudence | Intelligentsia / Industrialists; state | independence ceiling +10, population bureaucracy cost +3% | population bureaucracy cost −3%, legitimacy −3 |
| 12 | shift | The Last Shift (no real case yet) | Unrestricted Automation; Displaced Workers above zero | Trade Unions / Industrialists | lower strata standard of living +1, investment pool contribution −2 points | labor movement support +20%, Trade Unions approval −1, investment pool contribution +2 points |
| 13 | smoke | The Smoke Case (Georgia v. Tennessee Copper, 1907): a works must stop smoke that ruins its neighbors' land | an incorporated state with pollution over 100 and a level-3 heavy industry building | Rural Folk / Industrialists | pollution −10%, heavy industry throughput −2% | heavy industry throughput +2%, Rural Folk approval −1 |
| 14 | capture | The Capture Order Case (West Virginia v. EPA, 2022): plants ordered to capture carbon without a law that says so | any Capture Standard | Industrialists / Intelligentsia; state | heavy industry throughput +3%, greenhouse gas emissions +3%, environmental movement support +20% | greenhouse gas emissions −3%, Industrialists approval −1 |
| 15 | damages | The Climate Damages Case (Lliuya v. RWE, 2015–2025): oil companies must pay for what a warmer climate costs | Global Warming rule; environmental movement technology; 1.0 °C or more; an Oil Rig | Rural Folk / Industrialists | Industrialists strength −5%, investment pool contribution −2 points, greenhouse gas emissions −3% | Industrialists strength +5%, environmental movement support +20% |
| 16 | driver | The Driverless Car Case (no ruling yet; a death in Arizona in 2018 was settled): the maker answers for a death | Autonomous Vehicles | Petty Bourgeoisie / Industrialists | legitimacy +3, infrastructure −2% | infrastructure +2%, Petty Bourgeoisie approval −1 |
| 17 | robot | The Robot Tax Case (no real case yet): a machine can't be taxed for doing a worker's job | Robot Tax; an automated share of 5% or more | Industrialists / Trade Unions; state | investment pool contribution +2 points, tax collection −3%, Trade Unions approval −1 | tax collection +3%, investment pool contribution −2 points |

Cases 13 to 17 were added on 2026-12-25 for climate and automation, also without the owner. Every figure in them is a guess,
sized to the first twelve. They are events `.13`–`.17`, after which `.20` and `.21` are the rulings: a case past the
nineteenth needs an event number of its own.

A case is **moot** when its subject is gone before the ruling (Segregation repealed, the trust-busting law replaced) or the
court no longer hears such cases. It leaves the docket and may be filed again. The war ending doesn't moot The Seized Mills,
but Command Economy or Cooperative Ownership does, and leaving Public Schools moots The Separate Schools Case (2027-01-01).
A notice tells the country that its case was dropped.
A precedent also ends early once its subject is gone.

## 4. Which way the court leans

`te_jud_lc_lean` is read live. **Above 0 the claim is upheld; at 0 or below it is refused.** Every term is a line in the
tab's tooltip. The bar stops at −50 and +50; the figure is the true sum.

| Term | Points |
|---|---|
| Settled law | trust +10, seizure +5, strike and driver 0, dossier, gold, archive, formula, smoke and capture −5, warrant, shift and robot −10, schools, title, climate and damages −15 |
| Judicial Independence (state cases) | (score − 50) × 0.2: −4 at 30, +10 at 100 |
| Judiciary law (rights cases) | Judicial Supremacy +10, Constitutional Review +5, otherwise −5 |
| Interest Groups | (clout for − clout against) × 50, at most ±15 |
| Movement support | the linked movement's support × 100, at most ±15 (labor against in 1 and 17, for in 12; civil rights 6; anti-war 7; cultural minority 8; environmental for in 9, 13 and 15, against in 14) |
| War (state cases) | −10 while at war |
| Government's brief | ±10, or −25 for leaning on the judges |

## 5. The two decisions

**Filing** (`te_jud_docket_events.1`–`.17`, one an event, each with its own text and picture):

- Leave it to the judges (the default): Judicial Independence +3.
- Argue against the claim: −10. The group behind it disapproves.
- Argue for the claim: +10. The group against it disapproves.
- Lean on the judges (state cases only): −25, Judicial Independence −10, and the group behind the claim disapproves. If the
  claim is upheld anyway, −5 legitimacy fading over five years.

**The ruling**, two shared events with a description per case:

- Upheld (`.20`): **abide** (the precedent for 20 years, Judicial Independence +3); **change the law by statute** (private
  cases, or a court that can't strike laws: 150 authority fading over five years, and the other side's effects for 10 years;
  Parliament's answer to Taff Vale); **defy** (a state case and a court that can strike laws: Judicial Independence −20,
  `te_jud_ruling_defied`, and the other side's effects for 10 years) or **pack the court** (a court that can strike laws:
  `te_jud_pack_court`, −15, and neither side has a precedent).
- Refused (`.21`): **let it stand** (the precedent for 20 years), or **grant by statute what the court refused** (150
  authority fading, and the claim's effects for 10 years).

## 6. State, and a revolution's winner

All state is in country variables, so the winner continues the nation: the case (`te_jud_lc_case` 1–17, `_brief`, `_due`
as a month index), a ruling waiting for its answer (`te_jud_lc_ruled`) and, per case, `te_jud_lc_side_<key>` and
`te_jud_lc_until_<key>`, kept for good. The monthly pulse rules by the month index, not a delayed event, and puts a ruling
again after five months without an answer, so nothing is lost with the loser. `te_jud_lc_refresh_side` is the only writer of
the 34 precedent modifiers: it adds or removes each to match the variables.

## 7. The interface

A **Landmark Cases** section under the Judiciary card of the National Politics tab, public like the rest of it, with no
controls (the decisions are the events'). What a player checks: is a case coming, how will it go, what binds us now.

- **Before the court:** the case's name (the question on hover), a bar for the twelve months, and a second bar from −50 to +50
  with a line at 0 and "Leaning: Upheld (+12)"; hover for § 4's terms. The government's brief and the terms show only to the
  country itself, so no other government reads that one leaned on its judges.
- **Precedents in force:** a row each: the case, the ruling, years left; effects on hover.
- **Past rulings:** folded behind a button: lapsed precedents, and rulings reversed, defied or packed away.
- Empty: one line, "No case is before the court", or which courts could hear one.

The Help page takes its topic when the switch goes on (the text is with the player guide's patch), since it reads no country
and so can't be gated.

## 8. Tests and in-game checks

`test_judiciary_docket.py`: the switch's three gates; every case has its trigger, both modifiers, text and a branch in each
ladder; one refresh site; the lean's terms match the tooltip's; the table above matches the script. Play-test list: only that
a revolution's winner keeps a case and its precedents, and that switching off removes the modifiers.

## 9. Choices worth a look

1. The court decides, and the player only leans on it. 2. A 15% yearly roll with a three-year gap, so about one case a
decade. 3. Precedents stand 20 years, and only the end of its subject overturns one early. 4. The lean's weights. 5. Machine personhood is left
out, since AI risk is being designed separately. 6. The section has no buttons.
