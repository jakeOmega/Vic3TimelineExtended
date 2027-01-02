# Popup Settings

Part of the [mod systems reference](../mod_systems.md), which indexes every system.

The player chooses, for each kind of event that has a row, whether it comes as its popup, as a notification or not at all (owner, 2026-12-28). The window is `te_popup_settings_popup` (`gui/te_popup_settings.gui`), opened by Popups beside Map Room in the Timeline Extended window. The button hides while no row shows, so it would go with Organizations, Rebellions, Proxy Warfare and orbital debris. Seen in game 2026-12-28. Tests: `test_popup_settings.py`.

## How It Works

`te_pop_tell = { KEY = <key> EVENT = <id> NOTICE = <message> }` on the country, in place of `trigger_event`. The choice is the country variable `te_pop_<key>`: absent is the popup, 1 a notification, 2 neither. The AI always gets the event. Being a variable, it stays in the save and follows the winner of a revolution.

| Key | Event | Without it |
|---|---|---|
| `px_stake` | `te_px.1`, Whose War Is It? | we arm neither; Send Arms stays in the diplomatic actions |
| `reb_start` | `te_reb.1`, The Rising | Hold the Towns; the entry's four answers |
| `io_works` | `te_io_events.18`, Opening Day | a joint project is finished all the same; the notice, or the organization's page, says so (Jake, 2027-01-02; `joint_projects.md`) |
| `debris` | none: `te_sat_campaign_notice` and `te_debris_climb_notice` | Orbital debris: a notification or neither, so no `te_pop_tell` (`satellites.md`) |
| `io_votes` | none: `te_io_tell_vote` | How an organization's vote ended: 0 a toast, absent the feed, 2 neither (Jake, 2027-01-01; `organizations.md`). No event, since its text would be overwritten by the next notice. The notice of an automatic vote as it opens follows it too |

**Standing answers.** `nz_notice`, `nz_claim` and `nz_large` are another sort of row: notices about our investors' property abroad and unpaid claims, which a player can answer once for all (`te_nz_answers_alone`, [`nationalization.md`](nationalization.md)). Absent, we are asked. Their choices are answers, not ways of hearing, so they have their own buttons (50 to 71) and no `te_pop_tell`.

## Adding a Kind

Only an event that can be left out: its default option changes nothing, or what it would do is also a standing setting in a panel. A choice with a price or a deadline stays a popup.

1. Call `te_pop_tell` where the event was fired. It fires with no delay; a delayed one goes in a hidden event that calls it.
2. A message in `extra_messages.txt` or `te_io_messages.txt` with its three `notification_` keys, saying where to act.
3. `te_pop_shows_<key>` and its line in `te_pop_any`; `te_pop_now_<key>`; `te_pop_row_<key>_sgui`; three branches in `te_pop_set_sgui`, on the next ten.
4. A `te_pop_row` in the window, `te_pop_name_<key>` and `te_pop_name_<key>_tt`, and `te_pop_hint_tt` on the event's default option.

`test_popup_settings.py` names what is missing once the call is in.
