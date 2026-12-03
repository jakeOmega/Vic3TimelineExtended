# Steel mill methods: play-test

Four new production methods for Steel Mills (a Workshop request, 2026-12-01; `docs/systems/mod_systems/production_methods.md` § Steel through the late eras): Basic Oxygen Steelmaking and Hydrogen Direct Reduction in the steelmaking process, Continuous Casting and Computerized Process Control in its automation. `test_steel_methods.py` checked them offline: their technologies, the ladders, the gates, every combination's staff, the metal saved, the emissions and the capture methods. What the game shows, and what the AI picks, were not checked.

## How to run

Start a new game and console-research Modern Tools (era 6) for Continuous Casting, Prefabricated Construction (era 7) for Basic Oxygen Steelmaking, Microprocessor (era 8) for Computerized Process Control and Clean Energy Technologies (era 9) for Hydrogen Direct Reduction. Build or find a Steel Mill.

## Checks

1. **Names and order.** The process group lists Blister Steel through Electric Arc Process, Aluminum Substitution, Chromium Substitution, Basic Oxygen Steelmaking, Hydrogen Direct Reduction, Microgravity Alloying, then Fusion Torch Reclamation. The automation group lists No Automation, Watertube Boiler, Rotary Valve Engine, Continuous Casting, Computerized Process Control, then Bespoke Alloys. No raw key (`pm_continuous_casting`) shows, and each description reads on hover. Every new method borrows another method's icon for now; note any that reads wrong, for the painting batch.
2. **Pairings.** Computerized Process Control can be picked on every process method except Microgravity Alloying and Fusion Torch Reclamation, where it is greyed out. Continuous Casting can be picked on every one. Bespoke Alloys can be picked on Basic Oxygen and Hydrogen Direct Reduction. A Human Labor Quotas country keeps both new automation methods.
3. **Figures.** A mill on Basic Oxygen Steelmaking and Continuous Casting buys, for those two methods, 210 Structural Metals, 70 coal (Energy and Carbon Minerals), 40 electricity and 5 tools a level and makes 330 steel before throughput, with 1,500 machinists and 1,000 engineers. On Hydrogen Direct Reduction and Computerized Process Control it buys 170 Structural Metals, 255 electricity, 5 tools and 5 electronic components, makes 420 steel, and hires 1,000 machinists and 1,000 engineers. The tooltips should agree.
4. **Emissions and capture.** Basic Oxygen shows a greenhouse-gas line seven times Chromium Substitution's and offers the three capture tiers marked 70 Coal. Hydrogen Direct Reduction, Continuous Casting and Computerized Process Control show none, and the capture group offers only its not-applicable method on Hydrogen Direct Reduction.
5. **The AI's methods.** In an observer game, by the 1970s AI steel mills run Basic Oxygen or Continuous Casting where the techs are in; by the 2000s, Hydrogen Direct Reduction. If AI mills stay on the era-6 methods, note the prices of coal and electricity in that market.
6. **Warming.** In an observer run to 2015, read the warming against the owner's calibration of about 1.1 °C (run 1 reached 1.09 °C, run 2 1.31 °C). A reading well above run 2's, with most mills on Basic Oxygen in the 1970s and 1980s, means it adds too much; trim its coal before anything else.
7. **An old save.** Load a save from before the change that holds steel mills. Each keeps the methods it ran, and the new ones are offered once their technologies are in.

## Read so far

- **2026-12-02, a 2005 game** (harness run `20261203T020753Z`, a copy of the owner's Byzantium game on their playset; `docs/testing/game-qa-results-2026-12-02.md`). AI steel mills run all four methods, and Byzantium's mills took Basic Oxygen Steelmaking with Continuous Casting, then Hydrogen Direct Reduction with Computerized Process Control, and went back, by `activate_production_method`. That answers items 2 and 5 in part. Items 1, 3, 4, 6 and 7 are unread: no method list, figure or emissions line was looked at, and the game had been played on with the methods in.
