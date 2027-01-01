# Lend-Lease and arms shipments

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

Lend-Lease sends real goods to a country fighting the world war, and Send Arms ([`proxy_war.md`](proxy_war.md)) ships part of its help as
goods. Until 1.9.0 Lend-Lease was a modifier on the donor alone. Every number is a first proposal; they are in
`common/script_values/te_ll_values.txt`.

| Part | Where |
|---|---|
| Articles `te_lend_lease`, `te_arms_shipment` | `common/treaty_articles/135_lend_lease.txt` |
| Agreements (`te_ll_*`) and shipments (`te_sh_*`) | `common/scripted_effects/te_ll_effects.txt`, `common/scripted_triggers/te_ll_triggers.txt` |
| Pulse, events | `common/on_actions/te_ll_on_actions.txt`, `events/te_ll_events.txt` |
| Buttons, the event's option | `ww_lend_lease_button`, `ww_stop_lend_lease_button`, `world_war_events.20.b` |

## The agreement

`te_lend_lease` is a treaty article, so the player picks the client in the treaty designer. The donor is a major power or better outside the
war; the client is a belligerent still fighting the other side (`te_ll_can_be_client`). At most three clients. Each gives the donor +5%
prestige and 300 leverage generation against the client. It costs no influence. The article ends by itself when the client's world war ends,
the donor joins it, or the rule goes off.

The entry's button signs with up to three belligerents of one side (`te_ll_sign_up`): the largest first, those of no opposed ideology before
the rest, all of them fighting our rival or an opposed ideology and on terms with us. The Hour of Decision's second option starts with the war's
main defender. A client ruled by a player is asked (`te_ll.2`), and a refusal
keeps every AI from offering for a year (`te_ll_declined`). The Industrialists' approval for signing is given once while it lasts. The AI lends only by these two; it accepts a player's draft on the article's own
score. An AI past half its debt limit ends its agreements.

## The shipments

One treaty for each good and client: vanilla's `goods_transfer`, and `te_arms_shipment` beside it, which marks the treaty as script's own, hands
back 10 influence, `goods_transfer`'s cost before lobbies move it, and keeps the AI from leaving it. Only script can make the mark (`te_sh_sending`).

- **How much.** A third of what the client's market uses of small arms, ammunition, artillery, tanks and aeroplanes, limited by both markets' caps
  and by a fifth of what the donor's market makes, over all its clients. The five together are worth at most the budget: 1% of the donor's GDP a
  year for Lend-Lease, over all its clients, and the month's payment for Send Arms.
- **A small army.** A treaty moves at least 10. A share of 5 to 10 is sent as 10, so most small clients still get rifles; under 5, nothing.
  One already running stays down to 2.5, so an enemy hunting the convoys doesn't end it.
- **Asked by hand.** `can_create_treaty` takes no goods input, and `create_treaty` signs an order far over the caps, so `te_sh_could_ship`,
  `te_sh_want` and `te_sh_good` ask `goods_transfer`'s conditions.
- **When.** The donor's monthly pulse (`te_sh_month`) hands back the money, then signs, resizes or ends each shipment. One is replaced only when the
  wanted amount is a quarter over its own or a fifth under, so it doesn't flicker. A new agreement ships after two days (`te_ll.1`).
- **Money.** `goods_transfer` is a sale: the source buys at home and is paid what the goods fetch in the target's market. Lend-Lease hands that back
  monthly (`te_sh_hand_back`), measured by the client's `treaty_imports`, since script can't tell a frozen article. Send Arms needs no such step:
  its payment already covers it, so the backer's cost stays about what it was.
- **Send Arms** ships less for a backer of less than full weight and while the enemy hunts the convoys. Where the same donor lends to the same client,
  only Lend-Lease ships.

No route, one shared market or a customs union's junior means no goods. Lend-Lease then does nothing but bind the two; Send Arms sends money as
before. Rebels inside a country have no market, so Arm the Rebels is money only.

## Seen in game, and not

The probe (`docs/testing/probes/lend_lease_2026_12_30/`, laptop, 2026-12-30) saw script sign goods treaties with two countries at war, replace one in
the same effect, take a variable as the quantity, and the goods arrive. The sender's budget held both the purchase and the sale, at the client's
price as `te_sh_price` works it out; the client's held neither. Influence: each goods treaty took 15 from Britain,
not 10 (a lobby's clout moves an article's cost by up to half), so the mark's 10 is about right on average.

The systems themselves ran the same day (`docs/testing/probes/lend_lease_game_2026_12_30/`): the agreement, shipments by both systems, the money handed
back and the end with the world war all worked. A small Send Arms shipment ended when the Lend-Lease agreement did; since the fix it goes on (third
run, on 1.9.0). An agreement that ends in the middle of a month leaves the donor that month's receipts. Each signing, end and hand-back logs a `TE_SH` line. Self-check `arms_shipment`; list in
`docs/testing/lend-lease-playtest.md`.
