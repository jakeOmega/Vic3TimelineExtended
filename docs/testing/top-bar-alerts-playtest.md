# The systems' top-bar alerts: play-test

Thirteen round alerts above the outliner (the owner, 2026-11-30): colonial stability falling, a nuclear crisis (yellow
and red), a peacetime nuclear exchange, forces held at High Alert, a covert operation at risk, a banking crash risk, a
banking panic left unanswered, unused seabed claims, a rival that may lead a space race milestone, a colony that will
demand self-government or break away within 18 months, and a hostile fleet bound for Earth. Nine are in
`common/alert_types/te_system_alerts.txt`, the space race's four in `te_space_race_alerts.txt`. How each is built:
the "Alerts" or "Top-bar alert" note in each system's file under `docs/systems/mod_systems/`. Only Nuclear Crisis
has been seen in a game (2026-12-02, item 5). Mod alert files do load: the owner saw Private Actors' Move Abroad alert on the top bar (2026-11-30).

Each alert's hover has a name, a description with live figures and a hint, and each has its own switch in the game's
alert settings. For every item below, also check: no raw key or `0` where a figure belongs in the hover, and the switch
is listed under the alert's setting name and hides it.

## The clicks

Seven alerts open a Timeline Extended tab of a vanilla panel by its key, which vanilla's alerts never do. The tabs'
own buttons select them by the same key, and the top bar's Banking phase opens its tab with it, so it should work.

1. **Nuclear.** Click a nuclear crisis alert (or the exchange or High Alert one): the Military panel opens on its
   **Nuclear** tab.
2. **Covert.** Click Covert Operation at Risk: the Military panel opens on its **Covert** tab.
3. **Banking.** Click Banking Crash Risk High (or Banking Panic): the Budget panel opens on its **Banking** tab.

If a panel opens on another tab, or does not open, or `error.log` names the alert file: take the fallback, the panel
alone (`open_panel = military`, `open_panel = budget`), and change the alert's `_action` text to match.

The other six, the Space Race's, Colonial Stability Falling and Unused Seabed Claims, open the Timeline Extended window
through buttons laid over the alert's picture (`gui/00_te_alert_clicks.gui`, issue #2186): their clicks are
`docs/testing/private-actors-playtest.md` items 335 to 341, beside those of the Private Actors alerts and the Space
Race's two module-queue alerts. Items 4, 9 to 12 and 16 below raise them.

## Each alert

4. **Colonial Stability Falling** (red). With the Colonial Empire entry running, let the bar fall below 30 with the
   overview's arrow pointing down (a war of independence or the harshest minority-rights laws drain it).
   The alert shows; its hover gives the bar, the month's change with its sign and the bar in a year, the overview's
   three figures. Raise a colonial program a level until the arrow turns up: the alert goes within a frame or two.
   Above 30 it never shows.
5. **Nuclear Crisis** (yellow). Warn a country privately: as the issuer the yellow alert shows at once, with the
   stage (Warning), danger and the weeks to the deadline as the overview's crisis box gives them. As the target (load
   as the warned country, or have an AI warn you), it shows from the crisis's start, as the panel does, before the
   threat event arrives. The button is yellow round the bomb and its "!" badge, its brass rim showing.
   *Seen 2026-12-02 (QA harness runs `20261203T020753Z`, the full playset, and `20261203T023146Z`, the mod alone;
   1.15.3):* it drew as a red disc at the Confrontation stage with 8 weeks to the deadline, while vanilla's green
   No Research alert beside it drew green: its icon was the Nuclear tab's `crisis.dds`, a filled red disc that covered
   the tint. Fixed by #2322 (`crisis_alert.dds`, the bomb and badge on a clear ground). *Read 2026-12-02 on the fixed
   build* (run `20261203T032200Z`, the same save and playset, a public ultimatum to Egypt): a yellow button with its
   brass rim, the grey bomb and the dark badge with its red "!" on it, as the mock-up drew it.
6. **Urgent Nuclear Crisis** (red). Let the same crisis come within two weeks of its deadline, or turn it Acute (hold
   firm at the deadline, or let danger reach 70): the yellow alert gives way to the red one, never both at once. When
   the crisis closes, either goes. The red button looks like the yellow one but for its colour, and unlike Nuclear
   Exchange Under Way's (a larger bomb, no badge). *2026-12-02:* not seen itself; both drew the same icon, so the
   yellow one's red disc (item 5) made them look alike. Fixed by #2322. *Read the same run, 38 days on:* with the
   crisis Acute and five weeks from its deadline, the red Urgent Nuclear Crisis button stood where the yellow one
   had, the same bomb and badge on red.
