# The Americas, Britain and France at home, 1946 to 1955

Eighty-two events in the prefix `te_amer46_` (`te_amer46.1` to `.82`) and three journal entries. The owner's rules of
December 24, 2026: plenty of events for the first five to ten years, no railroading, sanity checks and real alternatives
for every event, journal entries where they fit.

`te_amer46_standing_month` (`common/on_actions/zz_te_amer46_on_actions.txt`) sends each event once, near its date. The header of
`common/scripted_effects/te_amer46_effects.txt` lists the variables. `test_late_start_americas.py` checks that every event is
sent, every text exists, no answer is certain, and that the Red Scare and the French governments run as below.

The first monthly pulse is on February 1, 1946. The two events of January, the steel strike (`.36`) and de Gaulle's
resignation (`.70`), are therefore sent as the game opens, and tried again in February if that didn't work.

## What each chain checks

Every event asks that its country exists and is nobody's subject, and asks again when it opens. Beyond that:

| Chain | Starts only if | What can turn it |
|---|---|---|
| Argentina (`.1` to `.10`) | February 1946. The later ones need **Perón alive and ruling** | Tamborini wins, the vote is put off, Eva Perón stands in 1951, peace with the bishops in 1954. The rising of 1955 needs the quarrel with the Church |
| Colombia (`.11` to `.15`) | February 1948, the conservatives in power, a vote and peace at home | Gaitán's chance of being shot: 70 in 100, 25 with a guard and an inquiry, 80 if his marches are forbidden. If he lives, he stands in 1949 |
| Bolivia (`.16` to `.21`) | July 1946, while Villarroel rules | He flies out or gives way; the voters' choice is honored in 1951; the regiments hold in 1952. Mines, land and American aid follow only a revolution or a deal with it |
| Cuba (`.22` to `.24`) | August 1951. The coup needs a voting Cuba at peace, March to May 1952 | Chibás may live; students armed, or a bargain with Batista. The attack of 1953 needs Batista in power |
| American recognition (`.25`) | any officers' coup above, at most once in 180 days | |
| Guatemala (`.26` to `.30`) | July 1949 with Arévalo's reforms. The American plan needs the land reform to have passed | A milder reform, the company paid in full, the plan refused or called off, unions armed (they win 4 times in 10), or a bargain |
| Costa Rica (`.31`, `.32`) | March 1948, a voting Costa Rica | Ulate takes office and there is no war |
| Venezuela (`.33`) | November 1948, an elected government | each answer |
| Brazil (`.34`, `.35`) | October 1953; August 1954 while Vargas rules | each answer |
| American strikes (`.36` to `.38`, `.53`) | the right to organize is law; for 1952 also a war in Korea, and the eighty days need the law of 1947 | each answer |
| Civil rights (`.39` to `.44`) | segregation is still law | A stronger or weaker plank, and a ruling enforced, left to the courts or defied |
| The Red Scare (`.45` to `.51`) | March 1947, only if the powers are at odds | see below |
| MacArthur (`.52`) | April 1951, America and China both fighting in Korea | each answer |
| Polio (`.54`) | April 1955 | each answer |
| Britain (`.55` to `.69`) | bread, coal, health and steel need the unions in government; the King and the coronation need the monarch | see below |
| France (`.70` to `.82`) | de Gaulle's resignation needs him ruling; the later ones need the republic | see below |

## The three entries

**The Red Scare** (`je_te_amer46_red_scare`, United States). Fear runs from 0 to 100 and starts at 30 with the loyalty order. It
moves a point a month toward 5, plus half of the Cold War's tension, 15 for the Soviet bomb, 10 for a Communist China and 15 for
war in Korea, less 25 once the Senate has condemned McCarthy (10 if the president has answered him). At 60 it starts to do
harm (`te_amer46_great_fear`). It ends at 20 or below from 1950, or in 1957. A player has two buttons, one press a year between
them: speak out (10 less), or publish another list (10 more). The AI never presses them.

**McCarthy** (`te_amer46_USA_joseph_mccarthy`) is an agitator from the speech in Wheeling (`.47`) on, unless the president answers
him the same night. He leaves when the Senate has condemned him or decided that it needn't (`.51`), and otherwise with the entry.
If he dies or is sent abroad first, the hearings and the vote don't come, and the fear eases as if he had been condemned. A role of
his own, Senator, keeps him from leading an interest group: the engine would often have made him Dewey's successor. The main mod
doesn't offer him Grant Leadership either (`te_may_be_given_leadership`). Leaving is `kill_character = { hidden = yes }`.

**The program of 1945** (`je_te_amer46_program`, Britain). Four measures: coal, transport and power, health, and steel. All
four give ten years of a modifier. It ends early if the unions leave the government, or in 1952.

**The Fourth Republic** (`je_te_amer46_fourth_republic`, France). A government's majority starts at 55, or 70 if the assembly
made governments harder to overthrow. It loses 2 a month, 1 more in a war, 1 more against de Gaulle's Rally and 1 more under
Mendès France, and 1 less if legitimacy is 60 or above. At 20 the government falls (`.77`), at most once in 150 days. The
count is kept to February 1956 and decides the ending. If the voters took the single chamber in May 1946, October's vote (`.73`) is about
adding a second one. De Gaulle can be called back, which ends the entry.

