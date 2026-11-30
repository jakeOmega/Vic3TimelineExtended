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

**Favor** is a firm's variable, 0 to 100: what the government has in hand with that firm. It starts at 0 and is never negative (Grievance is the other side). It fades by `te_pa_favor_fade` (0.05) of itself a year at the firm's turn, as Grievance does, so it cannot be banked for a generation. One writer, `te_pa_favor_set = { TO WHY }`, tallies the year's changes by cause (`earned`, `petition`, `spent`, `lost`, `fade`); the row carries them; the test that holds Connections' and Standing's writes holds Favor's.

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
| **Fund the Government** | One spend of its campaign money, in full, for the government: momentum for the governing party in an election campaign, otherwise patronage for the largest group in government (`te_pa_cm_gov`, as a kept pledge's backing does) | 15 | +1 while the largest group in government is one hostile to business (`te_pa_gen_ig_business_hostile`) |
| **Invest Here** | For ten years its investment leans to one of the country's own states: the concession family's `ai_value` term for its building types, in that state. Chosen from the state's card (the state panel's Private Actors list), which names each of the country's firms that could build there | 20 | +0.5 where the state has none of its building types' resources or buildings |

Rules common to all: one request of a kind at a time a firm; a request's effect ends early, without refund, when what it rests on ends (the cartel dissolved, the enactment over, the state lost); under secrecy nothing new is revealed (Ease the Cartel needs a known cartel, and a secret stall is not stood down because the state does not know of it, though the button's effect covers an open one).

This is the first set, from the owner's own list ("not to restrict throughput with their cartel or to help me pass a law or support a party or whatever"). Record in the system doc's Later Work the requests left out: wages or welfare at its works, sharing a laboratory's research, withdrawing from a concession, dropping a petition.

### F4. An AI government

It earns Favor by the same events and spends it through the same effects, by weights, once a quarter, at most one request a quarter a country (`te_pa_favor_ai_quarter`), no `is_ai` in any rule:

- Back This Law (or Stand Down where it cannot afford that) on the largest firm against the law it is enacting;
- Ease the Cartel where the cartel's good is 20% or more above its base price;
- Fund the Government in an election campaign;
- otherwise it keeps its Favor.

Each is a ledger line with its reason, as every AI answer is (§ 12.2 rule 1).

### F5. Surfaces

- **The roster row and the page**: Favor beside Connections and Standing, with the year's ins and outs in its hover, as theirs are. Favor is a concept (`concept_te_pa_favor` or the system's own form), linked wherever it is named.
- **The Favors card** on the page: the buttons of F3. **The state card**: Invest Here.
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
