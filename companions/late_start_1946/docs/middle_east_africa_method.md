# The Middle East and Africa, 1946 to 1962

Nine stories, 98 events, five journal entries. In each the AI's likeliest answer is what happened, and every event has two
to four answers. The events are in `events/te_meaf46_{palestine,egypt,suez,africa,maghreb,algeria}_events.txt`, the rules in
`common/scripted_effects/te_meaf46_effects.txt` and `common/scripted_triggers/te_meaf46_triggers.txt`, the text in
`localization/english/te_meaf46_l_english.yml`. **None of it has been tried in the game.**

An event goes out once, in the first monthly pulse from its date on in which it fits, and its own `trigger` looks again on the
day it arrives. The figures after an answer are the AI's weights; "+" is what the game's state adds.

## Palestine

| Event | When | Answers, history first |
|---|---|---|
| `.1` Egypt: the mandate ends | May 1948, or up to 1951 if Israel is founded late; neither is at war | Invade 20 (+3 with the armed forces in office, -14 under 5 battalions); volunteers 4; stay out 2 |
| `.2` Syria, Lebanon, Iraq, Saudi Arabia | Egypt is at war | Join 15 (Saudi Arabia 4; -6 under 2 battalions); volunteers 5 (Saudi Arabia 14); stay out 2 |
| `.3` Transjordan's Legion | The same | Hold the hills 14; go to the sea 3; stay out 4 |
| `.4` Israel's arms | A week in | Czech rifles 14; volunteers from overseas 4; everyone called up 3 |
| `.5` The truce of four weeks | A month in | Accept 14; fight on 5 |
| `.6` Lydda and Ramle | Month 2, unless a quarter of Israel is occupied | No order given 10; drive them out 6; forbid it 3 |
| `.7` Count Bernadotte | Month 4 | Disband the Stern Gang 14; a slow inquiry 3; his plan, and an offer of armistice 2 |
| `.8`, `.9` Rhodes | Month 8, then every four months | The side that lost more ground offers 14 or fights on 4; the other accepts 15 or refuses 3 (+7 if it is winning) |
| `.10`, `.11`, `.12` What the war decides | The day after | See below |
| `.13` Who is to blame | Every Arab country that didn't win | The cabinet goes 10; officers tried 4; the allies' fault 6 |
| `.14` The camps | Syria and Lebanon | Camps 13; citizenship 4 (Lebanon 1); the road closed 2 |
| `.15` The west bank | April 1950 | Annexed 14; held in trust 4; annexed, and everyone votes 2 |
| `.16`, `.17` Damascus | March and August 1949, after a lost war | Al-Za'im's coup 14, and his fall 14; or it is stopped, bought off, survives |
| `.18` The Jews of Baghdad | March 1950 | They leave and their property stays 14; with their property 3; nobody leaves 3 |
| `.20`, `.21` Abdullah | July 1951 | To pray as always 13 (shot 3 times in 4); guarded 5 (1 in 4); stays away 2. Then Talal 14 or Hussein 5 |
| `.22` Money from Germany | January 1952 | Accept 12; refuse 4; goods only 3 |
| `.23` One state, two armies | June 1948, where Britain left a single Palestine | A federation 9; the Haganah disarmed 8; the ships let in 2 |

**The war.** Egypt opens the play, so Britain isn't called in by its pact of 1936 with Egypt; the others join the war, not the
play. `te_meaf46.100` makes it a war the next day, because `war = yes` isn't honored in a running game. Until it is settled the
Arab armies have 15% less offense ("No Common Command"), and Israel 35% more defense, half as many conscripts again and faster
recovery. Israel starts it with about 3 battalions, or 12 if it was founded that month. It regains 20 war support a month while less
than a quarter of it is occupied, as the Communists do in China (unplayed): of the five wars whose end is known it had lost four, one after seven months
in which nobody held any of its land. **How it ends:**

- **An armistice** (`.9`, or the button from the fourth month): each side keeps what it holds in the state of Palestine, Gaza
  goes to Egypt, and a part of the west bank that Israel's army holds goes to Israel. If everything Israel has is occupied when
  the armistice is signed, that counts as a defeat.
