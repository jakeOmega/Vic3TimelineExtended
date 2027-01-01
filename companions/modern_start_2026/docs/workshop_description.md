# Workshop page of the 2026 start

The page exists since December 30, 2026: https://steamcommunity.com/sharedfiles/filedetails/?id=3866695317. This is its text, with the owner's
edits of that day. Its title and layout follow the 1946 start's page
(`companions/late_start_1946/docs/workshop_description.md`), so change both together. For a beta, change the word in the title (step 2),
the first line and the heading "What to expect from an alpha", and in the opening of the player guide.

- **Title:** Vic3TimelineExtended - 2026 Start (Alpha)
- **Tag:** Historical

Before the first upload:

1. Release the main mod first, from a commit that holds this start. Version 1.8.0 doesn't, so the page can't go up against it.
2. The name and version are in `.metadata/metadata.json`, and the guide's "Switching it on" gives the name too. If the title changes,
   change all three (`test_modern_start_release.py` compares them). An update raises the version.
3. Read "Known problems" below against the latest test game, and "What is still rough" in the player guide with it.
4. Write the mod folders from the tagged commit with `./scripts/deploy.sh --apply --release`. The 2026 start goes to
   `Vic3TimelineExtended_2026Start`, with `thumbnail.png` (the main mod's picture with a ribbon) and every language.
5. On the page, set Vic3TimelineExtended as a required item. The guide's link points at the tag 1.9.0, the release this is meant to go
   up with, and works once that tag is pushed. Move it with each release.
6. Add screenshots from the game. Suggested: the world map on January 1, 2026; the European Union; the front in Ukraine; the
   country selection screen; a country's opening briefing.

From then on, upload both mods together, always from one commit: a main mod newer than the 2026 start may not match it.

Steam takes up to 8,000 characters. `test_modern_start_release.py` checks the length, the tags and the game version.

```bbcode
[b]EARLY ALPHA. It runs, but it is not polished yet. Expect rough edges, and please report them.[/b]

[b]Victoria 3: 1.15.3. Needs [url=https://steamcommunity.com/sharedfiles/filedetails/?id=3721261891]Vic3TimelineExtended[/url], loaded before this mod.[/b]

[i]Start on January 1, 2026, in the world as it stood that day, and play on to 2136.[/i]

This is a companion to Vic3TimelineExtended. Enable both and a new campaign opens in 2026 instead of 1836. Switch this one off and new campaigns start in 1836 again.

[h1]The world in 2026[/h1]
[list]
[*]202 countries, by who controlled the land that day, with claims for those who dispute it
[*]Governments, laws, technology, leaders, armies, fleets and debts for the whole world, and today's parties in 25 countries
[*]People, farms and industry sized from published figures: who makes the steel, digs the copper and assembles the phones
[*]The European Union as a power bloc with the euro, and NATO, the CSTO, ASEAN, the African Union, ANZUS, Five Eyes, the Gulf Cooperation Council, Mercosur, RCEP, the Red Cross, the European Space Agency and ITER as organizations of their own
[*]Russia and Ukraine, and the two sides in Sudan, at war as the campaign opens, with money for Ukraine from fifteen partners
[*]Nine nuclear arsenals, 14 embargoes, the United Nations, and a world already 1.4 °C warmer
[/list]

[h1]The first year[/h1]
Fifteen countries open with a briefing on where they stand: the United States, China, India, Russia, Ukraine, Germany, France, Britain, Japan, South Korea, Taiwan, Brazil, Iran, Israel and Nigeria. Six stories pick up from that day, such as Venezuela's claim on Guyana, the dam on the Nile and the return to the Moon.

The setup is historical but afterward is dynamic. After those stories the main mod's systems carry the game: the United Nations, climate change, nuclear weapons, banking, the space race and the rest.

[h1]What to expect from an alpha[/h1]
The longest test games ran to April 2027 without a crash, but the game's AI played them. Later years are untested from this start. Known problems:
[list]
[*]The world economy grows too fast in the first years, above all in the United States, China and Germany
[*]Ukraine spends more on the war than its income and its partners' aid cover. In the AI's hands it runs out of loans and closes its air defenses within about 15 months
[*]Rare earths, lead, sulfur and some other goods are short at the start, so their prices open high
[*]China's share of the world's emissions is too low
[*]Most countries have no events of their own
[/list]
Balance and events will change. Changes to the starting setup only show in a new campaign.

[h1]Good to know[/h1]
[list]
[*]Load it [b]after[/b] Vic3TimelineExtended. If the setup screen says 1836, the order is wrong.
[*]Keep both mods up to date together. They are made to match.
[*]Start a new campaign. Don't add this mod to one under way, or remove it from one.
[*]It replaces the whole starting setup, so don't enable it with the 1946 start or with other mods that change the start date, the starting countries or their populations and buildings.
[*]The euro needs the Sphere of Influence expansion.
[*]The map shows who held the land on one day. It takes no side in any dispute.
[*]In English only for now. Other languages show English.
[/list]

The [url=https://github.com/jakeOmega/Vic3TimelineExtended/blob/1.9.0/companions/modern_start_2026/docs/player_guide.md]2026 player guide[/url] covers the countries with a briefing, the six stories, and what is still rough.

[h1]Feedback and AI-generated content[/h1]
Report bugs here or on the [url=https://github.com/jakeOmega/Vic3TimelineExtended/issues]issue tracker[/url]. Say that you played the 2026 start, which country, and the date in the game. A save or [i]error.log[/i] and [i]debug.log[/i] help a lot. If you know a country well and something is wrong on day one, a source is very welcome.

This mod was made with help from AI, including its event text and research. Its event pictures come from the main mod, and some of those are AI-generated.
```
