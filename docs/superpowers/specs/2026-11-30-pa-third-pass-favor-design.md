# Private Actors, third pass: Favor

Track 3 of three (rights, laws, Favor). Branch `pa3-favor`.

## Why

The owner, 2026-11-30, on petitions:

> the rewards for favoring them feel weak - I can just ignore them (choose the middle option to promise nothing) and ignore the petition. Unless it is easy to satisfy the petition, I don't see why I would bother. Maybe we need the concept of a "favor" or directed relations, so if I do something they like, I can peacefully get them not to restrict throughput with their cartel or to help me pass a law or support a party or whatever.

Offered a balance per firm (earned by meeting an ask or by anything else the firm wanted, spent from the firm's page on named requests, the price rising with how far the request cuts against the firm's goal) or a bargain struck only at a petition's answer, the owner chose the balance, and added:

> I might suggest that petitions give more than doing the same thing without a petition (double?) since they see it as you being responsive to their request, and from a gameplay perspective it makes the petition matter (I.e. you're better off doing the petition than some other thing they like, all else being equal).

## What is true today (check each against the files)

- What a granted petition pays goes to the firm: a kept pledge of rights is 10 Connections (`te_pa_rp_kept_conn`); a law pledge buys the firm's campaign money for the government at the next election (`te_pa_pl_back`) and a free yearly speed of that law (`te_pa_pledge_speed`); a charter is 15 Connections. Connections are what a firm spends to stall or speed a law, so a grant hands the government nothing it holds. Stand aside costs nothing on either side; Refuse costs the firm 10 Connections and adds a Grievance.
- Every action the government has on a firm is coercive or costs approval (§ The State's Actions: Inquiry, Bring Suit, Audit the Regulator, Levy on Rents, Grant a Charter; Close the Press; Send Troops, Arbitrate, Break the Town; Rescue). None asks the firm for anything.
- Connections and Standing each have one writer that tallies by cause (`te_pa_conn_set = { TO WHY }`, `te_pa_stand_set`), and `test_private_actors_scales.py` holds every other write off. Favor follows that pattern.
- The cartel's rents are one country modifier a firm type applied at `te_pa_cartel_mult` from the quarter (§ The Trust, "Rents"). A firm speeds a law with `add_law_progress` (`te_pa_do_speed`) and stalls with `te_pa_do_stall`. Campaign money goes through `te_pa_campaign_spend` and `te_pa_cm_pick`. The concession family has a generated `ai_value` term that leans investors toward a firm's building types in one state (§ Legal Bases and Privilege, "The draw").

## Goals

1. Meeting a firm's petition gives the government something it holds and can use: a reason to take a petition up that is not only avoiding Grievance.
2. A peaceful lever on a firm, beside the coercive ones: the government can ask for a named thing and get it, at a price it can read beforehand.
3. A petition met pays twice what the same act pays unasked.

Not goals: changing Connections, Standing, Grievance, the posture, or any existing answer's effects on them. Favor is added beside them.

Anti-goals: a currency farmed by toggling a law or a tariff; a second approval meter the player must tend; a button whose result is a dice roll.

## The rules

All numbers are first guesses and named values in a new `te_pa_favor_values.txt`.

### F1. The number

**Favor** is a firm's variable, 0 to 100: what the government has in hand with that firm. It starts at 0 and is never negative (Grievance is the other side). It fades by `te_pa_favor_fade` (0.05) of itself a year at the firm's turn, as Grievance does, so it cannot be banked for a generation. One writer, `te_pa_favor_set = { BY WHY }` (built: a signed change, held to 0–100, since every caller knows the change and not the result), tallies the year's changes by cause (`earned`, `petition`, `spent`, `lost`, `fade`); the row carries them; the test that holds Connections' and Standing's writes holds Favor's.

It is the government's with that firm, not the ruler's: it passes to whoever governs, and to a revolution's winner with the firm's other variables.

### F2. Earned

A table of things a firm wanted. Each pays its base when the government did it unasked and **twice the base when it keeps a pledge made to that firm's own petition** (the owner's rule; one named multiplier, `te_pa_favor_petition_mult` = 2).

| What happened | Base | Who earns it unasked |
|---|---|---|
| A law the firm is for comes into force | 5 a point of its stance (so 5 or 10) | every firm of the country with a stance above 0 on it, read at the sides' settlement |
| A tariff moves its way and holds a year | 5 | a firm whose output's import tariff rose or whose input's fell, read at its turn against last turn's level |
| A legal basis appears where it had an ask | 8 | the firm whose ask it was |
| A charter | 10 | the firm chartered through the state's action |
| A rescue or a relief line | 15 | petition only (it is always asked for) |
| Backed abroad (the petition for protection: Back) | 15 | petition only |
| A suit brought against the cartel that sells its input | 5 | each buyer of that cartel's good seeking Cheaper Inputs |
| Favored | 1 a year, only while its Favor is below `te_pa_favor_posture_cap` (20) | a Favored firm |

Against farming (the owner's exploit lens: ask where each benefit is strongest):

- a law pays a given firm once per law group in `te_pa_favor_again_years` (10); a tariff once per good in the same span; a basis once per host;
- the petition's double is paid when the **pledge is kept** (the law in force, the tariff held its five years, the basis standing), never at the answer;
- a pledge broken takes `te_pa_favor_broken` (20) and a refusal `te_pa_favor_refused` (10), floored at 0. A hostile state's action against the firm (a suit, the Levy on Rents, Break the Town, Close the Press, Send Troops) takes 5. Stand aside changes nothing: the carrot is what makes a petition worth taking up, and no new stick is added.

Each answer's tooltip says what is at stake in Favor, with the comparison the owner asked for made plain: Take it up, "Favor +20 when the pledge is kept: twice what the same law earns unasked".

### F3. Spent: calling in a favor

A **Favors** card on the firm's page beside the state's actions, one button a request, each with its price, its term and, when greyed, the reason. A firm with the Favor complies: nothing is rolled. Every request is a ledger line and has a cooldown of its term.

The price is `base × (1 + against)`, rounded, where `against` is how far the request cuts against the firm's own goal or stance, and one more tenth for each point of Grievance it holds. The button's hover gives the sum in words.

| Request | What the firm does | Base | Against |
|---|---|---|---|
| **Ease the Cartel** | For five years its cartel restricts no supply: the rents modifier is applied at 0 and its Funds accrue at the plain rate. The cartel, its strength and its upkeep stand. Needs a cartel the state knows of | 20 + its strength ÷ 2.5 (20 to 60) | +0.5 while its goal is Dominance or A Protected Market |
| **Stand Down** | On the law now being enacted: no stall, no money against it, for this enactment | 10 | × its stance against (1 or 2); not offered to a firm that is not against the law |
| **Back This Law** | On the law now being enacted: Stand Down, then its speed now (`add_law_progress` as `te_pa_do_speed`, outside its yearly count) and its side's campaign money | 15 | +0 for a law it is for, +1 neutral, +2 and +3 at stance −1 and −2 |
| **Back the Groups in Government** (named "Fund the Government" until the owner read that as a payment to the Treasury, 2026-11-30) | One spend of its own campaign money, in full, for the government's side: momentum for the governing party in an election campaign, otherwise patronage (political strength) for the largest group in government (`te_pa_cm_gov`, as a kept pledge's backing does). Nothing goes to the Treasury. The hover and the ledger line name the group or the party. Once a year | 15 | +1 while the largest group in government is one hostile to business (`te_pa_gen_ig_business_hostile`) |
| **Invest Here** (not built: Later Work, below) | For ten years its investment leans to one of the country's own states: the concession family's `ai_value` term for its building types, in that state. Chosen from the state's card (the state panel's Private Actors list), which names each of the country's firms that could build there | 20 | +0.5 where the state has none of its building types' resources or buildings |

