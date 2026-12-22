# Citizenship Laws

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

Vanilla's laws in `lawgroup_citizenship` decide acceptance by culture; the mod renames and retunes them in `common/laws/modified.txt`. The laws below are the mod's own (#627; owner, 2026-12-22: "All three laws, three amendments"). Built: Confessional Citizenship and Naturalization by Residence. To come, after an in-game test of per-class acceptance limits: Service and Proprietary Citizenship, with an amendment each.

A pop's acceptance is the sum of its culture lines (the citizenship law) and its faith lines (Church and State, most Minority Rights laws), kept to 0 to 100, plus its community's delta: a culture new to a state starts 40 down. From each block (heritage, language, tradition, religion) only the best line a pop fits applies, and a primary culture takes only its own line. The status steps are 20, 40, 60 and 80; the migration laws read the same figure (`pops_and_migration.md`).

## Confessional Citizenship (`law_confessional_citizenship`)

- **File:** `common/laws/te_citizenship_laws.txt`; its header has the acceptance table under Freedom of Conscience.
- **Rule:** a primary culture gives 60, any other 40 (the three language lines are all 40; heritage and tradition give 0). The state religion adds 40, a shared religious trait 0, a shared trait group −10, neither −20. These add to the Church and State law's own lines.
- **Also:** +100 authority, +50% conversion, −25% assimilation, +15% support for the civil rights movement, −3% cultural pull.
- **Conflicts:** Total Separation and State Atheism, both ways (`disallowing_laws` on each, so the consistency sweep reads it too). Every Minority Rights law but Affirmative Action allows it; enacting it turns Affirmative Action into Protection.
- **Progressiveness −25**, Cultural Citizenship's rung on the Private Actors breadth ladder.
- **Stances:** `CITIZENSHIP_STANCES` in `ideology_modifications.py`, and by hand in `extra_ideologies.txt`. The moralist ideologies of the Devout had no citizenship block, so theirs is neutral on vanilla's laws: the Devout want this law and are indifferent among the rest. Nationalists disapprove, since it lets in any foreigner of the faith.
- **No technology.** Any country can enact it from 1836, so watch in an AI-only game how many do.
- **Homelands don't count** (owner, 2026-12-22). No Colonial Affairs gives 10 acceptance in a homeland and Local Vernacular nothing, so most 1836 countries add 10 at home, and the law's `country_acceptance_homeland_add = -10` cancels it; `test_citizenship_laws.py` holds the figure to the two laws' sum. Prussia starts with Civic Monolingualism instead (`extra_history.txt`, every north German country), which takes 5 at home. So its Catholics (Brandenburg, 1836) sum to 60 + 15 shared trait under Freedom of Conscience − 1 from Discrimination + 10 − 5 − 10 = 69; the first build, before the cancellation, left them at 84, full acceptance. A country with colonies, or a language law other than Local Vernacular, goes below the header's figures at home, by up to 15.
- **Unverified:** whether a primary culture takes only its own line, as vanilla's comment says. If the language line's 40 came on top, the sum would reach the cap of 100. The first play-test (2026-12-22) read 80 or more, from before the homeland line, which fits both 84 and 100. `TE_SELF_CHECK confessional_primary` tells them apart (`docs/testing/citizenship-playtest.md`).

## Naturalization by Residence (`amendment_naturalization_by_residence`)

- **Rule:** `state_yearly_cultural_acceptance_add = 1` on Cultural, Assimilatory or Universal Citizenship. `state_yearly_cultural_acceptance_add_on_action` pays it monthly beside the engine's own decay of a new community's delta (a point a year), so 40 points close in about 20 years. It changes nothing for a culture with no delta.
- **Not on** the laws that decide by blood, race or faith.
- **Ways in:** `extra_law_events.93` in the debate pool; petition `amendment_petition_events.29` (`amendments.md`).

## What Reads a Citizenship Law

Script that lists citizenship laws, and where Confessional Citizenship counts:

- **With the laws that exclude:** Minority Rights' `unlocking_laws`, the hard-line citizenship test of the decision in `extra_decisions.txt`, the courts' docket rank 2 (`te_judiciary_values.txt`), two social-tension events, the AI's reluctance to sign Minority Protection, and `te_ap_enacting_in_citizenship`.
- **Left out on purpose:** tests of blood, race or national supremacy (irredentism, fascism, decolonization's regressive test, the parties' anti-racism term, cultural exchange), and the UN human rights dossier, which reads only Ancestral Citizenship.
- **Vanilla's, not overridden:** `is_citizenship_law` (Theocracy and the like pick a successor to Sovereign Subjecthood from a governing group's preferred laws, and fall back to Cultural Citizenship), `is_abolishing_subjecthood` (five Balkan events don't fire on a move from Subjecthood to this law), `accepted_cultural_minority_*` (no minority characters are picked under it).
