# Play-test: the World War entry's legibility (2026-12-01)

A Steam Workshop player escalated a communist great power's quarrel with Britain and France and saw nothing happen.
The mechanism works as designed, but the entry didn't say why: what made up its tension, which camp the country
counted as, or what The Brink of War still needed. The Gathering Storm now shows all three, and a self-check reports
whether The Brink of War's launch opens its play at all, which nobody has seen. Design and wiring:
`docs/systems/journal_entry_systems.md` § World War. Nothing here gates a merge; the release play-test works through it.

**What the offline checks hold.** `test_world_war_legibility.py`: the tension is the clamped sum of the five term values
the hover reads; `world_war_conditions_met` is made of the named triggers the list reads, and every condition is listed
or holds while the list shows; the list's figures (70%, ten years, about 20% a month) follow from the threshold, the
cooldown and the pool's weights; the camps hover names every law the camp triggers test; the self-check stores what it
reads before the play is created.

**How to run.** A great power in a game with the World War rule on Late Unlock (Early Unlock for item 5), once it has
Combined Arms: a late save, or an early one with the technology given from the console. "Within a month" is the
entry's next monthly pulse.

## In-game checks

1. **Tension breakdown.** Hover the figure on the entry's Ideological Tension line. Five lines, each with its figure
   (an opposed great power among our rivals, the opposed great powers and their count, our camp, nuclear weapons, at
   war), then the sum. The sum of the five equals the figure until it passes 100% or falls below 0%.
2. **Camp line.** Below it, Our Ideology names the camp and whom it opposes. Hovering the camp's name shows the four
   camps and their laws. As a Single-Party State with Command Economy and no Council Republic, the line reads
   Authoritarian, "which no camp opposes".
3. **The inactive page.** As that Authoritarian great power under Late Unlock, with the entry inactive, its activation
   list has one line on opposition that names Authoritarian and says a one-party state is communist only with Council
   Republic; its "democratic, communist and fascist camps" opens the camps hover. As a democracy facing a communist
   great power, the line reads "A great power whose ideological camp opposes ours", ticked.
4. **The Brink of War's list.** As a democracy with tension at 70% or more and a communist great power with the entry
   that you have declared a rival, every line is ticked and the rival line names it (within a month of the rivalry).
   End the rivalry: within a month the line is crossed and gives the count of opposed great powers. A rival without
   Combined Arms reads as not in the entry yet. Answer The Brink of War with Stand Down: the ten-years line appears,
   crossed. During a world war the list is gone for its two great powers and the clear line is crossed for the others.
5. **Early Unlock.** With Trench Works and no Combined Arms, an Authoritarian great power's camp line reads "opposed to
   democratic great powers while neither side has Combined Arms", and a democracy's names authoritarian ones too.
6. **No raw keys and no stray text** in any of the lines above, in English and in a language that ships an English
   copy.

## Self-checks

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK … ww_brink_play` | once a game: `START` when the first great power, AI or player, takes The Brink of War's launch option (`world_war_events.5`), the verdict three days later (`world_war_events.900`). An observer run to the 1940s usually gets one; a console `event world_war_events.5` as a great power that meets its trigger gets one at once | the launch opened its Contain Threat play (`dp_contain_threat`) against the rival: seen as it opened (`opened=1`, from `on_diplomatic_play_started`), or still open or a war three days on (`play=1` or `war=1`) | none of the three, so no world war can ever start: the next monthly pulse stands both powers down. `busy=1` or `target_busy=1`: a side was committed to another play, and `create_diplomatic_play` opened nothing. `pariah=0` with both sides free: Contain Threat's `possible`, which asks that its target be a pariah, binds a play created by script | a side busy: guard the launch option on `is_diplomatic_play_committed_participant = no` for both powers, as `decolonization_events.txt` does, and add the guard to the entry's list of The Brink of War's conditions. Pariah: a mod play type `dp_te_world_war` that copies `dp_contain_threat` without the pariah line (the mod's own play types are in `common/diplomatic_plays/`), launched in its place. `NO_VERDICT` (the target gone in three days): read the next game |
