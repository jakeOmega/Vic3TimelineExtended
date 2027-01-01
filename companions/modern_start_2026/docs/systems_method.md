# The UN, climate, space, empires, movements and expected living standards

Where the main mod's systems stand on January 1, 2026. The script is
`common/scripted_effects/te_modern_start_systems.txt`; `tools/build_systems.py` writes the long lists of countries from
`data/systems/`. Not played yet: only the file checks have run.

Records are set while history loads, before a country's journal entries open. What needs the finished world (buildings,
modifiers, which land is overseas) waits for the campaign to open, and expected living standards for February's figures.
`TE_SELF_CHECK` lines named `modern_start_un`, `_food_reserve`, `_climate`, `_space` and `_empires` are written in March 2026,
`_emissions` in April, `_expectations` in October and `_development_fund` in January 2027. Each system stays off when its game rule is off.

## United Nations

- **Members:** every country on the map except the fifteen in `un_outsiders.csv`. Those fifteen carry
  the main mod's mark `un_unrecognized_government`: neither the AI nor a player can join with them, and they are no pariahs
  for staying out. Nothing takes the mark away yet.
- **Permanent members:** the United States, Russia, China, Britain and France. The main mod takes a seat from a country that
  has been below great power for ten years.
- **Headquarters:** New York, with the building. The main mod's seat for the founder, and its bonus for founding members
  (10% prestige for good), are left out.
- **Authority:** 50, where the main mod founds it, under the unreformed charter. It moves toward the main mod's own figure
  from the first month.
- **Conventions:** the fourteen of the main mod's that are in force, each binding who had joined by January 1, 2026
  (`un_conventions.csv` has the lists and sources). A country that had given notice and was out within weeks counts as out:
  the United States from the Paris Agreement and the WHO, and Argentina from the WHO.
- **World Food Reserve:** in force. In the main mod it holds no grain: members pledge some of theirs, and a new aid mission draws on the
  pledges. That is the World Food Programme, founded in 1961 on voluntary contributions [17], with its International Emergency Food
  Reserve, which one speaker at the WFP's committee said "is not like a bank" [18]. A shared world reserve, as the FAO proposed in the 1940s, was never
  set up. While it stands, hunger counts for the UN's delivery: +3 while under 0.5% of the members' people live in
  famine, down to -10 at 5%. In the thirty-seventh test game it was 0.006% in December 2026. Hardly anyone could pledge: one member held 500 units of grain.
- **World Development Fund:** in force, on voluntary gifts alone, as the charter is unreformed. See below.
- **Left out:** the ban on anti-satellite tests, the space settlement and seabed conservation conventions and the standing force
  don't exist. The declaration against colonialism of 1960 does, but in the main mod it stirs up
  colonies and weakens their owners.

### The World Development Fund

Under the unreformed charter the main mod's Fund pays out what members choose to give, to members below a tenth of the average GDP per
head. That is the UN Development Programme with its Capital Development Fund [19], and the World Bank's fund for 78 poor countries, whose donors pledged 23.7
billion dollars in its last round [20]. Without the Fund nobody can give UN development aid, as the main mod opens that only once it stands.

**The gifts may be too large. Not played yet.** From the save of December 1, 2026 of the thirty-seventh test game, and the main mod's rules for
what the AI gives:

| | |
|---|---|
| Members below the line of £0.41 a head | 32, with 393 million people |
| Their output a year | 88M, 0.26% of the members' |
| Members whose AI would give | 60 |
| If each gives Token (0.0625% of GDP) | 296,000 a week, 17% of the receivers' output |
| At the size each would settle at, before debt holds any back | 446,000 a week, 26% (Congo 30%, North Korea 46%, Sudan 15%) |

The cause is the main mod's rule, not this start's figures. A gift is a share of the *giver's* GDP, nothing compares the sum with what the
receivers make, and the line is a fixed tenth of the average. In a world as unequal as today's that line leaves so little output under it
that even Token gifts are large. So no limit is set here. **Suggested to the main mod:** while a year's grants would be over about 5% of the
receivers' GDP, raise the line until they aren't. No money is lost, and it reaches more of the poor, as the real fund does:

| Line, of the average | Members | People | Settled gifts, of their GDP |
|---|---|---|---|
| a tenth (now) | 32 | 393M | 26% |
| 15% | 44 | 574M | 12% |
| a fifth | 54 | 886M | 5.6% |
| a quarter | 61 | 981M | 4.6% |

`TE_MODERN_START development fund` lines give a week's grants and their share of the receivers' GDP every three months, and in January 2027 each
receiver's own. The self-check calls more than 10% broken; that limit is a judgment, not a sourced figure.

## Climate

- **Warming:** 1.4 °C. The WMO has 2025 at 1.44 ± 0.13 [1]; NASA's series gives 1.41 and NOAA's 1.40 over 1850 to 1900 [2].
- **Adaptation:** countries are built for 0.95 °C. The main mod closes a twentieth of the gap a year; run over the two series
  from 1901, that gives 0.91 and 0.98. The gap of 0.45 costs about 2% of throughput and 7% of farm output, which fades only
  if warming slows.
- **Carbon pricing:** in force in the EU, Iceland, Norway, Switzerland and Britain [3].
- **Support for wind and solar:** the main mod's Renewable Investment is in force in the 30 countries of `renewable_policies.csv`, whose
  governments were still offering new plants a guaranteed price, a premium, a grant or a tax credit at the end of 2025. Each has a source.
  It costs a tenth of the value of the plants' electricity and a small heating grant by the head (since 2026-12-31; it was 0.5% of GDP),
  about 0.5% of GDP in America, 1% in Britain and 0.4% in China by the plants placed here at base prices. The economy plan has 15%
  fewer wind and solar plants there for the fifth more each makes, and more plants that burn fuel for the tenth less.
  - *Closed to new plants or only planned:* Sweden, Brazil (its discount ended for new plants in November 2025), Estonia,
    Lithuania at sea, Vietnam.
  - *No clear source either way:* Spain, Portugal, Finland, Norway, Hungary, Croatia, Slovenia, Albania, Kazakhstan, Israel, Chile, Mexico, Argentina.
  - *The state buys power at the price it is offered:* South Africa, Egypt, Morocco, Saudi Arabia. That isn't clearly support.
  - *Lacks the technology the policy asks for:* the Philippines, which had auctions in 2025.
- **Other policies** are left to the AI.
- **First-year emissions:** counted on February 1, March 1 and April 1, 2026 for every country and the world. The main
  mod takes each country's on its own day of the year and the world's only in January, so the AI had no shares to weigh a carbon capture law by until
  2027. Every country counts as a negligible emitter without them (10 points off its score). In the fourth test
  game's save of January 2027 China had 17.9% of the total, India 11.5%, the United States 6.5% and Germany 0.9%. At those
  shares China and India gain 20 points, the United States 13 and Germany 2. Really the United States emits more than India.
- **Who emits:** by an estimate from the opening buildings at full staff and the main mod's count of December 29, 2026, China gives off about 19%
  of the world's emissions, the United States 13%, the European Union 11%, India 9% and Russia 5%, of 311 (thousand, as the entry shows them).
  Really these are about 27%, 11%, 6%, 8% and 5% of greenhouse gases in 2023. No country has a factor of its own. China burns too little coal for
  electricity here. The thirty-seventh test game's April save gave 22%, 11%, 8%, 9% and 5% of 326: China makes 16% of the world's electricity
  there and about a third really, which is nearly all of its gap. `scripts/analysis/emissions_report.py` prints the table from any plain-text
  save; the main mod's `docs/systems/mod_systems/global_warming.md` has the comparison by sector.
  Since then the flat 15% cut for countries with Renewable Investment has gone, and the rare earth, nickel and lithium mines burn more oil. By the same opening
  buildings that is about 11% and 4% more from the world's industry. China's share of that stays the largest (16%, America 13.5%).
- **The capture law's cost:** the same count estimates it as a share of GDP, and the AI loses 4 points for each percent, 30 at
  most. Worked out by hand from that save, it is about 4 to 5% in China, 4 to 9% in India, 5 to 7% in the United States and 3 to
  5% in Germany. With the shares above, the score for the law moves by -2 to +5, -10 to +2, -13 to -8 and -16 to -10 points.
  The ranges are for what homes emit, which has no such cost and isn't in the save.