- **Peace by the AI's own hand**, which it makes when both sides are tired: the same as an armistice. The monthly pulse sees that
  the war is gone. Occupied land has gone back by then, so only Gaza changes hands.
- **Egypt's goal is enforced:** Egypt chooses one Palestinian state 8, a division with Transjordan 7, or a small Israel on the
  coast 4. A player who was Israel goes on as Egypt in the first two.
- **Israel's goal is enforced:** recognition 10, the west bank 4, or a payment 3.

Everyone who fought Israel has a truce of five years with it after that.

**People.** From the start of the war until eleven months after it, 53,000 Arabs a month leave Israel (75,000 if `.6` drove them
out, 21,000 if it forbade it) while more than 160,000 are left. Most go to the west bank, the rest to Transjordan, Lebanon and
Syria. They move through the main mod's refugee effect, so its census counts them. `.18` moves 9,500 Jews a month from Iraq for
a year.

## Egypt and the Sudan

| Event | When | Answers, history first |
|---|---|---|
| `.30` The garrisons | October 1946, Britain | To the canal 14; out altogether 1, since it ends the Canal Zone raids and two of the officers' reasons (it was 3, and came in five of twelve test games); stay in Cairo 2 |
| `.31` The treaty of 1936 | October 1951 | Torn up 13; more talks 4; a Western command 2 |
| `.32` Ismailia | January 1952, if it was torn up | The barracks stormed 14; surrounded 4; pull back 2 |
| `.33` Cairo burns | The day after `.32`'s first answer | The government dismissed 14; kept 3; the king turns to London 3 |
| `.34` The Free Officers | July 1952, with two of five reasons | The king sails 14; a republic at once 3; they are arrested 3 (+3 at 60 legitimacy); a bargain 2 |
| `.35` Land | September 1952 | 200 feddans 14; a tax 4; nothing 2 |
| `.36` The child king | June 1953 | A republic 14; the officers go back to barracks 4 |
| `.37` Naguib or Nasser | March 1954 | Nasser 14; Naguib and parliament 4; both 2 |
| `.38` Eight shots | October 1954 | The Brotherhood broken 12; one man tried 4; a pardon 1 |
| `.39` The canal base | October 1954, or after two raids, or when Britain likes | Out in twenty months 14; out now 2; stay 3 (+4 while Egypt is at war). A refusal is asked about once more after two years, or after two more raids |
| `.40`, `.41` The Sudan | February 1953, December 1955 | Three years, then a choice 14; free now 3; no 2. Then independence 15, union with Egypt 3, a dominion 1 |
| `.42` Arms | September 1955 | Czech arms 13 (+3 with the British still there); American rifles 3; a dam first 3 |

The officers' reasons are a lost war, the British army, Ismailia, estates worked by tenants, and a garrison that stayed in
Cairo. An Egypt that won its war and got the British out isn't likely to see them. When the British leave, the pact that lets
them station troops ends with them.

Britain's army in Cairo keeps a hold on the king's ministers (5% more influence for five years) and gives the officers a
grievance. Storming the barracks at Ismailia restores order on the canal (3% more prestige for two years), and a siege costs
2% while it lasts. A broken Brotherhood gives Nasser 5 legitimacy, and one left alone keeps its hidden arms for five years.

## Suez

