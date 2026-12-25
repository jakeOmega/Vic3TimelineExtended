# The Middle East and Africa, 1946 to 1957

Seven stories, 69 events, four journal entries. In each the AI's likeliest answer is what happened, and every event has two
to four answers. The events are in `events/te_meaf46_{palestine,egypt,africa,maghreb}_events.txt`, the rules in
`common/scripted_effects/te_meaf46_effects.txt` and `common/scripted_triggers/te_meaf46_triggers.txt`, the text in
`localization/english/te_meaf46_l_english.yml`. **None of it has been tried in the game.**

An event goes out once, in the first monthly pulse from its date on in which it fits, and its own `trigger` looks again on the
day it arrives. The figures after an answer are the AI's weights; "+" is what the game's state adds.

## Palestine

| Event | When | Answers, history first |
|---|---|---|
| `.1` Egypt: the mandate ends | May 1948, or up to 1951 if Israel is founded late; neither is at war | Invade 14 (+3 with the armed forces in office, -8 under 5 battalions); volunteers 4; stay out 2 |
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
recovery. Israel starts it with about 3 battalions, or 12 if it was founded that month. **How it ends:**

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
| `.30` The garrisons | October 1946, Britain | To the canal 14; out altogether 3; stay in Cairo 2 |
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

## Other rules it touches

- `te_awaits_scripted_settlement` holds the AI's own review of its colonies back for the Sudan (to 1958), the Gold Coast (to
  June 1958), Morocco and Tunisia (to 1959), or until the question is answered for good. Libya, Kenya and the Gold Coast before
  1951 are land that Britain owns directly, which that review doesn't look at.
- Freed countries that leave a large market get trade centers: Libya 1, the Sudan 3, Tunisia 2, Morocco 2, Ghana 5.
  `tools/estimate_economy.py` with the three subjects apart gives Tunisia the GDP it has now, Morocco 5% more and the Sudan 13%
  less; more trade centers didn't help the Sudan. It can't work out Libya and Ghana, which are no countries at the start.
- Four journal entries, each with buttons for a player that the AI leaves alone: the war (offer an armistice), the canal (raid
  the base; talk early), Kenya (an amnesty or a battalion, once a year), the protectorates (settle early; the United Nations).

## Self-checks and log lines

`TE_SELF_CHECK` names: `late_start_palestine_war`, `late_start_palestine_peace`, `late_start_libya`, `late_start_gold_coast`,
`late_start_sultan_returns`. `TE_LATE_START Palestine month=` gives the armies and the land lost each month of the war. Other
lines report independence, the British leaving Egypt and the end of Kenya's emergency.

## Choices and simplifications

- The war's modifiers, the grants (Libya 0.04% of Britain's yearly output, Germany's payment 4% of Israel's) and Kenya's figures
  are estimates chosen by hand.
- Algeria's war from November 1954 isn't here. Stories that ended in 1956 or 1957 run to their end.
- The Mufti's government in Gaza, the Sinai landings of late 1948 and each country's separate armistice are left out.
- Hashim al-Atassi, Danquah, Ben Arafa and the others who weren't leaders in 1946 are made by the event that seats them.

## Sources

English Wikipedia unless named otherwise, read December 24, 2026.

- Palestine: 1948 Arab–Israeli War, 1949 Armistice Agreements, Abdullah I of Jordan, March 1949 Syrian coup d'état, Operation
  Ezra and Nehemiah, Reparations Agreement between Israel and West Germany. Armies in May 1948: Israel 29,677, the Arab states
  23,500 to 26,500. The 700,000 who left and the 160,000 who stayed are the usual estimates, not looked up again.
- Egypt and the Sudan: 1952 Egyptian revolution, Anglo-Egyptian agreement of 1954, Egyptian–Czechoslovak arms deal
- Libya: Kingdom of Libya, Allied administration of Libya, Emirate of Cyrenaica
- South Africa: 1948 South African general election, Defiance Campaign, Freedom Charter. Seretse Khama's exile is from memory
- Gold Coast: 1948 Accra riots; [Ghana's early nationalism](https://www.globalsecurity.org/military/world/africa/gh-history-4-3.htm)
- Kenya: Mau Mau rebellion
- Tunisia and Morocco: Tunisian independence, Mohammed V of Morocco, Revolution of the King and the People. The declaration of
  La Celle-Saint-Cloud is from memory

The scenes, letters and remarks in the flavor texts are invented, except for four signed quotations: el-Nahas, Malan, the
Freedom Charter and Mendès France.
