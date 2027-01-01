# The independence dates of 1946 to 1948

Four countries had been promised a government of their own when the game starts: the Philippines, Transjordan, Burma and
Ceylon. Each overlord is asked on the real date, and history is the AI's likeliest answer, not the only one. The events
are in `events/te_ls_indep_events.txt`, the rules in `common/scripted_effects/te_ls_indep.txt` and the text in
`localization/english/te_ls_indep_l_english.yml`. In the sixteenth and
eighteenth test games the Philippines, Transjordan and Burma were freed near their dates.

## The questions

| Country | Asked | Of | Answers, history first |
|---|---|---|---|
| Transjordan (`.4`) | March 22, 1946 | Britain | Independence with a treaty and pay for the Legion; independence alone; put off; stays |
| Philippines (`.1`) | July 4, 1946 | United States | Independence, with terms to come; independence with a grant and no terms; put off; stays |
| Burma (`.6`) | January 27, 1947 | Britain | Independence, Burma choosing its form in 1948 (`.10`); a dominion at once; put off; stays |
| Burma (`.10`) | January 4, 1948 | Burma | A republic outside the Commonwealth; a dominion |
| Ceylon (`.12`) | February 4, 1948 | Britain | A dominion; independence with a treaty for the harbor; put off; stays |

- **Putting off** works once, for two years. The second time, "stays" takes its place among the answers.
- The AI is likelier to put a country off while it is at war, Britain also while the Trade Unions are out of government,
  and Ceylon while India is still a subject.
- **Sooner:** the overlord's journal entry, Promised Dates, has a button for each country. The country's own entry, Waiting
  for Our Date, lets it ask once a year (`.15`), and a refusal, a delay or a no brings it an event (`.16`). The AI presses
  neither.
- **Checks:** a question goes out only while the country is still the same overlord's direct subject, is no dominion, isn't
  at war with it and isn't being freed by a war goal. If nobody could answer, it goes out again after 150 days.

## Keeping the AI from freeing them first

`te_awaits_scripted_settlement` holds the AI's monthly review of its colonies back. It covers these four until their
question is answered for good (`te_ls_indep_waits`), or until 1955. Two events of the main mod could still free a colony with
a high liberty desire, India included: `decolonization_events.1` and `.3` now read the trigger too, which changes nothing in
the main mod alone. A war, a player, the United Nations or the collapse of an empire may still free any of them. What
follows is then sent only where it still fits.

## What follows

Each is sent once, in the first month from its date on in which it fits.

| Event | From | Needs |
|---|---|---|
| `.5` Abdullah becomes king: with Britain, for a Greater Syria, or with the Arab League | May 1946 | A free Transjordan with a throne |
| `.3` The Huks: fight, pardon, or a tenants' law | September 1946 | The Philippines holds Luzon |
| `.2` The American terms: all, bases only, none | March 1947 | A free Philippines without an American pact, not freed "with no terms" |
| `.7` Panglong: a union of states, one country, or the Shan stay British | February 1947 | Burma promised or free, holding the Shan states |
| `.8`, `.9` The stolen guns; Aung San and his council are shot unless a guard stops it (even chance) or U Saw is arrested | July 1947 | Aung San alive |
| `.11` Burma's debts to Britain | 1948 | A republic of Burma |
| `.13` Who is a citizen of Ceylon | August 1948 | Ceylon governs itself |
| `.14` The Karen: fight, a state in the union, or a country of their own | January 1949 | Burma governs itself and holds Tenasserim |

Nothing is sent after 1954.

## Choices and simplifications

- Freed countries leave a large market and get trade centers at once, like India: the Philippines 6, Burma 5, Transjordan 1,
  and Ceylon 4 if it leaves altogether. A dominion stays in the British market. `tools/estimate_economy.py --apart` gave the
  Philippines, Burma and Transjordan a GDP near today's with 5, 4 and 1.
