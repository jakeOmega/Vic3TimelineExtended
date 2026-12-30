# Play-test: loading a save from release 1.8.0 (2026-12-25)

What to look at when somebody first loads a 1.8.0 save (tag commit `6a0b02ba6`) on a newer build. The comparison
behind it was made offline against `main` at `20f4a8ea4`, and again at `7672c3310` on 2026-12-29 with the same result;
nobody had loaded such a save by then. On 2026-12-29 a 2014 save from about 1.8.0 (not proven to be exactly that build)
loaded at `e0c8acb8a` and ran over four months without a crash. If the next release is cut from a later commit, compare from that commit on.

## What the comparison found

- **Nothing a save names by key was removed or renamed** among laws, amendments, institutions, buildings, production
  methods and their groups, journal entries, treaty articles, static modifiers, ideologies, character traits and roles,
  game rules, principles, companies, religions, cultures or country tags. No existing law, building or method changed
  group, and every production method group still offers each method it had.
- **Removed:** the events `ch_world_events.1` to `.3` (the World Events calls to bid) and some script-only names that
  nothing calls. The alert `te_we_bids_open` and the World Events window now ask for the bid.
- **New journal entries reach old saves.** An entry that activates by itself never appears in a save older than it
  (`scripting_best_practices.md`). The three new ones of that kind, the Frontier AI Race, Political Violence and
  One-Party Leadership, each have the `te_entry_net` monthly net; the others are added by effect.
- **New game rules** are read so that a save without them gets the default: Luminaries, and
  Rebellions and Proxy Warfare on, International Organizations on, Nationalization off.
- **Numbers stored in saves** (Private Actors' laws and movements, the solar sites) kept their meaning: new rows were
  appended.
- **Variables that only a new game's setup or an entry's start would write:** none found. A founding of a religion
  already under way restarts at the first page with its picks kept, buried archaeological sites move to seeding round 5,
  and a private construction cap learned too low recovers.
- **Fixed with this list:** treaties signed before their article took an amount. Forced Disarmament, Lender of Last
  Resort, Debt Receivership and Swap Line now ignore an amount of 0, in case the engine reads a missing one so. A
  disarmament limit of 0 would have had an AI close every barracks.

## How to run

Load a 1.8.0 save, preferably from after 1950 with treaties, a power bloc and a free construction market. Play into the
**third month**: new laws take about five weeks to appear, and the monthly nets need a first pulse. Then run
`python3 scripts/analysis/log_triage.py`.

## Checks

1. **Old treaties survive.** Before loading, note a country under Forced Disarmament and one each with Education,
   Healthcare, Security or Nuclear Program Aid, a Debt Receivership or a Lender of Last Resort. The treaties are still in
   force afterwards. Unknown: whether the engine keeps an article that lacks an input its type now requires.
2. **No army is cut by an old disarmament.** `debug.log` has no `army_limit_ai_cut` line for a country whose only
   disarmament dates from 1.8.0, and its battalions stay.
3. **The retired Migration Controls institution.** A country that had it keeps its migration law. The institution stays
   in the list at level 1 (53 countries in a 2014 save, 2026-12-29). Since 2026-12-30 it is made free
   (`country_institution_cost_institution_migration_controls_mult = -1` in `base_values`) and has no row in the Budget
   Breakdown. Hover it in the institutions list: its bureaucracy cost should read 0.
4. **Company headquarters with a Build Works under way.** The works' input changed from a flat figure to a multiple of
   the headquarters' method. Until the firm's next monthly refresh the old copy is read as a multiple, so construction
   goods may be bought far over need for up to a month. After that month the purchase is back to normal (about 8 to 35 a week, by the works' size and the country's
   construction cost); if not,
   `te_pa_wk_hq_off` did not find the old copy.
5. **A World Events bid left open.** Save in 1.8.0 with a call-to-bid popup unanswered, then load. The popup may be
   gone; the game must not stop on it, and the bid can still be placed in the World Events window.
6. **AI countries get the new entries.** In the second month, as an AI country with AI Agents researched (observe or
   switch to it), the Frontier AI Race entry is there; likewise Political Violence in a country with a hidden or armed
   group.
7. **Hiring holds through the skills hand-over.** Skills replace the base game's qualifications state by state at each
   state's first hand-out. Over the first year no country's building employment drops sharply.
8. **Laws that changed by themselves.** Compare the player's laws before and after two months. Only a combination the
   mod calls inconsistent (`te_fix_inconsistent_laws`) should have moved.
9. **The systems this release switches on reach the save.** With Bombing Aircraft known, the Air Base is in the build
   menu. Send Arms is among the diplomatic actions toward a country at war. No state conquered before the update asks for
   a garrison, and the journal gets a Rebellions entry only once a movement rises or a new conquest needs one.
   With Multilateral Alliances known, the organizations window opens from the Diplomacy panel and an organization can be founded.

Expected, not faults: the Cultural Hegemony history chart shows no Corpocratic share before the update, and the
migration laws keep their old order in the list.