## How the AI chooses

Each answer has a weight, and history's is the likeliest almost everywhere, at 50 to 90 in 100. It is never certain. The
exceptions, where the choices are close:

- Chibás (`.22`): 40 in 100 each that he dies or lives.
- Smog (`.67`), Salk's vaccine (`.54`), Mendès France's milk (`.82`) and Poujade (`.79`): the historical answer is a little under half.
- French crises (`.77`): five answers, none over 30 in 100, and de Gaulle 5 in 100.
- Baseball (`.39`): leaving it to Brooklyn, as happened, 59 in 100.

Two weights look at the game: Argentina's purchase of the railways, and the American plan for Guatemala, which falls from
18 to 6 while the Cold War is calm. Taking every step together, **Guatemala's government falls in roughly one game in five**, not in
most games, because five separate decisions have to go the historical way. Cuba's coup is asked in almost every game that has
kept its vote, and succeeds in about two of three.

## Picks for the owner to change

- **Nationalization is a modifier and a payment.** The buildings keep their owners. The events move no ownership.
- **The ruling of 1954 leaves the segregation law standing** unless the president enforces it.
- **French governments fall every 10 to 24 months.** The real ones lasted about seven. Once a year was thought enough to read.
- **George VI's death** has 40 chances in 100 each month from February 1952.
- **Costa Rica without an army** is a modifier. Nothing stops it from building barracks.
- **Félix Gouin** leads France after de Gaulle and takes over the intelligentsia from Léon Blum.
- **McCarthy** belongs to the petty bourgeoisie, with the ideology Authoritarian and the traits reckless and demagogue. The movement
  he backs is the engine's choice, probably the reactionary one: the game's anti-communist movement exists only under a council republic.
- **Eva Perón, Mendès France and Bevan** are in the texts only. They aren't characters.
- The amounts of the modifiers and payments, the Red Scare's figures and the chances above are estimates, set by judgment.

## Sources

Wikipedia, read on December 24, 2026, for the dates and main facts of: Perón's election, the railways and the coup of 1955; the
Bogotazo and the coup of June 1953; the Bolivian revolution; the Cuban coup of 1952; Guatemala's land reform and the coup of
1954; Costa Rica's war; Venezuela in 1948; Vargas; the strikes of 1945 and 1946 and the law of 1947; Executive Orders 9981 and 9835; the
hearings, McCarthy, the McCarran Act and the Rosenbergs; the steel seizure; the ruling of 1954; MacArthur's dismissal; the polio
vaccine; Britain's coal, winter of 1947, health service, steel, *Windrush*, smog and rationing; and the French Republic's
constitutions, strikes, Poujade and the Rally.

From memory, so worth checking: the birth dates and birthplaces of the six people in
`common/character_templates/zz_te_amer46_people.txt` (Lonardi, Rojas Pinilla, Batista, Castillo Armas, Figueres, Gouin); the
Festival of Britain, the coronation, Petrobras, the Monnet plan, Électricité de France, the Abbé Pierre's appeal and Mendès
France's milk; the coalition in Colombia; and small details of the scenes. The people who speak in the flavor texts are invented,
unless they are named. Nothing comes from the Workshop mod.

## Self-checks and log lines

| Line | Good when | If BROKEN |
|---|---|---|
| `late_start_amer46_exile` | a month after somebody is sent abroad they are gone from the country | `exile_character` doesn't work on a ruler, a general or a group's leader. Use `kill_character = { hidden = yes }` in `te_amer46_goes_abroad` |
| `late_start_amer46_seated` | a month after a coup the man made for it rules | `te_amer46_seats_new`. Seat him a day after making him, as with Stalin's heir |
| `late_start_amer46_mccarthy` | the month after Wheeling he is an agitator with the role Senator and leads no group | `add_character_role` in `te_amer46_mccarthy_rises`: give the template `role = character_role_te_amer46_senator` instead |
| `late_start_amer46_mccarthy_gone` | one to two months after he leaves he is nowhere | `te_amer46_mccarthy_leaves`: `every_character` may miss somebody in exile |

`TE_LATE_START` lines, for counting: `taken by its officers` (each coup), `Guatemala fallen to the invasion`, `Gaitan lives`,
and `France, a new government after N fallen`.

## Look for in the next test game

- The steel strike and de Gaulle's resignation open in January 1946, once each.
- France is led by Gouin after January, with a cabinet that is still legitimate, and is still a parliamentary republic.
- Three new entries under "The World After the War", with bars that move: March 1947, January 1947, October 1946.
- France loses four to eleven governments by February 1956.
- Fear passes 60 in 1950 or 1951 if there is a bomb, a Communist China and a war in Korea, and falls after 1954.
- No revolution in the United States, Britain or France that wasn't in earlier test games. The events add radicals.
- Colombia, Bolivia, Cuba and Argentina after a coup: does the new cabinet have enough legitimacy to last?
- A player of the United States, Britain or France should see about two of these a year. More than that at once is worth noting.