- The main mod gives every new country trade centers a week after independence (`te_nct_*`), less all it has by then. Ours are given
  on the day itself, so nobody gets them twice and the rule only adds what is missing. Give them any later and it would. Only Japan is
  kept out of the rule (`docs/asia_method.md`).
- The grants are a share of the receiver's yearly output (a tenth, a twentieth for Burma), chosen by hand.
- Kachin is mostly Burmese in the game's borders, so only the Shan states can stay British.
- The Karen country is Tenasserim, the one state where the Karen are a large share and the capital isn't.
- One India (`te_late_start.4`) leaves British battalions between the League and the Congress: 5% dearer arms and 5% less
  influence for three years. Newfoundland (`te_late_start.19`) costs Canada 0.4% of a year's output, for the
  [grants of the Terms of Union](https://justice.gc.ca/eng/rp-pr/csj-sjc/constitution/lawreg-loireg/p1t212.html), $42.75 million
  over twelve years, and the debt it takes over. Both sizes are judgments.
- U Nu and Ne Win are made by the event, since neither is in Burma at the start.

## Canada, December 1949

The game counts a dominion as a subject and holds its rank at minor power at the most. In 1964 of the long game of December 31,
2026 Canada nearly matched France and still couldn't rise, so it becomes a country of its own about 1950. Events
`te_ls_canada.1` to `.8`, rules in `common/scripted_effects/te_ls_canada.txt`.

- **The date** is that of the last ties cut before 1982. The Supreme Court Act ended appeals to the Privy Council in 1949, and
  the British North America (No. 2) Act, at the request of Canada's Parliament, let Ottawa amend its own constitution. It passed
  the Commons on December 2, 1949. Canada was independent in practice long before; the date is a choice.
- **Canada is asked first** (`.1`): with an alliance (20 in 22), without one, or stay. Then Britain (`.2`): yes (30 in 32, or 30 in 36 at war),
  put off once for two years, or no. Canada hears the answer the next day (`.3`, `.4`).
- **What the AI does:** about 17 games in 20 end with a free, allied Canada by January 1950.
- **The alliance** is a defensive pact alone, for 20 years, signed two days later (`.5`): a subject can't sign one.
- **NATO:** a subject stands in the bloc behind its overlord. If Britain is a member, Canada joins two days after it is free. If
  only NATO stands, Canada is invited. If neither, NATO's founding invites it with the rest.
- It is not marked as a former colony (`decol_mark_former_colony`): the troubles of young states aren't Canada's.

### Its trade

A country made independent gets a market of its own at once. In that long game Canada broke away in January 1965, and its
GDP fell from 352 to 237 million by April. The two saves show where: its output of oil fell from 67 to 12 million a year, of nickel
and cobalt from 27 to 4, of sulfur from 9 to a loss and of iron from 6 to nothing. In a save of January 1951 Canada makes about 31,000 oil a week and uses 8,000; Britain uses 30,000 and makes 16,000;
and Canada has three levels of trade centers. Morocco, the Sudan and Tunisia, which left larger markets in 1956 with two or three
levels given by script, lost half to four fifths of their GDP.

**No pact keeps it in Britain's market.** A test game of December 31, 2026 freed Canada, Australia, New Zealand and South Africa with
four forms of market pact, and none held. Canada went from 53.8 million to 37.4 and was back
at 47.5 two months later, but that was in 1946, before it had built an industry for the British market.

**So it sells to the United States by treaty** (`te_ls_canada_sell_south`, `.8`), from the first week on: nine tenths of the oil, grain,
fertilizer, copper, sulfur and iron that Canada can't use, within what the two markets let a treaty move. The sizes are looked at
again every two weeks at first, then every three months, for ten years.

- **North Korea sells to the Soviet Union in the same way** (`cold_war_method.md`, "Trade in the bloc"). The treaties are written by
  `te_ls_contract` in `te_ls_contracts.txt`, which takes the good, the buyer, the treaty's name and the smallest order.
- **Why America and not Britain:** a goods treaty overseas takes ships, about 0.3 for each unit of oil in the saves of 1965. 20,000
  oil a week would need some 6,000, and Canada makes 180. Across a land border it takes none.
- **History:** in early 1950 the United States took three fifths of Canada's exports and Britain about a fifth. The pipeline from Alberta to
  Superior, Wisconsin, was completed that year.
- **It worked for what it covers.** In the second long game of that day a year after independence Canada's oil sold at 36 (39 before),
  sulfur at 45 (45), iron at 38 (33) and fertilizer at 30 (30), and America's prices hardly moved.

**What was left was cars, and that takes trade centers.** GDP still went from 149.9 million to 101 in nine days and stood at 128.8 a
year later, where a Canada in Britain's market gained 16% in 1950. The car plants explain most of it: they made 6,000 a week, mostly
for the British, at 97 each, then 3, then 48 with a third of the output gone. What they add to GDP fell from 18.7 million a year to 2.9.
The world market paid 86 to 92 all along, but Canada had one level of trade centers, and four by January 1951, nearly full.

- **More of them pay.** In April 1965, after it broke away in the first long game, Canada's 31 levels were full and brought in 318,000 a
  week. An earlier version of this page took that for a sign that more wouldn't help, with a model that gave a level a third of what
  it carries (about 20 trades, and 3 to 18 units of a good to each trade).
- **24 levels**, in Ontario, Quebec and British Columbia, owned by the government (`te_ls_canada_trade_center`): 3,500 cars a week
  take about 390 trades by the method Canada knows, of 480. They need about 190 ships a week and its ports make 180, so
  ships are the next limit. They need 24,000 workers.
- **What it should bring:** about 12 million a year by hand, or some 94% of the old GDP after a year. Hiring takes weeks, so the first
  drop stays. The world market takes in few cars (America alone sells about 4,300 a week there), so their price will fall somewhat.
- **Not cars, groceries or luxury clothes by treaty:** Americans pay less for them (cars 59 to 68) than they fetch in the world market, so
  Canada's treasury would lose on what it buys at home.
- **How big Canada should be:** its real GDP was 7.3% of America's in 1955 and 8.1% in 1965 (Maddison Project). In that game it had about 9
  and 8%, against 12 to 13% inside Britain's market.

## Sources

- Canada: [the No. 2 bill in the Commons](https://api.parliament.uk/historic-hansard/commons/1949/dec/02/british-north-america-no-2-bill-lords),
  [the act](https://justice.gc.ca/eng/rp-pr/csj-sjc/constitution/lawreg-loireg/p1t221.html),
  [the Judicial Committee](https://thecanadianencyclopedia.ca/en/article/judicial-committee-of-the-privy-council),
  [trade with Canada, debate of May 1, 1950](https://api.parliament.uk/historic-hansard/commons/1950/may/01/anglo-canadian-trade),
  [the pipeline of 1950](https://history.alberta.ca/EnergyHeritage/oil/the-leduc-era-1947-to-1970s/scientific-advances-and-pipeline-technology/pipeline-technology.aspx),
  [the plebiscite of 1942](https://en.wikipedia.org/wiki/1942_Canadian_conscription_plebiscite) (Quebec 72% against)
- Philippines: [Bell Trade Act](https://en.wikipedia.org/wiki/Bell_Trade_Act), [Juan Feleo](https://en.wikipedia.org/wiki/Juan_Feleo)
- Transjordan: [Treaty of London (1946)](https://en.wikipedia.org/wiki/Treaty_of_London_(1946))
- Burma: [Panglong Conference](https://en.wikipedia.org/wiki/Panglong_Conference),
  [Burma Independence Act 1947](https://en.wikipedia.org/wiki/Burma_Independence_Act_1947),
  [Karen conflict](https://en.wikipedia.org/wiki/Karen_conflict),
  [the last years of British Burma](https://www.globalsecurity.org/military/world/myanmar/history-british-8.htm)
- Ceylon: [Ceylon Citizenship Act](https://en.wikipedia.org/wiki/Ceylon_Citizenship_Act)

The scenes, letters and remarks in the flavor texts are invented.
