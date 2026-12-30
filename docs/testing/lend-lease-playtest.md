# Lend-Lease and arms shipments: play-test list

System: `docs/systems/mod_systems/lend_lease.md`.

## Self-checks

| Name | OK means | If BROKEN |
|---|---|---|
| `arms_shipment` | A shipment script signed still stands a month later, holding both articles | Run the probe in `probes/lend_lease_2026_12_30/`. If script can't sign one with a country at war, replace `te_sh_sign` with a payment toward the client's military goods |

## To look at

1. A donor's and a client's treasury over two months of Lend-Lease: the client pays nothing net for the goods, and the donor pays about what they cost at home.
2. After the world war's peace, no `Arms Shipment` treaty is left a month later.
3. The rule World War switched off while Lend-Lease runs: the agreements and shipments go.
4. An AI donor and an AI client over a year: neither leaves the shipments, and the donor's influence stays where it was.