7. **Covert Operation at Risk** (yellow). Run an operation against a country with strong counterintelligence at
   priority 3 and low funding until its row's Detection Risk reads 20% or more: the alert shows, counting the
   operations at 20% or more. Lower the priority or stand it down until none is: it goes at the click. A
   Counterintelligence Support operation never counts.
8. **Banking Crash Risk High** (yellow). In a market economy, let the cycle reach the overview's crash warning (90 or
   more, or a Boom with momentum Surging): with no leaning tool on, the alert shows, with the cycle value, momentum and
   bubble pressure. Switch on Moral Suasion: it goes. A command or cooperative economy never shows it. The button is
   yellow round the overview's High bubble (gold rim), its brass rim showing. *2026-12-02 (#2322, not seen in game):*
   its icon was Severe's bubble, whose red rim lay over the button's in a mock-up; changed to High's, re-look owed
   (the 2005 East Rome save of the re-check had Moral Suasion and Reserve Requirements on, so the alert could not
   show there).
9. **Unused Seabed Claims** (green). With Abyssal Plain Mining and a share of five claims or more in a basin, the
   alert shows with the claims and what next January can take. Queue Deep-Sea Mine levels for all but four of them:
   it goes at the next month's recording, not at once. Tick Build only on local claims while holding claims only in a
   basin without our coast: it goes. The button is round and green, the Deep-Sea Mine's crawler on it.
   *2026-12-02 (#2322, not seen in game):* its icon was the Deep-Sea Mine's building picture, a square that would
   cover the button; changed to its production method's crawler. *Read 2026-12-02 on the fixed build* (run
   `20261203T032200Z`; nine unbuilt Pacific claims set by a harness setup): a green button with its brass rim, the
   tan crawler on it. The setup set that one basin's variable on a country with no seabed record, and
   `te_seabed_unbuilt_total` then logged `Value of wrong type ... 'none'` at the alert's line four times every
   eight seconds: the test's doing, since `te_seabed_init_country` creates the five basins' variables together.
10. **A Rival May Lead the Race** (yellow). Fund a milestone a rival also runs, with the rival's band (on the Rivals
    rows) reaching above our progress: within a month the alert shows, naming the milestone with our progress and the
    top of the band in percent. Set its funding to 0: it goes. When any country completes it: it goes at once.
    Note how often it shows with an open band (no covert network in the rival): it is meant to, and whether that is too
    often is the owner's call.
11. **A Colony Will Demand Self-Government** (yellow). Under Simple or Full Colonies, hold a colony with 1,000 people
    or more whose Autonomy view shows its autonomy heading past 50 (a distant world, no Administration): the alert
    names it, with its autonomy now and in 18 months. While the demand's event is open it hides; once answered, it goes
    for that colony at once (its five-year cooldown).
12. **A Colony Nears Independence** (red). The same with autonomy heading for 100 (Revoke a colony's charter: it goes
    to 99): the alert names it. Under Full Colonies the hover adds that marines there can hold it. Once it is
    held by force at 100, the alert goes.
13. **Nuclear Exchange Under Way** (red). Let an accidental launch strike a country at peace with us (or be struck by
    one): both sides show the alert, naming the other. It stays through the seven quiet days and the decision, and goes
    when both stand down, or once the refusal's war is under way.
14. **Forces Still on High Alert** (yellow). Load a save at High Alert held six months or more with no crisis (the 1977
    United States save of 2026-11-19 holds 23): within a month the notice comes once and the alert stays, with the
    months held and crew strain. Order Heightened: the alert goes at once, before the forces step down.
15. **Banking Panic** (red). In a market economy, let the cycle fall below 10 (a crash) with neither the Bank Holiday
    nor Emergency Liquidity running: the alert shows with the cycle value. Declare a Bank Holiday: it goes. With the
    holiday on its cooldown and Emergency Liquidity not yet unlocked, it does not show.
16. **A Hostile Fleet Bound for Earth** (red). Under Full Colonies, at war with a space power, have its fleet sent to
    Earth: within a tick the alert shows with the fleets' count, the weeks to the first landing and both strengths, the
    Hostile Fleet cell's figures. It stays while any is in flight, whether `.111` opened or only the feed notice came,
    and goes the tick the last lands or turns back.

## Self-checks

None. Each alert fails visibly: it shows when it should not, or does not show.
