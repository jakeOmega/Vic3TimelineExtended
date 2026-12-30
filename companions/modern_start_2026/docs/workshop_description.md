# Workshop page of the 2026 start

A draft for the owner to change. Nothing is uploaded. Before the first upload:

1. Release the main mod first, from a commit later than 1.8.0: the 2026 start needs its ore deposits and organizations.
2. Play one clean test game on that main mod, with all expansions, and bring "Known problems" up to date from it.
3. Write the mod folder with `tools/build_mod.py`, which adds `thumbnail.png` and a copy of the text for every language.
4. On the page, set Vic3TimelineExtended as a required item. The guide's link points at the tag 1.9.0 and works once that tag is pushed. Move it with each release.

Steam takes up to 8,000 characters. `test_modern_start_release.py` checks the length and the game version.

```bbcode
[b]ALPHA: playable, but not polished yet. Expect rough edges, and changes from one update to the next.[/b]

[b]Victoria 3: 1.15.3. Needs [url=https://steamcommunity.com/sharedfiles/filedetails/?id=3721261891]Vic3TimelineExtended[/url], loaded before this mod.[/b]

[i]Start on January 1, 2026, in the world as it stood that day, and play on to 2136.[/i]

This is a companion to Vic3TimelineExtended. Enable both and a new campaign opens in 2026 instead of 1836. Switch it off and your 1836 campaigns are as they were.

[h1]The world in 2026[/h1]
[list]
[*]202 countries, by who controlled the land that day, with claims for those who dispute it
[*]Governments, laws, technology, leaders, armies, fleets and debts for the whole world, and today's parties in 25 countries
[*]People, farms and industry sized from published figures: who makes the steel, digs the copper and assembles the phones
[*]The European Union as a power bloc with the euro, and NATO, the CSTO, ASEAN and the African Union as organizations of their own
[*]Russia and Ukraine, and the two sides in Sudan, at war as the campaign opens
[*]Nine nuclear arsenals, 14 embargoes, the United Nations, and a world already 1.4 °C warmer
[/list]

Fifteen countries open with a briefing on where they stand: the United States, China, India, Russia, Ukraine, Germany, France, Britain, Japan, South Korea, Taiwan, Brazil, Iran, Israel and Nigeria.

The setup follows the real world and the play is free. Six stories pick up from that day, such as Venezuela's claim on Guyana, the dam on the Nile and the return to the Moon. After that the main mod's systems carry the game.

[h1]Known problems[/h1]
[list]
[*]The world economy grows too fast in the first years, above all the United States, China and Germany.
[*]Ukraine spends more on the war than its income and its partners' aid cover. In the AI's hands it runs out of loans and closes its air defenses within about 15 months.
[*]Rare earths, lead, sulfur and some other goods are short at the start, so their prices open high.
[*]China's share of the world's emissions is too low.
[*]Testing has covered little more than the first year. What the world looks like decades later is unknown.
[*]Most countries have no events of their own.
[/list]

[h1]Good to know[/h1]
[list]
[*]Load it after Vic3TimelineExtended. If the setup screen says 1836, the order is wrong.
[*]Start a new campaign. It can't be added to one under way, and an update may not suit an old save.
[*]Don't enable it together with the 1946 start, or with other mods that change the start date or the map's countries.
[*]The euro needs the Sphere of Influence expansion.
[*]English only for now.
[*]The map shows who held the land on one day. It takes no side in any dispute.
[/list]

Reports are welcome: which country, which month, and what looked wrong. The [url=https://github.com/jakeOmega/Vic3TimelineExtended/blob/1.9.0/companions/modern_start_2026/docs/player_guide.md]player guide[/url] has the details.
```
