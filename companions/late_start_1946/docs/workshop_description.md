# Workshop page of the 1946 start

No page exists yet. This is a draft for one, for the owner to change. Before the first upload:

1. Release the main mod first, from a commit that holds this branch: the 1946 start needs its files, and the page links to it.
2. In `.metadata/metadata.json`, take "(test)" out of the name and set the version. The guide's "Switching it on" names the mod too.
3. Write the mod folder with `tools/build_mod.py`, which adds `thumbnail.png` (the main mod's picture with a ribbon) and every language.
4. On the page, set Vic3TimelineExtended as a required item, and fill in the two links below.

Steam takes up to 8,000 characters. This has about 2,500.

```bbcode
[b]Victoria 3: 1.15.3. Needs [url=LINK TO THE MAIN MOD]Vic3TimelineExtended[/url], loaded before this mod.[/b]

[i]Start on January 1, 1946, a few months after the end of the Second World War, and play on into the modern era.[/i]

This is a companion to Vic3TimelineExtended. Enable both and a new campaign opens in 1946 instead of 1836. Switch it off and your 1836 campaigns are as they were.

[h1]The world in 1946[/h1]
[list]
[*]Borders as they were controlled that day: four occupation zones in Germany, two Koreas, a divided China under a truce, and Britain's empire at its widest
[*]Governments, laws, technology, leaders, parties, armies, fleets and treaties for more than a hundred countries
[*]People, farms and industry sized from historical figures, with war damage, debts, inflation and displaced people
[*]The United States with the only atomic bombs, and a Soviet program under way
[/list]

[h1]The first ten years[/h1]
Dated events bring up the questions governments faced, each with more than one answer: the Marshall Plan, the Berlin blockade, NATO, the partition of India, Palestine, the Chinese civil war, Korea, Vietnam, the Suez base, Algeria and many more. The setup is historical and the play is free. An event checks that its people and countries are still there, and the AI doesn't always choose what happened.

After that the main mod's systems carry the game: the United Nations, decolonization, nuclear weapons, banking, the space race and the rest.

[h1]Good to know[/h1]
[list]
[*]Load it after Vic3TimelineExtended. If the setup screen says 1836, the order is wrong.
[*]Start a new campaign. It can't be added to one under way.
[*]It rewrites the whole starting setup, so it doesn't work with other mods that change the start date or the map's countries.
[*]NATO and the other power blocs need the Sphere of Influence expansion.
[*]In English, and machine-translated into German, Spanish, Russian, Simplified Chinese, Japanese and Korean.
[/list]

The [url=LINK TO THE GUIDE]player guide[/url] lists every event, the journal entries, what the AI may not do, and what is still rough.
```
