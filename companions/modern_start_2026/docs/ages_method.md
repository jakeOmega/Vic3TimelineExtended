# Ages and sexes, 2026: the method

The main mod's census keeps the people of each state by year of birth and sex. Left alone it makes up a smooth pyramid from the
state's own birth and death rates. `tools/build_ages.py` gives it the real one, so Japan opens old and Niger young.

- **Figures:** the UN's World Population Prospects 2024, medium variant, people by single year of age and sex on January 1,
  2026 (`data/ages/un_2026.csv`, in thousands, ages to 95). The columns -4 to -1 are the children born since, taken from the
  UN's ages 0 to 3 of January 1, 2030. `build_ages.py import` reads them from the UN's file, which is not in the repository.
- **Who takes which:** each country's part of a state takes the ages of the UN country that most of its people are counted in
  (`data/people/regions.csv`). So Puerto Rico has its own ages, and occupied Ukraine and Crimea have Ukraine's.
- **Sharing:** places whose pyramids hardly differ share one between them (`ALIKE`). Big countries keep their own.
- **In the game** the tool writes `te_demog_start_ring`, which the main mod has empty. The census calls it whenever it opens a
  state's books, and it answers until the end of 2030. The state's total is always the game's own.

**Limits.** No detail inside a country: every American state has the same ages. Ukraine's are the UN's forecast, which has
more of the refugees, mostly women and children, back home than are.

Source: [UN World Population Prospects 2024](https://population.un.org/wpp/), CC BY 3.0 IGO.
