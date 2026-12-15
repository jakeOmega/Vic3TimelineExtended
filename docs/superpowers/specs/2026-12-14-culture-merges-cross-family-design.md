# Culture merges: cross-family merges and new rosters

Date: 2026-12-14. Owner's request, reached in conversation: "a handful of culture merges that are gated on
ubiquitous translation technology and allow merging cultures that speak different languages together", such as
an Indian culture, a European one, or one for the world of Arabs, Berbers, Kurds, Turks and Persians. The owner
called them super-cultures, "just a descriptor, we shouldn't call it that": a player sees only "Cultural Merge:
<result>", as for every merge today.

This is a design. Nothing is built. It extends the Culture Merges system as built
(`docs/systems/mod_systems/culture_merges.md`, the original spec `2026-11-07-culture-merges-design.md` and its
carry-on design `2026-12-12-culture-merge-carry-on-design.md`). § 2 records what the owner decided, §§ 3–9 the
design, § 10 the open questions with a suggestion for each, § 11 the build order.

**Tier numbers here are the script's.** The original spec's tiers 1, 1b and 2 are the script's 1, 2 and 3. The new
cross-family tier is 4.

## 1. Why

The original spec left two things out of v1: merges across language families ("Swiss, Belgian, Canadian, Welsh into
British, Breton into French"), and a civic tier for supranational identities (Ottomanism, Habsburg, Indian, Soviet,
Swiss, Belgian, Ethiopian). `derive_tier` still raises a validation error on any culture that shares no language
family with the merge's core.

Every existing tier measures closeness by language. A translation technology removes the language barrier, and the
next measure of closeness in vanilla is the heritage group (European, South Asian, Middle Eastern...). Most of the
owner's examples fit one heritage group closely: Indian is `heritage_group_south_asian`, European is
`heritage_group_european` without its settler heritages.

The mod's game runs to 2136 (`END_DATE`), and its late eras have little that touches culture. These merges also
remove cultures late in the game, when pop counts are highest and the game is slowest.

## 2. What the owner decided (2026-12-14)

1. **A fourth tier for cross-family merges, gated on a new technology, Universal Translation** (era 11, after
   Globalization and Social Media; it was Generative AI until 2026-12-15, a production technology the society tree
   could not draw a line from). Translation is necessary, not sufficient: every gate the other tiers have still applies (hold,
   acceptance, standard of living, years together).
2. **The technology also narrows the language gap in acceptance** everywhere, for whoever researches it (§ 4).
3. **Years together count before the technology.** The owner: "if you've had a European Union for 80 years when you
   unlock the tech, you can immediately start it? Should we extend this to others?" The designer recommended every
   tier, counting from Pan-nationalism, and the owner accepted that in the summary before this spec (§ 5).
4. **A threshold shape, with no core culture.** The owner: "allow all cultures to be optional and instead have a
   number requirement". It starts when cultures making up **50% of the roster's population** qualify (owner:
   "sure!"), weighted by population rather than counted by culture, since counted by culture Russia's sphere alone
   holds most of the Baltic, Finnic, Volga and Caucasus peoples vanilla files as European (owner: "good point").
5. **Pillars by language family.** Each threshold merge names families that must each have a qualifying culture.
   The owner: "I had thought about pillar cultures but rejected it because I didn't like deciding that, say, French
   was essential to a European culture but Italian was not or something. But gating by families fixes that!"
6. **Rosters are written out**, not taken whole from a heritage group. Vanilla's European group includes 26 settler
   cultures of the Americas and South Africa, which get merges of their own.
7. **The Middle Eastern merge in the vein of the Islamic golden age**, "which included plenty of non-Muslims
   (mainly, but not exclusively, Christians and Jews)", under a name that does not name the religion. Merges never
   touch religion.
