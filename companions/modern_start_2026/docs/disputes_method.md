# Disputes in motion on January 1, 2026

Six quarrels and races that were under way when the campaign opens, as event chains (`te_dispute`). Not played yet: only the file
checks have run. `common/on_actions/zz_te_modern_start_disputes_on_actions.txt` opens each chain once, near its date, and
only while its countries exist, are independent and aren't at war with each other. No event names a living person or says
what one did. What happened after January 1 sets when a chain opens and what is at stake, never how it ends.

| Chain | Opens | Events |
|---|---|---|
| Venezuela's claim on Guyana | May 2026, the World Court's hearings; the judgment from November 2026 | 1 to 7 |
| The Nile dam | June 2026, the start of the rains; a dry year between 2028 and 2035 | 10 to 14 |
| Armenia and Azerbaijan | July 2026, after Armenia's election; a referendum ten months later | 20 to 25 |
| Southern Yemen | January 2026, the government's march | 30 to 32 |
| Back to the Moon | April 2026, a crew around the Moon; again when China lands or the United States has a base | 40 to 43 |
| Bougainville | December 2026, the vote in Papua New Guinea's parliament; September 2027 and September 2030 | 50 to 52 |

## Venezuela's claim on Guyana

Guyana asks the Court to uphold the arbitral award of 1899 [1], and expected the judgment between November 2026 and January
2027 [2]. No judgment turned up in a search on December 24, 2026. The chances are a judgment call: 80% that the award
stands, 20% that it is void and the two must agree on a border.

- Venezuela's claim goes only if Venezuela accepts the ruling or the two settle. A settlement also lets Venezuelan companies
  invest in Guyana (`foreign_investment_rights`).
- Defying or accepting the ruling carries the main mod's own World Court modifiers. Its World Court can't hear this case: it
  opens with Charter Reform I, hears only a claimant's request, and never rules on a capital.
- **No event starts a war over it.** Guyana is one state in the game, so a war for the claim would take the whole country and not the
  Essequibo. A country that keeps its claim can still start one itself.

## The Nile dam

Ethiopia opened the dam in September 2025 [3]. Egypt wants a binding agreement on how it is run [4]. Ethiopia can refuse,
send daily figures or sign a rule for dry years, which costs it some power for ten years. Without a rule, each August,
September and October from 2028 has a 12% chance of a dry year, about 32% a year. It comes once.

## Armenia and Azerbaijan

The treaty was initialed in August 2025 [5]. Azerbaijan won't sign while the preamble of Armenia's constitution refers to a
document on uniting with Nagorno-Karabakh [6]. In August 2026 the vote on a new constitution had no date [7].

- The referendum passes with a chance of 60% if Armenia's legitimacy is at least 50 when it is called, and 40% below that.
  The odds are a judgment call.
- The AI of Azerbaijan signs in about 22% of cases as things stand, 91% once the constitution is changed, and 94% with the
  offer of a road as well.
- The signed treaty gives each side a right of transit through the other.

## Southern Yemen

The Southern Transitional Council took Hadhramaut and Mahra in early December 2025, and Saudi-backed government troops retook
them in the first days of January [8]. The map has the south as South Yemen. Yemen's government chooses whether to march
(the AI does in 75% of cases), and South Yemen whether to fight or dissolve itself. **Fighting starts a war** for all of its
land, the only one these events start: the game's Yemen is a single state region, so Hadhramaut can't change hands alone.
The AI dissolves in 40% of cases, or 60% when its army is the weaker.

**What follows is the same choice after either ending**, asked at once when the south dissolves and within about a month when it is taken in
a war. A war is recognized by South Yemen being gone and Yemen's part of the region holding half as many people again as on January 1.

