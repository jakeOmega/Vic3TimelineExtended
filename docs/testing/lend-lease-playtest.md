# Lend-Lease and arms shipments: play-test list

System: `docs/systems/mod_systems/lend_lease.md`.

## Self-checks

| Name | OK means | If BROKEN |
|---|---|---|
| `arms_shipment` | A shipment script signed still stands a month later, holding both articles | The probe in `probes/lend_lease_2026_12_30/` signed them, so look at `te_sh_could_ship` and at whether the AI left the treaty |

## To look at

1. A donor's and a client's treasury over two months of Lend-Lease: the client pays nothing net for the goods, and the donor pays about what they cost at home.
2. After the world war's peace, no `Arms Shipment` treaty is left a month later.
3. The rule World War switched off while Lend-Lease runs: the agreements and shipments go.
4. A country that lends to one side of the world war and sends arms to another war: when its last Lend-Lease agreement ends, the Send Arms shipments go on
   (they stopped in the laptop game of 2026-12-30, before the fix). `TE_SH ended` lines in `debug.log` give the reason.
5. An AI donor and an AI client over a year: neither leaves the shipments, and the donor's influence stays where it was.
