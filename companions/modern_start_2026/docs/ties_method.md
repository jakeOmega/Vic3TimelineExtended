# How countries stand to each other

`data/ties/relations.csv` has a row for each pair that was on good or bad terms on January 1, 2026, and `tools/build_ties.py` writes
them to `common/history/diplomacy/te_modern_start_ties.txt`. Not played yet.

Without them every pair but Germany's with the EU began at 0. In the fifth test game Russia and Ukraine stood at -32 after eight
months of war, and Israel and the Palestinians at +23.

- **The figures are judgments from memory**, not measurements: 80 friendly, 50 amicable, 20 cordial, and the same below zero.
  A note says what lies behind a figure that would otherwise surprise. -100 is a war between the two.
- **EU members** the table doesn't name have 40 with each other, and Hungary 10. Germany's own are in
  `te_modern_start_relations.txt`, because the EU's cohesion follows its leader's worst relations with a member.
- **NATO members** neither covers have 30 with each other. In the twentieth test game Canada, Turkey, Iceland and others stood at 0 with
  most of their allies, and were the likeliest to refuse them.
- **A pair left out** starts at 0, as before.
- **No rivalries are declared.** The main mod lets a nuclear power threaten a rival that claims its land, so a rivalry between India and
  Pakistan could open a nuclear crisis in the first months. The AI declares its own within months, so it is also held back from such threats
  until 2036 ([forces_method.md](forces_method.md)).
- **Thailand and Cambodia** have a truce for a year, for the ceasefire of December 27, 2025
  ([NPR](https://www.npr.org/2025/12/27/g-s1-103785/thailand-cambodia-new-ceasefire-agreement)).
- **To watch:** bad relations may make an AI with a claim likelier to go to war. No new war began in the fifth game, without them.
- **Morocco and Western Sahara** have a truce for ten years: [forces_method.md](forces_method.md).

## Embargoes

`data/ties/embargoes.csv` lists the 14 embargoes in force on January 1, 2026, each with a source, and the same tool writes them to
`common/history/diplomacy/te_modern_start_ties_embargoes.txt`.

- **On Russia:** the United States, the EU, Britain, Canada, Japan, Australia and Norway. **On Iran:** the United States, and since the
  UN's sanctions came back in September 2025 the EU and Britain. **On North Korea:** the United States, South Korea and Japan.
  **On Cuba:** the United States alone; 165 countries voted in October 2025 for ending it.
- **Germany holds the EU's.** The game allows no embargo to a member of a customs union other than its leader. The union shares one
  market, so Germany's should cover all of it.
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
- **Influence:** each embargo costs its maker 100. The Standing Sanctions modifier gives it back for five years.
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
  `common/diplomatic_actions/te_modern_start_embargo.txt` is the game's own action with all three rules lifted for the table's 14
  while Standing Sanctions lasts, five years. A player may end theirs at any time. In the ninth game, with the AI's rule and the one
  on relations lifted, the other 12 stood until it stopped on July 1.
- **When influence runs short:** in the twelfth game, whose commit had all of this, the United States ended its embargoes on Russia,
  Iran and North Korea at the end of February. The action's rules don't explain it: Iran at -80 is one even the game's own rule
  keeps. The likely cause is an influence deficit, in which the AI gives up pacts by a rule of its own that script can't reach. So
  each month `te_modern_start_embargoes_keep` puts back any of the 14 that an AI maker lost, with 100 influence for two years to
  pay for it, and writes `TE_MODERN_START embargo put back` to the log. A player's stays ended.
- **Treaties that end one:** an embargo ends when its maker gets investment rights from the target. In the twenty-third test game Germany
  and Russia signed a treaty of April 7, 2026 with a trade privilege and those rights. Germany's embargo ended, and the monthly repair
  leaves such a treaty alone. So while Standing Sanctions lasts, neither side of an embargo its holder keeps may agree to either article
  (`common/treaty_articles/zz_te_modern_start_treaty_articles.txt`). A player ends the embargo first. Not played yet.
- **To watch:** that slide in relations could make a war or a nuclear threat likelier, above all between Russia and the West. The
  self-check `modern_start_embargoes` in March and September 2026 names any that didn't last.
