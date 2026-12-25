# Budgets and debt, 2026: the method

`data/budgets.csv` has revenue, spending, balance and gross public debt in 2025, as percentages of GDP, from the IMF's World
Economic Outlook and Fiscal Monitor of October 2026. `assets` is what the state holds against the debt: the central bank's reserves
with gold, and sovereign wealth funds, both of 2026 and by GDP of 2025. The balance is the IMF's own and can differ from
revenue less spending by rounding or by source.

`tools/build_budgets.py` turns debt less assets into a treasury and writes `common/scripted_effects/te_modern_start_budgets.txt`.

- **A debtor** has used 20% of its credit for each 100% of GDP it owes, at most 35%. Credit in the game is only about half of
  GDP, so the real debt would bankrupt most rich countries at once. An AI country cuts its officials' pay above 25% and stops
  most building at 40%. Only Japan, Sudan, Greece and a few others start at or above the first line.
- **A creditor** starts with gold: a full treasury for Norway, the Gulf's funds, Singapore, Brunei and Libya, and at least the
  quarter the game gives everybody.
- `treasury` overrides the rule, from -80 (a debt) to 100 (full gold).

The treasuries are set as the campaign opens and once more in February, because both limits follow GDP, which reads too low
until prices settle. A player who borrowed in January starts again from there too.

Seventeen countries have no row and keep the game's start: those without IMF debt figures (Cuba, North Korea, Eritrea, Venezuela,
Syria, Somalia, Yemen) and the unrecognized governments. Venezuela's debt is well over its GDP, but nobody agrees on the figure.
Both governments of Libya get Libya's figures.

Revenue and spending aren't used yet. They are there to check the taxes and the budgets of a test game against:
`TE_MODERN_START budget` lines come each month of 2026, and `build_budgets.py game <debug logs>` lists them. `modern_start_treasuries`
reports after two months.
