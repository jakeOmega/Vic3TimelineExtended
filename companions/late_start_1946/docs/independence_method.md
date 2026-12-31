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
`te_ls_canada.1` to `.7`, rules in `common/scripted_effects/te_ls_canada.txt`.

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
and cobalt from 27 to 4, of sulfur from 9 to a loss and of iron from 6 to nothing. Its 31 levels of trade centers were busy before and
after. In a save of January 1951 Canada makes about 31,000 oil a week and uses 8,000; Britain uses 30,000 and makes 16,000;
and Canada has three levels of trade centers. By a rough model of that save's prices, Canada's farms, mines and factories earn 125
million a year in Britain's market, 30 in a market of their own, and 36 with 40 levels of trade centers. Morocco, the Sudan and
Tunisia, which left larger markets in 1956 with trade centers given by script, lost half to four fifths of their GDP.

So Canada stays in Britain's market, through a pact that only script makes (`te_ls_commonwealth_market`,
`common/diplomatic_actions/te_ls_canada_market.txt`). It is made just before independence. Either country may end it after five
years; the AI never does. It stands for the wheat contract of 1946, the imperial preference and the war's supply lines. The real
Canada sent only about a fifth of its exports to Britain in early 1950 and three fifths to the United States: the game's Canada
has grown its industry for the market it is in, and this keeps that market.

Whether the engine lets a pact hold an independent country in another's market isn't known (vanilla's two market pacts only give a
subject its own), so there is a way out: two days after independence, if Canada isn't in Britain's market, Britain buys Canada's
spare oil, grain, fertilizer and copper by treaty from two weeks on (`te_ls_canada_contracts`). It is unplayed as well.

## Sources

- Canada: [the No. 2 bill in the Commons](https://api.parliament.uk/historic-hansard/commons/1949/dec/02/british-north-america-no-2-bill-lords),
  [the act](https://justice.gc.ca/eng/rp-pr/csj-sjc/constitution/lawreg-loireg/p1t221.html),
  [the Judicial Committee](https://thecanadianencyclopedia.ca/en/article/judicial-committee-of-the-privy-council),
  [trade with Canada, debate of May 1, 1950](https://api.parliament.uk/historic-hansard/commons/1950/may/01/anglo-canadian-trade),
  [the plebiscite of 1942](https://en.wikipedia.org/wiki/1942_Canadian_conscription_plebiscite) (Quebec 72% against)

- Philippines: [Bell Trade Act](https://en.wikipedia.org/wiki/Bell_Trade_Act), [Juan Feleo](https://en.wikipedia.org/wiki/Juan_Feleo)
- Transjordan: [Treaty of London (1946)](https://en.wikipedia.org/wiki/Treaty_of_London_(1946))
- Burma: [Panglong Conference](https://en.wikipedia.org/wiki/Panglong_Conference),
  [Burma Independence Act 1947](https://en.wikipedia.org/wiki/Burma_Independence_Act_1947),
  [Karen conflict](https://en.wikipedia.org/wiki/Karen_conflict),
  [the last years of British Burma](https://www.globalsecurity.org/military/world/myanmar/history-british-8.htm)
- Ceylon: [Ceylon Citizenship Act](https://en.wikipedia.org/wiki/Ceylon_Citizenship_Act)

The scenes, letters and remarks in the flavor texts are invented.