- **Why it is counted three times:** the cost divides by GDP, and GDP reads low while the economy settles. The sixth test game
  counted on February 1 alone, and the cost was worth the full 30 points in all four countries below. The last column takes
  February's emissions at April's GDP. Emissions rose as well (Turkey's by a fifth by its own day before April, Germany's by
  44% within the year), so Germany's real figure is more like 5 to 8%.

| Sixth test game | GDP, February 1 | GDP, April 1 | Cost as counted | Cost at April's GDP |
|---|---|---|---|---|
| Germany | 273M | 655M | 12.5% | 5.2% |
| Russia | 427M | 966M | 14.8% | 6.5% |
| United States | 1,006M | 3,055M | 14.7% | 4.8% |
| Turkey | 195M | 309M | 13.1% | 8.3% |

- The announcements of the first 0.5 and 1 degrees are marked as past.

## Space

| Milestone | First | Also |
|---|---|---|
| A person in space, and in orbit | Russia (Gagarin, 1961) | United States, China: the only others to launch their own crews |
| Moon landing | United States (Apollo 11, 1969) | nobody |
| Deep-space probe | United States (Pioneer 10, past Jupiter in 1973) | Russia, China, Japan, India, and the 23 members of the European Space Agency together [4] |

Russia, the United States and China open with a Space Program, on its cheapest mission. It employs 40,000 and costs a lot,
so the AI may close one it can't afford. India and others can found theirs. France runs the European Space Agency's, and its members share
the cost and what it gives ([organizations_method.md](organizations_method.md)).

## Colonial empires

Without help the Colonial Empire entry would open for Britain, France, the United States and others over a few islands,
and could break them up. So every country that holds land overseas, away from its own people's homelands, opens with
the question settled for good (`colonial_empire_completed`). A country without such land can still build an empire and lose it.
No country falls apart for being small and poor in the first twenty years (`decol_collapse_grace`).

## Social movements

| Movement | Finished in | Elsewhere |
|---|---|---|
| Civil rights | the EU (its directive of 2000 [5]), and Britain, Norway, the United States (1964), Canada (1977), Australia (1975), New Zealand (1993) and South Africa (1996), by law | open |
| Marriage for same-sex couples | 36 countries on the map [6] | open, where the main mod's other conditions hold |
| Digital rights, mental health | nowhere | open: both are argued about today |
| Human augmentation, bodily freedom, post-scarcity | nowhere | needs technology of the future |

## Expected living standards

As in the 1946 start ([systems_method.md](../../late_start_1946/docs/systems_method.md)): in February 2026 every country comes to
expect what it has, and again in July. Otherwise everyone would be delighted for decades.

Where people have become poorer since 2018 they expect more: 0.7 of the wealth lost, which is what a half-life of ten years
leaves of a loss about five years old. The sum is 0.7 × 17 × ln(income in 2018 / income in 2025) / ln(23). Incomes are the
IMF's at purchasing power, 2018 raised by American inflation; losses under 0.3 points are left out. Sudan and Lebanon are the
highest, at more than 3 points. The IMF has no figure for Syria or Cuba, and Venezuela's fall before 2018 isn't counted.

## Alliances

NATO, the CSTO, ANZUS and the Gulf Cooperation Council are also organizations whose members are asked to defend each other ([organizations_method.md](organizations_method.md)); the
treaties here stay beside them, because the game's AI knows an ally by its treaty. NATO has all 31 allies of the United States and the EU all 27 members, so neither is touched. `te_modern_start_treaties_other.txt` adds
defense treaties, one a pair, in the same form:

| Treaty | Countries |
|---|---|
| Russia's alliance, the CSTO [7] | Russia with Belarus, Kazakhstan, Kyrgyzstan and Tajikistan. Armenia froze its part in 2024 |
| Russia and North Korea, 2024 [8] | the two |
| China and North Korea, 1961 [9] | the two |
| Saudi Arabia and Pakistan, 2025 [10] | the two |
| Shusha Declaration, 2022 [11] | Turkey and Azerbaijan |
| Alliance of Sahel States, 2023 [12] | Mali, Burkina Faso and Niger |
| Alliance and Strategic Partnership, in force 2015 [13] | Russia and Abkhazia, which Georgia claims |
| Turkey's guarantee | Turkey and Northern Cyprus, where it keeps troops. Turkey claims the right from the Treaty of Guarantee of 1960 [14]. The date is the day it recognized the north |

