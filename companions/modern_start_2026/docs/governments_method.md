# How the 2026 governments and laws are set

The rules behind the `profile`, `laws`, `ruling`, `election` and `sources` columns of `data/nations/`. One rule decides each law
for every country, from published ratings rather than anyone's view of it. `data/government_ratings.csv` holds the ratings and
`data/sources/` the links. The `military` column belongs to the armed forces work and isn't covered here.

## Kind of government

| Profile | Who gets it |
|---|---|
| `liberal_democracy` | V-Dem calls it a liberal democracy, or an electoral democracy that is in the EU or an advanced economy (IMF) |
| `dominant_party` | Freedom House rates it Not Free, unless the last election changed who governs (Iraq, Thailand) |
| `developing_democracy` | Every other elected government |
| One-party profiles | The constitution names a leading party: China, Laos and Vietnam with a market economy; Eritrea, Cuba and North Korea with a planned one |
| `military_rule` | A coup or an army government with no national election since: Mali, Niger, Sudan, Burkina Faso, Myanmar, Libya's Benghazi government, Madagascar, Guinea-Bissau |
| `ruling_monarchy`, `theocracy`, `breakaway` | The monarch or the clergy govern; or an armed movement governs land it holds |

Governments with no national vote behind them (Haiti, the Tripoli government of Libya, South Sudan, Somalia, Syria, Yemen, Palestine) have
an oligarchy.

## Laws

| Law | Rule |
|---|---|
| Republic or monarchy | As the constitution says. Parliamentary republics follow Wikipedia's list, plus those whose president is chosen by parliament (Botswana, Kiribati and South Africa among them). Semi-presidential states count as presidential |
| Religion | Secular state by its constitution and on Wikipedia's list: total separation, Russia, Turkey, Kazakhstan and Azerbaijan included. State atheism: China, Vietnam, North Korea. Official Islam under a monarchy that isn't Free: People of the Book. Theocracies: state religion. Otherwise freedom of conscience |
| State religion | The largest faith among the country's people, those with none left out. `data/state_religions.csv` holds the exceptions: Bahrain and Oman go by their rulers' faith, and the Houthis' government by its movement's. State atheism sets its own. It is the game's label, so secular states have one too |
| Regions | Federations are federal; Spain and the United Kingdom are devolved |
| Army | Conscription in force: mass conscription. Otherwise a professional army |
| Speech | V-Dem's freedom of expression: 0.70 and Freedom House's Free, protected speech; 0.50, right of assembly; 0.25, censorship; lower, outlawed dissent. Small states that V-Dem leaves out go by Freedom House |
| Women | The World Bank's Women, Business and the Law score: 80, protected class; 45, women's suffrage; 10, women own property; lower, no women's rights |
| LGBTQ people | Criminalized: active persecution. Marriage, adoption, full protection from discrimination and gender recognition: full equality. Marriage, or a ban on all discrimination: Anti-Discrimination Laws (`law_comprehensive_rights`). A ban on some, as EU employment law is: basic protections. Otherwise legal limbo. A country without the technology gets the nearest law it can have |
| Inheritance | See below |
| Citizenship | See below |
| Navy | The Todd and Lindberg ranks: 1 to 3, Capital Fleet; 4, Diplomatic Fleet; the rest, Littoral Defense. Landlocked countries hold the last, which the game doesn't show them |
| Courts | Constitutional Review in a democracy, but Statutory Courts in the United Kingdom, New Zealand and the Netherlands, where no court can strike down an act of parliament |
| Language | Several languages official by region or state: Multilingual Federalism. Done so far for Belgium, Switzerland, Canada, Ethiopia, India, South Africa, Spain and Iraq; the others weren't compared |
| Internet | Net neutrality only where a rule is in force. The United States' was struck down on January 2, 2025 |
| Hungary | EU law binds it, so it shares the other members' laws on trade, data and the internet |
| Next election | The next national vote that decides who governs, on its real date. A date known only by month is set to the 15th. Where Wikipedia's list has no date fixed yet it gives the latest one the law allows, and so do we. The law is that of January 1, 2026: Zimbabwe's vote is due in 2028, though an amendment of July 2026 moved it to 2030. Blank where no vote is due; a one-party state without one (Eritrea, Nicaragua, Venezuela, Western Sahara) gets January 1, 2036, because its law calls a vote after three months, and all four voted on April 1 in test games 36 and 37 |

