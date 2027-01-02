# Money for Ukraine

Fifteen partners send Ukraine money every week by a treaty with one Money Transfer, from the campaign's first day.
`data/ties/aid.csv` has what each gave and `tools/build_aid.py` turns it into the treaties; `build_aid.py report` prints both.
First played in the twenty-ninth test game (January 2026 to April 2027).

- **What counts:** the mean of 2025 and 2026. Military aid is the Kiel Institute's count by donor and month, release 32, to October 31,
  2026, with ten months raised to twelve. Budget aid is what was paid, from its Policy Brief 222: the G7's loans are counted with each lender.
  Humanitarian aid, the IMF, the World Bank and other donors' small budget aid are left out.
- **The EU's own aid** has no country to send it, so its members send it, by their shares of the national contributions to the EU's budget. The
  shares are those of 2023, the latest found. Hungary, Slovakia and Czechia pay for none of the loan of 2026 and get no part of
  the rest either.
- **To the game's money:** the same part of Ukraine's output as in life. That is 73.4 billion euros a year of 222 billion dollars, at 1.15 dollars to the
  euro, and an output of 80 million pounds in the twenty-eighth test game. The game's output follows purchasing power, so by the donors'
  output the same aid would be about a third as large. Arms are bought at world prices, so this rather overstates them.
- **Who gets a treaty:** donors of a billion euros a year or more, with 94% of the money. Ukraine pays 25 influence for each treaty, and
  `te_modern_start_aid_upkeep` gives that back while the treaty stands.
- **How long:** two years, as the EU's loan runs through 2027. The United States is bound for one: its budget aid was its part of the G7's loans, and that was
  paid out by the end of 2026. The AI keeps a treaty while it binds, and may end it afterwards. A donor in default sends nothing.
  From 2028 an AI partner ends its treaty once the war with Russia is over (`te_modern_start_aid_follows_war`). If the partners leave while it goes on,
  the main mod's War Aid (PR 3471, not in main on January 1, 2027) fills the gap by who is close to Ukraine, so nothing holds the treaties past that date.
- **How far it goes:** 547,200 pounds a week. Between March 2026 and April 2027 of the twenty-eighth test game Ukraine took in 0.64 million a week and
  spent 2.25 million, so it closes about a third of the gap.
- **In the twenty-ninth game** all fifteen treaties stood to the end, and Ukraine took in 1.11 to 1.21 million a week from March 2026. It owed
  57 million in December instead of 73. But the AI also spent more, 3.0 to 3.5 million a week in the winter, about 80% of it on
  the forces, and defaulted in March 2027, a month later than without the money. By April it had no Military Bases left, as before.
- **Self-check:** `modern_start_aid` in February, July and December 2026 names any treaty that is gone.

Other wars that open with the campaign have outside backers too, above all the two sides in Sudan. No figures were looked up for them, and nothing is set.