| Event | When | Answers, history first |
|---|---|---|
| `.43` Egypt takes the canal | July 1956 if the British have left or promised to, otherwise July 1957; Egypt independent and at peace | Nationalized, with payment 18 (if the officers don't govern, -8 with the British still there and -3 once they've gone); half of the tolls 2; an international board 1 |
| `.44` France's plan | October 1956 | To London with it 16 (-6 at war); no 3 |
| `.45` Israel | A week later, if France has a plan | Attack across Sinai 16 (-10 at war); French planes instead 4 |
| `.46` Britain | Ninety days after `.43` | Land 18 (-10 at war, -12 if it left in 1946); a users' association 2 (+3 if it left in 1946); let Egypt have it 1 |
| `.47` The United States | Eight days later | No dollars and no oil 16; silence 2; a loan 1 |
| `.48` The Soviet Union | Eleven days | A letter about rockets 14 (only with the bomb); protest and wheat 4; nothing 1 |
| `.150` Port Said | The landing, on the twelfth day | Rifles for the town and ships sunk in the canal 15; the army saved 3 |
| `.49` Britain again | The fourteenth day | Cease fire and leave 17; go on 2 (+12 if the Americans didn't object, or +6 if Britain left in 1946) |

By the weights a landing that ends in a withdrawal comes about 6 times in 10, if the officers govern Egypt and nobody is at war.

**After an early exit** (`te_meaf46_left_in_1946`, `.30`'s second answer) the crisis comes all the same: Egypt takes the canal about 8 times
in 10, whoever governs it. Britain then lands about 1 time in 2 instead of 6 in 7. With no base in Egypt and no right to return, the landing
costs 1% of a year's output instead of 0.5% and 15 infamy instead of 10, and staying costs another 1% for a new base. The figures are
guesses (Jake's yes, January 1, 2027).

**What it costs.** Britain's prestige falls by 20% if it lands and withdraws, 10% if it goes on against the Americans' will, 8% if it
lets Egypt have the canal and 5% with a users' association. France's falls by 10% if it took part in a landing that failed. One
point comes back each year ([systems_method.md](systems_method.md#standing)). Going on also costs 15 infamy, 3% of a year's output if the Americans have
stopped the money, and five years of a garrison. Egypt gains 10% for ten years by a withdrawal, besides the 10% for the canal.

**It is no war of the game's own.** The real one lasted nine days, and a landing in the game would be two armies crossing Egypt for a year.
The canal is Egypt's building from the start here, and the company is an Egyptian one, so taking it over changes no owner: the
events give Egypt the tolls (2% more tax) and the standing. Left out: the Australian prime minister's mission to Cairo, the
pilots' walkout, Hungary in the same week, the oil pipeline blown up in Syria, and Pearson's plan beyond a mention of the blue helmets.

## Libya, South Africa, the Gold Coast, Kenya

| Event | When | Answers, history first |
|---|---|---|
| `.50`, `.51`, `.52` Libya | November 1949, late 1951, December 24, 1951 | One Libya 15, split with Italy 2, kept 2; the Fezzan joins 8, joins but France keeps an airstrip 8, stays 3; free with a grant 15, without 3, kept 1 |
| `.53`, `.54`, `.55` Libya's first years | 1951 to 1953 | Federal under Idris 14, unitary 4, a republic 2; parties banned 14, not 4; bases for both 12, Britain only 3, none 2 |
| `.60` South West Africa | December 1946 | As before 12; annexed 3; trusteeship 1 |
| `.61` Two reports | March 1948 | Fagan's 10 (the National Party wins 65 in 100); no change 6 (58); the country seats 3 (47) |
| `.62` or `.63` The election | May 1948 | Malan 14, slowly 3, a coalition 2; or Smuts carries on 12, or reforms 4 |
| `.64` Apartheid | 1950, with the National Party in office | All of it 14; pass books only 3; shelved 1 |
| `.65`, `.66` Defiance, Kliptown | June 1952, June 1955 | Arrests 12, emergency powers 6, the signs come down 1; names taken 13, left alone 4, answered 1 |
| `.67` Seretse Khama | March 1950, Britain | Kept in London 13; recognized 4 |
| `.70`, `.71`, `.72` Gold Coast | March 1948, January 1950, February 1951 | The six arrested and a commission 12, fair prices 4, neither 2; Nkrumah jailed 13, heard 4; he governs 15, Danquah 3, suspended 2 (asked once more after two years) |
| `.73`, `.74` | August 1954, March 1957 | A cocoa fund 13, federal 3, farmers paid 4; independence 15, a dominion 3, no 1 |
| `.80` Kenya | October 1952 | Emergency 14 (strength 60); a land commission 4 (40); the police 3 (70) |
| `.81`, `.82`, `.83` | March 1953 to December 1954 | The home guard 13 or courts-martial 4; Anvil 13, General China 5, hold 2; villages 12, the Highlands opened 3, more money 3 |
| `.84` or `.85` The end | Strength 0, or 90 and more | Seats for Africans 12, the camps opened 3, powers kept 4; or terms 8, brigades 9 |

- **The Gold Coast** becomes a new country, `GHA`, a British colony with a government of its own that also gets Britain's part
  of Togoland. It is called the Gold Coast while it is
  anyone's subject, and Ghana after that.
- **Kenya's bar** moves by +1 a month, less 1 for each of: a land commission, the home guard, Anvil, the villages, and a half
  for Kenyatta's arrest. On the real course it reaches 0 about the end of 1955.
- **The election of 1948** counts as won if the game's own has already put the National Party's groups in office.
- **Who is pleased, who is not.** Afrikaner shopkeepers and farmers like apartheid and the arrests. Settlers and officers resent a
  land commission in Kenya, and like the emergency's powers kept.

## Tunisia and Morocco

| Event | When | Answers, history first |
|---|---|---|
| `.90`, `.91` Tangier | April 1947 | The thanks left out 14, or read 3; then Juin 12, or Labonne's reforms 4 |
| `.92` The note to the Bey | December 1951 | Refused 13; home rule 4 |
| `.93` Farhat Hached | December 1952, after a refusal | A general strike 13; the United Nations 5 |
| `.94` The Glaoui's petition | August 1953 | The Sultan exiled 12; the Glaoui refused 6; the Sultan signs 3 |
| `.95` Carthage | July 1954, after a refusal | Home rule 9 (+8 once the war in Vietnam is over); troops 5; free now 1 |
| `.96` Home rule | June 1955 | Bourguiba 13; Ben Youssef 4 |
| `.97` The Sultan's return | November 1955 | He returns 14; a throne council 3; troops 3 |
| `.98` Both protectorates | March 1956, or by the button | Both free 15, and the Sultan comes home if still in exile; put off for 400 days 4 (+3 while Vietnam's war goes on); never 1 |

Settlers' friends sat in every French cabinet of these years, so home rule in `.92` and the Sultan's return in `.97` cost the
Fourth Republic 10 of its majority, and landowners and the army take sides on each answer.

## Algeria

War comes in 79% of games by the AI's weights, home rule in 18% and independence in 3%, over the steps of 1947, 1948 and 1954
together. The twenty-fourth test game had home rule, the twenty-fifth the war.

| Event | When | Answers, history first |
|---|---|---|
| `.110` The statute | September 1947 | Two colleges 14; one person, one vote 2; no assembly 3 |
| `.111` The Assembly's election | April 1948, after two colleges | Rigged 13; an honest count 4 |
| `.112` All Saints' Day | November 1954, if the election was rigged, there was no assembly, or `.113` refused | Police 14 (strength 20); order, then reforms 4 (15); a division 3 (12) |
| `.113` Abbas's motion | November 1954 instead, if the votes were honest | Home rule 11; refused 4; independence 2 |
| `.114` Philippeville | August 1955 | A free hand 12; courts 4; Soustelle's reforms 3 |
| `.115` Tomatoes in Algiers | February 1956 | Conscripts 14; Catroux stays 3; regulars only 3 |
| `.116` Ben Bella's airplane | October 1956, once Morocco and Tunisia are independent | Brought down 14; let fly 4; met in Tunis 2 |
| `.117` The Casbah | January 1957 | Massu 13; the police 4; a truce 2 (works 2 times in 5) |
| `.118` The Morice Line | June 1957, if a neighbor shelters the FLN | Built 13; over the frontier 3; no fence 2 |
| `.119` Guests with rifles | Tunisia and Morocco, each from April 1956 once independent | Camps 14; beds only 4; disarmed 1 |
| `.120` The balcony | May 1958 with patience at 50 or less, or any time from June 1956 at 25 or less; not if de Gaulle rules | De Gaulle 14; the generals dismissed 3; they govern 1; independence now 2 |
| `.121` Cairo | December 1954, Egypt | Rifles 13; the radio 4; neither 2 |
| `.122` Three choices | September 1959 | Self-determination 14; one summer more 4; partition 1 |
| `.123` Four generals | April 1961, if the choice was promised and de Gaulle rules | To the soldiers by radio 14; a blockade 4; give way 1 |
| `.124` Évian | March 1962 if the choice was promised, any time once patience is at 5, or by the button | Independence 15; partition 2; broken off 2, and asked again after 400 days |
| `.125` Two governments | Summer after independence, Algeria | Ben Bella 14; Ben Khedda 4; an assembly under Abbas 3 |
| `.126` The harkis | The month after independence | Left 12 (90,000 people come all the same); brought over 4 (250,000) |
| `.127` Quiet in the mountains | Strength 0 | One vote each 8; home rule 7; as before 4 |
| `.128` *La Question* | March 1958, if Massu had the city | Seized 12; left on sale, with an inquiry 4 |
| `.129` The countryside is lost | Strength 95, once | Talks 9; more men 8 |
| `.130` Sakiet | February 1958, if Tunisia shelters the FLN | Mediation 12; an apology 4; no mediators 3 |

The war is two figures, not a war of the game's own. Both have a bar in France's journal entry.

- **The FLN's strength**, 0 to 100, grows by 1.25 a month, by 0.5 more under 20. Tunisia's camps add 0.4, Morocco's 0.3, Egypt's
  rifles 0.25. Reforms take off 0.4, conscripts 1, the line 0.8 and the offensives 1.25 (for 22 months).
- **France's patience** starts at 100, or 85 while the war in Indochina goes on. A month takes 0.6, 0.01 for each point of the
  FLN's strength and 0.4 with conscripts there. De Gaulle's return gives back 55.
- **The real course** in these figures: strength 50 in the summer of 1956, 44 after the battle of Algiers, 54 in May 1958, when
  patience is 27 and the generals rise, 33 after the offensives and 42 in March 1962.
- **How it ends** if every AI answers by the weights, in 20,000 runs of the same sums outside the game: independent as at Évian 69%
  of the time, independent in the crisis of 1958 10%, divided 14%, the FLN beaten 7%. Half of the wars end in 1962, one in five
  before 1960.
- **Independence** makes the vanilla tag `ALD`, with all five states or, divided, with Constantine and the eastern Sahara. 85% of
  the French, Spanish and Jewish population leaves for France at once after a war, and a quarter of the French after an agreement
  without one. The main mod's `decolonization_events.23` then asks Algeria about those who stayed. Home rule is a protectorate, as
  in the main mod.
- **A player** as France has three buttons: an offer to fighters who give up, a sweep (either, once a year), and the talks, after
  a year of war. Releasing Algeria from the Colonial Holdings panel ends the entry without an outcome.

## Other rules it touches

- `te_state_awaits_scripted_settlement`, a new hook in the main mod, keeps the main mod's own wars of independence
  (`decolonization_events.9`, `.13`, `.70` and a collapse's wave) out of land whose story is told here: Algeria until 1958 or while
  its war runs, Kenya until 1955 or while its emergency runs, the Gold Coast to 1954, Libya to June 1952. Without it Algeria could
  have had two wars at once.

- `te_awaits_scripted_settlement` holds the AI's own review of its colonies back for the Sudan (to 1958), the Gold Coast (to
  June 1958), Morocco and Tunisia (to 1959), or until the question is answered for good. Libya, Kenya and the Gold Coast before
  1951 are land that Britain owns directly, which that review doesn't look at.
- Freed countries that leave a large market get trade centers: Libya 1, the Sudan 3, Tunisia 2, Morocco 2, Ghana 5, Algeria 5
  (2 if divided).
  `tools/estimate_economy.py` with the three subjects apart gives Tunisia the GDP it has now, Morocco 5% more and the Sudan 13%
  less; more trade centers didn't help the Sudan. It can't work out Libya, Ghana and Algeria, which are no countries at the start.
- Five journal entries, each with buttons for a player that the AI leaves alone: the war (offer an armistice), the canal (raid
  the base; talk early), Kenya (an amnesty or a battalion, once a year), the protectorates (settle early; the United Nations),
  Algeria (above).

## Self-checks and log lines

`TE_SELF_CHECK` names: `late_start_palestine_war`, `late_start_palestine_peace`, `late_start_libya`, `late_start_gold_coast`,
`late_start_sultan_returns`, `late_start_algeria`, `late_start_de_gaulle_returns`. `TE_LATE_START Palestine month=` gives the armies and the land lost each month of the war. `TE_LATE_START
Algeria strength=` gives the two figures each month of that war. Other lines report independence, the British leaving Egypt, each step of Suez and the end of Kenya's emergency.

## Choices and simplifications

- The war's modifiers, the grants (Libya 0.04% of Britain's yearly output, Germany's payment 4% of Israel's) and Kenya's figures
  are estimates chosen by hand.
- Stories that ended in 1956 or later run to their end, Algeria's to 1962.
- Algeria's figures are chosen so that the real answers give roughly the real dates. Its cost is 0.02% of France's yearly output a
  month, 0.06% with conscripts.
- Left out of Algeria's story: Messali Hadj's own fighters, the settlers' week of barricades in January 1960, the terror of the OAS
  beyond a mention at Évian, and the killings of October 17, 1961 in Paris.
- The Mufti's government in Gaza, the Sinai landings of late 1948 and each country's separate armistice are left out.
- Hashim al-Atassi, Danquah, Ben Arafa and the others who weren't leaders in 1946 are made by the event that seats them.

## Sources

English Wikipedia unless named otherwise, read December 24, 2026.

- Palestine: 1948 Arab–Israeli War, 1949 Armistice Agreements, Abdullah I of Jordan, March 1949 Syrian coup d'état, Operation
  Ezra and Nehemiah, Reparations Agreement between Israel and West Germany. Armies in May 1948: Israel 29,677, the Arab states
  23,500 to 26,500. The 700,000 who left and the 160,000 who stayed are the usual estimates, not looked up again.
- Egypt and the Sudan: 1952 Egyptian revolution, Anglo-Egyptian agreement of 1954, Egyptian–Czechoslovak arms deal
- Suez: Suez Crisis, Protocol of Sèvres, read December 31, 2026. The company's hundred million dollars a year against Egypt's three is
  what Nasser said in his speech. That the marshals knew how few rockets could reach London is a guess
- Libya: Kingdom of Libya, Allied administration of Libya, Emirate of Cyrenaica
- South Africa: 1948 South African general election, Defiance Campaign, Freedom Charter. Seretse Khama's exile is from memory
- Gold Coast: 1948 Accra riots; [Ghana's early nationalism](https://www.globalsecurity.org/military/world/africa/gh-history-4-3.htm)
- Kenya: Mau Mau rebellion
- Tunisia and Morocco: Tunisian independence, Mohammed V of Morocco, Revolution of the King and the People. The declaration of
  La Celle-Saint-Cloud is from memory
- Algeria: Algerian War, Toussaint Rouge, 1948 Algerian Assembly election, Organic Statute of Algeria, Battle of Algiers (1956–1957),
  La Question, May 1958 crisis in France, Algiers putsch of 1961, Évian Accords, Harki, Ahmed Ben Bella, 1962 Algerian crisis;
  [the military aspects of the war](https://www.cheminsdememoire.gouv.fr/en/node/8647);
  [Mollet in Algiers](https://www.historytoday.com/archive/france-1956-decisive-moment). From memory: the airplanes and the
  seventy dead at Sakiet, the 5,000 volts, the shots at Batna, Khenchela and Arris, Abbas's trade, the shouts of "enough" in 1962
- The costs of each answer, read December 27, 2026: [the note on Tunisia](https://history.state.gov/historicaldocuments/frus1951v05/d784),
  whose French majority might have split; [Morocco in 1955](https://time.com/archive/6828149/morocco-violence-vacillation);
  [the shots at Nasser](https://en.wikipedia.org/wiki/Attempted_assassination_of_Gamal_Abdel_Nasser)

The scenes, letters and remarks in the flavor texts are invented, except for six signed quotations: el-Nahas, Malan, the
Freedom Charter, Mendès France and two by de Gaulle.