### Laws from facts

`data/law_facts.csv` holds one published fact a country for each law below, and `build_nations.py` turns it into the law
(`fact_laws`). The order is profile, then facts, then the `laws` column, which is for exceptions. Armed movements and unrecognized
governments that publish none of this have no row and keep their profile's laws.

| Law | Fact | Rule |
|---|---|---|
| School-leaving age | UNESCO's entrance age plus the years of compulsory schooling, 2025 or the latest before it | The game has two laws: several years of primary school (so leaving at about 12) and school until 17. The nearer one: 15 and over, secondary; under 15, primary. Blank where UNESCO has no figure, and the profile decides |
| Competition | Is there a competition authority? A member of the International Competition Network or on Wikipedia's list; for Cameroon, Mozambique and Uganda, Bowmans' guide | Yes: Trust Busting. No: Freedom of Contract. Dirigisme and planned economies keep theirs: there the state picks the champions, and having an authority as well (China, Russia) doesn't change that |
| Ministries of the environment, science, culture, labor and religion | A minister whose title names the subject on January 1, 2026; for labor, "employment", "manpower" and "human resources" count. So does a body that answers to the head of government, such as the EPA (the `note` names each) | It has that ministry. A secular state can't have one of religion, whatever it's called, so its entry has no effect. Labor is pro-labor where unions are free and pro-capital elsewhere |
| Taxes | The top rate of personal income tax, regional and surtaxes included where the source gives them, without social contributions | None: Consumption-Based Taxation. Under 35%: Proportional Taxation, as a flat tax or a low top rate is close to an equal share for all. 35% and over: Graduated Taxation |
| Farmland | Do farms of 100 hectares or more hold at least half of the farmland? Eurostat's farm survey of 2020 (2010 or 2013 for Britain, Iceland, Montenegro and Switzerland), otherwise the FAO's farm censuses, or an average farm of 50 hectares and over where a census lumps its large farms together | Yes: Commercialized Agriculture. No: smallholders, which is Homesteading in the New World and Peasant Proprietorship in the Old. Planned economies keep Collectivized Agriculture |

Nobody is on Tenant Farmers, because the game describes its land as held by hereditary elites. China, Vietnam and Laos, where the village
or the state owns land that households farm, are smallholders: that is the nearest law. Belarus' large farms are mostly the state's, but
Collectivized Agriculture needs a planned economy.

How sure each is:

- School and competition come straight from the sources.
- Ministries were put together from Wikidata's and Wikipedia's lists and Wikipedia's cabinet pages, which miss ministries and keep
  abolished ones, and from what was known of each cabinet. The CIA's World Leaders list for December 2025 was read for only about 15
  countries, because its site could be read only a few pages at a time. It is the list to check the rest against. Least certain: the
  agencies in the `note` column, small island states, and countries that changed government late in 2025 (Bolivia, Czechia, Madagascar,
  Guinea-Bissau, Saint Vincent).
- Tax rates are PwC's (most countries), then Trading Economics', then Wikipedia's. Twelve African and Pacific countries rest on a
  weaker site and seven on memory (see `tax_source` and `note`). The line at 35% is a choice, and 22 countries sit exactly on it, such as
  Mexico, Indonesia and Vietnam. Benin and Burundi are the ones most likely to be wrong: other sources say 30%.
- Farmland is firm for Europe. Most censuses elsewhere date from 1990 to 2004. Where no figure was found (the `note` says so), small farms are assumed, which
  is most likely to be wrong for Uzbekistan, Turkmenistan, Israel, Saudi Arabia and Mauritius. Kazakhstan and Malaysia are taken to
  have large farms without a figure.
- Afghanistan keeps Restricted Child Labor: UNESCO gives 16, but girls may not attend after primary school.

### Choose a law by what the player reads

