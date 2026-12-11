# Regional Blocs: eight privileges and eight liabilities

**Status:** design, 2026-12-11 (Claude, overnight; owner's review pending).
**Ask (owner, 2026-12-11):** "extend the regional bloc liability and privilege options to 8 each, like the other actor
types. We have 5 privileges and 4 liabilities now. An agent could be set to brainstorm on this."
**Builds on:** `docs/systems/mod_systems/private_actors.md` § Regional Blocs (slices c3a and c3b), the grants chassis
(`2026-12-07-pa-privileges-design.md`) and the grant picker (`2026-12-08-pa-grant-picker-design.md`).

## What the eight already do

| Grant | Side | Holding it moves | Other lever |
| --- | --- | --- | --- |
| Fiscal Autonomy | privilege | Administration +15 | its states' tax −10%; answers Fiscal Share |
| Block Grants | privilege | Board +20 | 1% of its states' GDP a year; answers Regional Development |
| Regulatory Carve-Out | privilege | Administration +10 | answers Policy Alignment |
| Regional Veto | privilege | Caucus +20 | Regional Leverage +10; answers Autonomy; the one a unitary lobby may hold |
| Local Police Control | privilege | Guard +20 | the Guard's calm ×1.5 |
| Interstate Commerce Preemption | liability | Board −15 | |
| Revenue Clawback | liability | Administration −15 | its states' tax +5% |
| Conditional Grants | liability | | Regional Leverage −10; no Non-Compliance |
| Federal Receivership | liability | every ceiling 0 | ends Non-Compliance |

The gaps: no privilege speaks to a **unitary** country's lobby beyond the Veto (the soft-caps default says a ban should
be a steep penalty with a way in), none to the region's **economy**, and none to its place **in government**. On the
liability side nothing restrains the **Caucus** or the **State Guard** short of Receivership, nothing takes the
**Administration** away from the region's own people, and nothing shifts **cost** onto the region.

## Brainstorm

Privileges considered: Home Rule Charter; Special Economic Zone; Regional Affairs Ministry (a seat in cabinet);
Regional Courts (its own supreme court); Resource Royalties; Cultural and Schooling Autonomy; Internal Improvements
(public works); Revenue-Sharing Formula; Regional Militia Command.

Liabilities considered: Reapportionment (redrawn seats); Appointed Governors (prefects); Guard Federalization;
Unfunded Mandates; Loyalty Oaths; Internal Customs Levy; Language Mandate; Court Stripping.

Set aside: Cultural and Schooling Autonomy and the Language Mandate (they would act on a culture, which the identity
bar, spec § 2.3, keeps out of every mechanic); Internal Improvements and the Revenue-Sharing Formula (the regional bloc
spending thread's ground, and Block Grants already pays money); Resource Royalties and the Internal Customs Levy (a
second Fiscal Autonomy and a second Clawback); Regional Militia Command (a second Local Police Control); Regional Courts
and Court Stripping (they belong with the Constitutional Challenge court cases the plan keeps for later); Loyalty Oaths
(an organization's grant in all but name).

## The picks

### Privileges (three new: eight)

- **Home Rule Charter** (`hrc`, weight 2, 50 authority). The region gets an elected assembly of its own. The soft cap
  for a unitary country: its lobby may hold its Regional Administration (ceiling at the unitary third, `h_unitary`) as
  well as its Caucus, and its cooperation relieves the drag as a federal bloc's does (its own share only). Under a
  federal or devolved law it adds Administration +10. Answers Jurisdictional Autonomy beside the Veto. Never beside
  Appointed Governors.
- **Special Economic Zone** (`sez`, weight 1, 25 authority and 0.5 bureaucracy). The region's states take investment on
  easier terms: construction +10% in its member states (`te_rb_pv_sez_states`), Board +10.
  Answers Regional Development beside Block Grants. The Industrialists like it; nothing resents it.
- **Regional Affairs Ministry** (`min`, weight 1, 50 authority). A cabinet seat for the region. Its cooperation +0.15,
  its Standing's anchor +10, its Grievance fades twice as fast, Caucus +5.

### Liabilities (four new: eight)

- **Reapportionment** (`rap`, weight 1, 50 authority). Its seats are redrawn: Caucus −20, Regional Leverage −5. Never
  beside the Regional Veto.
- **Appointed Governors** (`apg`, weight 1, 50 authority). The capital names its governors: Administration −15,
  Regional Leverage −10 (kept at −10 to −15 so the spending thread's Regional Commissioner directive can stack or give
  way), its cooperation's Administration term counts nothing. Never beside a Home Rule Charter.
- **Guard Federalization** (`gfd`, weight 1, 25 authority). Its Guard answers to the capital: Guard −20, and Federal
  Enforcement against it costs no more for its Guard. Never beside Local Police Control.
- **Unfunded Mandates** (`ufm`, weight 1, 0.5 bureaucracy given back). National programs the region must pay for: its
  income halved, and the country gets half an institution level's bureaucracy back (a negative bureaucracy upkeep, as
  Delegated Administration's). The spending thread counts it on the pays-in side.

Each liability is imposed only, at Grievance +1 and Favor's hostile action, Burden's Grievance at the bloc's turn, as
the four before it. Each privilege is granted from the picker as the five before it, revoked at Grievance and Favor.

## Open questions for the owner

1. Home Rule Charter's relief under Unitary State: the bloc's own share only, as written, or a smaller fraction?
2. Special Economic Zone's figures (construction +10% in its states, as built) are a first guess; a throughput term was left out to keep it from overlapping the Development Board.
3. Should the AI grant Home Rule to a unitary lobby pressing Autonomy, as it grants the aim's privilege today?