Rules common to all: one request of a kind at a time a firm; a request's effect ends early, without refund, when what it rests on ends (the cartel dissolved, the enactment over, the state lost); under secrecy nothing new is revealed (Ease the Cartel needs a known cartel, and a secret stall is not stood down because the state does not know of it, though the button's effect covers an open one).

This is the first set, from the owner's own list ("not to restrict throughput with their cartel or to help me pass a law or support a party or whatever"). Record in the system doc's Later Work the requests left out: wages or welfare at its works, sharing a laboratory's research, withdrawing from a concession, dropping a petition.

**Invest Here was left for Later Work** (the "Left to the builder" clause). Its term is the concession pull's: `gen_pa_concession_pull.py` writes it into about ninety generated `ai_value` blocks, read from one refresh site (`te_pa_cn_state_monthly`) that clears and rewrites `te_pa_pull_<group>` only on states that hold a concession. Leaning a firm to a home state means either a new term in every one of those blocks or a share of that refresh site, neither a hook; and the state card has no list of the country's firms with buttons, a new per-state datamodel. F8's third item (the economic system law on its price: +0.5 under Laissez-Faire, −0.25 under the laws under which the state directs investment, greyed where private ownership has ended) goes with it.

### F4. An AI government

It earns Favor by the same events and spends it through the same effects, by weights, once a quarter, at most one request a quarter a country (`te_pa_favor_ai_quarter`), no `is_ai` in any rule:

