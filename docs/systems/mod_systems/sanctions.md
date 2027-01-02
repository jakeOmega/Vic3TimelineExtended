# Sanctions with a Cause

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

An embargo in the base game is a mood. The AI ends it once relations aren't hostile or its influence runs short, it ends by itself above relations of -20 or without diplomatic relevance, and it moves the target's prices by a few percent. An embargo on a country that has **given cause** for one is on record as sanctions instead: it lasts as long as the cause, costs a quarter, and bites by the share of the world that joins in. Proposed for the Modern Day start, which held its 14 embargoes together with rules that named countries; nothing here names one. No game rule: it is the embargo itself. Every figure is a first proposal (2026-12-31), none seen in game.

**Files:** `te_sanctions_effects.txt` (the variables are listed at its top), `_triggers`, `_values`, `_modifiers`, `_on_actions`, `_custom_loc`, `_messages`, `events/te_sanctions_events.txt`, `common/amendments/te_sanctions_act.txt`, and `common/diplomatic_actions/te_embargo.txt`, a `REPLACE:` of the game's own action.

## The Causes

`te_sx_causes` looks each month at what a country has done, and lists it in the global `te_sx_wanted` while one stands.

| Variable | Cause | Stands until |
|---|---|---|
| `te_sx_c1` | It took land by war from a recognized country (`te_sx_from`): a war goal enforced in a play about conquest, annexation, a treaty port or a strait | It holds no state that country claims, or that country is gone. One taken whole counts for ten years (`te_sx_gone`), unless a unification or a civil war took it (`te_sx_play_swallows`) |
| `te_sx_c2` | Its nuclear program runs (`nuclear_program_is_proliferating`), or it holds a bomb in breach of the Non-Proliferation Treaty (`te_sx_bomb_breach`). Never an armed party to the treaty that broke nothing (`te_sx_bomb_lawful`) | A freeze or a disarmament, at once, or a year without funding. A breach: a year after it gives the bomb up or, if it built it outside, joins |
| `te_sx_c3` | It owes a claimant for property it seized ([Nationalization](nationalization.md)). For the claimant alone | The claim is settled or lapses |
| `te_sx_c4` | Its infamy reached Pariah | Infamy falls below Infamous |
| `te_sx_c5` | It opened a war of aggression (`te_sx_play_aggression`) on `te_sx_av` | Two years after the war with that country ends (`te_sx_war_days`) |

- **Land goes by claims.** Conquering an incorporated state gives its old owner a claim, so nothing is written on states, which vanish when they merge. Taking back one's own (`return_state`) is no cause. Script can't read which goal was enforced, only what the play was about, so a humiliation in a conqueror's war counts where the loser also claims something the winner holds.
- **Only recognized countries' land counts**, as with the dues of the organizations: a colonial war in 1850 brought nobody sanctions.
- **Aggression is opening a play that becomes a war on a recognized country** (`te_sx_war_opened`), whatever is taken. Only the play's initiator counts: never who is attacked, nor who joins either side, since script can't tell an ally's promise from greed. Not aggression: a civil war or a subject's war on its overlord; what the organizations don't count as an attack (`te_io_play_no_attack`: unification, a UN mandate, a nationalization's decree); liberation, independence, more autonomy, leaving a bloc, containing a threat; a war on a country that is waging one itself (`te_sx_aw`); and taking one's land back from who took it by war (`te_sx_from`). A claim alone excuses nothing. One victim is kept, the last.
- **A breach** is a first bomb built while the treaty stood, either outside it (`un_npt_built_outside`, the UN's own mark) by a country still outside, or as a party to it (`te_sx_npt_broken`). A freeze doesn't end it. Who was armed before the treaty is in no breach.
- **A lawful nuclear power gives no cause**, whatever its Works add: while the treaty is in force, an armed party to it in no breach. Jake's U.S. was sanctioned by Cuba and Venezuela in 2026 for the surplus of its one Plutonium Works (2026-12-31). An AI stops at the arsenal it wants, which hid it. Armed countries outside the treaty, unarmed parties and everyone before it count as ever; such a country ends the cause with an arsenal ceiling of its own, a year later. Any surplus counts there, since without a ceiling every surplus becomes warheads.
- **A new cause** is one more variable in `te_sx_causes`, `te_sx_any_cause`, `te_sx_cause_for`, `te_sx_ai_cares` and `te_sx_cause_t`, with its text.

## What Makes an Embargo Sanctions

Any embargo does, however it was laid: the diplomatic action, an organization's vote, the UN, an event. `te_sx_accept` records it at once and `te_sx_maker_month` finds the rest within a month, also one whose target gives cause later. On record (`te_sx_on` on the one side, `te_sx_by` on the other):

- **It stands** (`te_sx_stands`, in the replaced action): neither diplomatic relevance nor poor relations are needed, to lay it or to keep it, and the AI's `will_break` is off. The other rules still end it: a treaty port, a customs union, war.
- **The AI's everyday embargoes** (`will_propose`) still ask for both. Vanilla leaves them to the pact's own rules, so once a cause waived those, China and Russia embargoed North Korea, their ally, for having a radical leftist government (three 2026 test games). The AI's sanctions are laid by `te_sx_lay` and don't pass through `will_propose`. Of vanilla's reasons (hostile relations, a pariah's infamy, an embargo in return, a radical leftist government or economy) the last doesn't count against a fellow member of an organization that heeds embargoes (`te_io_fellow`, 2027-01-01).
- **No deal beside it.** While either of two countries sanctions the other, neither trade privileges nor investment rights can be signed or renewed between them, nor the members' versions (`te_sx_may_deal` in the articles' `can_ratify`). A treaty of the two that already stands no longer ends sanctions on record, but does keep a government from laying new ones; a start's `te_sx_lay` isn't stopped by it.
- **It costs a quarter** of an embargo's influence. The pact's own price can't depend on a cause, so `te_sx_upkeep` gives the rest back, by rank (`te_sx_back_one`, from `te_io_joint_cover`). In a joint embargo the seat already gives half back. It is worked out monthly and a day after sanctions are recorded (`te_sx_events.5`), never twice in one effect, which would leave two copies.
- **It bites by degree**: `te_sx_bite` on the target, times the share of the world's economy, its own left out, that keeps the sanctions (`te_sx_share`; a customs union's leader counts for its juniors, who can lay none). At 50%: -30% trade advantage, -15% trade capacity, +20% interest. This is beside what the engine's embargo does.
- **When the cause is gone** (`te_sx_end`) the AI lifts it, unless relations are hostile, and a player is asked (`te_sx_events.2`). Nothing ends within two months of being recorded (`te_sx_fresh`).

