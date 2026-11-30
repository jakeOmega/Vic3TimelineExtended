# Private Actors, third pass: the petition for investment rights

Track 1 of three (rights, laws, Favor). Branch `pa3-rights`.

## Why

The owner, 2026-11-30, after playing with about six firms in the mid twentieth century:

> investment rights - two things. 1. It doesn't seem to recognize the subject of a country I have investment rights in as me having investment rights in. E.g. they ask me to get investment rights in Iraq, a puppet of Russia. I have investment rights in Russia, which means I can build in Iraq too. Meaning the petition shouldn't be necessary. And since it is not possible to get investment rights directly in a puppet, it is impossible for me to fulfill. Second, they often ask for investment rights in powerful hostile countries. I am actually okay with they asking for investment rights in hostile countries - it gives a good incentive to force open weaker countries. But when they ask for it in a major power that is friendly with great powers, it's a hard sell.

## What is true today (check each against the files)

- The legal basis "Investment Rights" (`te_pa_cn_b_treaty`, `common/scripted_triggers/te_pa_abroad_triggers.txt`) reads only an article whose source is the host itself. Vanilla's own article refuses a subject whose top overlord has already granted the other country rights (`vanilla_parsed/common/treaty_articles.json`, `foreign_investment_rights`, `possible`: `is_subject = yes` … `binds = root.top_overlord` … `source_country = root.top_overlord`), which fits what the owner saw in play: the overlord's grant covers its subjects. `top_overlord = c:TAG` was read in the game today.
- `te_pa_cn_ask_ok` lets any country that is not decentralized and not closed to the home be asked. It never asks whether that country can grant anything.
- The ask is ranked by `te_pa_cn_site_order` (the site's tier, then the cheapest). Nothing reads how attainable the rights are. An AI government's own answer reads rank, a shared bloc and relations (`te_pa_ai_lean_rights`), but that shapes an AI's answer only, never what a firm asks.
- Vanilla's article can be ratified only while the receiving country holds an interest in the granting country's capital region at `interest_tier_effect_can_sign_foreign_investment_rights_min_tier` or more (`can_ratify`).

## Goals

1. A firm never petitions for what its government already holds, or for what nobody could grant.
2. A firm asks first for what is within reach. A weak country stays a target however hostile. A major power sheltered by a great power falls far down, by a steep penalty and not a ban (the owner's design default: soft caps, not eligibility gates).
3. The petition says, live, what would meet it.

Not goals: changing what a basis licenses, the price of a concession, Expel, or the petition frame.

## The rules

### R1. The overlord's grant is a basis

Basis 2 (Investment Rights) also holds where the host is a subject and its **top overlord** has granted the home an Investment Rights article (source the top overlord, target the home). Every reader of "does the home hold rights in this host" must agree: the basis code and its hover, the price reader `te_pa_cn_rights`, the Corporate Concessions gate `te_pa_cc_home_invests`, and the pledge's keep (`te_pa_cn_basis_any`). The basis keeps code 2 and its ceiling term; its hover names the overlord where the grant is the overlord's ("Investment Rights, through its overlord <country>").

Whether an overlord can also invest in its subject's subjects (basis 1 reads `is_subject_of`, the direct overlord) is not changed here; note it in the system doc's Later Work if you find the engine's rule.

### R2. The grantor

For a host that is a subject of a country other than the home, the country that can grant rights is its top overlord: call it the **grantor**. For a sovereign host the grantor is the host. Everything in the petition for rights that today reads the host as the party to deal with reads the grantor instead:

- the ask (`te_pa_cn_ask_ok` and the ask's writes): a subject host is askable when its grantor is a country not closed to the home; when the grantor is the home itself or has already granted, there is a basis and nothing to ask;
- the petition's text, the petition box, the reminder, the ledger lines and the marks other countries see: "investment rights in <state>, <host>'s, which its overlord <grantor> grants" (wording is yours, to the loc style guide);
- an AI home's treaty from script (`te_pa_rights_ai_treaty`), which signs with the grantor;
- an AI government's lean and its withholding (`te_pa_ai_lean_rights`, `te_pa_ai_withhold_rights`), which read rank, bloc and relations against the grantor;
- the five years' wait and the pledge, which follow the grantor read live (a host that changes overlord changes grantor; the existing "state in other hands" lapse stays).

### R3. Reach: how attainable the rights are

A new value in state scope on the ask's scopes, `te_pa_cn_ask_reach`, from 0.05 to 1, the product of these terms against the grantor G for home H. All numbers are first guesses and named values in `te_pa_rights_values.txt`:

| Term | Reads | Factor |
|---|---|---|
| Rank | G's rank against H's | G lower: 1. Equal: 0.5. G higher: 0.25 |
| Shelter | G leads a power bloc, or belongs to one led by a country other than H whose rank is at least H's; or G has an alliance, defensive pact or guarantee of independence from a great power other than H | 0.2 where G's own rank is major power or above, 0.5 for a lesser G |
| Interest | H holds no interest in G's capital region at the tier vanilla's article needs | 0.5 |

Hostility is deliberately not a term: the owner wants a hostile weak country to stay a target. So a weak hostile country reads 1 (or 0.5 without an interest), a major power inside a great power's bloc 0.5 × 0.2 = 0.1 or less, a great power 0.25 or less.

Where it bites:

- **The ask's order.** Among candidates with no basis, order by `te_pa_cn_site_order × reach`, so a sheltered major power's best site loses to an ordinary site in a country within reach. The comparison between the best ask and the best site with a basis (plan P9) uses the same product.
- **The petition's rank and floor.** A petition for rights is nominated with rank = the firm's goal score × reach (the frame's `te_pa_move_nom_rank`, § Declared Moves step 8), so a hard ask loses the month's slot to another firm's petition. An ask whose reach is below `te_pa_rp_reach_hard` (0.25) is declared only when the firm's goal score is at least `te_pa_rp_hard_score` (80). Nothing is banned: a firm pressed hard enough still asks.
- **A concession it already holds whose basis has gone** (`te_pa_cn_ask_held`) is exempt from the floor: it petitions to restore what it holds whatever the reach.

### R4. The petition says what would meet it

In the petition box, the end event `te_pa.160` and the firm's page (the pledge line), read live:

- who grants: the grantor by name, and "through its overlord" where it is not the host;
- the ways: an Investment Rights treaty with the grantor (and that a diplomatic play can force one); the host or grantor becoming a subject; the home's bloc on Foreign Investment with the host a lower-ranked member; a Corporate Concessions article naming the firm; shown as a hover, not a wall of text;
- the reach in one or two words as the system's reasons are (concept keywords): "Within Reach", "Outranks Us", "Sheltered by <bloc leader or guarantor>", "No Interest in <region>". Each is a reason the player can act on.

### R5. Tests, docs, guide

- `test_private_actors_basis.py`, `_rights.py`, `_site.py`: the overlord's grant in every reader; the grantor in every place R2 lists; the reach terms and their product pinned from the parsed values; the order; the floor and its exemption; no `is_ai` in the rules.
- Self-check `rights_overlord_basis`: the first time a slot's basis is 2 through an overlord, log host, overlord and the article found. Fallback named in the play-test list: basis 2 reads the host's own article only (today's behavior).
- System doc § Legal Bases and Privilege; play-test items 287–294; the player guide's petition table in `03-economy.md` (a sentence on the overlord and on reach, at the depth of what is there).
- A lesson for `docs/guides/scripting_best_practices.md`: Investment Rights from a top overlord cover its subjects, with vanilla's `possible` block as the evidence.

## Left to the builder

The scopes each value runs in, how the grantor is saved and cleared, the exact loc, where the reach words sit in the 480-wide cells, whether reach is cached on the firm at the search or read live by the surfaces (a call to action reads live), and whether the bloc-shelter term can reuse a trigger the system already has.
