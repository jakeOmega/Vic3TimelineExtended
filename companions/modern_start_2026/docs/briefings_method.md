# Opening briefings

One event window for each player as the campaign opens: where the country stands on January 1, 2026, what it faces, and what the
start sets up for it in the game. Fifteen countries have their own (`te_briefing.1` to `.15`) and everyone else gets a general one
(`te_briefing.100`). Russia's, the longest, was seen in the game on December 28, 2026, with room for about three more lines. Bold (`#b`) looks
like the text around it there, so each point has a bullet and a pale yellow label (`#yellow`).

- **Who and when:** `te_modern_start_briefings_opening` sends it to players only, one day in, as a popup. It comes once, and its
  one option does nothing. The AI never gets it.
- **Two parts.** The first paragraph is the real world, with figures of 2025. The list under "In the game" says only what this start
  sets up, and says so where something in the first part has no counterpart (tariffs, export controls).
- **Game rules:** a line about a system shows only while its rule is on.
- **When the start changes, change the text:** warheads, treaties, embargoes, claims, election dates and opening interest rates are typed in.
  Warheads are the game's, one for about 30 real ones, and each text says so.
  `test_modern_start_briefings.py` compares them with the files.
- **People:** no text names a living person. Disputed matters say who claims or counts what.
- **The 1946 start has no such briefing**, so there was nothing to reuse from it.

## Sources

Output, prices, deficits and debts are the IMF's World Economic Outlook of October 2026. Births, deaths and ages are the UN's World
Population Prospects 2024, which are projections for 2025. Interest rates, warheads, elections and chip-making capacity are in this mod's
own tables (`data/money.csv`, `docs/forces_method.md`, `data/nations/`, `data/industry.csv`). The rest:

| Country | What | Source |
|---|---|---|
| United States, China | The truce of October 30 and its terms | [CFR](https://www.cfr.org/articles/united-states-and-china-agree-trade-truce) |
| China | Trade surplus, property, sales to America | [NPR](https://www.npr.org/2026/01/14/nx-s1-5677029/chinas-trade-surplus-surges-1-2-trillion-trump-tariffs) |
| China | Fewer people each year since 2022 | [NBC](https://www.nbcnews.com/world/asia/chinas-population-falls-fourth-straight-year-rcna254757) |
| China, Taiwan | Exercises of December 29, defense budget, legislature | [NPR](https://www.npr.org/2026/01/22/nx-s1-5683130/taiwan-defense-spending) |
| India | American tariffs and talks | [Dawn](https://www.dawn.com/news/1960684) |
| India | The four days of fighting; the Indus treaty stays suspended | [Wikipedia](https://en.wikipedia.org/wiki/2025_India%E2%80%93Pakistan_conflict), [The Star](https://www.thestar.com.my/aseanplus/aseanplus-news/2025/05/11/india-pakistan-water-treaty-remains-suspended-despite-ceasefire-sources) |
| Russia, Ukraine | Land held and taken in 2025 | [Russia Matters](https://www.russiamatters.org/node/40790), [Al Jazeera](https://www.aljazeera.com/news/2026/1/2/over-400000-russians-killed-wounded-for-0-8-percent-of-ukraine-in-2025) |
| Russia | Growth of 1% | [Kyiv Post](https://www.kyivpost.com/amp/post/69366) |
| Russia | Value-added tax up two points | [BOFIT](https://www.bofit.fi/en/monitoring/weekly/2026/vw202603_1/) |
| Ukraine | The twenty points | [Euromaidan Press](https://euromaidanpress.com/2025/12/25/russo-ukrainian-war-day-1400-zelenskyy-unveils-20-point-peace-plan/) |
| Germany | Growth and exports | [Euronews](https://www.euronews.com/2026/01/15/germany-edges-back-into-growth-after-two-years-of-contraction) |
| Germany | The change to the constitution | [OFCE](https://ife.eco/ofce/blog2024/en/2025/20250424_CA/) |
| France | The special law | [French government](https://www.info.gouv.fr/actualite/budget-2026-ce-qu-il-faut-retenir-de-la-loi-speciale) |
| Britain | The budget of November | [Institute for Government](https://www.instituteforgovernment.org.uk/comment/autumn-budget-2025-rachel-reeves-announcements) |
| Japan | The coalition's majority | [Brookings](https://www.brookings.edu/articles/japans-thunderbolt-election-takaichi-resets-politics-economics-and-diplomacy/) |
| Japan | Travel advice and seafood | [Al Jazeera](https://www.aljazeera.com/news/2025/11/15/china-issues-travel-warning-for-japan-over-threats-to-intervene-in-taiwan), [News On AIR](https://www.newsonair.gov.in/china-halts-japanese-seafood-imports-over-taiwan-remarks) |
| South Korea | Tariffs and investment | [Korea Times](https://www.koreatimes.co.kr/economy/others/20251225/top-10-economic-news-stories-of-2025-a-year-marked-by-tariff-truce-kospi-4000-era) |
| South Korea | The armistice of 1953 | [Wikipedia](https://en.wikipedia.org/wiki/Korean_Armistice_Agreement) |
| Brazil | The climate conference in Belém | [Wikipedia](https://en.wikipedia.org/wiki/2025_United_Nations_Climate_Change_Conference) |
| Brazil | Interest rate and tariffs | [bne IntelliNews](https://www.intellinews.com/outlook-brazil-2026-419251/) |
| Iran | Protests, dams, the war of June | [Al Jazeera](https://www.aljazeera.com/news/2025/12/29/protests-strikes-after-irans-economic-situation-rapidly-deteriorates) |
| Iran | Prices: 52.6% above a year earlier in the month to December 21; food up 72% | [Press TV](https://www.presstv.co.uk/Detail/2025/12/27/761389/Iran-annual-inflation-rise-December-SCI), giving the Statistical Center of Iran's figures; [Al Jazeera](https://www.aljazeera.com/amp/news/2026/1/2/five-things-you-need-to-know-about-protests-in-iran-2) |
| Iran | The UN's sanctions | [The Print](https://theprint.in/world/how-sanctions-and-a-currency-crash-triggered-mass-protests-in-iran/2821862) |
| Israel | The ceasefire and who holds what | [Chatham House](https://www.chathamhouse.org/2026/01/phase-two-gazas-ceasefire-will-fail-without-political-vision-palestine) |
| Israel | The health ministry's count, and the 1,200 killed on October 7, 2023 | [PBS](https://www.pbs.org/newshour/world/palestinian-death-toll-surpasses-70000-since-start-of-israel-hamas-war-gaza-ministry-says) |
| Nigeria | People driven from their homes | [UN News](https://news.un.org/en/story/2026/01/1166857) |
| Nigeria | The strikes of December 25 | [CFR](https://www.cfr.org/article/dynamics-behind-trumps-decision-bomb-isis-nigeria) |
| General | Sudan's war since April 2023 | [Al Jazeera](https://www.aljazeera.com/news/2024/4/11/why-did-war-break-out-in-sudan-a-year-ago-where-does-it-currently-stand) |
| General | The three warmest years on record | [WMO](https://wmo.int/news/media-centre/wmo-confirms-2025-was-one-of-warmest-years-record) |

**Iran's prices** are the one place where a text leaves the IMF's table. Its 71.8% for the end of 2025 (`cpi_2025` in `data/money.csv`)
is well above the 52.6% that Iran's own statistics give for December 2025, so the text uses the lower figure, and so does the start
(`inflation` in the same table). It is above the level of 50 where the main mod's hyperinflation crisis starts, as the text says.
