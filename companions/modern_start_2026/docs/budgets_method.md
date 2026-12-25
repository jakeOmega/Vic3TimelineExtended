# Budgets and debt, 2026: the method

`data/budgets.csv` has revenue, spending, balance and gross public debt in 2025, as percentages of GDP, from the IMF's World
Economic Outlook and Fiscal Monitor of October 2026. `assets` is what the state holds against the debt: the central bank's reserves
with gold, and sovereign wealth funds, both of 2026 and by GDP of 2025. The balance is the IMF's own and can differ from
revenue less spending by rounding or by source.

`tools/build_budgets.py` turns debt less assets into a treasury and writes `common/scripted_effects/te_modern_start_budgets.txt`.

- **A debtor** has used 20% of its credit for each 100% of GDP it owes, at most 35%. Credit in the game is about a year's
  GDP (1.0 to 1.2 of it in the large countries of the fourth test game; about 2 on January 1, 2026, when GDP still reads low), so the real debt would leave most rich countries near
  bankruptcy at once. An AI country cuts its officials' pay above 25% and stops
  most building at 40%. Only Japan, Sudan, Greece and a few others start at or above the first line.
- **A creditor** starts with gold: a full treasury for Norway, the Gulf's funds, Singapore, Brunei and Libya, and at least the
  quarter the game gives everybody.
- `treasury` overrides the rule, from -80 (a debt) to 100 (full gold).

The treasuries are set as the campaign opens and again on February 1 and April 1, because both limits follow GDP, which reads too low
until prices settle. In the sixth test game China's credit more than doubled in between, and its debt fell from 12% of it to 6%. A player
keeps what the months before cost or brought: only the difference between the old share and the new is added.

The script trigger `credit` is a 32-bit number, though the game keeps the whole one: past 2.1 billion it reads negative, and America
opened the fifth test game with gold for its debt. `te_modern_start_budget_credit` puts it right with the help of GDP.

Seventeen countries have no row and keep the game's start: those without IMF debt figures (Cuba, North Korea, Eritrea, Venezuela,
Syria, Somalia, Yemen) and the unrecognized governments. Venezuela's debt is well over its GDP, but nobody agrees on the figure.
Both governments of Libya get Libya's figures.

Revenue and spending aren't used yet. They are there to check the taxes and the budgets of a test game against:
`TE_MODERN_START budget` lines come each month of 2026, and `build_budgets.py game <debug logs>` lists them. `modern_start_treasuries`
reports after two months.