## In a Customs Union

An embargo ends when the country holding it becomes the junior of a customs union, which is vanilla's rule and the market's: juniors trade in the leader's. Britain lost three as it joined the EU in the long 2026 game, with 5,500 influence to spare, and North Macedonia, Albania, Montenegro and Switzerland lost theirs the same way (2027-01-01). So the leader lays them for the members (the owner, 2027-01-01):

- **A wish** (`te_sx_uw`) is a country it would sanction and doesn't. A member gets one when its sanctions end by joining (a player is asked, `te_sx_events.7`), when its AI would lay some (`te_sx_ai_year`), or from a start's `te_sx_lay`. It lasts as long as the cause, and no longer than it stays unfriendly, at peace with that country and no subject.
- **The leader lays them** (`te_sx_wish_month`) once members with half the union's economy, its own counted in the whole, wish for the same country. One a month, and never on its own friend. A player who leads is asked (`te_sx_events.6`) at most every five years for each country; refusing costs 10 relations with each member that asked. The leader's are then sanctions like any other: they stay while the cause does, also if the members lose interest.
- **The members pay.** What the sanctions cost the leader after its refund (`te_sx_net_one`) is split between it and the members that wish for them, by GDP: `te_sx_members_pay` joins the leader's refund, and `te_sx_dues` is each member's part.
- **Subjects** in their overlord's market are left out of all of it.

**The target is told** by `te_sx_events.1`, once a year at most: how many keep them, why, and that they last as long as the reason. It defies them (legitimacy, relations -10 with each) or asks for terms (prestige, relations +15). A notification says when the last is gone.

## The AI

Once a year, with a chance of 30% (`te_sx_ai_yearly`), a country picks one it has cause against **and cares about** (`te_sx_ai_cares`): land taken from itself, an ally or a friend; the bomb of a rival or an enemy; its own unpaid claim; a pariah it is on poor terms with; a war of aggression on itself, an ally or a friend. A war on an ally or a friend opened to take land the attacker claims (a return play, `te_sx_ac`) moves it a third as often (`te_sx_ai_claim_share`), unless something else does too (`te_sx_ai_cares_fully`; the owner, 2026-12-31: a cause still, but with a lower chance). Never on a friend, and only with the influence to pay for them (`te_sx_net_one`), laid in its next month. **A country taken whole** (`te_sx_gone`, 2027-01-01) has nobody left to be a friend of, so Israel took all of Palestine in a 2026 test game and only Iran answered. Who minds depends on the order that stands, with no dates:

| Who | Minds | How often it acts |
|---|---|---|
| A friend, ally or bloc partner of what was taken, noted as the goal is enforced (`te_sx_gw`) | Always | In full, 30% a year |
| A UN member that champions the order, or borders the taker | While the UN stands | In full |
| Any other UN member that doesn't undermine the order (`te_sx_upholds_order`) | While the UN stands | A third as often |
| A neighbor of the taker outside such an order | On Poor terms with it or worse | A third as often |

