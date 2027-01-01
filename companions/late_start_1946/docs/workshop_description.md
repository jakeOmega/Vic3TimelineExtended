# Workshop page of the 1946 start

The page exists since December 30, 2026: https://steamcommunity.com/sharedfiles/filedetails/?id=3866692071. This is its text for the release
after 1.9.1, with the owner's edits of that day kept. The change notes that go with it are in `change_notes.md`. The owner wants it out as an alpha or beta, "flagged as not
polished yet", ideally together with the main mod's next release (December 29, 2026). The draft says alpha, because hardly anybody
has played it by hand and nothing after January 1966 is tested. For a beta, change the word in the title (step 2), the first line and
the heading "What to expect from an alpha", and in the opening of the player guide.

- **Title:** Vic3TimelineExtended - 1946 Start (Alpha)
- **Tag:** Historical

Before the first upload:

1. Release the main mod first, from a commit that holds this start. Version 1.8.0 doesn't, so the page can't go up against it.
2. The name and version are in `.metadata/metadata.json`, and the guide's "Switching it on" gives the name too. If the title changes,
   change all three (`test_late_start_build.py` compares them). An update raises the version.
3. Read "Known problems" below against `docs/testing/late-start-1946-playtest.md`, and "Rough edges" in the player guide with it.
4. Write both mod folders from the tagged commit with `./scripts/deploy.sh --apply --release`. The 1946 start goes to
   `Vic3TimelineExtended_1946Start`, with `thumbnail.png` (the main mod's picture with a ribbon) and every language.
5. On the page, set Vic3TimelineExtended as a required item. The guide's link still points at the tag 1.9.0. Change it to the new
   release's tag before pasting the text. It works once that tag is pushed.
6. Add screenshots from the game. Suggested: the world map on January 1, 1946; Germany's four zones; China's two governments; the
   country selection screen with a 1946 introduction; The World After the War in the journal; an event with its answers.

From then on, upload both mods together, always from one commit: a main mod newer than the 1946 start may not match it.

Steam takes up to 8,000 characters. This has about 4,700. `test_late_start_build.py` checks the length, the tags and the game version.

```bbcode
[b]EARLY ALPHA. It runs, but it is not polished yet. Expect rough edges, and please report them.[/b]

[b]Victoria 3: 1.15.3. Needs [url=https://steamcommunity.com/sharedfiles/filedetails/?id=3721261891]Vic3TimelineExtended[/url], loaded before this mod.[/b]

[i]Start on January 1, 1946, a few months after the end of the Second World War, and play on into the modern era.[/i]

This is a companion to Vic3TimelineExtended. Enable both and a new campaign opens in 1946 instead of 1836. Switch this one off and new campaigns start in 1836 again.

[h1]The world in 1946[/h1]
[list]
[*]The map as it was controlled that day: four occupation zones in Germany, two Koreas, Nationalists and Communists under a truce in China, and the European empires on the edge of breaking up
[*]Governments, laws, technology, leaders, armies, fleets and treaties for about a hundred countries, and the parties of the time in more than seventy
[*]People, farms and industry sized from historical figures, with war damage, debts, inflation and price controls
[*]The United States with the only atomic bombs, and a Soviet program under way
[*]The Arab League and the Red Cross already standing, and about a hundred companies of the time
[*]Air wings ready in thirteen countries, and rebellions in Ukraine, Lithuania and Poland from February 1946
[/list]

[h1]The first ten years[/h1]
About 500 events and two dozen journal entries bring up the questions governments faced, each with more than one answer: the Marshall Plan, the Berlin blockade, NATO, the partition of India, Palestine, the Chinese civil war, Korea, Vietnam, Suez, Algeria and many more. A few are about laws and plans that most people have forgotten. You may see one or two of those in a campaign.

The setup is historical but afterward is dynamic. An event checks that its people and countries are still there, and the AI usually, but not always, chooses what happened, so no two campaigns run quite alike. After that the main mod's systems carry the game: the United Nations, decolonization, nuclear weapons, banking, the space race and the rest.

[h1]What to expect from an alpha[/h1]
About forty test games have run without a crash, but the game's AI played nearly all of them. Most of the long ones stopped in 1956 and the longest in January 1966, so later decades are untested from this start. Known problems:
[list]
[*]The United States grows faster than it did in fact, and can run up a very large debt or even go bankrupt by the early 1960s
[*]Luxembourg and Iceland become far too poor within a few years, and Sweden, Denmark and Finland fall behind the rest of Western Europe
[*]West Germany and Italy often grow too rich
[*]Canada loses about a third of its output when it becomes independent, and needs about a year to win it back
[*]Hardly anybody is out of work after 1948, even where many people were
[*]The air war and the rebellions are still new here. The international organizations, the votes on the kings of Italy and Greece and the hydrogen bomb are newer, and have had little or no testing
[*]Population and industry are estimates in parts of Africa, Vietnam and Manchuria
[/list]
Balance and events will change. Changes to the starting setup only show in a new campaign.

[h1]Good to know[/h1]
[list]
[*]Load it [b]after[/b] Vic3TimelineExtended. If the setup screen says 1836, the order is wrong.
[*]Keep both mods up to date together. They are made to match.
[*]Start a new campaign. Don't add this mod to one under way, or remove it from one.
[*]It replaces the whole starting setup, so don't enable it with the 2026 start or with other mods that change the start date, the starting countries or their populations and buildings.
[*]NATO and the other power blocs need the Sphere of Influence expansion.
[*]In English, and machine-translated into German, Spanish, Russian, Simplified Chinese, Japanese and Korean. Other languages show English.
[/list]

The [url=https://github.com/jakeOmega/Vic3TimelineExtended/blob/1.9.0/companions/late_start_1946/docs/player_guide.md]1946 player guide[/url] covers the events country by country, the journal entries, and what the AI is held back from doing.

[h1]Feedback and AI-generated content[/h1]
Report bugs here or on the [url=https://github.com/jakeOmega/Vic3TimelineExtended/issues]issue tracker[/url]. Say that you played the 1946 start, which country, and the date in the game. A save or [i]error.log[/i] and [i]debug.log[/i] help a lot. If you know a country's history well and something is wrong on day one, a source is very welcome.

This mod was made with help from AI, including its event text, translations, and historical research. Its event pictures come from the main mod, and some of those are AI-generated.
```
