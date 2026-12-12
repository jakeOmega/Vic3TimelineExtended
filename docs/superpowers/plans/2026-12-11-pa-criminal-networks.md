# Private Actors Phase 3: Criminal Networks — Implementation Plan

**Goal:** a country's one Criminal Network as a container actor of type 3 (spec § 4), as agreed in the spec's Appendix B.

**Spec:** `docs/superpowers/specs/2026-12-09-pa-subnational-criminal-corruption-design.md` § 4, § 2.3, Appendix B. Built on Phase 1 (the container host) and Phase 2 (Regional Blocs, for `te_rb_mr`).

## Global constraints

- **Identity bar (§ 2.3).** No culture, faith or homeland read in any `te_crim_` file (`test_crim_network.py`).
- **Rule parity.** Under `te_private_actors_rule` off nothing runs; the chassis's teardown and resume cover the record.
- **One network.** The country's `te_crim_net_actor` names it; only `te_crim_make` and `te_crim_end` write it.
- **Dynamic modifiers** (from step 2): one refresh site each, a state modifier from the state pulse.
- **Standing policy over events** (owner): frequent reactions come from Posture and the laws; events are rare.

## Decisions

| Item | Decision |
|---|---|
| Type | `te_pa_ca_type` 3; trigger `te_crim_is_net` |
| Prefix | `te_crim_` (`te_pa_cn_` is the concessions') |
| Ledger | 860 forms, 861 dissolves, 862 kind changes, 863 seat moves; 864 to 999 kept |
| Focus key | per-type prefix (`te_pa_crim:`) and the seat's name, so a network seated in a bloc's anchor gets its own page |
| Banned goods | `te_crim_banned_n`, generated from every good (`gen_crim_goods.py`) |

## Steps (one pull request each)

- [x] **1. Forms and shows.** Opportunity and Enforcement read yearly; forming and dissolving with hysteresis; states, seat and kind; income; the page's Why It Exists and Where It Operates; ledger 860 to 863; self-checks `crim_ban_read`, `crim_terms`.
- [x] **2. Holdings and Heat.** Rackets, Pipeline, Enforcers, Bought Officials on the strength module with their modifiers; Heat; the stage ladder; aims; Rackets on the State Card as Unlocated; ledger 864 to 871. The Map Room view moves to step 3.
- [ ] **3. Actions and verbs**, in two pull requests:
  - [x] **3a. The state's actions.** Exposure and the search for Bought Officials; Open a Task Force (Located), Prosecute, Raid, Anti-Corruption Purge; posture buttons; an AI government's use; Criminal Justice, Privacy, Intelligence and Right to Information as terms; ledger 872 to 877.
  - [x] **3b. The network's verbs and events.** Bribe Officials, Skim Firms, Contraband Surge, Money Laundering, the declared Intimidate and Assassinate; the three rare events (Power Vacuum, The Ring Exposed, A Judge Killed); ledger 878 to 883.
  - [x] **3c. The Map Room view**, moved out of 3b as its own pull request: Illicit Activity (selector 104, the spec's name), plum by the rackets, a located network's states striped orange, from marks the state pulse sets; a map button on the network's page.
- [ ] **4. Grants and petitions.** The eight privileges and eight liabilities on the grants chassis; petitions for its own privileges from Organized, once in about ten years; stall against reforms.
  - [x] **4a. The eight privileges**, all covert, with their exposure by Right to Information, the AI's Truce and Informant Network; ledger 884 to 909.
  - [x] **4b. The eight liabilities**, imposed only; ledger 910 to 925.
  - [ ] **4c. Petitions and Entitled's demand**, and the stall against reforms through Bought Officials, in two pull requests:
    - [x] **4c1. The stall and Entitled's demand** (a permanent truce, te_crim.4); ledger 926 to 930.
    - [ ] **4c2. Petitions** for its own privileges, from Organized, once in about ten years. DEFERRED by the owner (2026-12-12: "let's not even do the petitions now").
- [x] **5. The bloc links** (§ 4.4): wet states, local machine capture, allied crackdowns.

Tuning rests on the `crim_terms` self-check and an observer run: the 1836 laws come partly through scripted effects, so no offline model reproduces them yet.
