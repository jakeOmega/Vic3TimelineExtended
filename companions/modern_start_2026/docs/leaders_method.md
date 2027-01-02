# How the 2026 leaders are chosen

The rules behind `data/leaders/`. Real people appear only as names, offices and game traits. No event, decision or line of text
puts words or acts on them. The same rules hold for every country.

## Who is in it

The head of state, the head of government, the supreme leader where one stands above both, and in monarchies the heir if they were 18 or older,
as of January 1, 2026. That is 369 people in 202 countries. Each row names its sources, and its note gives the office, the party and the
Wikidata entry.

**The ruler** is the monarch, or the governor-general in the 14 other realms of the British monarch; the president where the
office governs; the prime minister in parliamentary republics; and the supreme or party leader where that person stands above the state. The
other office holder leads an interest group.

## Leaders of the interest groups

130 more people lead interest groups in 29 countries: the 26 the plan covers in most detail, and Italy, Spain and Argentina. With
those above and the heads of the armed forces, 200 of their 232 groups open under a real person. The same steps fill the groups
of every country, in this order:

1. **Whoever is above** keeps their group.
2. **The deputy:** the vice president or the first deputy prime minister. They are left out where their party has no free group.
3. **The leaders of the parties that have groups** in `data/parties.csv`, among them the official leader of the opposition. Each takes the group of
   their party's position, else the landowners, else the party's first free group. The unions go to their own head where the party has
   another group free. A party that has someone in the game already gets its head in as the landowners' leader only. Italy, Spain and Argentina
   have no row there, so their parties with a tenth of the lower house count. In Russia and Turkey, whose other parties have no groups, the head of the largest of
   them leads the group of its position.
4. **The head of the body that speaks for such people:** the largest union confederation, the main employers' federation, the largest farmers' union, the largest
   religious body, the small firms' association, the landowners' association, the national academy of sciences.
5. **The head of the armed forces** leads the armed forces' group wherever nobody above does, in every country: 169 people. Vanilla has 41 such officers of its own.

- **Politicians** stand for what the table below gives their party, and have the trait for their years in office. Heads of other bodies are
  moderates without traits, because their bodies speak for members of many views; professors are erudite. The exception to the table is Russia's Gennady Zyuganov, a communist by his party's name.
- **Nobody is put in where it isn't clear who it was.** The game makes up a leader for the other 32 groups. Among them are Israel's unions,
  whose chairman was suspended; Nigeria's People's Democratic and Labour parties, where the post was in dispute; the small firms of Australia, whose chair changed
  on a day we couldn't date; and the landowners of eleven countries, where no body speaks for them or none was found.
- **The least certain** are Pakistan's Khalid Khokhar, Ukraine's Andriy Dykun and Spain's Pedro Barato, whose sources are some months
  from January 1, and South Korea's Kim Dong-myeong, whose source is of May 2025.
- **They don't move the parties.** A group stays in the party of `data/parties.csv` until 2036, whoever leads it ([parties_method.md](parties_method.md)).
  After that, leaders' views count: by `scripts/analysis/party_model.py modern`, which leaves our tie out, 73 of 147 groups would pick the same party
  with these leaders, and 76 would with moderates in their place.
- `TE_SELF_CHECK OK|BROKEN modern_start_group_leaders` on February 1 counts the groups under someone else, and a `TE_LATE_START leader lost` line
  names each. In the long game of January 2, 2027 all 585 were in place on February 1, 574 a year later and 514 in February 2031,
  where most of the others had died. Parties and governments opened as in the games before.

## Titles

The game takes a ruler's title from the government type, which vanilla picks by law, culture and the size of the country: a monarchy as
big as Canada has a king or queen, a smaller one a prince, and every parliamentary republic a chancellor.
`common/government_types/` names the offices of 2026 where that is wrong:

| Countries | Vanilla's title | Title here |
|---|---|---|
| The 14 other realms of the British monarch | Queen, Prince, or none | Governor-General |
| Saudi Arabia, Jordan, Bahrain, Morocco, Eswatini, Lesotho, Tonga | Emperor, Emir, Hakim, Sultan, Prince | King |
| Kuwait, Qatar | None: vanilla has no type for a city-state monarchy outside Europe | Emir |
| Afghanistan; the Houthis | Imam; Ayatollah | Emir; Leader |
| Syria, South Sudan, Madagascar | General | President |
| China, Vietnam, Laos, North Korea; Cuba; Eritrea | Chairman | General Secretary; First Secretary; President |
| Botswana, Guyana, Suriname, Nauru, Marshall Islands, Micronesia, Switzerland, Togo, South Africa | Chancellor, Prime Minister | President |
| Other parliamentary republics, except Germany and Austria | Chancellor | Prime Minister |

- **A title follows the law.** A realm that becomes a republic, or a kingdom that loses its king, takes vanilla's title for its new laws.
- **Names leave the title out**, or the game would say King King Charles III. `data/royal_names.csv` has the name shown, with the house or
  family name last, as vanilla gives its own monarchs. The leaders' tables keep the old form, because templates are named after it and
  saved games look them up.
- **A governor-general has no children in line.** The game gives every monarchy an heir of the ruler's family. Someone of 58 made up by the
  game waits for the post instead (`te_modern_start_governors_general`).
- **Left as they are:** Ibrahim Traoré is a captain and shown as General, as the leaders of Mali, Niger and Guinea-Bissau rightly are.
  Muhammad Yunus, chief adviser, is shown as Prime Minister until Bangladesh votes. The heads of the M23, the Syrian Democratic Forces, the
  RSF, the Arakan Army and the Wa are shown as President. Malaysia's king gets an heir, where its rulers really take turns.

## What they stand for

Interest group and ideology follow the party's position on Wikidata, or on Wikipedia where Wikidata has none (`wp_party`).
Where Wikidata lists more than one position, the person's own politics in their Wikipedia article settle it (`wp_politics`): that puts
Friedrich Merz at the center-right and Micheál Martin in the center. The same goes for an independent whose politics the article states,
on either side: Catherine Connolly is on the left, Karol Nawrocki on the right. Only these four have been checked that way so far, and
the ideology never follows from the party a group should land in.

| Party's position | Interest group | Ideology |
|---|---|---|
| Left, center-left | Trade unions | Reformer |
| Center | Intelligentsia | Liberal |
| Center-right, libertarian | Industrialists | Market liberal |
| Right | Petty bourgeoisie | Traditionalist |
| Green | Intelligentsia | Humanitarian |
| Religious | Devout | Theocrat |
| Communist party of a one-party state | Trade unions | Vanguardist or communist |
| None, or independent without politics stated | Intelligentsia | Moderate |

- A republic that is Not Free or holds no vote has an authoritarian ruler, from the armed forces if they rose through the army
  and otherwise from the group above, or from the industrialists where the party can't be placed.
- Monarchs, heirs and governors-general belong to the landowners. Monarchs are royalists, the others moderates.
- If two people of a country would lead the same group, the second takes the next one that fits.

## Traits

Only facts of a career, never character, health or conduct.

- **Years since first public office:** under 10, basic; 10 to 25, experienced; over 25, expert political operator. Monarchs count years
  on the throne; heirs get none. A seat in parliament, a ministry or an elected mayor's office counts, from the career in the person's Wikipedia article:
  Wikidata's list of offices often starts with the latest one.
- **At most one more:** a former foreign minister or diplomat, an engineer, a business owner, a professor or scientist, or a
  career civil servant.

## Culture, religion, birth

- Culture is the country's largest where the person was born, unless the office is reserved for a community (Bosnia, Lebanon, Iraq,
  Northern Cyprus) or a published biography names their group. It is a guess by rule, not a claim about the person.
- Religion is what Wikidata states with a reference, where that differs from the rule below (32 people; Guyana's president from
  Wikipedia). The game has one entry for having no religion, "atheist", so it also stands for agnostics and the non-religious.
  Everyone else has the largest faith of their culture's people in the country, or of the whole country where the population table
  has none of that culture. That is a guess by rule too. The game's own default would be the faith of 1836, animist for most of Africa.
- Birth dates are Wikidata's. A year alone becomes July 1 and a month alone the 15th. People with no published date are
  60 years old; their notes say so.