**A law's key is often not its name.** Several laws were renamed and kept their keys so that saves still work, so read the title and
the description in `localization/` (vanilla's are in `vanilla_parsed/localization_english.json`) before
giving a law to a country. The first version of this start gave `law_equal_inheritance` to 189 countries, the United States among them, and the game calls it Forced Heirship. The other traps:

| Key | What the game calls it |
|---|---|
| `law_partible` | Customary Inheritance: no national rule |
| `law_professional_navy` | Capital Fleet: a battle fleet to impress and deter rivals |
| `law_comprehensive_rights` | Anti-Discrimination Laws |
| `law_multicultural`, `law_cultural_exclusion`, `law_national_supremacy` | Universal, Assimilatory and Cultural Citizenship |
| `law_direct_democracy` | Collective Governance: no one person holds executive power |

### Inheritance

One question decides: may a parent leave a grown child who can work out of the will?

| Law | Who gets it |
|---|---|
| Forced Heirship | No. Most civil law countries, and those whose Muslim majority inherits by the fixed shares of Islamic law. The default |
| Freedom of Testation | Yes. Common law countries; Mexico and Central America; and those that reserve a share only for minors and people who can't work: Russia, Ukraine and most former Soviet republics, China, Vietnam, Cuba. Also Albania, Israel, Thailand, Ethiopia and Eritrea |
| Customary Inheritance | It depends on where you live or which community you belong to: Nigeria, Indonesia, Myanmar, South Sudan, Burundi, Lesotho, Eswatini, and Pacific islands where custom holds most land |
| Primogeniture & Entail | Tonga: under its constitution land passes to the eldest son, and nobody can sell it |

A federation or a plural system goes by the rule for most of its people: Louisiana and Scotland don't count.
The least certain are Belarus, Armenia, Abkhazia and
Central Asia (taken from Russia's code, whose model they share), Ethiopia and Eritrea, and the customary group outside Indonesia and Myanmar, for which no source was read.

### Citizenship

One question decides: is a child born to foreigners who live in the country a citizen from birth?

| Law | Who gets it |
|---|---|
| Universal Citizenship | Yes. The 29 countries of the Americas that give it to nearly everyone born there, with Lesotho, Fiji and Tuvalu, and those that give it to the children of settled residents: the United Kingdom, Ireland, Germany, Portugal, Australia, New Zealand, South Africa, Namibia, Colombia, and São Tomé and Príncipe |
| Assimilatory Citizenship | No, but a foreigner can become a citizen. The default |
| Cultural and Confessional Citizenship | The Gulf monarchies, Brunei, Morocco and Eswatini; the theocracies |

Source: Wikipedia's list of birthright citizenship by country. Universal Citizenship needs a Ministry of Refugee Affairs, so its holders have one.
The least certain are the second group (Germany, Portugal and the others ask for years of residence first), Lesotho, Fiji and Tuvalu (listed without detail), and four left Assimilatory:
Pakistan and Tanzania, whose law says yes and whose practice is no; Chad, where the choice comes at 18; and Cuba, whose closed borders bar the ministry.
France is Assimilatory because a child of foreigners born there becomes French only at 13 or later, unless a parent was born there too.

`ruling` names the interest group of the person who governs, from the leaders' table, and a partner. In the countries of
`data/parties.csv` it names a group of each governing party ([parties_method.md](parties_method.md)).

# Flags and names

`data/flags/flags.csv` lists the 135 countries whose flag vanilla lacks (74 of them) or has in another or older version.
`tools/build_flags.py` draws them. Most come from [flag-icons](https://github.com/lipis/flag-icons) 7.9.0, under the MIT license
(`data/flags/LICENSE-flag-icons`), stretched slightly to the shape of the game's flags. Six are drawn for this mod.

- **The flag is the one the government flew that day**, with one exception, so that rivals can be told apart on the map (Jake,
  2026-12-24). Where two governments fly the same flag, the one with the UN seat keeps it plain. The other gets its own
  documented flag if it has one, as North and East Syria does. If not, it gets the same flag inside a purple border, a color no flag of 2026
  uses: the governments in Sanaa, Benghazi and Nyala, the Congo River Alliance, and Wa State beside Myanmar.
- **A change of law keeps today's flag** for a republic, a dictatorship or an oligarchy. A communist, fascist or restored royal
  government still gets vanilla's flag.
- Names that vanilla ties to a form of government read as the country is called today (`te_modern_start_nations_names_l_english.yml`).
