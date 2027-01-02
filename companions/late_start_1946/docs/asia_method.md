# Asia, 1946 to 1957

Three stories that history had already opened when the game starts: the occupation of Japan, the quarrel of India and Pakistan
over Kashmir with Hyderabad beside it, and the Emergency in Malaya. 47 visible events, three journal entries and one war of
the game's own. History is the AI's likeliest answer, not the only one, and every event checks that its country, its land
and its peace still stand.

| Story | Events | Effects and triggers |
|---|---|---|
| Japan, `te_asia46.1` to `.18` | `events/te_asia46_japan_events.txt` | `te_asia46_japan.txt` |
| India and Pakistan, `.20` to `.45` | `events/te_asia46_india_events.txt` | `te_asia46_india.txt` |
| Malaya, `.50` to `.61` | `events/te_asia46_malaya_events.txt` | `te_asia46_malaya.txt` |

The variables are listed at the head of each effects file. The entries, buttons, bars, modifiers and values are in the files named
`te_asia46_*`, the pulse in `common/on_actions/zz_te_asia46_on_actions.txt`. Test: `test_late_start_asia.py`.

## Japan

Everything here needs Japan to be America's subject still.

| Event | Date | Answers, history first (the AI's weights) |
|---|---|---|
| `.1`, `.2`, `.3` The constitution | February 1946 | America hands over its own draft, lets the cabinet write one, or ends the throne (20, 3, 1). Japan accepts, asks for room for an army, or refuses (20, 8, 1), and America answers a refusal |
| `.4` Land reform | October 1946 | The state buys the landlords' land; a cap on rents; nothing (20, 3, 1) |
| `.5`, `.6` The general strike | January 1947 | Ban it; let it run; find the money (20, 2, 4). After a ban Japan chooses an election, dismissals or works councils |
| `.7` What the occupation is for | March 1948 | Rebuild; finish the reforms; make peace soon (20, 3, 1) |
| `.17` The Tokyo verdicts | November 1948 | Let them stand; no hangings; the emperor too (20, 3, 0) |
| `.8` The Dodge budget, if America chose to rebuild | March 1949 | All of it, with the yen at 360 if the money system allows; in steps; no (20, 5, 1) |
| `.9` The police reserve, in the Korean War or at a tension of 65 | July 1950 | Raise it; refuse; a real army (20, 3, 2) |
| `.10` Orders for Korea, if America fights there | 1950 | All; shared out; no shells (20, 5, 3) |
| `.11`, `.12` The peace | August 1951, or from September 1948 after "peace soon" | With bases; without, and neutral; two more years, once; never (20, 2, 1, 1). Neutral gains 8 in a calm world. Japan signs both treaties, refuses the bases, or holds out a year (20, 3, 1) |
| `.13` Moscow at the conference | after the signing | Walk out; sign; speak for a neutral Japan (20, 2, 3) |
| `.14`, `.15` The first day, and the crowd on the plaza if the bases stay | seven months after the signing | About even |

- The treaty takes effect 210 days or more after the signing, which gives April or May 1952 on the real dates. Then Japan is made
  independent, gets 15 trade centers, and two days later the pact (and military access for the bases, where the
  player's DLC has treaties).
- The entry "The Occupation of Japan" lets America start on a treaty and Japan ask for one (`.18`) from March 1947. The AI
  leaves both alone.
- `te_awaits_scripted_settlement` needs no line for Japan, because the AI's colonial review doesn't look at a puppet. Japan can still
  fight for its independence, and the entry then ends without a treaty.

## India's answer

British India is a country that can be played, as Britain's colony. Nehru, Patel, Gandhi and Jinnah each lead one of its interest groups, so it is
the one that answers, for the Congress and the League together. Pakistan doesn't exist before the partition and can't be asked.

- **May 1947 (`te_ls_india.1`)**: what its leaders would sign. Two countries (AI weight 40), the Cabinet Mission's plan of May 16, 1946 (2), or one
  India with a strong center (2). In fact both parties had accepted that plan in 1946 and taken it back in July. They accepted two countries on June 3, 1947.
- **June 1947 (`te_late_start.4`)**: London decides, and waits for the answer up to 100 days. Its AI weighs partition 40, a dominion 2 and another year 1. If India
  would work the plan, a fourth answer opens at 30 and partition falls to 10. If India wants a strong center, they are 25, 15 and 5.
- **The plan**: India is free and whole. The center had foreign affairs, defense and communications, and a province could ask to change that after
  ten years, so `te_ls_provinces_first` lasts ten. British battalions stay for 18 months.
- **Another year (`te_ls_india.2`)**: India's leaders stay in the viceroy's government (6), or walk out as in 1942 (4), which brings the question back in four months
  at the price of 20% less in taxes for half a year, radicals and worse relations. India is asked again before London is.
- With the AI on both sides India is divided at the first asking in 88 games of 100.

Without a partition there is no Kashmir quarrel, and nobody shoots at Gandhi. Hyderabad still asks for its year.

Sources, read on January 1, 2027: the [statement of May 16, 1946](https://sourcebooks.web.fordham.edu/mod/1946-india-ukpolicy.asp);
Wikipedia on the [Cabinet Mission](https://en.wikipedia.org/wiki/1946_Cabinet_Mission_to_India) and the
[Indian Independence Act](https://en.wikipedia.org/wiki/Indian_Independence_Act_1947). From memory: the meeting at Simla in May 1947. The weights and the
size of every modifier are guesses.

## Indonesia's two answers

The Republic can be played from the first day. It is asked first on both dates, and the
Dutch wait for the answer up to 120 days.

- **October 1946 (`te_ls_indonesia.1`)**: what the Republic would sign. Java and Sumatra and a union under the Dutch crown (AI weight 40, and what
  was initialed at Linggadjati on November 15), all of the Indies or nothing (2, the line of the Nationalists and Masyumi), or the truce of October 14 and no treaty (1).
- **November 1946 (`te_late_start.8`)**: the Dutch decide. The old treaty is on the table only if the Republic will sign it: 20 against 4 for refusing. Otherwise they can
  keep the truce for a year (14), refuse (10, or 6 if it only wanted the truce), or, if it asked for everything, give it everything (1).
- **Without a treaty the Java Sea is closed** (`te_ls_java_sea_closed`, 25% less trade capacity, one year with the truce and two without). By March 17, 1947 the Dutch navy
  had stopped British ships there eleven times. With one, the union costs Indonesia legitimacy and prestige for the two years of the truce.
- **August 1949 (`te_ls_indonesia.2`)**: the conference at The Hague. Carry the debt of the colonial government and leave New Guinea for later (40, what happened), carry it
  only for New Guinea (2), or pay nothing (2).
- **November 1949 (`te_late_start.9`)**: the Dutch keep New Guinea (20), give up everything (3) or stay (2). If Indonesia pays only for New Guinea that is 14, 10 and 4, and they lose the
  debt if they keep it. If it pays nothing, 10, 1 and 8. The debt was 4.5 billion guilders, some 3.9 of them paid by 1956, so it
  lasts six years: 7% of Indonesia's taxes, and 2% more for the Dutch.
- **If they stay (`te_ls_indonesia.3`)**: Indonesia waits two years (3), or sends envoys round the world (7), which brings the question back in six months and adds 15
  to the Dutch weight for leaving. Indonesia names its terms again first. A second refusal is final.
- With the AI on both sides the treaty of 1946 is signed in 78 games of 100 (83 before), and at the first asking in 1949 the Dutch leave in 90 (92 before) and keep New Guinea in 77 (80 before).

Not in it: the two Dutch offensives of July 1947 and December 1948, the federal states that the Dutch founded, and the end of the payments in 1956.

Sources, read on January 1, 2027: Wikipedia on the [Linggadjati Agreement](https://en.wikipedia.org/wiki/Linggadjati_Agreement), the
[Round Table Conference](https://en.wikipedia.org/wiki/Dutch–Indonesian_Round_Table_Conference) and the
[Indonesian National Revolution](https://en.wikipedia.org/wiki/Indonesian_National_Revolution); the House of Commons on the
[ships stopped](https://api.parliament.uk/historic-hansard/commons/1947/mar/17/british-ships-dutch-action); the American telegrams of October 1949 on
[New Guinea](https://history.state.gov/historicaldocuments/frus1949v07p1/d370) and the [debt](https://history.state.gov/historicaldocuments/frus1949v07p1/d378).
The weights and the size of every modifier are guesses.

## Kashmir and Hyderabad

India and Pakistan must both exist, govern themselves and be at peace. The first event waits 80 days after the partition.

**The contest.** Pakistan lets the tribesmen go, asks for a vote or sends its army (`.20`; 20, 4, 1). India flies in troops, asks
the people first, or attacks at Lahore (`.21`; 20, 3, 1). In the first two cases Kashmir is a contest with a bar, as Greece is, and
no war: India's hold starts at 45 and moves each month by twice the difference of the two efforts, half that from November to
February. An effort step costs India 0.03% of its yearly GDP a month and Pakistan 0.06%. The AI adds a step when its side does badly.

- A letter to the United Nations (`.24`) brings a cease-fire to both after 13 months, which is the end of 1948 on the real dates.
  Without it they tire after 20. Either can offer one after six months.
- A line leaves Pakistan the far north at a hold of 75 or more. Below that it also gets the west and Skardu, about the line of 1949. Below 35 it
  gets the Valley too.
- A vote is a year off and goes 60 to 40 for Pakistan. This is a guess: three in four Kashmiris were Muslims, and the largest
  party of the Valley stood with India.
- At a hold of 5 or less India may give up, stand once more or attack (`.31`). At 95 or more Pakistan has the like choice (`.33`).

**The war.** Any of the four "attack" options opens a play of its own (`dp_te_asia46_kashmir_war`), which `te_asia46.34` turns into a war the
next day. Each side's goal is all of Kashmir. When the shooting stops the monthly pulse hands it to the winner. **If the AI
makes peace with nothing settled, the line is drawn as after the contest.** A war between the two that somebody else began while Kashmir is contested ends the same way.

A simulation of the AI's weights, 20,000 times: a line 74%, nearly always the one of 1949; a vote 11%; war 8%; all of it India's 7%.

**Gandhi.** The money owed to Pakistan and the fast (`.25`), the bomb in the garden (`.26`) and the shooting (`.27`), if Gandhi is
alive and leads in India. The guard chosen in `.26` sets the chance of the shooting: 70% with plain clothes and no searches, 20% with
searches, 40% if Gandhi leaves Delhi. The AI's weights make it about 60% in all. If it fails, `.28` follows.

**Hyderabad** is part of India on the start's map. The Nizam asks for a year (`.40`, November 1947): a standstill, accession at once, or
a country of the Nizam's own under India's protection (20, 5, 1). In September 1948 (`.41`): the army, closed roads, a vote, or that country
(20, 4, 4, 1). Then the reports of killings (`.42`), the rising in Telangana (`.43`) and Pakistan's answer (`.44`). If the roads
were closed, the Nizam gives in after eight months (`.45`).

## Malaya

Britain governs `STATE_MALAYA` itself, Singapore included. The Emergency is a contest with a bar and never a war of the game's own.

- **The hold** starts at 40 in June 1948. Each month it moves by -2, +1 for each step of effort (1 to 3), +1 for the guarded
  villages, +0.5 each for good government, citizenship and a date for independence, -1 for a Communist China, -0.5 for a killing
  that nobody answers for, and +1 from 1960, so that it ends. It is won at 95.
- **The decisions:** the union or a federation (`.50`, June 1946), the planters (`.51`), Batang Kali (`.52`), General Briggs's plan
  (`.53`, 1950), the high commissioner's death (`.54`, 1951), Tanjong Malim (`.55`, 1952), the election of 1955 and the date (`.56`) and
  Baling (`.57`, at a hold of 55 or more).
- **Independence** two years after the election, at once, after the Emergency or never (20, 3, 4, 1). The new country is `MLY`, defined
  here, with a flag of vanilla's parts, Singapore inside it, Tunku Abdul Rahman at its head and a British pact. It fights on if it must.
- **Defeat** (`.58`) makes it a one-party state under Chin Peng, whether it was British or free.

The same kind of simulation, with a Communist China from late 1949: won in 91% of cases, the middle one in 1956 and most between 1954 and 1961;
settled by talks 9%; lost in fewer than 1%. The real Emergency was declared over on July 31, 1960, with little fighting after 1955.

## Defaults picked for the owner to change

- Kashmir is a contest first, and an open war only by choice. The real war of 1947 and 1948 was undeclared and stayed inside Kashmir.
- The AI never tries the emperor, and it leaves every button about Japan's peace alone.
- A neutral Japan is possible, more likely in a calm world.
- Gandhi may live. Jinnah is not in the story: in the game Jinnah leads a group in India, and nothing moves that person to Pakistan at the
  partition. His death in September 1948 is left out for that reason.
- Malaya becomes free with Singapore in it, because the game keeps both in one state.
- Okinawa stays American after the peace, and nobody is asked about it before 1955.

## Sources

Wikipedia, read on December 24, 2026: [Constitution of Japan](https://en.wikipedia.org/wiki/Constitution_of_Japan),
[February 1 General Strike](https://en.wikipedia.org/wiki/February_1_General_Strike_(1947)),
[Reverse Course](https://en.wikipedia.org/wiki/Reverse_Course), [Dodge Line](https://en.wikipedia.org/wiki/Dodge_Line),
[Treaty of San Francisco](https://en.wikipedia.org/wiki/Treaty_of_San_Francisco),
[the war of 1947 and 1948](https://en.wikipedia.org/wiki/Indo-Pakistani_war_of_1947–1948),
[Assassination of Mahatma Gandhi](https://en.wikipedia.org/wiki/Assassination_of_Mahatma_Gandhi),
[Annexation of Hyderabad](https://en.wikipedia.org/wiki/Annexation_of_Hyderabad),
[Malayan Union](https://en.wikipedia.org/wiki/Malayan_Union), [Malayan Emergency](https://en.wikipedia.org/wiki/Malayan_Emergency)
and [Briggs Plan](https://en.wikipedia.org/wiki/Briggs_Plan). The land reform is from M. Williamson's article of 1951, the police
reserve from the [National Diet Library](https://www.ndl.go.jp/modern/e/cha5/description13.html), the 55 crore rupees from
mkgandhi.org. From memory: Kennan's visit to Japan, the Tokyo verdicts, the crowd of May 1, 1952, the Pakistani battalions of May 1948,
the Malayan election of 1955, Baling and most of the small details in the flavor texts. The people who speak there are invented.

Estimates, not sources: the money each contest costs, every chance named above, the size of the modifiers, the two
battalions Malaya starts with, and Japan's 15 trade centers. Hyderabad's four stand for some 22,000 state troops. `tools/estimate_economy.py` with Japan in a market of its own puts its output a little above that inside
the American market, with few trade centers or many, so the number matters little there. The main mod's rule for new countries
would add to the 15 (its own figure for Japan is about 47, by estimate), so `te_asia46_free_japan` keeps Japan out of it
(`te_nct_skip`, 60 days) until a test game compares the two.

## Not tried in the game

- Whether the Kashmir play becomes a war (`late_start_kashmir_war`), and whether the line leaves Pakistan its part
  (`late_start_kashmir_line`).
- Whether Japan's treaties are valid two days after its independence, and whether `create_country` founds `MLY`
  (`late_start_malaya_independent`) and `HYD` with the rulers made for them.
- Whether the AI, asked by a button's weight, adds effort too often. The waits are five months in Kashmir and eight in Malaya.