8. **The Kushitic cultures go to a Horn of Africa merge**, not the Middle Eastern one (owner: "I think so").
9. **Indigenous merges, regional.** The owner on leaving them out: "a common 'challenge' playthrough is to try to
   reclaim the Americas for Native Americans or Australia for Aboriginal Australians or similar. In general, these
   groups didn't have a lot of commonality, but opposition to colonizers/imperialists can generate a sense of shared
   identity through schismogenesis". On the regional split: "I like this much better than one for the whole of the
   Americas!" A Siberian one "just for completeness, if it is easy"; a Polynesian one "might be a nice add".
10. **Peer merges and an explicit capstone.** Two merges that share a culture without one being above the other are
    declared peers (§ 8). A pan-Asian union is a capstone of its own, and the owner suggested its start: "you need
    one of those two done first, and a majority of the people in the other group".
11. **The roster** (§ 9): tier 4 European, Indian, Middle Eastern, Horn of Africa, Pan-American, East Asian,
    Southeast Asian and West African; tier 4 small merges Canadian, Belgian, Swiss and South African (owner: "I like
    them!"); tier 3 Indic (owner: "Can we also add this as a tier 3?"), Latin American and Pan-Bantu (owner: "maybe
    we call it Pan-Bantu or something, to avoid the association"); tier 1 Pan-Mongol ("it can be a rare/challenge
    one") and Polynesian; indigenous North American, Mesoamerican, South American and Siberian; the Pan-Asian
    capstone.

## 3. Tiers and shapes

| Tier | Cultures share | Technology | Years together | Acceptance |
|---|---|---|---|---|
| 1 | language and heritage | Pan-nationalism (vanilla, era 3) | none | Full (80, lost below 75) |
| 2 | language | Mass Media (the mod's, era 6) | 30 | very high (90, lost below 85) |
| 3 | language family | Television (the mod's, era 6) | 50 | Full |
| **4** | **heritage group, or set by hand** | **Universal Translation (new, era 11)** | **50** | **Full** |

The indigenous merges (§ 9.5) take tier 4's rules with tier 2's technology and years: their shared identities formed
in the 20th century, through a colonial common language and shared struggle, not through translation. That is a
merge-level override, `Merge.tech_tier`.

A merge has one of three **shapes**:

- **Core and optional**, as every merge has today: each core culture held at 60%, accepted and within the
  standard-of-living gap; optional cultures join where they qualify. The small tier 4 merges (§ 9.2), Indic and the
  tier 1 additions use it.
- **Threshold** (new, § 7): a roster with no core, pillars and a population threshold. The large merges use it,
  whatever their tier: Pan-Bantu and Latin American at tier 3, the large tier 4 merges and the indigenous ones.
- **Capstone** (new, § 8): two peer merges as its pillars. Only Pan-Asian.

## 4. Universal Translation

- `universal_translation`, era 11, category society, unlocked by Globalization and Social Media (era 9; Generative AI until 2026-12-15), and it unlocks the Ubiquitous Translation language law (Machine Learning until then). Real-time translation in
  every earpiece and on every screen, cheap enough that the language a person was raised in stops deciding whom they
  can work, study or argue with. It opens tier 4.
- **Modifier:** `country_acceptance_no_shared_language_trait_add = 10` and
  `country_acceptance_shared_language_trait_group_add = 5`. The citizenship laws set the ladder today
  (`common/laws/modified.txt`, shared language / shared family / neither):

  | Law | Today | With the technology |
  |---|---|---|
  | Multicultural | 80 / 70 / 60 | 80 / 75 / 70 |
  | Cultural Exclusion | 60 / 50 / 40 | 60 / 55 / 50 |
  | National Supremacy | 50 / 35 / 20 | 50 / 40 / 30 |
  | Racial Segregation | 30 / 25 / 20 | 30 / 30 / 30 |
  | Ethnostate | 15 / 5 / 0 | 15 / 10 / 10 |
  | Subjecthood | 20 / 15 / 0 | 20 / 20 / 10 |
  | Official Nationality | 10 / 5 / 5 | 10 / 10 / 15 |

  The figures under Official Nationality and Racial Segregation would invert or flatten the ladder. The builder
  either accepts that (the shared-language term still separates the cultures) or caps the two additions so the
  column never inverts; § 10 Q6.
- It also offsets a cost of the tier: a tier 4 result speaks a language in a family of its own (§ 6), so it shares
  no language family with anyone outside its merge.
- The nine `country_acceptance_*` types carry the `cultural_acceptance` tag, which phases a law's change in through
  cultural community deltas. Whether a technology's modifier phases in the same way is unread; either is fine.
- An icon through the image pipeline, the technology's loc, an AI weight, and a row in the player guide.

## 5. Counting years before the technology

- **Today** a merge's census runs only while some country is a candidate (`te_cmg_<m>_census_wanted`), and
  candidacy (`te_cmg_<m>_is_candidate`) requires the start tier's technology. So a tier 3 merge's 50 years start at
  Television. The part census itself never reads the technology (`te_cm_census_part`).
- **The change:** `is_candidate` asks for Pan-nationalism (`te_cm_tier_tech_1`) for every merge. The tier's
  technology stays in `can_start`, in `can_join` and in carrying a complete merge on. A merge's counters then run from
  Pan-nationalism while the hold and acceptance gates hold, and never reset, as now.
- **The entry shows from then,** with the technology as an unchecked line and the years so far, which answers the
  owner's 2026-11-18 complaint that "it is not clear if I have 1 or 29 more years".
- **The existing merges move too.** Anglophone, Latin, Pan-Slavic, Pan-Turkic, Pan-Malay and East African count from
  Pan-nationalism. A long-standing empire that held and fully accepted the cultures can start them the day the
  technology lands, and the AI starts any merge it can (`ai_chance = 100`). In practice Full Acceptance before the
  multicultural laws is rare, so most counters will start in the 20th century.
- **Old saves:** counting starts at the next census. No backfill.
- **Cost:** more merges are censused for longer. The threshold merges' candidate test (§ 7) keeps their census to
  countries that could reach the threshold. The play-test list's § Cost gets a row.

## 6. Tier 4

- **Derived tier:** `derive_tier` returns 4 where a culture shares the merge's heritage group but no language family.
  Anything else is a validation error unless set by hand (`tier=4` on the culture, with a reason in the roster).
  Hand-set cultures in § 9: into Middle Eastern, Armenian (Persianate tradition), Sudanese and Haratin (already in
  the Arab merge) and Tatar, Bashkir, Crimean Tatar and Caucasian Turk (already in Pan-Turkic); into Indian, the
  Tibeto-Burman peoples of northeast India and Pathan; into East Asian, Vietnamese, Zhuang and Manchu (Sinosphere
  tradition); into Pan-American, the Afro-American cultures; into South African, Boer. A shared vanilla tradition, or
  an existing merge that already joins the culture to the others, is the preferred justification.
- **A threshold merge has one tier, the merge's**, and every culture joins on its conditions. Per-culture tiers stay
  for the core-and-optional shape *(designer's call: with no core there is nothing to measure each culture against)*.
- **The result's heritage:** `heritage_cm_<m>` in the lead culture's heritage group (R16's rule: minted only where the
  cultures share no heritage).
- **The result's language:** `language_cm_<m>` in a new family, `language_group_cm_<m>`, with its loc. Borrowing the
  lead's family would make "European" a Romance language. Vanilla's families are bare strings on the trait, but no one
  has read a family with no vanilla member in game, so it gets a self-check
  (`cu:cm_<m> = { has_discrimination_trait_group = language_group_cm_<m> }`, and a pop of a vanilla culture in the
  same country to show the family is not shared), with the lead's family as the fallback.
- **Acceptance, hold, standard of living:** as tier 3. Full Acceptance; hold opens at 60% and closes below 50%; the
  gap opens below 3 and closes above 4. Full Acceptance across families means a multicultural law in practice, which
  is the right picture.
- **Game rule:** a second rule, *Cross-Family Culture Merges*, on by default, so a player can keep the merges of
  related cultures without these; § 10 Q7. Off pauses the tier 4 and indigenous merges as `culture_merges_rule` off
  pauses every merge.

## 7. The threshold shape

- **Roster:** a list of vanilla cultures. The generator builds a slot for each, with every result the culture can
  switch into below this merge as an alternative (`successors_of`), and folds cultures that share a lower result into
  one slot, as Latin's Platinean slot does for Argentine and Uruguayan. So a European roster that lists Corsican
  accepts `cm_italian` and `cm_latin` there.
- **A culture qualifies** when, for the starter's sphere: its hold gate is on, it is accepted, it has its years
  together, it is available (not in another running merge, not switched elsewhere), and its standard of living is
  within 3 of the reference (closes past 4). The reference is the population-weighted average of the cultures that
  pass hold and acceptance *(designer's call: against the best-off culture, as optional cultures are measured today,
  a small rich culture such as Icelandic would set the bar for everyone)*. A culture better off than the reference
  always passes.
- **Start:** the rule; the result exists; a roster culture or the result is a primary culture; the tier's
  technology; the cultures that qualify hold at least **50%** of the roster's homeland population (the sum of the
  census's `te_cm_home_<c>` over qualifying slots, against the sum over every slot); **every pillar is met**; any
  standing gate; the merge not complete and its result not switched.
- **A pillar** is a trait group: a language family for tier 4, a language or a heritage where the merge shares one
  family (Latin American's pillars are Hispanophone and Lusophone, Pan-Bantu's are four Bantu heritages). A pillar is
  met when its qualifying cultures hold at least **a quarter** of that pillar's population in the roster *(designer's
  proposal, § 10 Q4: with "one qualifying culture", Ashkenazi, who speak a Germanic language, would carry European's
  Germanic pillar for whoever holds their homeland)*.
- **Founders:** every culture that qualifies at the start joins then and is recorded
  (`te_cm_founder_<m>_<c>`). The merge is complete (state 2) once every founder has switched. Later cultures join at
  the census as optional cultures do today, and the starter's gold outcome waits for them too (R5).
- **Running:** each joined culture converts on its own gates. The whole merge stalls (keeping its progress) while
  the joined and switched cultures fall below 40% of the roster's population or a pillar is lost, and resumes at 50%
  with every pillar *(designer's proposal, § 10 Q5)*.
- **Lead culture:** named in the roster, it supplies what one culture must: religion, graphics, name format, seal and
  assimilation rate. Ethnicities are the roster's, weighted by 1836 population and trimmed to the largest few; name
  lists come from every culture, as now *(designer's proposal: a European culture drawn with one ethnicity would look
  wrong)*.
- **Candidate test:** a country is a candidate only where its sphere's total population is at least 30% of the
  roster's homeland population (60% hold of 50% of the roster), a cheap check that keeps the census to countries that
  could start the merge. Without it every European country would census 67 cultures a year.
- **The entry:** the share that qualifies against 50%, each pillar met or not, and rows only for cultures whose
  homeland the sphere holds some of. Today's one-row-per-optional-culture list would run to 67 rows for European.
- **Not restated:** the government-type restatement (`ledger.restated_government_types`) needs every core culture
  named, and a threshold merge has none, so no ruler title is restated.

## 8. Peers and the capstone

- **Today** every culture two merges share sits in a lower and a higher merge, and the lower merge's result stands in
  for it in the higher one (the roster docstring in `culture_merges_config.py`, `RepresentationTest`).
- **Peers** share a culture with neither above the other: East Asian and Southeast Asian share Vietnamese and Zhuang.
  Under today's rule each would treat the other as lower, and whichever finished second would take the other's whole
  result through one minor slot.
- **The rule:** peers are declared in the roster, `validate` refuses a shared culture between two merges that are
  neither lower and higher nor declared peers, and a peer's result never stands in for the shared culture. The first
  merge to join the culture keeps it (`te_cm_in_<c>`); the other loses it.
- **The peer pairs in § 9:** East Asian and Southeast Asian (Vietnamese, Zhuang); Indian and Southeast Asian
  (Manipuri, Lushai, Naga); European and Middle Eastern (Armenian); European and Pan-American (the Anglophone result,
  whose homelands span the Atlantic); West African and Pan-Bantu (Tiv, Fang); Pan-Bantu and South African (the Nguni
  cultures, Sotho, Tswana); Canadian and Anglophone (Anglo-Canadian); Belgian and Dutch (Flemish); Belgian and French
  (Walloon); Swiss and German (Alemannic).
- **A capstone** has two peer merges as its pillars. **Pan-Asian** (`cm_pan_asian`) over East Asian and Southeast
  Asian starts, on the owner's suggestion, when one of the two is complete and, in the starter's sphere, cultures
  making up at least half of the other's roster population qualify (the other's result counts as one culture if it
  is complete; while it runs, its cultures are taken and the capstone waits). A starter has either result as a
  primary culture. Tier 4 technology and years.
- **Chain depth reaches four** (Javan → Indonesian → Pan-Malay → Southeast Asian → Pan-Asian). The code that follows
  chains (fervor copy order, homeland removal, `te_cmg_resolve_switched_result`, formable injection) needs tests at
  that depth.
- The same shape could later give a Pan-African merge over West African, Horn of Africa and Pan-Bantu, or an Atlantic
  one over European and Pan-American. Not proposed.

## 9. The merges

Counts are vanilla cultures, from `vanilla_parsed/` (1.15.3). "Stand-ins" are the existing merges whose results take
their cultures' places. Suggested names are in quotes; § 10 Q1 lists the ones still open.

### 9.1 Tier 4, threshold

| Merge | Roster | Pillars | Stand-ins | Likely starter |
|---|---|---|---|---|
| "European" | 67: the European heritage group without its settler heritages (Latin American, North American and African settlers), Australian, and the four Pan-Turkic cultures of European heritage (Tatar, Bashkir, Crimean Tatar, Caucasian Turk), which go with Middle Eastern. Romance 15, Germanic 13, Slavic 12, Uralic 9, Celtic 4, Baltic 2, seven Caucasus peoples (Georgian, Armenian, Ossetian, Dagestani, Chechen, Abkhazian, Circassian), and Albanian, Greek, Maltese, Basque and Chuvash | Romance, Germanic, Slavic | German, Italian, Latin, French, British, Anglophone, Dutch, Scandinavian, Finnish, Hungarian, East Slavic, Czechoslovak, Yugoslav, Pan-Slavic, Belgian, Swiss | the leader of an EU-like bloc |
| "Indian" | 29: the South Asian heritage group (25), with Manipuri, Lushai, Naga (Southeast Asian heritage, homelands in India) and Pathan (Iranian heritage, Hindustani-speaking, homeland in India) by hand. Indo-Aryan 21, Dravidian 5, Tibeto-Burman 3 | Indo-Aryan, Dravidian | Indic, Hindustani, Dravidian | India |
| Middle Eastern (name open) | 32: the Middle Eastern and Central Asian heritage groups without Pathan; by hand, Armenian (Persianate tradition), Sudanese and Haratin (Arabic-speaking, already in the Arab merge), and the four Pan-Turkic cultures of European heritage. Semitic 9 (with Assyrian), Iranic 8 (with Kurdish), Turkic 11, Berber 2, Armenian, Sephardic | Semitic, Iranic, Turkic | Arab, Persian, Oghuz Turkic, Pan-Turkic | a bloc from the Maghreb to Iran |
| Horn of Africa (name open) | 7: Amhara, Tigray (Semitic); Oromo, Afar, Sidama, Beja (Kushitic, Abyssinian heritage); Somali (Kushitic, its own heritage) | Semitic, Kushitic | none | Ethiopia |
| "Pan-American" | 30: the Latin American and North American settler heritages (25), with the five Afro-American cultures (Afro-American, Afro-Caribbean, Afro-Caribeño, Afro-Brazilian, Afro-Antillean) by hand | Germanic, Romance | Latin American, American, Anglophone, Canadian, Andean, Gran Colombian, Platine, Brazilian | a US-led bloc that includes Mexico |
| "East Asian" | 12: Han, Hakka, Min, Yue, Japanese, Ryukyuan, Korean, Miao, Yi; by hand, Vietnamese, Zhuang and Manchu (Sinosphere tradition). Tibetan is left out, as the original spec left China's "Five Races" out *(designer's call, § 10 Q9)*; Uighur goes with Middle Eastern through Pan-Turkic | Sinitic, Japonic, Koreanic | Chinese (into Han), Japanese | an East Asian bloc; no single country fills all three pillars |
| "Southeast Asian" | 31: the Southeast Asian heritage group. Austronesian 15, Tibeto-Burman 6, Austroasiatic 4, Daic 4, and the two Spanish-speaking Filipino cultures | Austronesian, Daic, Austroasiatic | Indonesian, Filipino, Pan-Malay | an ASEAN-like bloc led by Indonesia |
| "West African" | 25: the Guinean and Sahelian heritages. Volta-Niger 5, Mande 3, Chadic 1 (Hausa), and Kwa, Kru, Gur, Senegambian, Senufic, Songhai, Saharan, Central Sudanic, Benue-Congo, Mal, and Tiv and Fang (Bantu) | Volta-Niger, Mande, Chadic | none | an ECOWAS-like bloc; Nigeria is about half the population, and the Mande pillar keeps it regional |

### 9.2 Tier 4, core and optional

| Merge | Core | Optional | Notes |
|---|---|---|---|
| "Canadian" | Anglo-Canadian, Franco-Canadian | none | peer of Anglophone; a stand-in for Pan-American |
| "Belgian" | Flemish, Walloon | none | peer of Dutch and French; a stand-in for European |
| "Swiss" | Alemannic, Francoprovençal | none | peer of German; both share vanilla's Helvetic tradition, so the result carries it (R13); a stand-in for European |
| "South African" | the Nguni cultures (or the Greater Nguni result), Sotho, Tswana, Boer | Griqua, Khoisan | Boer is set by hand (European heritage group). Its acceptance gate, a Boer-led country fully accepting Black South Africans, is the post-apartheid condition itself. Peer of Pan-Bantu |

### 9.3 Tier 3

| Merge | Shape | Cultures | Notes |
|---|---|---|---|
| "Indic" | core and optional | core: Hindustani (the Hindustani merge as a component), Bihari, Marathi, Gujarati, Rajput, Oriya; optional: Bengali, Panjabi, Sindhi, Assamese, Kashmiri, Kho, Nepali, Pahari, Sinhala, Deccani, Pathan | Bengali, Panjabi and Sindhi are optional because partition puts most of their people outside India: as core cultures they would hold up a post-partition India, as Walloon held up France. A new culture, not Hindustani absorbing everyone, which after the Bengali Language Movement and the anti-Hindi agitations would read as Hindi imposition. Not "Indo-Aryan": "Aryan" in a culture's name reads as the 20th-century racial term. "Indic" is vanilla's own word in three of its eight Indo-Aryan languages (`language_southern_indic`, `_northwestern_indic`, `_western_indic`) |
| "Latin American" | threshold | 20: the Latin American settler heritage (15 Hispanophone, 5 Lusophone); pillars Hispanophone, Lusophone; stand-ins Andean, Gran Colombian, Platine, Brazilian | Platinean (and Platine), Argentine, Uruguayan and Chilean leave Latin's optional list, so Latin is Europe's Romance cultures and Romanian, and the Americas go through Latin American (§ 10 Q8) |
| "Pan-Bantu" | threshold | 31: every culture speaking a Bantu language; pillars the Congolese (6), Eastern Bantu (12), Southern Bantu (8) and Southwestern Bantu (3) heritages; Tiv and Fang (Guinean heritage) besides; stand-ins East African, Greater Nguni | Central African states founded the International Centre for Bantu Civilizations in Libreville in 1983. "Pan-Bantu" after the owner, since apartheid made "Bantu" the official word for Black South Africans |

### 9.4 Tier 1

| Merge | Cultures | Notes |
|---|---|---|
| Pan-Mongol (absorbs into Mongol) | core Mongol, Buryat; optional Kalmyk | Buryat is tier 3 by its traits (a different Mongolic language) and set to tier 1 by hand, as Mazanderani was, since it is often counted a dialect of Mongolian. An absorb merge needs a second core culture to complete (its own result never joins), and Buryat's homeland is in Russia, so Mongolia starts it only once it holds Buryatia: the Pan-Mongolist programme of 1911, and a challenge merge (owner) |
| Polynesian (absorbs into Polynesian) | core Polynesian, Hawaiian; optional Māori | Polynesian, Hawaiian and Māori share a language and a heritage. A revival merge for a Pacific challenge run |

### 9.5 Indigenous (tier 4 rules, tier 2's technology and years)

A merge can only be started by a country with one of its cultures as a primary culture, so only an indigenous-led
country can start these, never a settler state. Vanilla already makes Aboriginal Australians one culture
(`aborigine`), so Australia needs no merge.

| Merge | Roster | Pillars | Notes |
|---|---|---|---|
| North American (name open) | 20: the Plains, Eastern Woodlands, Subarctic, Southwest, Great Basin, Plateau, Northwest Coast, Californian and Circumpolar heritages | Algic (Algonquian, Cree), Siouan (Siouan, Dakota), Iroquoian (Iroquoian, Cherokee): roughly the geography of Tecumseh's confederacy | Comanche, Apache, Navajo and the rest qualify like any other culture; Métis (a Romance language in vanilla, Subarctic heritage) is in by heritage |
| "Mesoamerican" | 5: Nahua, Maya, Zapotec, Mixtec, Tarascan | Uto-Aztecan, Mayan, Oto-Manguean | the Pan-Maya movement is the nearest modern parallel |
| South American (name open) | 10: Quechua, Aymara, Muisca (Andean), Amazonian, Tupinambá, Guaraní, Patagonian, Guajiro, Miskito, Cariban | Quechuan, Tupian *(designer's proposal)* | |
| "Siberian" | 5: Yakut, Tuvan, Evenki, Chukchi, Ugrian (the Siberian heritage) | Turkic, Tungusic | Russia cannot start it, since no Siberian culture is a Russian primary culture. The nearest modern parallel is the association of the small-numbered indigenous peoples of the North (1990) |

### 9.6 Capstone

Pan-Asian, over East Asian and Southeast Asian (§ 8).

## 10. Open questions, with a suggestion for each

1. **Names.**
   - Middle Eastern: *suggest "Middle Eastern"*, plain and geographic, though a stretch for Central Asia. The
     alternatives are "West Asian" (leaves out the Maghreb) and "Islamicate", Marshall Hodgson's term for exactly the
     golden-age sense (the culture of societies where Muslims ruled, non-Muslims included), which most players would
     still read as religious. The golden age goes in the text either way: the Abbasid translation movement at
     Baghdad's House of Wisdom, carried largely by Syriac Christian translators such as Hunayn ibn Ishaq, is the
     obvious theme for a merge gated on translation, and Assyrians and Sephardim are in the roster.
   - Horn of Africa: *suggest "Ethiopian"*, the original spec's civic-tier word and an old name for the region, though
     heavy for Somalis and Eritreans; the alternative is "Horn African".
   - North American indigenous: *suggest "Native American"*; alternatives "First Nations" (Canada's usage) and
     "Turtle Islander" (activists' pan-indigenous name, an awkward demonym). Not "Indian", which the South Asian merge
     takes and which is pejorative in Spanish as "indio".
   - South American indigenous: *suggest "Native South American"*; the alternative "Abya Yalan" takes the
     pan-indigenous movements' name since the 1990s, but that names the whole of the Americas.
   - The rest as in § 9: European, Indian, Indic, Pan-American, Latin American, East Asian, Southeast Asian, West
     African, Pan-Bantu, Canadian, Belgian, Swiss, South African, Mesoamerican, Siberian, Pan-Asian.
2. **The indigenous merges' technology.** *Suggest Mass Media, with 30 years together*, as in § 3. The alternative is
   Universal Translation for uniformity, which puts the reward about a century after the real movements.
3. **Build the Pan-Asian capstone?** *Suggest yes, last.*
4. **How strong a pillar must be.** *Suggest a quarter of the pillar's roster population* (§ 7). The alternative, one
   qualifying culture, is simpler and lets one small culture carry a family.
5. **When a running threshold merge stalls.** *Suggest below 40% of the roster or a pillar lost, resuming at 50% with
   every pillar* (§ 7). The alternative is no whole-merge stall at all: every culture on its own gates.
6. **Universal Translation's figures.** *Suggest +10 for no shared language and +5 for a shared family, capped where
   they would invert a law's ladder* (§ 4).
7. **A game rule of their own.** *Suggest yes, on by default*, so a player can keep the merges of related cultures
   without the cross-family ones (§ 6).
8. **The Americas leave Latin.** *Suggest yes* (§ 9.3): Latin keeps Europe's Romance cultures and Romanian, and
   Latin American takes Platine, Argentine, Uruguayan and Chilean.
9. **Tibetan in East Asian.** *Suggest out*, following the original spec's call on China's "Five Races".
10. **Formable injection of the new results.** Today every new result is injected into the vanilla formables whose
    lists name one of its cultures, so the European result would join the culture list of nearly every European
    formable: a European country would pass every European formable's culture requirement, with the states
    requirement still binding. *Suggest injecting as today*: without it a country whose cultures have all switched
    into European could form nothing.

## 11. Build order

Each step a PR of its own, with its tests, docs and player-guide changes.

1. **Universal Translation** (§ 4). Independent of the rest.
2. **Counting from Pan-nationalism** for every tier (§ 5).
3. **Pan-Mongol and Polynesian** (§ 9.4): roster entries and one hand-set tier, no new machinery.
4. **Tier 4 machinery** (§ 6: derived tier, minted family and its self-check, the rule) **and peers** (§ 8), with the
   four small merges (§ 9.2) as its first users.
5. **The threshold shape** (§ 7), with Latin American and Pan-Bantu, and Indic (core and optional, needed before
   Indian).
6. **The eight tier 4 threshold merges** (§ 9.1).
7. **The indigenous merges** (§ 9.5, `Merge.tech_tier`).
8. **The capstone** and Pan-Asian (§ 8).

## 12. Costs and risks

- **Scripted effects:** the merge effects are shared and called with arguments, so new merges add almost none
  (`preflight.py`'s `effect-count` guards the budget). Generated triggers and script values grow by a few hundred
  slots' worth; triggers have no ceiling.
- **Mod references to merged cultures:** `test_culture_merge_mod_refs.py` asks every mod reference to a culture to
  name its successors too, or carry a `REVIEWED` comment. The new results are successors of nearly every culture, so
  the 25 references it settled when the merges were built each need a second look in step 6.
- **Census cost:** every threshold merge walks its whole roster once a year once a candidate exists, and § 5 makes
  candidates exist earlier. The candidate test (§ 7) is the guard; the play-test list measures it.
- **Old saves:** a save begun before a new culture existed has no object for it, and the `exists = cu:<r>` guard
  keeps those merges from starting. The § 5 change applies to old saves.
- **Content that goes dark:** a culture that switches leaves the primary cultures once nothing holds it (the ledger's
  1936 window and running journal entries). By the era these merges run, that is mostly the mod's own content.
- **Self-checks:** the minted language family (§ 6); whether Universal Translation's modifier phases in (§ 4).
- **Play-test list:** the counters running from Pan-nationalism, a European start in an EU-like bloc, the peer rule
  on Vietnamese, the threshold entry's rows, the census cost.
