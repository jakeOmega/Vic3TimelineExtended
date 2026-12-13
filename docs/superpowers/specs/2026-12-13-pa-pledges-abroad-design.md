# Private Actors: protection as a treaty goal, and every pledge in the journal

Owner's request, 2026-12-13, from play. A full design: why, what the owner decided, the approaches, the design, and the
calls the designer (Claude) made, each marked as such. The system's reference is
`docs/systems/mod_systems/private_actors.md` § Abroad, § Pulled Abroad, § Legal Bases and Subsidies and § Politics at
Home ("The pledge's journal entry").

## 1. Why

The owner, playing the Ottoman Caliphate, got `te_pa.143` ("A Pledge Falls Due"): Senegal had taken the Paper
Corporation of Eastern Thrace's concession in Yoruba States, which the Ottomans had pledged to protect. The owner asked
"I have investment rights, why am I getting this?", and then: "it is not clear what protection means in terms of game
mechanics or what players are intended to do to protect the concession."

What the investigation found:

- **Nothing to do between Back and the loss.** A concession is lost three ways (§ Pulled Abroad, "The redress"): its
  host expels it (a six-month countdown the home is told of but can't answer), a newly independent country nationalizes
  it (at once), or a rival firm drives it out (the quarterly contest). The home has no lever on any of them.
- **The guarantee doesn't deter.** The only ongoing effect of a pledge is Trouble −30. An AI host's lean to expel
  (`te_pa_ex_lean_value`) has no term for a guarantor.
- **Keeping the word is symbolic.** The redress counts as kept once a play against the taker exists (`te_pa_rd_acted`),
  so pressing and backing down keeps it; no outcome restores the concession.
- **The redress's play can be meaningless.** `te_pa_rd_press` picks `dp_give_foreign_investment_rights` unless the
  taker is unrecognized or its trade is closed. The Ottomans already held investment rights in Senegal, so the play
  demanded rights already in force (vanilla's `validate_foreign_investment_rights` almost certainly refuses that goal;
  unverified in game).
- **The words don't match the cause.** A rival's drive-out names the rival's home as the country that "has taken it",
  and the flavor reads as a governor closing the offices.
- **What Back does is not spelled out** in the petition event's description (the owner: "this is not made clear
  either"); only the option's tooltip lists the figures.

## 2. What the owner decided

The owner's words, or a choice the owner made between options put to them:

1. **What protection is.** "I'd imagine either diplomatic pressure, threats, or war. If you do it well, the firm should
   be happy and perhaps get corporate concessions in the relevant country. That treaty article could also block
   expulsion or a local firm driving it out."
2. **Rivals under the treaty** wear the concession down less: "Perhaps also wear it down less per attempt?"
3. **Nationalization is out of scope.** The owner means vanilla's nationalization button, which the engine already
   handles through investment rights, and which "may not be possible per company". The mod's own nationalization at
   independence (`decolonization_events.15`) is not what the owner meant.
4. **The pledge's shape** (a "slightly reframed B"): "The goal is the treaty, but if you fail, you can avoid the
   negative consequences (though also not getting the positive consequences, so it is a worse option) via the avenge
   option."
5. **The deadline with no treaty counts as a failure**, even with the concession still standing: "Let's count it as a
   failure."
6. **Spell out Back's terms** to the player (+1,500 Involvement, Trouble −30, relations −20): "This probably needs
   spelling out too, to the player."
7. **A journal entry for the pledge**, "like the law promise, to keep track of it", and **the investment-rights pledge
   gets one too**.
8. **Approach A** (§ 4): one family of pledge entries for every promise to a firm.
9. **The article keeps its technology, Corporate Charters** (era 2), and Back in a country is greyed until the home has
   it: "This is typically the first tech that unlocks a company slot for countries - seems fine to me." The frontier
   answer is not gated.

The owner read and did not change these proposals (they are the designer's, approved by "Looks good!" or left
standing):

- Winning the avenge play counts as success, since that play demands the treaty; starting it and backing down only
  keeps the word.
- Against a rival's home (a drive-out) the avenge play is a humiliation, since that country can't grant a concession in
  another's land.
- Back keeps its terms while the pledge runs; Back on the frontier is unchanged.
- The pledge runs five years, not ten.
- The journal entry's three endings: **Kept** (the treaty signed: the firm's reward), **Honored** (moved against the
  taker, no treaty: nothing gained, nothing lost), **Broken** (today's broken-word penalty).
- A **Demand the Treaty** button in the entry (the threats route); diplomacy stays in vanilla's treaty screen, which the
  entry names.
- One **extension**, as the law pledges have: three years, at the cost of half the reward.
- `te_pa.143` stays as the alert when the concession is lost or the time runs out, and points at the entry.
- The petition event's description spells out what Back gives and costs; the entry repeats the part that runs on.

## 3. Goals, non-goals, anti-goals

**Goals.** A player who backs a firm knows what they took on, has a finish line (the treaty) and the means to reach it
(a treaty proposal, a play, a war), and sees the pledge in the journal with its clock. The treaty, once signed, actually
protects the concession. The bug the owner hit is gone. The law, investment-rights and protection pledges look and
behave alike in the journal.

**Non-goals.** Vanilla building nationalization; the mod's nationalization at independence; Back on the frontier; the
ladder after Forbid; campaign money abroad; the protector's countdown. No new acceptance term in the host's evaluation
of the article (vanilla's power and attitude terms, and the article's own, stand; see § 11).

**Anti-goals.** A pledge that can be kept without risk or effort (today's press-and-back-down). A journal entry that
says something the script doesn't do. AI homes that promise what they can't deliver (the rights track's rule, "an AI
that cannot deliver does not promise").

## 4. Approaches

- **A. One family of pledge entries for every promise to a firm (chosen by the owner).** `je_te_pa_pledge_<N>` gains two
  kinds, investment rights and protection, and grows from three copies to six. One look, one extension button, one
  set of endings. Cost: the law-pledge entries, already merged, are reworked and their tests must keep passing; each
  entry's text grows a branch per kind and phase.
- **B. A second family for pledges abroad**, the law-pledge entries left alone. Safer for what works, but two kinds of
  pledge entry that look slightly different, and every later fix copied twice.
- **C. One summary entry per kind** with a custom panel listing each pledge. No copy limit, but not "like the law
  promise", new GUI work, and vanilla's one-entry-per-promise feel lost.

A was chosen because the owner asked for the law promise's mechanism and all three are the same promise: the
government told a firm it would get X by a deadline.

## 5. The protection pledge

**Back's gate.** In a country, Back is unavailable until the home has researched Corporate Charters
(`corporate_charters`, the article's `unlocked_by_technologies`), with the reason in its tooltip (owner's decision 9). An
AI home without it answers Stand aside. On the frontier Back is not gated.

**Back** (in a country; the frontier is unchanged) gives what it gives today: the home's Involvement in the region
+1,500 at once (less at Pervasive, none at Hegemonic, `te_pa_pr_back_involve`), relations with the host −20, the
firm's Connections +15, and the guarantee, the concession's Trouble −30 while the pledge holds. It now also sets the
pledge's **goal**: a Corporate Concessions article in force, the grantor granting, the home receiving, naming the firm.
**The grantor** is the host or, for a host with no diplomacy of its own (a puppet, a colony, crown lands), its top
overlord, as the rights track reads it (`te_pa_rp_grantor_save`, `te_pa_cn_rights_via_overlord`; designer's call,
following that precedent). So basis 4 (`te_pa_cn_b_cc`), the protections of § 6, the AI's treaty test and the play's
target all read the grantor's article, not only the host's. **In the home's own subject** (its top overlord is the
home) no treaty can be made and no play opened; there the home's authority is the protection: the concession has § 6's
protections without an article, and its firm never petitions for protection (designer's call).

**The treaty clock**: five years (`te_pa_pr_pledge_years`, today 10; the frontier's ten-year truce keeps its own 120
months: split the value). The home may reach the goal by:
- **pressure**: proposing the article in vanilla's treaty screen;
- **threats**: the entry's **Demand the Treaty** button, which presses a play against the grantor whose primary goal
  enforces the article for the firm (§ 7). The article's war goal costs half its infamy while its holder has a running
  protection pledge against that target (the article's own `wargoal.infamy` value reads the pledge), so the discount
  covers this demand and nothing else in the play (designer's call: the country-wide `te_pa_pr_redress_infamy`, renewable
  by pressing again and again, would halve the infamy of any conquest added to the play);
- **war**: the same goal added to any war or play.

A play pressed in the treaty clock that ends without the treaty does not end the pledge: the clock runs on, and the home
may try again.

**The avenge clock** (24 months, `te_pa_pr_redress_months`) opens when either:
- the concession is lost (expelled, driven out by a rival, nationalized): the taker is the country that took it, as
  `te_pa_pr_lost`'s `CAUSE` saves it today; or
- the treaty clock runs out with no treaty: the taker is the host.

`te_pa.143` fires (player) as it opens. In the avenge clock:
- **Kept**: the treaty comes into force (it still counts: after a loss, the firm then holds a legal basis to reopen).
- **Honored**: the home is at war with the taker or leads a play it is party to (today's `te_pa_rd_acted`). The entry then
  waits for that war or play to end: Kept if the treaty is in force by then, Honored if not.
- **Broken**: the clock runs out with neither: today's `te_pa_rd_break` (prestige −10% for five years, every firm's
  Boldness +5, every firm's Connections to `te_pa_conn_after_broken`, the firm's Favor `te_pa_fv_by_broken`, ledger 152,
  the notice).

**Rewards.** Kept: the Favor a Back pays today at its ten years survived (`te_pa_fv_pts_back`), halved if extended, and
Connections (first guess `te_pa_rp_kept_conn`, 10), with a ledger line in both ledgers. Honored: nothing, and the Favor
record drops. A pledge whose firm is gone, whose concession's state changes hands in the treaty clock, or which the rule
switches off ends with no reward or penalty (as a rights pledge lapses, ledger 164).

**The guarantee** (Trouble −30) holds while the concession stands and the pledge runs, in either clock.

**The extension**: once a pledge, in the treaty clock only, three years (`te_pa_pl_ext_months`), the reward halved, as
`te_pa_pje_extend` does for laws.

**A protected concession doesn't petition** (designer's call): a concession that already has § 6's protections (the
article in force, or the home's own subject) is never the subject of a petition for protection
(`te_pa_can_declare_protection`), so a Kept pledge can't be asked for and paid again every two years once its
guarantee ends, and no pledge is ever "kept at once".

**One protection pledge a firm at a time** (designer's call): a firm with a running pledge doesn't petition for
protection again. This puts the pledge on the firm, as the law and rights pledges are, so the journal entry's slot
tracks a firm and a kind (`te_pa_pje_tracked`), and the avenge clock survives the concession's close (which drops the
slot's variables). Suggested prefix `te_pa_gp_*` (unused today): the state, the host, the clock's end month, the phase,
the taker, the cause, the pressed month, the extension. The slot's `te_pa_c<N>_pledge` stays as the guarantee's marker
for Trouble and the rows, or is read from the firm (builder's choice).

**What goes:** the country-wide redress (`te_pa_rd_*`, its joined losses and `te_pa_rd_count`, its ledger size), the
ten-year term, and the Favor paid for ten years survived. A Back given to a concession already lost (`te_pa.140.d_lost`)
starts the pledge in the avenge clock.

## 6. The treaty's protections

They belong to the article, pledged or not: wherever a Corporate Concessions article is in force from the host to the
firm's home naming the firm, its concessions in the host's states are protected.

- **No expulsion.** The host's Expel button (`te_pa_ab_expel_sgui`) is invalid, with a reason naming the treaty; an AI
  host never picks such a concession (`te_pa_ex_lean_load` skips it). An expulsion declared before the article came into
  force ends at the next step (ledger 132, "no longer to be expelled", and the notice).
- **Rivals can't close it.** In the rivalry contest (`te_pa_cn_rival_win`) a rival takes half the strength it would
  (first guess 0.5, the owner's "less per attempt"), and the concession's strength doesn't fall below 1, so no drive-out
  (124) closes it.
- **Nationalization: unchanged** (§ 2, decision 3).

The article's description and `docs/systems/mod_systems/treaties.md` § Corporate Concessions say so.

## 7. The play

- **Against the host** (the treaty clock's Demand button, and the avenge clock when the host took it or the deadline
  passed): `create_diplomatic_play` against the host with an `add_war_goal` of `type = enforce_treaty_article`,
  `primary_demand = yes`, `article = { article = corporate_concessions source_country = <host> target_country = <home>
  inputs = { { company = <firm> } } }` (vanilla's form in `00_sepoy_mutiny_scripted_effects.txt`; the `company` input
  per `create_treaty`'s documentation, 1.15.3 `effects.log`). The play type is vanilla's `dp_default_treaty_article`.
  Its `possible` is `always = no`, but vanilla starts it from script (`tibetan_expedition.txt`, event 10, option b), so
  script is not held to it. Unverified: that an `add_war_goal` inside `create_diplomatic_play` replaces or joins the
  type's default goal (a money transfer), and that the article takes the `company` input there (§ 12's
  `cc_demand_play`).
- **Against a rival's home** (a drive-out): `dp_humiliation`, with today's `te_pa_pr_redress_infamy` (infamy
  generation halved for two years), granted once a pledge.
- **Gates**: today's `te_pa_rd_can_press` (not at war, neither side committed to another play, nothing pressed last
  month still unseen), the option or button greyed with its reasons.
- **Seen next month**: as today (`te_pa_rd_pressed`, then `te_pa_rd_acted`); a press that opened nothing loses its
  halved infamy (`te_pa_rd_press_failed`).
- This replaces `dp_give_foreign_investment_rights`, `dp_open_market` and `dp_make_protectorate` in the redress, which
  fixes the bug the owner hit.

## 8. The investment-rights pledge in the journal

Tracking only: the rules stay (`te_pa_rights_effects.txt`, a three-year deadline to hold any legal basis in the state,
kept with Connections and the concession opened, broken as a refusal, lapsed when the state changes hands). It takes a
pledge entry like a law pledge, and gains the extension (three years once; what keeping pays is halved), which is the
one rule it adds.

## 9. The journal entries

- **Kinds**: 1 a firm's law pledge, 2 an organization's (today's), 3 investment rights, 4 protection. **Six slots**
  (`PLEDGE_JE_SLOTS`, `scripts/generators/private_actors_config.py`, 3 → 6): a government answers at most one petition a
  year, so six covers what can run. A pledge that finds no free slot still runs and takes one when it frees, as law
  pledges do today.
- **Still a view**: each pledge's own monthly step keeps, honors or breaks it and marks the slot (`te_pa_pje_end`, now
  1 kept, 2 broken, 3 honored); the entry's outcomes read the mark. A third outcome, Honored, for kind 4 (neutral color).
- **Text**, a branch per kind and phase. Protection, treaty clock:

  ```
  Pledge: A Concession in Yoruba States
  We pledged Paper Corporation of Eastern Thrace a Corporate Concessions
  treaty from Senegal for its concession in Yoruba States. 52 months are left.
  While the pledge holds, the concession's Trouble is 30 lower.
  To keep it, propose the article to Senegal in a treaty, or demand it
  in a play at half the usual infamy.            [Demand the Treaty]
  If no treaty is signed in time, we must move against Senegal
  or break our word.
  ```

  Avenge clock: "Senegal expelled the concession. Go to war with Senegal or lead a play against it within 23 months, or
  the pledge is broken. A Corporate Concessions treaty from Senegal still keeps it in full." Waiting on a play: "Our
  play against Senegal is under way. If it wins the treaty, the pledge is kept; otherwise it is honored." Investment
  rights: the firm, the state, the grantor, what would count and the months left (the firm page's copy,
  `te_pa_rp_page_write`, already has the words).
- **Buttons**: Extend (every kind, once, treaty clock only for kind 4), Demand the Treaty (kind 4). A journal entry
  listing two `scripted_button`s is assumed to show both (verify; § 12).
- **Player only**, as today: an AI home keeps its pledges in script.
- **The six copies** differ only in the slot's number; `test_private_actors_pledge_je.py` holds them identical.
  Generating them is the builder's choice (if generated, register the file in `docs/auto_generated_files.md`).

## 10. Player-facing text

- **The petition event** (`te_pa.140`, `d_country` and `d_lost`) says in its description what Back gives (Involvement
  +1,500 in the region at once; the concession's Trouble −30 while the pledge holds), what it costs (relations with the
  host −20) and what it promises (a Corporate Concessions treaty within five years, or moving against the host). Back's
  tooltip (`te_pa_pr_back_tt`) keeps the figures.
- **`te_pa.143`** opens the avenge clock: its description and flavor by cause (expelled, nationalized, driven out by a
  firm of <country>, the deadline passed), so a drive-out no longer reads as a governor's order. Options as today:
  press now (Demand the Treaty, or Humiliate against a rival's home), take the months (default), let it pass. It names
  the journal entry.
- **Ledger** lines for kept by treaty, honored and lapsed (135–139 are free).
- **Concepts and tooltips** follow `docs/guides/tooltip_style_guide.md`; the event text the `event-text` skill.
- **Translations** in the PR (German, Spanish, Russian translation memories; the owner's rule of 2026-12-13).
- **Player guide** (`docs/player_guide/03-economy.md`): "Pulled abroad" (the Back row and "A pledge lost", rewritten as
  the pledge), the petitions table (rows for investment rights and protection abroad), the law pledge's journal paragraph
  (now all pledges), and "Concessions abroad" (what Corporate Concessions protects). Rebuild the PDF.

## 11. The AI

- **Answering a petition** (home): an AI backs only where it can deliver, as for rights (`te_pa_ai_withhold_rights`):
  it can sign the article itself with an AI host now (a `te_pa_cc_treaty_ok` modeled on `te_pa_rp_treaty_ok`), or its
  pressing rule holds (`te_pa_rd_ai_presses`). Otherwise Stand aside, with a reason of its own.
- **AI home, AI host**: signs the article from script at Back (`create_treaty`, as `te_pa_rights_ai_treaty` signs
  rights), so the pledge is kept at once.
- **AI home, player host**: no script can negotiate with a player. The AI presses Demand the Treaty in the clock's last
  year when its pressing rule holds, and otherwise lets the pledge break at the deadline. The player host can avoid the
  play by offering the article first.
- **The article's AI** (`104_corporate_concessions.txt`): the receiving side's −100 where the home already invests
  (`AI_CC_INVESTS_ALREADY`) and `company_input_filter`'s `NOT = { te_pa_cc_home_invests = yes }` stop applying to a firm
  with a running protection pledge, whose article buys protection, not a license. (The −100 is the home's own interest
  in the article, never the host's acceptance.)
- **The host's acceptance**: unchanged in this pass (−60 base and the article's terms). Whether pressure is enough in
  play is a play-test question.

## 12. Constraints and checks

- **Scripted-effect budget**: 6,166 of 6,356 (190 spare, 2026-12-13). Parameterize by slot and kind; the redress's
  removal (about 15 effects) should cover the new ones. Run `scripts/analysis/scripted_effect_budget.py`.
- **The rule off** (`te_pa_on`): a pledge's clocks pause and move on by the months off (the rights pledge's
  `te_pa_rights_teardown` / `te_pa_rights_resume`); the entries end through their invalid outcome and are taken again
  when the rule returns.
- **A revolution's winner** keeps the firm's variables (companies carry the pledge); entries rebuild from them.
- **Legibility** (§ 12.2): every effect on another country sits in a logged effect or a tooltip
  (`test_private_actors_protect.py`'s `LegibilityTest`).
- **Audits** that bite here: `trigger_event_cycle_audit` (te_pa.143 fired from the step it reads), `tooltip_walk_variable_audit`
  (the Demand button's body), `variable_guard_audit`, `silent_variable_audit`, `delayed_event_trigger_audit`.
- **Old saves**: no conversion of a redress running in an older save; it is dropped (designer's call, § 14).

**Unverified engine facts, with self-checks** (`TE_SELF_CHECK OK|BROKEN <name>`, a row each in
`docs/testing/private-actors-playtest.md`'s Self-checks table):
- `cc_demand_play`: `add_war_goal` inside `create_diplomatic_play` takes an article with a `company` input. Armed at the
  first Demand play; OK when the home leads a play against the grantor a month on, and the line says whether the type's
  default money-transfer goal stayed beside it. Fallback: a play with a humiliation goal, which still counts as moving
  against the grantor (Honored) but can't win the treaty, so the treaty is then reached only by negotiation or war.
- `cc_names_firm` (exists, unread): `input_company` compares with a company scope, which every Kept reads.
- A journal entry with two `scripted_button`s shows both (vanilla precedent to find, or a play-test row).
- Whether the **grantor** also needs Corporate Charters to grant the article, in a treaty or by an enforced war goal
  (vanilla's `treaty_articles.md` says only that the article is unlocked for "a negotiating party" that has the
  technology). The owner expects it doesn't ("I don't think it needs it, but good to confirm"). A play-test row: propose
  the article to a host without the technology. If the grantor needs it, Back is
  also greyed where the grantor lacks it, with that reason (designer's call, following decision 9), and the AI's
  treaty test reads it.

## 13. Numbers (first guesses)

| What | Value | Where |
|---|---|---|
| Treaty clock | 5 years | `te_pa_pr_pledge_years` (frontier truce stays 120 months) |
| Avenge clock | 24 months | `te_pa_pr_redress_months` |
| Extension | 36 months, once; reward ×0.5 | `te_pa_pl_ext_months`, `te_pa_pl_ext_fv_mult` |
| Rival take under the treaty | ×0.5; strength floor 1 | new |
| Kept: Favor | `te_pa_fv_pts_back` | today's Back payment |
| Kept: Connections | 10 | as `te_pa_rp_kept_conn` |
| Journal slots | 6 | `PLEDGE_JE_SLOTS` |
| Back's terms | +1,500 Involvement, Trouble −30, relations −20, Connections +15 | unchanged |

## 14. Calls the designer made (for the owner to check)

1. One protection pledge a firm at a time (§ 5), so the pledge lives on the firm.
2. A play in the treaty clock that ends without the treaty doesn't end the pledge.
3. The guarantee holds through the avenge clock while the concession stands.
4. Honored waits for the war or play to end, so a won play still counts as Kept.
5. After a loss, the treaty still keeps the pledge in full (the firm may reopen).
6. A pledge lapses with no reward or penalty when its concession's state changes hands in the treaty clock.
7. The extension is available to investment-rights pledges too (the one rule they gain).
8. AI homes press against a player host in the clock's last year, not at once.
9. No new term in the host's acceptance of the article in this pass.
10. No conversion of a redress running in an older save.
11. The grantor is the host or its top overlord, as for investment rights; in the home's own subject the concession is
    protected without an article and never petitions (§ 5).
12. A concession that already has the treaty's protections never petitions for protection (§ 5).
13. The infamy discount sits on the article's own war goal while a pledge runs, not on the whole country (§ 5, § 7).
14. If the grantor also needs Corporate Charters, Back is greyed there too (§ 12).

## 15. Left to the builder

Variable names and the slot's storage, ledger codes, whether to generate the six entries, the reason code for the AI's
Stand aside, the reminder before the treaty clock's end (follow `te_pa_rp_reminded`), the exact text (to the style
guides), and the tests.
