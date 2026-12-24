# Citizenship Laws

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

Vanilla's laws in `lawgroup_citizenship` decide acceptance by culture; the mod renames and retunes them in `common/laws/modified.txt`. The laws below are the mod's own (#627; owner, 2026-12-22: "All three laws, three amendments"). Confessional Citizenship judges by faith; Service and Proprietary Citizenship set limits by social class, and an amendment brings a weaker form of each to the other laws.

A pop's acceptance is the sum of its culture lines (the citizenship law) and its faith lines (Church and State, most Minority Rights laws), kept to 0 to 100, plus its community's delta: a culture new to a state starts 40 down. From each block (heritage, language, tradition, religion) only the best line a pop fits applies, and a primary culture takes only its own line. The status steps are 20, 40, 60 and 80; the migration laws read the same figure (`pops_and_migration.md`).

## Confessional Citizenship (`law_confessional_citizenship`)

- **File:** `common/laws/te_citizenship_laws.txt`; its header has the acceptance table under Freedom of Conscience.
- **Rule:** a primary culture gives 60, any other 40 (the three language lines are all 40; heritage and tradition give 0). The state religion adds 40, a shared religious trait 0, a shared trait group −10, neither −20. These add to the Church and State law's own lines.
- **Also:** +100 authority, +50% conversion, −25% assimilation, +15% support for the civil rights movement, −3% cultural pull.
- **Conflicts:** Total Separation and State Atheism, both ways (`disallowing_laws` on each, so the consistency sweep reads it too). Every Minority Rights law but Affirmative Action allows it; enacting it turns Affirmative Action into Protection.
- **Progressiveness −25**, Cultural Citizenship's rung on the Private Actors breadth ladder.
- **Stances:** `CITIZENSHIP_STANCES` in `ideology_modifications.py`, and by hand in `extra_ideologies.txt`. The law is meant to be rare (owner, 2026-12-23: "rare/fringe"). Only those who would rule by the altar want it: theocrat, Carlist, Miguelist and integralist leaders and their movements, the churches of the Papal States, Montenegro and Oman, the Heavenly Kingdom's theocrats and, among founded religions, some societies. The Devout otherwise disapprove, since it makes officials the judges of who belongs to the church; a theocrat leading them outweighs that. The Landowners, Rural Folk, Petite Bourgeoisie and traditionalist leaders disapprove too, and so do nationalists, since it lets in any foreigner of the faith.
- **No technology.** Any country can enact it from 1836. In the first build the Devout strongly approved and traditionalists approved, and an AI-only game had 166 countries on it by 1841 and 220 of 272 by 1866, mostly under governments with a traditionalist leader. A technology would only have delayed that, and the Devout on "approve" would still have spread it, so the stances changed instead. The consistency sweep never hands it out either (`NEVER_REPLACEMENT` in `gen_law_consistency.py`): it used to give it to monarchies on Subjecthood that became republics.
- **Homelands don't count** (owner, 2026-12-22). No Colonial Affairs gives 10 acceptance in a homeland and Local Vernacular nothing, so most 1836 countries add 10 at home, and the law's `country_acceptance_homeland_add = -10` cancels it; `test_citizenship_laws.py` holds the figure to the two laws' sum. Prussia starts with Civic Monolingualism instead (`extra_history.txt`, every north German country), which takes 5 at home. So its Catholics (Brandenburg, 1836) sum to 60 + 15 shared trait under Freedom of Conscience − 1 from Discrimination + 10 − 5 − 10 = 69; the first build, before the cancellation, left them at 84, full acceptance. A country with colonies, or a language law other than Local Vernacular, goes below the header's figures at home, by up to 15.
- **A primary culture takes only its own line**, as vanilla's comment says: the language line's 40 does not come on top of the law's 60. Read in game on 2026-12-22 in Prussia, where the state-culture Catholics fell from 100 to below 75 (69 expected) within 45 days of the law (`docs/testing/probes/citizenship_confessional/README.md`).

## Service Citizenship (`law_service_citizenship`)

- **Rule:** culture counts as under Assimilatory Citizenship, then the class limits hold: soldiers, officers and spacers stand at 80 or more, every other class at 79 or less, natives included. The 79 is a first proposal the owner has seen and not ruled on.
- **Also:** +100 authority, +25% political strength for soldiers and officers, +25% attraction of soldiers' jobs, +25% assimilation.
- **Requires** General Staff (era 2). Progressiveness 0.
- **Minority Rights:** Violent Hostility and Ghettoization bar pops below 60 from the army, which would close the only road in, so neither is allowed and enacting the law moves both to Discrimination. The rest are allowed.
- **Barred** both ways with Caste System Enforced and Codified and the three Edo laws, whose classes would override it (owner, 2026-12-22).

## Proprietary Citizenship (`law_proprietary_citizenship`)

- **Rule:** the same culture lines; the upper class stands at 80 or more, the middle class at 60 or more, the lower class at 59 or less, natives included. Soldiers, officers and spacers get at least 60, and soldiers and spacers stop at 79. The 59 is a first proposal, as above. Property means profession: a rich farmer is middle class.
- **Also:** +50 authority, +10% efficiency of capitalists' investment, −3% cultural pull.
- **Requires** Corporate Charters (era 2). Progressiveness −25.
- **What 59 costs** depends on Minority Rights: under Discrimination 80% less voting power and 10% lower wages, under Protection almost nothing.
- **Barred** as Service Citizenship, and with Colonial Slavery, which can enslave anyone below 60 (`COLONIAL_SLAVERY_ACCEPTANCE_THRESHOLD`) and would reach the nation's own workers.

## Class Limits (`country_<class>_acceptance_min_add` / `_max_add`)

- **Vanilla registers the pattern** for the caste and Edo classes only; `te_social_class_modifier_types.txt` registers it for the rest. A pop's class follows its profession, so standing ends with the service or the property, and a household shares it. A game keeps no record of past service.
- **Soldiers and officers have classes of their own:** `te_soldiers_class` and `te_officers_class`, and `te_soldiers_caste` and `te_officers_caste` for Hindus where the caste hierarchy applies. `common/social_classes/00_default.txt` and `01_british_indian_caste_system.txt` replace the base game's files, so compare them after a patch. Spacers have theirs already. `test_citizenship_laws.py` holds every profession to exactly one class of each hierarchy: a pop without one can crash the game.
- **Read in game 2026-12-22** (`docs/testing/probes/citizenship_classes/`): the limits hold after 35 days for the ordinary classes and the split ones; a save made before the split loads and its soldiers and officers move over at once. A minimum beats a maximum: Brahmins, at least 80 under Caste Not Enforced, ignored a maximum of 79.
- **Both laws read in game** (Britain, 1836, 696c70eb, enacted by a test setup): every limit held about a month on, and Proprietary's still in January 1837. The castes' modifier is not among them (`docs/testing/citizenship-playtest.md`).
- **The castes' limits are a modifier, not law lines** (`te_cit_caste_*`, `te_cit_caste_sync`): held by a country with the caste hierarchy while it has the law or amendment, so that nobody else's law tooltip lists ten castes. Synced when either law comes or goes and monthly. Service takes a point off the Brahmins' minimum, which brings them to 79.
- **The caste laws repeat** for the two new castes what they say of shudras (soldiers) and kshatriyas (officers). A kshatriya engineer who becomes an officer now leaves the caste's class, so Caste System Enforced stops that (−100%, was −80%) where vanilla's qualifications run; the census's skills (`te_demog_sk_law_mult`) count the new classes with the old castes and change nothing.

## Citizenship Through Service and Citizenship by Investment

- **Citizenship Through Service** (`amendment_citizenship_through_service`): soldiers, officers and spacers stand at 60 or more. On Subjecthood and its Russian variant, Racialized, Cultural, Assimilatory and Confessional Citizenship. Armed Forces. Ways in: `extra_law_events.95`; petition `amendment_petition_events.31`, at war with soldiers below 60.
- **Citizenship by Investment** (`amendment_citizenship_by_investment`): the upper class stands at 60 or more. On the same laws without Subjecthood. Industrialists. Ways in: `extra_law_events.96`; petition `amendment_petition_events.32`, with owners below 60.
- **Later:** a Civilian Service Alternative giving bureaucrats the soldiers' standing, once Service Citizenship has been played.

## Naturalization by Residence (`amendment_naturalization_by_residence`)

- **Rule:** `state_yearly_cultural_acceptance_add = 1` on Cultural, Assimilatory, Universal or Service Citizenship. `state_yearly_cultural_acceptance_add_on_action` pays it monthly beside the engine's own decay of a new community's delta (a point a year), so 40 points close in about 20 years. It changes nothing for a culture with no delta.
- **Not on** the laws that decide by blood, race or faith.
- **Ways in:** `extra_law_events.94` in the debate pool; petition `amendment_petition_events.30` (`amendments.md`).

## What Reads a Citizenship Law

Script that lists citizenship laws, and where the mod's count:

- **Confessional, with the laws that exclude:** Minority Rights' `unlocking_laws`, the hard-line citizenship test of the decision in `extra_decisions.txt`, the courts' docket rank 2 (`te_judiciary_values.txt`), two social-tension events, the AI's reluctance to sign Minority Protection, and `te_ap_enacting_in_citizenship`.
- **Service and Proprietary:** Minority Rights' `unlocking_laws` (Cultural Assimilation, Discrimination, Protection, Affirmative Action), the courts' docket (rank 3 and 2), the same two social-tension events, `te_ap_enacting_in_citizenship`. Not the hard-line test nor Minority Protection's: a foreigner stands as under Assimilatory Citizenship.
- **Left out on purpose:** tests of blood, race or national supremacy (irredentism, fascism, decolonization's regressive test, the parties' anti-racism term, cultural exchange), and the UN human rights dossier, which reads only Ancestral Citizenship.
- **Vanilla's, not overridden:** `is_citizenship_law` (Theocracy and the like pick a successor to Sovereign Subjecthood from a governing group's preferred laws, and fall back to Cultural Citizenship), `is_abolishing_subjecthood` (five Balkan events don't fire on a move from Subjecthood to this law), `accepted_cultural_minority_*` (no minority characters are picked under it).
