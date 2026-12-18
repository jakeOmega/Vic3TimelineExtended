# Steel mill methods: play-test

Four new production methods for Steel Mills (a Workshop request, 2026-12-01; `docs/systems/mod_systems/production_methods.md` § Steel through the late eras): Basic Oxygen Steelmaking and Hydrogen Direct Reduction in the steelmaking process, Continuous Casting and Computerized Process Control in its automation. `test_steel_methods.py` checked them offline: their technologies, the ladders, the gates, every combination's staff, the metal saved, the emissions and the capture methods. What the game shows, and what the AI picks, were not checked.

## How to run

Start a new game and console-research Modern Tools (era 6) for Continuous Casting, Prefabricated Construction (era 7) for Basic Oxygen Steelmaking, Microprocessor (era 8) for Computerized Process Control and Clean Energy Technologies (era 9) for Hydrogen Direct Reduction. Build or find a Steel Mill.

## Read so far

- **2026-12-02, a 2005 game** (harness run `20261203T020753Z`, a copy of the owner's Byzantium game on their playset; `docs/testing/game-qa-results-2026-12-02.md`). AI steel mills run all four methods, and Byzantium's mills took Basic Oxygen Steelmaking with Continuous Casting, then Hydrogen Direct Reduction with Computerized Process Control, and went back, by `activate_production_method`. That answers items 2 and 5 in part. Items 1, 3, 4, 6 and 7 are unread: no method list, figure or emissions line was looked at, and the game had been played on with the methods in.