## Heads of the armed forces

The highest-ranking serving officer of every country with an armed force, on January 1, 2026: 174 people. In five countries that
publish no single chief, the officer in charge of the army stands in (Bangladesh, Sri Lanka, Zambia), or a serving general who is
the minister (Mexico, the Dominican Republic). Where the ruler commands the forces in person, as in Myanmar or the areas held by
the Rapid Support Forces, there is no one else.

- All belong to the armed forces, are moderates and have no traits. Officers of a navy are admirals. The others lead their country's
  largest army, and rank follows its size.
- Names come from Wikipedia's page on each post as it stood that day (`wp_chiefs`), corrected from the source in the row where it was
  out of date. Birth dates are Wikidata's. For 64, mostly in small countries, none is published: they are 60 years old, and their
  notes say so.
- Those pages can lag years behind a change of command: 13 chiefs were replaced from news and official sources. The least certain are
  El Salvador's, Eswatini's, Paraguay's, Turkmenistan's, Laos's, Tonga's, Burundi's and Northern Cyprus's, which rest on that page alone.

## Keeping them in office

In the third test game 15 rulers were gone by February 1, because the game's AI works by its own rules:

- **Monarchs.** The AI has a monarch of 75 or more abdicate once their interest group is weak. For the monarchs of January 2026
  it no longer does (`common/character_interactions/zz_te_modern_start_abdication.txt`). A player still can.
- **Prime ministers.** As parties form on the first day, the game drops their members from the governments of `data/nations/`. What was
  left often had two or three percent of the clout, and the AI replaced it, and the prime minister with it. As the
  campaign opens, before the player can look, each country gets its government back (`te_modern_start_seat_governments`) and its
  ruler. The first tick disbands and forms parties again, which cost 22 countries their government in the fifth test game, so on January 2
  each gets it back once more. A player's own change on the first day is left alone. The AI's get a last look nine days in,
  and any law begun by the other government is dropped. `TE_SELF_CHECK OK|BROKEN modern_start_governments` on January 4 says whether
  they lasted. Every AI government then stays until the country's election, or where that is more than
  two years off or there is none, for one to two years, spread out so that they do not all end on one day, with 50 legitimacy in place of the votes that the parties here don't have. Players are left alone.
  At first only parliamentary ones did: by September of the fifth test game 9 of those 50 had changed, all but one of them (Togo) in
  countries with an election in 2026, against 64 of the 143 others, where the AI had seated the trade unions alone in Russia and Saudi Arabia.
- **Reshuffles inside a party.** A group that joins the ruling party can hand the post to another leader, as in Israel in April of that
  game. Prime ministers are put back each month while their government is settled.
- **Spain.** Vanilla starts a regency in any Spanish monarchy after 1836, and removes the king. The start ends it at once, but until the first
  tick Spain keeps the regency's form of government, where the leader of the governing group rules. Felipe VI
  lost the crown that way in the fifth test game and retired, so he now holds a second role for eleven days.
- **Hungary.** A vanilla event of the 1800s made it a kingdom or a presidential republic in January. It and nineteen others of its
  time are switched off (`events/00_te_modern_start_retired_events.txt`).
- **Old age.** Vanilla has people die at 75 on average and at 90 at the latest, and whoever is past the age drawn for them dies
  within weeks: 59 of the start's 90 people over 70 were gone by the end of 2026. The average is 84 here, and those of 75 or more on
  January 1 get a further 4 to 15 years by age. `TE_SELF_CHECK OK|BROKEN modern_start_elders` on April 1.
- **Votes and deaths** still change rulers. The game holds its own count on the day of a real election, and knows nothing of the real result.
- **Uganda, Portugal and Costa Rica** voted in January and on February 1, and in the ninth and tenth test games the game's count turned
  out all three presidents. Yoweri Museveni won with 71.65% (Electoral Commission, in
  aljazeera.com/news/2026/1/17/ugandas-president-yoweri-museveni-wins-seventh-term-electoral-commission), so an AI Uganda keeps him. The other
  two keep theirs until the real change of power, below. Later elections are left to the game: Armenia's of June 7 turned out Nikol
  Pashinyan in the tenth, though his party won it and he was reappointed on August 2.

