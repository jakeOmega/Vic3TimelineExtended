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

## Sources

- Philippines: [Bell Trade Act](https://en.wikipedia.org/wiki/Bell_Trade_Act), [Juan Feleo](https://en.wikipedia.org/wiki/Juan_Feleo)
- Transjordan: [Treaty of London (1946)](https://en.wikipedia.org/wiki/Treaty_of_London_(1946))
- Burma: [Panglong Conference](https://en.wikipedia.org/wiki/Panglong_Conference),
  [Burma Independence Act 1947](https://en.wikipedia.org/wiki/Burma_Independence_Act_1947),
  [Karen conflict](https://en.wikipedia.org/wiki/Karen_conflict),
  [the last years of British Burma](https://www.globalsecurity.org/military/world/myanmar/history-british-8.htm)
- Ceylon: [Ceylon Citizenship Act](https://en.wikipedia.org/wiki/Ceylon_Citizenship_Act)

The scenes, letters and remarks in the flavor texts are invented.