Before the UN that leaves an annexation in 1836 to friends and to neighbors with a quarrel. Only recognized countries' land is a cause in any era, and a friend of the taker never acts. A claim on the country makes no difference here: it excuses a border war in part, not the end of a country.

An AI short of influence drops pacts by a rule of the engine's, which goes by the pact's price and not by the refund. So its sanctions can't be broken by choice while they stand (`actor_can_break`; not played yet: a `TE_SANCTIONS lost_why` with `union=0` at peace means the engine doesn't ask). Those lost all the same become a wish (`te_sx_uw`), and it lays them again in the first month it can pay what they really cost, a quarter of an embargo (`te_sx_ai_can`), or for a customs union's leader what its members leave of that (`te_sx_ai_leader_can`). Lost for good, they left the whole EU without sanctions on Russia (Germany, August 2028).

## Organizations

The joint embargo ([organizations](organizations.md), motion 7) takes a cause where there is one:

- a member's embargo stands whatever its relations with the target (`te_io_joint_stands`);
- the vote weighs the cause at +10 instead of the usual wariness of -20, or at -5 where it is only a war for claimed land, and lifting it at -40 while it stands (`te_io_op_base`), where weariness grows otherwise;
- an AI member moves one on a country it cares about sanctioning, a rival or not (`te_io_ai_move`);
- one laid for a cause ends with it (`te_io_jc`, `te_io_joint_month`), with no vote.

## The Sanctions Act

`amendment_sanctions_act`, on Mercantilism, Protectionism or Free Trade. While it stands the country's sanctions cost no influence, stay when their cause is gone, and can be lifted neither by the government (`actor_can_break`) nor by an organization or the UN. After America's Helms-Burton Act of 1996. Way in: petition `amendment_petition_events.34`, 5% a year once sanctions have been kept for five years. Way out: its repeal, or another trade law. The AI repeals it only with nobody left under sanctions.

## How a Start Sets It

Who sanctions whom on day one is a starting fact. In a start's history, after its embargo and claims:

```
c:AAA = { te_sx_took_from = { WHOM = c:BBB } }		# AAA holds land it took from BBB, which claims it
c:FFF = { te_sx_attacked = { WHOM = c:GGG } }		# FFF opened the war on GGG; after the war is made
c:CCC = { te_sx_lay = { ON = c:AAA } }			# CCC sanctions AAA: makes the embargo if there is none
c:DDD = {						# DDD's sanctions stand in law, cause or no cause
	te_sx_lay = { ON = c:EEE }
	active_law:lawgroup_trade_policy ?= {
		add_amendment = { type = amendment_sanctions_act sponsor = PREV.ig:ig_armed_forces cooldown = 0 }
	}
}
```

- **Land** needs the call above and the claim.
- **A war of aggression** needs its call where the war is under way on day one, after the war is made: the cause then lasts as long as the war and two years. For a war already over it lasts two years from the start. Where it was opened for land the attacker claims, add `set_variable = { name = te_sx_ac value = 1 }`. A play that becomes a war later is read by itself.
- **The others** are read from the game itself: a nuclear program needs its funding (`nuclear_weapons_program_funding` 1 or more and a progress variable), a bomb in breach the treaty in force (`un_agency_iaea`), the `nuclear_power` modifier and `set_variable = un_npt_built_outside` (never joined) or `te_sx_npt_broken` (joined, then built), seized property its claim (`te_nz_claimant`), a pariah its infamy.
- **`te_sx_lay` doesn't ask for a cause**, so a missing one shows two months on, when the AI lifts it: `TE_SANCTIONS cause_gone` in debug.log names the pair.
- **Every sanction needs a cause of the table, or the Act.** An old quarrel with none (Cuba's) is what the Act is for.
- **The event** to a target comes in the first days for a player. To leave it out, set `te_sx_told` on the target with `days = 365` first.
- A start that replaces `embargo` itself overrides `te_embargo.txt`: drop that file to use this.

## Civil Wars

A revolution's winner inherits no lists, so `te_sx_repair_after_civil_war` writes the land the nation took, the land taken from it, and who mourns or is mourned (`te_sx_gw`), on the winner, and makes the winner whom the nation's attacker attacked. The nation's own attack is in variables, which are inherited. Its embargoes are found again by the monthly pass. The Act goes with the trade law if the winner's lacks it.

## Reading the Log

`TE_SANCTIONS laid | cause_gone | lost | lost_why | for_members | land_taken | swallowed | attacked` with the countries and the date. `lost_why` follows each `lost`: `union=1` where it had joined a customs union, and the influence it has left, the lost embargo's price included. Play-test: `docs/testing/organizations-playtest.md`, items 60 to 63, 66 and 71.