- **Elected in early 2026.** Portugal: António José Seguro took office on March 9
  (rr.pt/noticia/politica/2026/03/09/antonio-jose-seguro-toma-posse-como-presidente-da-republica/462253), and the prime minister's group goes on
  governing with his. Costa Rica: Laura Fernández on May 8
  (aljazeera.com/news/2026/5/8/laura-fernandez-sworn-in-as-costa-ricas-new-president), with the group of Rodrigo Chaves, who stayed as a minister.
  They follow the rules above and those of the next point.
- **Elected in 2025, in office in 2026.** Honduras (Nasry Asfura, January 27), the Netherlands (Rob Jetten, February 23) and Chile
  (José Antonio Kast, March 11) had voted before January 1. An AI country gets its new leader on that date, Honduras on February 2, after
  the count of rulers. A new president brings their own interest group, with the parties it belongs to, and the lock on the government closes
  again for 600 days (`te_modern_start_successors.txt`). A player keeps their own leader until the next election.
  `TE_SELF_CHECK OK|BROKEN modern_start_handovers` on June 1, for all five.

The log for February 1 has a `TE_LATE_START ruler lost` or `ruler voted out` line for each one gone, a `law lost` line for each
country's law on government, power, citizenship, church or speech that is gone, and
`TE_SELF_CHECK OK|BROKEN modern_start_rulers_kept` with the count.

## Keeping their laws

Laws can change from the first day, but three things of the fourth test game were not politics:

- **China, Vietnam and Laos** had a command economy within months, from the button of vanilla's State and Revolution entry that starts
  a Five-Year Plan and changes the law without a vote. The AI doesn't press it before 2036.
- **India** became a unitary state in November 2026, and the United States had a bill for it. The AI leaves the choice between
  unitary, federal and devolved states alone until 2031, unless a strong movement asks for it.
- **New Zealand** became Aotearoa in January, with another flag. The AI no longer takes the name.

## Scientists, artists, stars and astronauts

`data/luminaries.csv`, 81 people. They use the main mod's Luminaries, and follow its game rule. The same rule picks them in each of
the 26 countries the plan covers in most detail, and nobody was added or left out by judgment, except as listed.

1. **Scientist.** Every country, detailed or not, with a living Nobel laureate in science or Abel laureate of 2021 to 2025 working there has
   the latest one; between several of one year, the one below decides. The others have the living scientist with the most Wikipedia
   editions among members of the Royal Society, the US National Academy, the World Academy of Sciences or Academia Europaea and
   people awarded a Nobel, Abel or Fields prize.
2. **Artist.** The living writer, composer, painter or filmmaker with the most Wikipedia editions.
3. **Star.** The living actor or singer with the most Wikipedia editions. No athletes, because the mod announces their retirement.
4. **Astronaut.** One for each country with people in orbit that day (the United States, Russia, Japan, China): the one with the most
   Wikipedia editions.

- For 1 to 3, Wikidata's description must name the country first and that work first. Residence doesn't count.
- Left out: politicians, political activists and diplomats, anyone with a criminal conviction or a prison term, and people already in
  `data/leaders/`. If two tie, the younger one.
- One exception: Corbin Bleu, whose number of editions is known to be inflated. The next in line is there instead.
- Editions were counted in December 2026, so the count is not the one of the start date.
- No scientist fits for Indonesia, Iran, Mexico, Pakistan or Saudi Arabia, and no star for Saudi Arabia.

In the game they count for their country, and can win the Nobel Prize ([world_events_method.md](world_events_method.md)). The script
keeps the main mod's public-stand events, departures and quarrels over a prize from using them, and all are humanitarians, so that none is named as the head of a weapons program. That is a setting,
not a claim about their views. A country can still offer one a chair, and the answer is a roll of the dice.

Laureates date from the month of their prize, astronauts from the launch, and everyone else from the month they turned 30. The home
state is the birthplace if the country holds it, and otherwise the capital. Culture follows the rule above or a published biography;
religion is the culture's own, except that two Nigerians have their people's largest faith of today.
