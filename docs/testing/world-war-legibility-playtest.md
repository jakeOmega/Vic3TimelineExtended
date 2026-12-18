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

## Self-checks

| Line in `debug.log` | When | OK means | BROKEN means | Fallback |
|---|---|---|---|---|
| `TE_SELF_CHECK … ww_brink_play` | once a game: `START` when the first great power, AI or player, takes The Brink of War's launch option (`world_war_events.5`), the verdict three days later (`world_war_events.900`). An observer run to the 1940s usually gets one; a console `event world_war_events.5` as a great power that meets its trigger gets one at once | the launch opened its Contain Threat play (`dp_contain_threat`) against the rival: seen as it opened (`opened=1`, from `on_diplomatic_play_started`), or still open or a war three days on (`play=1` or `war=1`) | none of the three, so no world war can ever start: the next monthly pulse stands both powers down. `busy=1` or `target_busy=1`: a side was committed to another play, and `create_diplomatic_play` opened nothing. `pariah=0` with both sides free: Contain Threat's `possible`, which asks that its target be a pariah, binds a play created by script | a side busy: guard the launch option on `is_diplomatic_play_committed_participant = no` for both powers, as `decolonization_events.txt` does, and add the guard to the entry's list of The Brink of War's conditions. Pariah: a mod play type `dp_te_world_war` that copies `dp_contain_threat` without the pariah line (the mod's own play types are in `common/diplomatic_plays/`), launched in its place. `NO_VERDICT` (the target gone in three days): read the next game |