The United States also has a treaty with Thailand, the Southeast Asia Treaty of 1954 [15]. Australia's with Papua New Guinea
came into force in July 2026 [16], so it is left out. How countries stand to each other is in [ties_method.md](ties_method.md).

Russia's alliance is treaties and not a bloc because a country can be in only one bloc, and its members trade freely with others.

## Landlocked countries

A market without a port or a neighbor's leave to use one trades nothing with the world. In the fourth test game (January 2027 save) 38
countries were in that state, and the larger economies among them had 0.62 of February's output left in April (the median). `data/systems/transit.csv` gives
each landlocked country outside the EU a transit rights treaty with the country its goods really pass through, as vanilla gives
Switzerland in 1836. It joins no market and costs no independence. The table has a source for
each route.

- Behind two or three countries, there is a treaty with each. The game wants a border with the other country, or with one that
  already lets the goods through.
- Goods can take several ways out, and a country gets one: the main one by its source. Tajikistan's rail freight goes north through
  Uzbekistan and Kazakhstan, though its neighbors' goods go south to Bandar Abbas.
- The game refuses transit through a junior member of a customs union, so of the EU only Germany can give it. North
  Macedonia, Bosnia and Moldova use a neighbor outside the EU instead of the port they really use.
- Not played yet. `te_modern_start_is_cut_off` counts those still without a way out: `modern_start_transit` checks in February and
  `_transit_holds` in April, and `cut_off` lines name them each month of 2026.

## Sources

1. WMO: https://wmo.int/news/media-centre/wmo-confirms-2025-was-one-of-warmest-years-record
2. GISTEMP and GCAG, yearly: https://github.com/datasets/global-temp
3. World Bank: https://carbonpricingdashboard.worldbank.org/compliance/price
4. Wikipedia, list of Solar System probes: https://en.wikipedia.org/wiki/List_of_Solar_System_probes
5. Directive 2000/43/EC: https://eur-lex.europa.eu/eli/dir/2000/43/oj. The national laws are from memory: the Civil Rights Act, the
   Canadian Human Rights Act, the Racial Discrimination Act, the Human Rights Act, South Africa's constitution
6. Pew Research Center: https://www.pewresearch.org/religion/fact-sheet/same-sex-marriage-around-the-world/
7. Wikipedia: https://en.wikipedia.org/wiki/Collective_Security_Treaty_Organization and https://en.wikipedia.org/wiki/Armenia%E2%80%93CSTO_relations
8. Moscow Times: https://www.themoscowtimes.com/2024/12/05/russia-north-korea-defense-pact-enters-force-a87233
9. Wikipedia: https://en.wikipedia.org/wiki/Sino-North_Korean_Mutual_Aid_and_Cooperation_Friendship_Treaty
10. Al Jazeera: https://www.aljazeera.com/news/2025/9/18/watershed-how-saudi-pakistan-defence-pact-reshapes-regions-geopolitics
11. Daily Sabah: https://dailysabah.com/politics/diplomacy/shusha-declaration-published-in-turkeys-official-gazette
12. Al Jazeera: https://www.aljazeera.com/news/2023/9/16/mali-niger-and-burkina-faso-establish-sahel-security-alliance
13. OSW: https://www.osw.waw.pl/en/publikacje/osw-commentary/2015-03-12/abkhazias-creeping-incorporation-end-experiment-a-separatist
14. Wikipedia: https://en.wikipedia.org/wiki/Treaty_of_Guarantee_(1960)
15. Defense One: https://www.defenseone.com/ideas/2017/02/mapped-americas-collective-defense-agreements/135114/
16. Prime Minister of Australia: https://www.pm.gov.au/media/alliance-papua-new-guinea-enters-force
17. FAO: https://www.fao.org/4/p4228e/P4228E14.htm
18. FAO: https://www.fao.org/4/AK662E/ak662E28.htm
19. UNCDF: https://www.uncdf.org/history
20. World Bank: https://www.worldbank.org/en/news/press-release/2024/12/05/donors-and-world-bank-group-boost-IDA-development
