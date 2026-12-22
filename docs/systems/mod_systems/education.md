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
