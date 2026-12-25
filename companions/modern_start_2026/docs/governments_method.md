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
| Religion | Secular state: total separation. State atheism: China, Vietnam, North Korea. Official Islam under a monarchy that isn't Free: People of the Book. Theocracies: state religion. Otherwise freedom of conscience |
| State religion | The largest faith among the country's people, those with none left out. `data/state_religions.csv` holds the exceptions: Bahrain and Oman go by their rulers' faith, and the Houthis' government by its movement's. State atheism sets its own. It is the game's label, so secular states have one too |
| Regions | Federations are federal; Spain and the United Kingdom are devolved |
| Army | Conscription in force: mass conscription. Otherwise a professional army |
| Speech | V-Dem's freedom of expression: 0.70 and Freedom House's Free, protected speech; 0.50, right of assembly; 0.25, censorship; lower, outlawed dissent. Small states that V-Dem leaves out go by Freedom House |
| Women | The World Bank's Women, Business and the Law score: 80, protected class; 45, women's suffrage; 10, women own property; lower, no women's rights |
| LGBTQ people | Criminalized: active persecution. Marriage, adoption, full protection from discrimination and gender recognition: full equality. Marriage, or a civil union with full protection: comprehensive protections. One of the two, or EU employment law: basic protections. Otherwise legal limbo. A country without the technology gets the nearest law it can have |
| Next election | The next national vote that decides who governs, on its real date. A date known only by month is set to the 15th. Where Wikipedia's list has no date fixed yet it gives the latest one the law allows, and so do we. The law is that of January 1, 2026: Zimbabwe's vote is due in 2028, though an amendment of July 2026 moved it to 2030. Blank where no vote is due |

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
