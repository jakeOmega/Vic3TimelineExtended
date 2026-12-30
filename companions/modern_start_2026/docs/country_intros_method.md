# The paragraphs on the country selection screen

Pick a country before the campaign and the screen shows a paragraph about it. The game reads `<TAG>_FLAVOR_TEXT`, and
`GENERIC_FLAVOR_TEXT` for a tag that has none. Vanilla's are about 1836, so this start replaces them: one for each of its 202
countries and the generic one, in `localization/english/replace/te_modern_start_country_intros_l_english.yml`, edited by hand.
They follow the 1946 start's.

- **Shape:** where the country stands, what presses on it, and a question for the player. At most 400 characters, as in 1946.
- **Date:** true on January 1, 2026. "This year" is 2026, and a month without a year is the nearest one: "in December" is the one
  just over, "in April" with a verb of the future is the one coming.
- **People:** no text names a living person, as in the briefings ([briefings_method.md](briefings_method.md)).
- **Disputes:** each side's paragraph says who claims, counts or denies what, and doesn't settle it. Rival governments and
  countries that few recognize are described by what they hold.
- **The real world only:** they don't say what the game sets up. The briefings do that.
- **A country new to the map needs one**, and a change of an election date may need a new sentence.
  `test_modern_start_country_intros.py` checks both, with the length and the names of leaders in `data/leaders/`.

## How they were checked

- Elections and who governs, against `data/nations/` and `data/leaders/`. The test compares the six election days typed in.
- Events of 2025, against Wikipedia's "2025 in ..." page for about 110 countries, and news searches for about 50 subjects where a page was
  missing or thin. Many of those searches confirmed a headline and not every figure in the text.
- Not looked up one by one: standing facts such as what a country sells, its share of tourists or emigrants, or its history. They
  were written from general knowledge. Correct a wrong one in the text; nothing else depends on it.
- Wars, treaties, tariffs and debts that the briefings also mention have their sources there.
