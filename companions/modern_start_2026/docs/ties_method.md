# How countries stand to each other

`data/ties/relations.csv` has a row for each pair that was on good or bad terms on January 1, 2026, and `tools/build_ties.py` writes
them to `common/history/diplomacy/te_modern_start_ties.txt`. Not played yet.

Without them every pair but Germany's with the EU began at 0. In the fifth test game Russia and Ukraine stood at -32 after eight
months of war, and Israel and the Palestinians at +23.

- **The figures are judgments from memory**, not measurements: 80 friendly, 50 amicable, 20 cordial, and the same below zero.
  A note says what lies behind a figure that would otherwise surprise. -100 is a war between the two.
- **EU members** the table doesn't name have 40 with each other, and Hungary 10. Germany's own are in
  `te_modern_start_relations.txt`, because the EU loses cohesion when its leader is on bad terms with a member.
- **NATO members** neither covers have 30 with each other. In the twentieth test game Canada, Turkey, Iceland and others stood at 0 with
  most of their allies, and were the likeliest to refuse them.
- **A pair left out** starts at 0, as before.
- **No designs on a fellow member.** The AI chooses whom it would conquer by its strategy and by culture, whatever the bloc. Austria, German
  by culture and out for land, had such a plan for Germany in test games 30 and 33. A plan makes a country hostile, which takes 1,000 off its
  wish to stay, and at -600 it goes: in game 33 Austria left the EU on January 8. In game 30 the EU was a trade league, which a member can't leave so
  easily. The main mod now turns an AI member's plan to conquer or dominate a fellow member into friendship at the leader's monthly pulse, if
  the two are at peace and on fair terms (#3413), and a member on such terms with the leader loses at most 50 for its attitude. Austria's relations
  with Germany open at 60, so that covers it from the first day, and this start's own rule is gone. Unplayed. `TE_DIPLOMATIC_FRAMEWORK plan
  dropped` names the two.
- **No rivalries are declared.** The main mod lets a nuclear power threaten a rival that claims its land, so a rivalry between India and
  Pakistan could open a nuclear crisis in the first months.
- **Thailand and Cambodia** have a truce for a year, for the ceasefire of December 27, 2025
  ([NPR](https://www.npr.org/2025/12/27/g-s1-103785/thailand-cambodia-new-ceasefire-agreement)).
- **To watch:** bad relations may make an AI with a claim likelier to go to war. No new war began in the fifth game, without them.
- **Morocco and Western Sahara** have a truce for ten years: [forces_method.md](forces_method.md).

## No plans without a quarrel

The saves of test games 30 to 37 keep each AI country's plan for every other, with its reasons. The AI wants the land where its own
culture lives, and opposes its strongest neighbor, and neither looks at relations. Some 65 to 75 plans to conquer or dominate stood in every game,
about 57 of them without a quarrel: Burkina Faso against Niger, its ally at 80; Russia against Belarus, also at 80; Turkey against Syria at 60;
Eswatini and Lesotho against South Africa, Kenya against Ethiopia, Mauritius and Brazil against France. Each made its country hostile and had it
damage relations all year. The plans to oppose made rivals of Myanmar and Malaysia and of Pakistan and Iran in eight games of eight, and of
Chile and Argentina, the Emirates and Iraq, and Jordan and Syria in seven. None had led to a war by January 2027.

So until 2036 an AI country's plan to conquer, dominate or antagonize another needs a quarrel: relations of -20 or worse, a war or a
diplomatic play between them, a claim on the other's land, or a rivalry with a player. `te_modern_start_drop_unfounded_plans` drops the others on
January 2 and 11 and each month, to friendship where relations are cordial, else to none. The rule names no country. By the save of December 1,
2026 of the thirty-seventh game these would stay, among others: India and Pakistan both ways, Israel and the Palestinians both ways,
Kosovo on Serbia, South Korea on North Korea, Japan on Russia, Morocco on Algeria, Ethiopia on Eritrea, Rwanda on Burundi, Yemen on
the Houthis, Venezuela on Guyana, Syria on the northeast and China on the Philippines.

- **Where it comes from:** the 1946 start drops such plans each month too, but by a list of countries that may fight. The main mod does it
  between members of a bloc (#3413), and Austria's plan for Germany, dropped once on January 11, didn't return all year in games 34 to 37.
- **Played in the thirty-eighth game, all 2026.** 52 plans of conquest and 95 to oppose fell on January 2, and no more than 2 of conquest in any month after.
  Three stood on better than poor terms at the end, each on a claim: China on Bhutan, South Sudan on Sudan, the Philippines on Malaysia. The rivalries above are gone.
  Plans to oppose keep coming back, up to 31 a month, and are dropped again.
- **To read in a game:** `TE_MODERN_START plans dropped` gives the two counts each month, and `plan dropped against` and `by` name the plans of conquest.
  The self-check `modern_start_plans` in April is BROKEN when more than 15 plans of conquest came back within a month.

## Embargoes

### Why each one stands

The main mod counts an embargo as sanctions while its target gives cause ([the rules](../../../docs/systems/mod_systems/sanctions.md)).
The table's `basis` says what each of the 14 rests on, and `te_modern_start_sanctions_causes` sets it as history loads. In test game 33 all
fourteen stood from January to September 2026.

- **`land`, six:** Germany, Britain, Canada, Japan, Australia and Norway on Russia. Russia is on record as having taken land from
  Ukraine by war, and Ukraine claims it. They end when Russia gives it back or Ukraine drops its claims.
  Russia is also on record as having opened a war of aggression on Ukraine
  ([UN General Assembly resolution ES-11/1](https://en.wikipedia.org/wiki/United_Nations_General_Assembly_Resolution_ES-11/1), March 2, 2022), a cause of its
  own while the war goes on. The main mod counts a war begun before the start only where it is told (`ATTACKED` in the tool). No row rests on it alone.
  It isn't marked as a war for land Russia claimed (`te_sx_ac`), which would move AI countries a third as often: the main mod means a war opened to
  get claimed land back, this one is a war of conquest in the start (`dp_conquer_state`), and Russia claimed the four regions only in September 2022.
- **`act`, four:** the American ones, by the Sanctions Act on the trade law. Congress wrote the sanctions on Cuba into law in 1996
  ([Helms-Burton Act](https://en.wikipedia.org/wiki/Helms%E2%80%93Burton_Act)) and those on Iran, Russia and North Korea in 2017
  ([Public Law 115-44](https://www.congress.gov/115/plaws/publ44/PLAW-115publ44.htm)). In the game an Act covers all of a country's
  sanctions. They cost no influence, and no government can lift them before it repeals the Act. The one on Russia has its cause too.
- **`bomb`, two:** Japan and South Korea on North Korea, which joined the Non-Proliferation Treaty in 1985, left it in 2003 after the
  [IAEA found it in breach](https://en.wikipedia.org/wiki/North_Korea_and_weapons_of_mass_destruction) and tested a bomb in 2006. The main mod counts a bomb held in
  breach of the treaty (#3410). They end when North Korea gives its bombs up. India and Pakistan never joined, and by the letter of the rule theirs count
  too, but the sanctions of 1998 were lifted by 2001 and nobody keeps an embargo for it, so the start doesn't set it for them. Israel's are older than the treaty.
- **`kept`, two:** Germany and Britain on Iran. The main mod counts a weapons program only while it is funded, and Iran isn't known to run one.
  So these stay as below, by the start's own Standing Sanctions for five years.
  `te_modern_start_embargo_triggers.txt` restates one small trigger of the main mod, `te_sx_stands`, to let them stand.

A cause that is missing shows after about two months: the AI lifts the sanctions, and the log has `TE_SANCTIONS cause_gone` with
the pair.

### The table and what it does

`data/ties/embargoes.csv` lists the 14 embargoes in force on January 1, 2026, each with a source, and the same tool writes them to
`common/history/diplomacy/te_modern_start_ties_embargoes.txt`.

- **On Russia:** the United States, the EU, Britain, Canada, Japan, Australia and Norway. **On Iran:** the United States, and since the
  UN's sanctions came back in September 2025 the EU and Britain. **On North Korea:** the United States, South Korea and Japan.
  **On Cuba:** the United States alone; 165 countries voted in October 2025 for ending it.
- **Germany holds the EU's.** The game allows no embargo to a member of a customs union other than its leader. The union shares one
  market, so Germany's should cover all of it.
- **The members ask for those on Russia** (not played yet). In test game 39 Germany lost them on November 7, 2026, and didn't have them back by January 2027.
  So on January 6 the members call the main mod's `te_sx_lay`, which for a member is
  [a request to the union's leader](../../../docs/systems/mod_systems/sanctions.md#in-a-customs-union). With half the union's economy behind it, an AI leader
  that loses them lays them again when it has the influence, a new leader takes them over, and the members pay their part. They last as long as their cause.
  - Who asks is `members_ask` in the table: all but Hungary and Slovakia, 24 members with about 75% of the EU's economy in game 39.
    The EU prolongs its sanctions unanimously, last before the start [until July 31, 2026](https://www.eeas.europa.eu/delegations/ukraine/russia%E2%80%99s-war-aggression-against-ukraine-council-extends-economic-sanctions-further-6-months_en).
    But those two [opposed prolonging them in 2025](https://www.kyivpost.com/post/55256) and
    [blocked the next package in February 2026](https://www.rferl.org/a/hungary-slovakia-block-eu-sanctions-russia/33685525.html), against the other 25. Austria
    [held one up in October 2025](https://www.portfolio.hu/en/eu-funds/20251016/not-hungary-but-two-other-countries-torpedo-the-new-eu-sanctions-against-russia-793642) over
    a bank's loss, not over the sanctions, so it asks.
  - Not while history loads: before the customs union is there, `te_sx_lay` would give each member an embargo of its own.
  - A player in the EU isn't signed up, since nobody can take the request back.
  - Germany's on Iran has no cause by the rules, so no member can ask for it.
  - To read: the self-check `modern_start_union_asks` in February and September 2026. A repair shows as `TE_SANCTIONS for_members`, and `TE_SANCTIONS lost_why` says what was lost and why.
- **Left out:** Switzerland, New Zealand, South Korea, Taiwan and Singapore, whose measures against Russia are narrower; Ukraine, whose
  war already costs trade three quarters as much; and everyone but the three neighbors and rivals on North Korea, though the UN's
  sanctions bind all. China, India and Turkey keep trading with Russia.
- **What it does to trade: little.** An embargo in the game doesn't forbid trade. It halves how much the two sides' trade centers
  prefer each other, and takes a point of trade advantage from the target for each percent of its trade that goes to a country
  with an embargo on it; a full 100 points move the price by a quarter. By trade center levels in the fifth test game in September
  2026, the makers hold about 23% of the trade outside Russia, 19% outside Iran, 8% outside North Korea and 7% outside Cuba. If trade
  followed those shares, the targets would sell at prices about 6%, 5%, 2% and 2% worse. The makers lose no advantage. Real sanctions
  did far more: Russia's share of the EU's imports fell from 9.2% to 1.0%
  ([Eurostat's figures](https://sofiaglobe.com/2026/02/24/eurostat-90-drop-in-eu-imports-from-russia-between-q1-2022-and-q4-2025/)).
- **Influence:** each embargo costs its maker 100. The main mod gives back three quarters for sanctions and all of it under the Act. For the
  two without a cause, the Standing Sanctions modifier gives it back for five years.
- **How long they last:** an embargo made in play can't be broken for 12 months, but one made by script can, at once. The game's AI
  may end any of its own where relations aren't hostile (-80 or less) or its attitude is conciliatory, and only the American one on
  Iran begins that low. In the eighth test game six of the 14 were gone by March 1, 2026.
  An embargo also ends by itself above relations of -20. In the seventh game, which had none, Russia worked on its relations with the
  United States from January 7 and brought them from -31 to -17 in a year, some 4.4 hundredths of a point a day. The embargoes made
  in that game cost 1.2 to 1.4 hundredths a day, so the American one on Russia would have ended early in 2027.
  And one ends when the target isn't diplomatically relevant to its maker, by a treaty, a border, a rivalry, two great powers or
  overlapping interests. Germany's and Britain's on Iran were gone by February 1 in the eighth and ninth games, most likely for that:
  of the action's rules it is the only one that sets them apart from the American one on Iran and from their own on Russia. In the
  ninth game's save of January 8 both had already stopped worsening relations, and the opening's grace on interests ended on
  January 31. How strong the overlap has to be isn't clear from the saves.
  The main mod's embargo action lifts all three rules for whatever `te_sx_stands` holds: sanctions with a cause, and the two without
  one while Standing Sanctions lasts, five years. A player may end theirs at any time, unless a Sanctions Act holds it. In the ninth game, with the AI's rule and the one
  on relations lifted, the other 12 stood until it stopped on July 1.
- **When influence runs short:** in the twelfth game, whose commit had all of this, the United States ended its embargoes on Russia,
  Iran and North Korea at the end of February. The action's rules don't explain it: Iran at -80 is one even the game's own rule
  keeps. The likely cause is an influence deficit, in which the AI gives up pacts by a rule of its own that script can't reach. So
  each month `te_modern_start_embargoes_keep` puts back either of the two without a cause that an AI maker lost, with 100 influence for two years to
  pay for it, and writes `TE_MODERN_START embargo put back` to the log. It waits while the two are at war. A player's stays ended.
- **Treaties that end one:** an embargo ends when its maker gets investment rights from the target. In the twenty-third test game Germany
  and Russia signed a treaty of April 7, 2026 with a trade privilege and those rights. Germany's embargo ended, and the monthly repair
  leaves such a treaty alone. The main mod now rules both articles out between the two sides of sanctions with a cause, and lets such sanctions outlive
  an older treaty (#3410). For the two by Standing Sanctions the start adds them to the
  main mod's check (`te_sx_may_deal`, in `te_modern_start_embargo_triggers.txt`): an addition to the articles themselves is lost, since the main
  mod replaces both. A player ends the embargo first. Not played yet.
- **To watch:** that slide in relations could make a war or a nuclear threat likelier, above all between Russia and the West. The
  self-check `modern_start_embargoes` in March and September 2026 names any that didn't last.