- **Let the south run its own affairs:** Yemen becomes a state with Devolution, and the south stays calm. Going back on it later lets the movement form.
- **One army, and one command:** a Home Rule Movement (`movement_home_rule`) forms and may become a rebellion by the main mod's own rules, which
  need activism of 60% at two looks half a year apart. Activism grows by a hundredth a week at most, so none comes before 2027. Federal System or
  Devolution ends the movement, and Yemen's AI, which otherwise leaves that law alone until 2031, may pass one while the movement stands. The AI picks this in a
  third of cases after a dissolution and in half after a war.

Why not a rebellion from the first day (Jake chose this on January 1, 2027): the south had its own government and army on January 1, 2026, and fell in about a week [12].
Afterwards came protests, at least two deaths in Mukalla in April and an armed raid on an office in al-Dhalea [13], but no organized insurgency in the
sources read. By November some southern factions refused to fight for the north [14].

Limits: southerners share the government's culture and faith here, so the movement draws on people of every part of Yemen, soldiers, officers and civil servants
first. Yemen is one state once the south is in it, so a rebellion stands on all its land.

In a test game without this aftermath (main at 266efbc40), the south dissolved itself on about January 4 and Yemen granted autonomy on January 9. No
war was fought, so the lines about wars ending had nothing to report. Yemen's part of the region went from 6.9 to 15.0 million people, well past the half
more that marks a conquest. In the second long game, with the aftermath, it went the same way, and the south stayed calm under Devolution to February 2031:
no southern movement, no script error. Yemen's only rebellion, from June 2030, was a fascist movement's, after the state's bankruptcy.
Unplayed: a war over the south, and the choice to rule it directly. Watch the lines `TE_MODERN_START southern Yemen` (dissolved itself, taken in a war, runs itself, ruled directly),
`TE_MODERN_START home rule movement` (activism and support each month until 2029) and `TE_REB start`.

## Back to the Moon

An American crew flew around the Moon in April 2026. A landing is planned for 2028, and China means to land by 2030 [9]. The
events set how hard each side pushes, and the space race itself decides. The main mod has the American landing of 1969 as
done, so what counts as the return is the first lunar colony. The events need the Space Race rule on.

## Bougainville

97.7% voted for independence in 2019. Papua New Guinea's parliament voted against, 25 to 81, on December 2, 2026 [10].
Bougainville's leaders aim for self-government on September 1, 2027 and independence on September 1, 2030 [11]. Only the
events create the country (`BGV`), whose flag is simplified. Its last choice for the AI: independence in 43% of cases, or 69%
once it has been promised.

## Sources

1. https://www.jurist.org/news/2026/05/icj-opens-oral-hearings-as-guyana-asks-court-to-affirm-century-old-boundary-with-venezuela/
2. https://oilnow.gy/news/guyana-government-expects-world-court-ruling-as-early-as-november-2026-in-essequibo-border-case
3. https://en.wikipedia.org/wiki/Grand_Ethiopian_Renaissance_Dam
4. https://www.yahoo.com/news/egypt-says-ethiopias-completed-power-153104356.html (its headline; the page wasn't read)
5. https://www.mfa.am/en/press-releases/2025/08/11/Initialed%20Arm-Az%20Peace%20Agreement%20text/13394
6. https://www.thestar.com.my/news/world/2026/07/16/azerbaijan-at-039real-peace039-with-armenia-but-wants-it-to-change-constitution
7. https://eurasianet.org/assessing-armenian-azerbaijani-peace-deal-one-year-later
8. https://www.aljazeera.com/news/2026/1/4/saudi-backed-government-forces-retake-multiple-cities-in-southern-yemen
9. https://www.dawn.com/news/1990139
10. https://www.lowyinstitute.org/the-interpreter/bougainville-independence-parliament-says-no-marape-says-not-yet
11. https://pina.com.fj/2026/12/21/bougainville-leaders-reaffirm-2030-independence-roadmap-after-png-parliament-rejection/
12. https://acleddata.com/qa/qa-southern-yemen-how-did-we-get-here-and-what-happens-next
13. https://sanaacenter.org/the-yemen-review/april-june-2026/28062
14. https://www.yahoo.com/news/world/articles/yemens-aden-divided-government-forces-150255586.html