- Back This Law (or Stand Down where it cannot afford that) on the largest firm against the law it is enacting;
- Ease the Cartel where the cartel's good is 20% or more above its base price;
- Back the Groups in Government in an election campaign;
- otherwise it keeps its Favor.

Each is a ledger line with its reason, as every AI answer is (§ 12.2 rule 1).

### F8. The laws that bear on a request (the owner, 2026-11-30)

The owner asked that requests interact with laws, naming campaign finance: "maybe it makes the campaign finance unavailable or risk exposure". The rule of thumb is thematic fit: each request reads only the law that governs the thing it touches, named in the button's hover ("under <law>: +50%"), read live, the same for a player and an AI government. All numbers are first guesses and named values.

1. **The money requests and the Electoral Finance laws** (Back the Groups in Government, and the campaign-money part of Back This Law). The spend goes through the one campaign-money path, `te_pa_campaign_spend`, so the law splits it into open and secret exactly as a firm's own money: all open under No Campaign Finance Laws and Unregulated Donations; open up to the firm's yearly room under Donation Limits, the rest secret; all secret, at half effect, under Publicly Funded Elections. An executive whose Boldness is below 0 gives nothing in secret (`te_pa_cm_secret_bold`), and under Publicly Funded Elections gives nothing at all (`te_pa_cm_allowed`).
   - `against` gains the share of the spend that would be secret (0 to 1), so an all-secret spend doubles the base for half the effect under public funding.
   - A cautious firm will not break the law for the government: it gives only the open part. Where nothing can go openly Back the Groups in Government is greyed with that reason; Back This Law drops only its money part, its price leaves the share out, and the hover says so.
   - The secret money a request solicited is marked on the firm (`te_pa_fv_cm_asked`, with the law it was asked under, the graver kept), and the mark fades as the secret money it rides on does (`te_pa_pat_keep` a quarter, gone below `te_pa_cm_secret_floor` or with the money).
   - When that firm's secret campaign money is exposed (`te_pa_expose_cm`) while the mark stands, the firm's own costs and the take-back of what the money bought stand as they are; the ledger line says the money was given at the government's request (217); the government takes a five-year scandal, a country modifier of −5 legitimacy (`te_pa_fv_scandal_limits`, Donation Limits) or −10 (`te_pa_fv_scandal_public`, Publicly Funded Elections), one copy at a time, a newer replacing an older; a player gets a notice. The hover states the risk beforehand whenever part would go in secret.
   - An AI government does not ask for secret money while its legitimacy is below `te_pa_fv_ai_legit_min` (50).
   - Changing the law afterwards neither dodges nor doubles the scandal: the mark is on money already spent, under the law it was spent under, and one exposure clears it.
2. **Ease the Cartel and the antitrust law.** `against` gains +0.5 where the law in force makes the cartel lawful (`te_pa_cartel_lawful`: Guilds and Chartered Monopolies, Freedom of Contract, Regulated Utilities for a cartel outside the utilities), +1 more where it holds a charter (a right it was granted; a charter makes the cartel lawful under any law, so a chartered cartel's terms are +1.5), and −0.25 where the cartel is known and unlawful (the law is already the government's side: it could sue instead), the whole multiplier never below 0.5.
3. **Invest Here and the economic system law**: with Invest Here, Later Work.
4. **Stand Down** reads no law.

### F9. Once private ownership has ended (the owner, 2026-11-30)

Companies still exist under Command Economy and Cooperative Ownership (`te_pa_private_ownership_ended`), but they keep no Funds, run no cartel, give no campaign money (`te_pa_cm_allowed` is false) and make no private investment. Stalling and speeding laws run on Connections and still work. So, while private ownership has ended in the firm's country:

1. Ease the Cartel and Back the Groups in Government are greyed, each with the one reason that names the law in force: "Under <law> our firms keep no money of their own" (`te_pa_fv_owned_tt`); their other conditions are not listed.
2. Stand Down works as designed; Back This Law does its Stand Down and its speed and drops the money part, saying so in its hover, at its base price with no secret share.
3. Favor is still earned, lost and faded by the same rules. A request already running when the law arrives ends early without refund, by the common rule: an eased cartel ends at the next quarter (ledger 218).
4. The AI's quarter never picks a greyed request.

### F5. Surfaces

- **The roster row and the page**: Favor beside Connections and Standing, with the year's ins and outs in its hover, as theirs are. Favor is a concept (`concept_te_pa_favor` or the system's own form), linked wherever it is named.
- **The Favors card** on the page: the buttons of F3. **The state card**: Invest Here (Later Work).
- **Every petition's answers** (the end events and the petition box's early answers): the Favor at stake on each option.
- **The ledger**: earns Favor (with the cause), calls in a favor (with the request), a request ends. Codes 200–229.
- **The Watch line** (#2181): nothing added.

### F6. The rule off, and saves

Favor and the terms of requests are kept while the `te_private_actors` rule is off, and each term's end moves on by the months off when it returns (the pledges' pattern, `te_pa_resume`). Ease the Cartel's modifier is the cartel's own, so the teardown already removes it. A save from before this build starts every firm at Favor 0.

### F7. Tests, docs, guide

- A new `test_private_actors_favor.py`: one writer and its tallies; every earn in the table with its base and the single multiplier; the once-per spans; the double paid at the keep and never at the answer; every price worked from the parsed values; each request's effect, term, cooldown and early end; the AI's quarter using the same effects; no `is_ai` in a rule; secrecy; the rule off and back on.
- `test_private_actors_scales.py`: Favor's writes held to its writer.
- Self-check `favor_cartel_eased`: a month after the first Ease the Cartel, the country's cartel throughput modifier for that firm's main building reads 0. Fallback: the request lowers the cartel's strength by half for the term instead.
- System doc: a new `## Favor` section (and its row in `docs/systems/mod_systems.md`), plus a line in § Declared Moves' answers. Play-test items 310–329.
- Player guide `03-economy.md`: a short subsection, since this is a system the player works through (what earns it, the petition's double, the requests and what moves their price), at the depth of the petition and state's-actions text beside it. Rebuild the PDF.

## Left to the builder

The names of everything; how "a law the firm is for comes into force" is read at the sides' settlement without walking every firm twice; how last turn's tariff level is kept; where the Favors card fits in the page's two 480 columns and how the state card lists the firms for Invest Here; whether Stand Down and Back This Law share one mark; the loc. If Invest Here cannot be built cleanly on the state card, build the other four, say why, and leave it for Later Work.

## The independent review's fixes (2026-11-30)

As built after the review of PR #2185, each with its test in `test_private_actors_favor.py`:

1. The AI eases at `te_pa_fv_ai_ease_price` 0.2: `te_pa_v_out_pricier` is a fraction, the scale of the AI's suit lines (0.15, 0.3).
2. A basis pays 16 at most: no unasked 8 while the firm's own petition for rights is before the government, and a host that paid the 8 pays only the rest at a later petition's keep.
3. Back abroad pays only for the protection system's own pledge kept: its ten years with the concession still under it, or the redress kept for every loss joined to it; nothing where the Back attached none.
4. Under Dirigiste Policy Ease prices the cartel as lawful whatever the posture.
5. Stand Down and Back This Law read one opposition test, the politics' own (stance below 0, or its cartel threatened by the law, priced as stance −2); Back This Law is greyed where neither its money, its speed nor a stand-down would change anything.
6. The scandal is the dynamic-modifier pattern's: untimed, its end month and kind in country variables, one monthly refresh; the rule off keeps the variables and the resume moves the end month on.
7. A cautious firm whose open room under Donation Limits is used up is told so, not that its Funds fall short.
8. Every price is held to Favor's most, 100 (the coordinator's call), and the hover says when.
9. A suit's line names one of its own buyers (a variable list cleared after each suit).
10. Ease's hover says its term runs five years from the click; the secret term says it adds its share.
