# Children's Rights and Schooling

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

## Compulsory Secondary Education (`law_compulsory_secondary_education`)

The fourth law of the base game's Children's Rights group (issue #629; design approved by the owner on 2026-12-22, first-pass numbers). `common/laws/te_childrens_rights_laws.txt`. The group sets the age people leave school and start work: 10 to 14 at a share under the child labor laws, 15 under Compulsory Primary School, 17 here.

| | Compulsory Primary School | Compulsory Secondary Education |
|---|---|---|
| Unlock | Human Rights | Public Works Programs (era 6) |
| Schools' maximum | +2 | +3 |
| Per level of schools | nothing | Science training +8%, Letters +3%, Mechanics +3%, qualifications +2% |
| Costs | nothing | schools' bureaucracy +25%, dependents' wages −10%, desired fertility −5%, work from 17 |

- **Schools' levels.** The technologies (Rationalism, Empiricism, Dialectics, Computing Machines, Digital Education, Brain-Computer Interfaces) and this law add up to exactly `MAX_INSTITUTION_INVESTMENT`, 9. Public Works Programs gave a level until this law came with it (owner: with it the law's last level would have done nothing). A technology or law that adds a level now needs another to give one up; `test_schooling_laws.py` holds the sum.
- **Work from 17** is the census type `state_school_years_add`, 2 on this law ([Demographics](demographics.md)). In the census model it takes about 7% of the workers of a developing country in 1950, 4% of an industrial one's then and of a rich one's today. It acts only under the Full Demographics setting, as the law's training lines do.
- **The institution modifier** adds to the institution's own per-level lines, but the law's page shows only the institution's, so an enactment tooltip restates the law's (as Civic Monolingualism's does).
- **Stances** (`CHILDRENS_RIGHTS_STANCES`, `ideology_modifications.py`; six in `extra_ideologies.txt`). The reformers who only approve of primary school (reformer, humanitarian, modernizer, labor movement) strongly approve, so that someone asks for the step. Employers disapprove, market liberals strongly. The Agrarian ideology, with no view of the group in the base game, disapproves of this law alone: the farms lose two years of hands.
- **AI.** No standing pull. −1000 (`te_ai_unstaffed_institution_law_weight`) until schools stand at level 5, near what Compulsory Primary School allows by era 6: below that the law brings only its bill. The literacy weight on Compulsory Primary School is off while this law is held.
- **Private Actors.** Firms rate it −1 on labor, twice Compulsory Primary School's −0.5. Law 63, numbered last (`LAWS_APPENDED`), so no number a save holds moved.
- **Base game content that names Compulsory Primary School.** Technocracy (`te_vanilla_technocracy.txt`) and the last two steps of the Egalitarian Society objective (`te_vanilla_egalitarian_society.txt`) take either law; without that, enacting this one would have ended the objective. Left alone: content that is over long before era 6 (the Paris Commune, Russia's Educational Reform, British India's Imperialism of Promise, the Modernizer Movement's start on a technology), Vargas's entry, the weights by which agitators and exiles pick ideologies, a campaign event about child labor, an achievement, and the objective's own start condition for its last step (`sg_egalitarian_society`), which still asks for Compulsory Primary School.
- **The icon** borrows Compulsory Primary School's until the next icon batch (`icon_prompts.py`).

## Schooling Amendments (`te_schooling_events`)

Three amendments to the Education System laws for the years past secondary school (issue #629; approved by the owner on 2026-12-22, first-pass numbers). All three can sit on one law.

| | Tuition-Free Higher Education | Guaranteed Places | Adult Education |
|---|---|---|---|
| Technology | Civil Rights Movement (era 7) | Knowledge Economy (era 9) | Television Broadcasting (era 7) |
| Schools law | Religious, Public | Religious, Private, Public, beside Compulsory Secondary Education | Public |
| Gives | University throughput +15%, Wealth Concentration target −5 | Letters, Science and Mechanics training +20% | adults close 4% of each skill's gap a year instead of 2%; 2 more points of Displaced Workers find work a month |
| Costs | schools' bureaucracy +15%, half a year more of school | schools' bureaucracy +30%, a year more of school | schools' bureaucracy +10% |
| Asks, else | Intelligentsia, Trade Unions | Intelligentsia, Trade Unions | Trade Unions, Intelligentsia |
| Displeased | Landowners | Industrialists | Petite Bourgeoisie |

- **Files**: `common/amendments/te_schooling_amendments.txt`; `te_schooling_triggers.txt`, `te_schooling_effects.txt` and `te_schooling_on_actions.txt` (`te_edu_*`); `events/te_schooling_events.txt`.
- **Way in** (the owner's idea): a one-time offer. `te_edu_offer`, on the country's monthly pulse, sends `.1`–`.3`, at most one a month, once `te_edu_ok_<x>` holds: the technology, a schools law that takes the amendment, no other schools law being enacted and a group that isn't marginal to ask. The event marks `te_edu_offered_<x>`.
- **Again**: a new schools law takes the old one's amendments with it, so `on_law_activated` clears the marks and each that still fits is offered anew. Enacting Compulsory Secondary Education clears Guaranteed Places' alone. An amendment refused, or accepted and later repealed, comes back at 2.5% a year (`te_edu_again_<x>`). An offer counts as a petition (`te_ap_recent_petition`), so that second chance waits five years, as the [petitions](amendments.md) do; the first offer doesn't wait for them.
- **A revolution's winner** keeps the marks. If the amendments went with the old government, the 2.5% roll brings them back.
- **Guaranteed Places stands on a law of another group.** `possible` isn't asked again once an amendment is in force, so `te_edu_amendment_upkeep` lifts it each month when Compulsory Secondary Education has gone. Everything it gives is the census's, so it needs the Full Demographics setting (`te_edu_places_fit`) and is lifted when the setting changes.
- **Parents**: Public Schools for the first and third, Compulsory Secondary Education for Guaranteed Places. A group opposes an amendment as it opposes its parent.
- **AI**: takes an offer at 2 to 1, or 4 to 1 with the sponsor in government; 2 is added to refusing when the displeased group governs. It always refuses while its bureaucracy is short.
- **Seen in game** (France, fresh 1836 game and a copy of a 1900 save, 2026-12-22): each offer arrives by itself, the figures reach the country, Guaranteed Places is lifted when its law goes, and a new schools law brings the offers back. University throughput does raise the training a University gives its state (`TE_SELF_CHECK OK university_training_throughput`, 0.350 to 0.380). `te_edu_offered_guaranteed_places` stays set while Compulsory Secondary Education is gone; enacting that law again clears it.
- **Older saves.** The amendments reach a save made before them. Compulsory Secondary Education does not (`scripting_best_practices.md`, "A Law Added to an Existing Group Can Be Missing From Older Saves").
- **Pictures**: `.2` and `.3` show interim art until `school_leavers_places` and `adult_evening_class` are drawn.
