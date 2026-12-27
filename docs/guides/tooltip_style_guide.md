# Writing tooltips, concepts and other rules text

**Adopted 2026-12-04**, from the owner's play-test note of that day and a reading of vanilla's own text. It covers the text a player plans from: tooltips (`*_tt`, `*_tooltip`), concept descriptions, button descriptions, modifier descriptions, law descriptions where they state a rule, journal entry text, breakdown lines and "Label: value" lines. Event descriptions, flavor and options are narrative and keep to `loc_style_guide.md`.

**Extended 2026-12-08** (rules 2, 4 and 6, the new rule 11, three lint rules and the checklist). `concept_te_pa_pv_entr_desc` was written three days after this guide, passed every check and still read as a formula with no meaning, with a fragment for an opening and its figures clipped to fit. Rule 11 and the three failing rules close that gap.

This guide is the sentence-level layer of `loc_style_guide.md`, which still holds for everything else: the voice, who speaks ("we", § "Who is speaking"), what each kind of key is for and how long it runs (§ "Each kind of text"), and § "Tooltips, concepts and journal entry text". Where the two differ on rules text, this guide wins. Where a text sits in a panel (a cell, a header, a greyed button's reason), `gui_style_guide.md` decides what goes in the hover at all.

The owner's note, verbatim:

> We generally want tooltips to use straightforward sentences and to avoid many conjunctions or the like. I know it is tempting (look at my paragraph above!), but it goes against the purpose of the tooltips. So, avoid 'cuts 50% more' or 'half again' - say 'reduce by [or to, depending on the context] half' and the like. Be concise, but include transition words ('therefore' or the like) and spell things out (e.g. 'Moderate or Militant, it rallies for its movements' -> 'When at Moderate or Militant, the organization rallies for its movement'). Use simple sentence structure ('Our people on the Moon, at our colonies there not occupied:' -> 'Our Lunar Population (excluding occupied colonies - ideally we could even define a planetary population concept so we can leave this parenthetical out an put it in the new concept):')

Vanilla examples below are shown as the player reads them: a concept link as its word, a figure as a number. Mod examples give the key, so the later rewrite can find them.

## What vanilla's rules text looks like

Measured on vanilla's committed snapshot (`vanilla_parsed/`, 1.15.3) and the mod's `localization/english/te_*` on 2026-12-04, with the kinds of `scripts/analysis/loc_corpus.py` (3,185 vanilla tooltips, 627 concepts; 3,044 mod tooltips, 299 concepts).

| Measure | Vanilla | The mod |
|---|---|---|
| Words in a tooltip, median and 90th percentile | 6, 13 | 15, 47 |
| Words in a concept sentence, median and 90th percentile | 11, 21 | 16, 34 |
| Concept sentences over 25 words | 3% | 21% |
| Concepts over 60 words in one block (no line break) | 12 of 627 (2%) | 133 of 333 (40%) |
| Concepts whose first sentence is a fragment and a colon ("What an actor's privileges have built: ...") | 0 of 627 | 36 of 333 (11%) |
| A fraction written as a word ("a quarter of", "a third more") in rules text | 1 of 100,972 | 194 of 36,966 |
| Tooltips with a semicolon | 0 of 3,185 | 213 (7%) |
| Concepts with a semicolon | 2 of 627 | 91 (30%) |
| Tooltip sentences over 35 words | 0 | 99 |
| Tooltip sentences with five or more conjunctions | 0 | 37 |
| Tooltip sentences with five or more of it/its/they/their/them | 0 | 47 |
| "and" per 100 concept sentences | 28 | 44 |
| "half again", "as much lower", "5% more of it" and the like, in rules text | 0 | 9 keys |
| A sentence opening on a bare word or list before "it" ("Armed, it attacks"), in text that explains | 0 | 21 keys |
| "Label: value" labels of five words or more | 14 of 794 (2%) | 192 of 1,434 (13%) |

Vanilla's rules text is short, plain and repetitive on purpose. It names the subject again rather than lean on "it", it puts one fact in a sentence, it states a figure as a figure, and it links a concept instead of explaining a term inline. The mod's sentences run longer (a median of 16 words in a concept against 11), joined with semicolons, colons and "and", and clipped to fit more in. The rules below close that gap. `python3 scripts/analysis/check_loc_style.py --report` recounts the mod's side of the last four rows, and `--rule wall-of-text`, `--rule colon-opener` and `--rule spelled-fraction` the three rows added on 2026-12-08 (measured the same way); `loc_corpus.vanilla_texts()` gives vanilla's text by the same kinds.

## 1. One idea a sentence

A sentence states one fact or one rule. Where a draft joins two with "and", ";", ", which" or a colon, make two sentences. A tooltip is one to three such sentences.

> **Vanilla** (`alert_above_company_limit_desc`): You have more Companies than your limit permits. This causes all your Companies to suffer heavy penalties to the Throughput they provide.

> **Before** (`concept_te_pa_org_goal_demand_desc`): An organization with this aim wants the law its movement most desires, if it is a law an organization may ask the state to pledge, which no law on citizenship, minority rights, language or religion is.
> **After:** An organization with this aim wants the law its movement most desires, as long as the state can be asked to pledge it. No law on citizenship, minority rights, language or religion can be pledged.

**Say what the thing is, not what it isn't** (owner, 2026-12-27). A text that rules out a misreading ("not how many believe") makes sense only to someone who had it, or who was there when it was reported. When a text has been misread, change the words that misled; don't add a denial. An exception the player needs in order to plan is not a denial, and stays ("excluding occupied colonies").

> **Before** (`te_cr_readiness_bar_desc`): How prepared the government is, not how many believe
> **After:** How prepared the government is to adopt the new faith

Vanilla uses no semicolon in a tooltip and two in 627 concepts. Use a full stop. A dash is rarer still (`loc_style_guide.md` § "Punctuation and formatting").

## 2. Subject first, and spelled out

Each sentence opens on its subject, named: "the organization", "the firm", "the fleet", "our colony". Use "it" only for the subject of the same sentence or the one before, and only once or twice in a sentence. Vanilla repeats the noun rather than stack pronouns.

> **Vanilla** (`concept_radicalized_interest_group_desc`): When an Interest Group's Approval is below Angry, it is said to be Radicalized. A Radicalized Interest Group is likely to become Insurrectionary, or stage a Coup against the sitting Government.

> **Before** (`concept_te_pa_org_goal_recog_desc`): It wants it while it is unrecognized and not banned and its Interest Group is out of government, and nothing makes it want it more.
> **After:** The organization wants recognition only while it is unrecognized and not banned, and while its Interest Group is out of government. Nothing makes this want stronger.

The first sentence of a tooltip or concept never opens on "It": the reader has not met the thing yet. A tooltip's header names it; the body's first sentence names it again or opens on what it does.

**One noun for one thing, and the narrowest noun that is true.** Name the kind the rule is true of and keep the name through the text: "the organization" and then "the organization", not "the actor" and then "the movement". Use the wide word ("the actor") only where a firm and an organization both do it, and put an effect that belongs to one kind in a line that names the kind. A second noun makes the player suppose a second thing, and a wide noun hides that an effect is one kind's. In `concept_te_pa_pv_entr_desc` Boldness is a firm's and an open body an organization's, so "The actor becomes bolder" would have been wrong for half its readers; the bullets say "A firm's Boldness" and "An organization's Open Body ceiling".

**A quantity the game already names keeps that name** (owner, 2026-12-27). A pioneer event said their "fame starts again at its height" and meant the Prestige they bring. The owner asked "what is fame, what was its height, and why do I care?" Write Prestige, with the figure now and the figure after. A colorful synonym for a mechanic reads as a second mechanic.

## 3. A condition is a clause, with a verb

A condition is a clause: "When …", "While …", "If …", "Once …", "unless …". Put it first when it limits the whole sentence, and follow it with the subject, named. Never a bare adjective or participle in front of "it" ("Moderate or Militant, it …", "Armed, it …", "Broken, its Favor falls …"). The lint fails that shape (`fronted-fragment`).

- **When**: at the moment something happens, or each time it does.
- **While**: for as long as a state lasts.
- **If**: a case that may never arise.
- **Once**: from that point on.

> **Vanilla** (`poland_events.5.tt`): If we are a subject, the effects of our aid will be halved.
> **Vanilla** (`concept_loans_desc`): Whenever the Treasury is running a negative balance, it will automatically increase its Loans unless it has sufficient Gold Reserves to cover it.

> **Before** (`concept_te_pa_org_goal_growth_desc`; the owner's example): Moderate or Militant, it rallies for its movement.
> **After:** When at Moderate or Militant, the organization rallies for its movement.

> **Before** (`te_pa_org_pl_page_tt`, figures shown as N): Kept, the organization's Favor rises by N. Broken, its Favor falls by N and its Grievance rises by N.
> **After:** If the government keeps the pledge, the organization's Favor rises by N. If the government breaks it, the organization's Favor falls by N and its Grievance rises by N.

A list of conditions is a list, one to a line, under a lead-in that ends in a colon ("The organization wants recognition while all of these hold:"), not a sentence of "and … and … unless".

**What unlocks a thing is that list, with where we stand** (owner, 2026-12-26). Each condition is a line marked met or not, with our figure: "Fewer than 15 million people (now 36M)". A contest names who leads and by how much: "The most financial districts: held by France with 123, and we have 45". What the thing gives can be read before it is unlocked. Where that would make the list too long, make the thing a concept that holds its bonuses, so its name in the list is the hover (the specialty forms, `concept_ch_spv_<form>`).

## 4. Give the figure plainly

State the number the player will see, or the plain operation on it. Vanilla says "halved", "doubled", "half of", "#v 1%#! of all", "falls by 30%".

> **Vanilla** (`will_halve_petition_warning_tt`): The effects of completing this Journal Entry will be halved.
> **Vanilla** (`spa_economic_regeneration_events.4.tt`): As we have already postponed the reforms once, the penalties for doing so again are doubled.

| Write | Not |
|---|---|
| reduced by half, halved | cuts 50% more |
| 50% more, 1.5 times | half again, half as much again |
| 20 lower | as much lower |
| 25% more, 10% of GDP | a quarter more, a tenth of GDP |
| 50% faster | half again as fast |
| 1 Cultural Pull, and Cultural Pull 5% higher | flat Cultural Pull, 5% more of it |

**The game does the arithmetic, not the player** (owner, 2026-12-27). Never print a rule for working out a cost ("100, divided by our Reach into them"): print the result, and beside it any input the player can't look up elsewhere. In a diplomatic action's `custom_tooltip`, `[SCOPE.ScriptValue('x')|0]` reads a script value from the acting country, and the value may read `scope:target_country`, as vanilla's `upset_every_princely_state_variable_liberty_desire_tt` does. Print the same script value the effect charges, so the two can't differ (`ch_act_charm_pay_tt`). In a treaty article, the amount and both countries are readable only beside the quantity field, so the figure goes there and not in `_effects_desc` (`docs/systems/mod_systems/treaties.md` § Negotiated Amounts).

> **Before** (`ch_act_institute_pay_tt`): We spend Soft Power to open the institute: 100, divided by our Reach into them.
> **After:** We spend 167 Soft Power to open the institute. The base cost is 100.
> Our Reach into them is ×0.60. The higher it is, the less our acts there cost.

**"By" or "to".** "By" gives the change, "to" gives the result. For a half they agree; for anything else they do not: "reduced by 20%" leaves 80%, "reduced to 20%" leaves 20%. Write the one the player needs to plan, and when both matter give both: "reduced by 30%, to 70% of its base".

**A fraction is a figure.** Write 25%, 33% and 10% of GDP, not "a quarter", "a third" and "a tenth of GDP". Half and double (halved, twice) are the only fractions that stay words, since a reader takes them in at once (owner, 2026-12-08). Vanilla's rules text has one spelled fraction in 100,972 texts, and the mod's has 194. "The firm's quarters" are a unit of time, not a fraction, and stay.

**A figure named by another figure is still a riddle.** "For as much innovation as one more funding level" makes the player look up a second number. Give the cost, or the rule that sets it, and an example.

> **Before** (`sr_fl_seize_tt`): The fleet goes back to seizing its target: at integrity 0, with more marines than half again its garrison and militia, the site is ours to occupy. Taking it kills marines as many as half its garrison and militia.
> **After:** The fleet goes back to seizing its target. Once the site's integrity is 0, we occupy it if our marines number more than 1.5 times its garrison and militia. The assault kills a number of our marines equal to half its garrison and militia.

> **Before** (`te_lolr_calls_tt`): Every call costs its guarantor half as much again as the last.
> **After:** Honoring the first call costs the guarantor 5% of the ward's GDP. Each later call costs more: 7.5%, then 10%, 12.5% and at most 15%.

The relation hid the rule as well as the figure: the script adds half the first call's cost for each call before (`te_mon_lolr_honour_cost`), so the second call costs 50% more than the first but the third only a third more than the second. Read the script before turning a relation into a figure.

> **Before** (`CH_INCREASE_PROGRAM_FUNDING_DESC`): Each step adds flat Cultural Pull, 5% more of it, and a matching recurring expense scaled to our GDP.
> **After:** Each step adds 1 Cultural Pull and raises our Cultural Pull by a further 5%. It also adds a recurring expense, scaled to our GDP.

The lint fails "half again", "a fifth again", "as much lower", "as many more", "cuts 50% more" and "5% more of it" in rules text (`relative-figure`), and a fraction written as a word (`spelled-fraction`), as it has failed "but" meaning "except" since 2026-12-03 (`but-except`).

## 5. A label is a noun phrase

A "Label: value" line names the quantity, in one to three words. Vanilla's labels are "Total", "Current", "Value", "Population", "Progress", "Cost", or a concept link ("Political Strength:"); 543 of its 794 labels are one word. A label holds no comma and no clause. A short qualification goes in parentheses; one that recurs goes in a concept (rule 6). Write it in Title Case when it is a name ("Our Lunar Population"), in sentence case when it is a description ("Total").

> **Vanilla** (`CULTURE_STATE_TOOLTIP`, two lines): The Bavarian people in Upper Bavaria. Population: 2.4M

> **Before** (`je_space_race_widget_world_people_moon`; the owner's example): Our people on the Moon, at our colonies there not occupied: 1,240
> **After:** Our Lunar Population (excluding occupied colonies): 1,240
> **Better:** Our Lunar Population: 1,240, with "Lunar Population" a concept (rule 6).

A breakdown follows vanilla's shapes: a lead-in that says what follows ("The following States are in Turmoil:", "Political Strength is due to:"), then one line per item, "+5 from Industrialists" or "Industrialists: +5". `gui_style_guide.md` has the layout rules.

## 6. A qualification that recurs is a concept

When the same qualification rides along in several texts ("at our colonies there not occupied", "the firm's home market, cut by the share imported", "under any banking law but Unregulated Banking"), define it once in a concept and link it. The texts then use the concept's name, and the qualification is one hover away. Vanilla does this for nearly every term: "Isolated", "Incorporated", "Radicalized", "Disenfranchised" are each a concept that a tooltip names in one word.

> **Vanilla** (`concept_isolated_state_desc`): A State Region is considered Isolated from its Market if it is not connected by land to its Market Capital, and is not connected by land to a Port that can make a Port Connection to its Market Capital.
> **Vanilla** (`alert_isolated_state_alert_desc`): An Isolated State is unable to buy and sell goods from the larger market.

> **Before** (`je_space_race_widget_world_people_mars`, `_moon`, and the colony requirement lines): "at our colonies there not occupied", spelled out in each.
> **After:** a "Lunar Population" and a "Martian Population" concept (our people at our colonies on that world, excluding colonies an enemy occupies), linked from each label.

The test: if the qualification appears in three texts, or one text needs a parenthesis to carry it, it is a concept. Two more shapes need one. **A sub-mechanic carried in a ", which" clause**, a term with a rate, a duration or rules of its own: "each one's weight times its tenure, which rises 25% over 15 years" is a concept (Tenure) that four texts had spelled out. **A named state at a threshold**: "At 3 the actor is overmighty" names a state with rules of its own (what a firm and an organization do there), and those belong in a concept (Entitled) that every text naming the state links. A new concept follows `loc_style_guide.md` § "Each kind of text" (40 to 120 words, the rule complete enough to plan around). Link it the first time a text mentions it, and not again in that text.

## 7. Join sentences with a transition word, not a conjunction

Short sentences need their logic stated. Vanilla says it with a transition word between two sentences, or "and therefore" inside one, and seldom chains clauses with "so", ";" or "which". Of vanilla's 627 concepts, 10 use "as a result", 10 "additionally" and 5 "therefore"; the mod's 299 concepts use none of the three. The owner asks for them ("include transition words ('therefore' or the like)").

> **Vanilla** (`concept_unemployed_desc`): An Unemployed Pop does not work in any of its State's Buildings and therefore does not collect a Wage.
> **Vanilla** (`concept_disenfranchised_desc`): A Disenfranchised Pop is prohibited from participating in the Country's politics. As a result they cannot support any Interest Groups.
> **Vanilla** (`concept_subsidized_wage_desc`): … the remainder is covered by government Subsidies through the Treasury. In return the Building will never fire its Workforce.

> **Before** (`te_pa_cut_desc`): The cartels of the firms that work this building type hold back its supply across the country, so its goods cost more.
> **After:** The cartels of the firms in this building type hold back its supply across the country. Therefore, its goods cost more.

Use: *therefore, as a result, so* (inside a sentence, for a direct consequence), *also, additionally, instead, otherwise, in return, however, for example, then*. Leave out *moreover, furthermore, thus, hence* and *notably*: vanilla uses them 11 times in some 17,800 rules texts, and they read as an essay. One transition in a sentence; never two in a row ("However, as a result, …").

## 8. Plain order, nothing clipped

- **Normal word order.** Subject, verb, object, then where and when. Not "at our colonies there not occupied" (a postposed negative), not "kills marines as many as half" (an inverted comparison), not "a quarter reads half" (a clipped formula).
- **Every word that a reader would supply, written.** "When at Moderate", not "Moderate,"; "each month", not "monthly" after a figure in a list; "the organization's Favor", not "its" when the last noun was the government.
- **A formula is a sentence with an example** (`loc_style_guide.md`): "divided by its owner's transmission efficiency: 33% more at 75%".
- **A number with its unit, where the reader meets it:** "rises by 2 a month", "for 10 years".

## 9. Buttons, modifiers and headers

- **A button's description** opens on the verb of what pressing it does, then what follows: vanilla's "Dismiss this suggestion. A new suggestion will appear every 3 months." and "Show only Private Construction".
- **A modifier type's description** says what the value scales, in vanilla's own formula where it fits: "A bonus or penalty for the production of Oil", "An increase or decrease to the …". When it applies goes after, in one sentence (`loc_style_guide.md` § "Modifier names").
- **A tooltip header** is the thing's name (`#b Name#!` or vanilla's `#header`), then a line break, then the first sentence. The header is not repeated in the body.

## 10. What vanilla never does in rules text

- "half again", "as much lower", "cuts N% more", a figure stated through another figure.
- A sentence that opens on a bare adjective, participle or list ("Militant, it …"). Its two hits in vanilla's rules text are spoken lines in event options ("Free or not, they must return").
- A semicolon in a tooltip.
- A tooltip sentence over 35 words, or with five conjunctions, or with five pronouns.
- A label with a comma or a clause in it.
- *Moreover, furthermore* or *hence* in a tooltip or concept (one *thus* in 627 concepts).
- A term explained inline in every text that uses it, where a concept could hold it.

## 11. A concept says what the thing stands for, then how it works

A concept has two jobs: tell the player what the thing is in the world the game models, and give the rule precisely enough to plan around. Do both, in this order.

1. **Open on what it is**, in a sentence with a verb: "Entrenchment measures how firmly embedded an actor's privileges have become." Vanilla opens the same way ("When an Interest Group's Approval is below Angry, it is said to be Radicalized"). Never a fragment and a colon ("What an actor's privileges have built: each one's weight times its tenure ..."); the lint fails it (`colon-opener`).
2. **Keep the meaning, then give the formula.** The meaning is why the game has the number at all, the reason a company is a firm and not a zone or a color: the mechanics would be the same under any of those names, and the name still carries the player's sense of the thing into every tooltip that uses it. The formula says only how the number is made. A first sentence that is the formula alone drops the meaning (owner, 2026-12-08: "descriptions of what this concept is meant to represent in the real world should *not* be dropped"). The meaning is a clause, not a paragraph, and the verdict-word lint still applies: "firmly embedded", not "deeply rooted".
3. **List the effects.** Three or more parallel effects go in a list under a lead-in that ends in a colon ("Entrenchment has these effects:"), one sentence and one figure (rule 4) a bullet. An effect that belongs to one kind of thing says so in its bullet ("A firm's Boldness ...", "An organization's Open Body ceiling ..."; rule 2).
4. **Close on the threshold.** A named state at a line gets a sentence of its own that links its concept ("At 4 or more, the actor is Entitled"), and that concept holds the state's rules (rule 6).

In loc a paragraph break is `\n\n` and a bullet is `\n• ` (the mod's form, 223 uses in the concepts file; vanilla's are `$EFFECT_LIST_BULLET$` and `#indent_newline:3 •`). Vanilla has a paragraph break in 30% of its concepts and a list in 5%; its median concept runs 31 words and its 90th percentile 67, against the mod's 64 and 146. A concept of one or two sentences needs none of this. One over 60 words with no break is a wall, and the lint fails it (`wall-of-text`). Whatever can stand alone moves to a concept of its own, so that the list can stay on effects: Entrenchment hands Tenure and Entitled a concept each.

> **Before** (`concept_te_pa_pv_entr_desc`, 2026-12-07; figures as the player read them): What an actor's Privileges have built: each one's weight times its tenure, which rises 25% over 15 years. A firm grows bolder with it, by up to 65, faster as it climbs. The Favor an actor settles at rises from 20 by up to 24. Its requests cost 10% more a point, and revoking one privilege costs more for each point of the others. At 3 the actor is overmighty.
>
> **After:** Entrenchment measures how firmly embedded an actor's Privileges have become. Each privilege adds its weight times its Tenure.
>
> Entrenchment has these effects:
> - The Favor the actor settles at rises from 20 by up to 24.
> - Each point makes the actor's requests cost 10% more.
> - Revoking a privilege costs 25% more for each point from the actor's other privileges.
> - A firm's Boldness rises by up to 65, faster at higher levels.
> - An organization's Open Body ceiling rises by 3 for each point, and its Connections by 2 a year.
>
> At 4 or more, the actor is Entitled.

## What the lint checks

`python3 scripts/analysis/check_loc_style.py` (`--check` in preflight and CI) holds rules text to the parts of this guide a pattern can see. Rules text is every key except an event's title, description and flavor; `fronted-fragment` and the report rules also skip event options, names and technology descriptions.

| Rule | Fails? | Catches |
|---|---|---|
| `relative-figure` | yes | "half again", "a fifth again", "as much lower", "as many more", "cuts 50% more", "5% more of it" |
| `but-except` | yes | "every ceiling but a cartel's" |
| `fronted-fragment` | yes | "Moderate or Militant, it", "Armed, it", "#b Vetoed#!, it", "Broken, its" |
| `wall-of-text` | yes | a concept of more than 60 words with no line break |
| `colon-opener` | yes | a concept whose first sentence is a fragment and a colon: "What an actor's privileges have built: ..." |
| `spelled-fraction` | yes | "a quarter of", "a third more", "two thirds of", "a tenth of GDP" |
| `long-sentence` | no | a sentence over 35 words |
| `semicolon` | no | a semicolon |
| `conjunction-pileup` | no | five or more conjunctions in a sentence |
| `pronoun-pileup` | no | five or more of it/its/they/their/them in a sentence |

A failing rule is a ratchet: the mod's older text is in `scripts/analysis/loc_style_baseline.txt`, so only new or changed text fails, and a fixed line must leave the baseline (`--update`). A use that is meant takes `# REVIEWED YYYY-MM-DD (loc_style: <rule>): why` trailing on the loc line. The report-only rules never fail: `--check` lists their hits on the keys a branch changed under "worth a look" (preflight shows the same as a note), and `--report` lists every hit in the mod, the queue for a rewrite pass. Each threshold is a named constant at the top of the rules in `check_loc_style.py`, with vanilla's rate beside it.

The vendored Vale rule that flags formal transitions (`signs-of-ai-writing.Transitions`, report-only) reads only event text and world descriptions since 2026-12-04, so a "therefore" in a tooltip is no longer flagged.

The three added on 2026-12-08 read concepts (`wall-of-text`, `colon-opener`) and all rules text (`spelled-fraction`). `colon-opener` passes a colon that ends its line, a clause with a verb before the colon ("Hold is a firm's share of what its home market consumes: ...") and a lead-in to a list ("depends on two main factors:"), unless the sentence opens on What, How or Who. `spelled-fraction` leaves "each quarter" and "two quarters" (a firm's quarters) alone. Each has vanilla's rate beside its threshold in `check_loc_style.py`, and `test_check_loc_style.py` fails if a rule fires on more of vanilla than that rate allows, so a threshold cannot drift from vanilla.

What no pattern can judge, and the writer must: whether a sentence holds one idea, whether "it" has a clear antecedent, whether a qualification deserves a concept, whether the figure is the one the player needs, whether a concept keeps what the thing stands for, and whether a bare "more" or "faster" needs a figure. A rule for the last fired on 18% of vanilla's concepts ("the higher the X, the more Y") against 22% of the mod's, so it stays a reader's check.

## Before you commit a tooltip

1. Read it without the panel. Does the first sentence name the thing and say what it is or does?
2. Count the ideas in each sentence. More than one: split it.
3. Find each "it" and "its". Is the thing it stands for the subject of the same sentence or the one before? If not, name it.
4. Find each condition. Does it have a verb ("When at Militant")?
5. Find each figure. Is it a number or a plain operation ("halved", "50% more", "20 lower")? Is it "by" or "to"?
6. Find each label. Is it a noun phrase of one to three words?
7. Find each qualification that also appears in another text. Should it be a concept?
8. Run `python3 scripts/analysis/check_loc_style.py --check` and read the "worth a look" lines.
9. For a concept: does the first sentence say what the thing is, with a verb, and keep what it stands for? Is it a fragment and a colon? (Rule 11.)
10. Is each noun the narrowest one the sentence is true of? "The actor" only where a firm and an organization both do it. (Rule 2.)
11. Are three or more effects a list, and is every fraction a numeral, "25%" not "a quarter"? (Rules 4 and 11.)
12. Would a player who never saw the last version, or the bug report, wonder why a sentence is there? Cut it. (Rule 1.)
