# Cease-fire lines play-test checklist

`docs/systems/mod_systems/cease_fire_lines.md`. **Off** (`te_cease_fire_on = always = no`): set it to `yes` in the test copy only.
In-game checks do not gate a merge.

## Self-checks

The first logs once a game, the others at each armistice, to `debug.log`.

| Self-check | OK means | BROKEN means | Fallback |
|---|---|---|---|
| `cfl_controller_read` | a state of a country 40% occupied has an enemy as its controller, so the armistice can be offered | a country with five states, 70% occupied, has none: `controller` on a state reads the owner. (The first game's BROKEN, October 1946, came from an older test that a small country could fail) | count provinces (`gm_state_tr_holds_half`) |
| `cfl_war_stopped` | (never logged OK) | the two were still at war the day after `end_play` | drop every war goal first, as the companion's Vietnam armistice does |
| `cfl_land_moved` | a signer has a state it took | the marks or `set_state_owner` failed | transfer before `end_play`, as vanilla's Russian Civil War does |
| `cfl_rival_government` | the new country is the taker's puppet, three days on | `create_dynamic_country` made nothing, or the pact was refused | release an existing tag of that culture, or test the refused rule in `te_cfl_can_set_up_government` |
| `cfl_demand_opened` | a play stands two days after a cease-fire was broken | the truce ended for nothing | test what the play refused in `te_cfl_can_demand` |
| `cfl_entry_back` | (never logged OK) | `add_journal_entry` didn't bring the entry back for a later line, or for a revolution's winner | a second entry of the same shape, used in turn |

## Played so far

**A 1946 game to January 1956, December 25, 2026** (the review's fixes in; without the rules on world wars and allies). Five armistices
were staged by script in 1946, past the offer.

- Worked: `cfl_land_moved` OK three times, `cfl_rival_government` OK twice, no `cfl_war_stopped`, `cfl_demand_opened` or `cfl_entry_back`
  BROKEN. Six incidents, one truce extended, one line recognized after three months (Colombia and Venezuela), one broken (Afghanistan's
  demand on Persia, at Tension 100). Syria's line stood nine years, its Tension going from 50 to about 30. Nothing was left after the
  switch-off.
- `cfl_controller_read` BROKEN in February 1947 was a false alarm: Indochina, two states. The check now asks for five states.
- Two errors, fixed: `te_cfl_months` read by the entry's buttons just after a line had ended.
- **The AI offered no armistice.** The wish stood at -20 to -40 in most wars. Only Israel's against Syria got above 0 (+5 in July 1955,
  Syria's at -10). Few wars between two countries that began them outlasted a year, so this says little about `te_cfl_w_base` yet.
- The wish was already -20 a month into a war: the engine calls a war goal stalled from the start if nobody has marched on it. An ally
  that is asked would have agreed at once, so for allies it now counts only from the war's twelfth month.
- The window, opened on that game's save of April 1954 (Syria): it works, and the buttons read well. Fixed since and not seen again: the
  Tension terms didn't add up, because a figure on screen is cut off and not rounded; what raises Tension was green; the bar had no number.
  Ask for the Other Half shows only while the other half is a subject, so its protector exists.

**The same start again, December 25, 2026**, with the rules on world wars and allies. Three armistices were staged through `te_cfl.89`,
which skips the offer.

- All three were signed the next day, and their lines lasted to the switch-off in 1955. Turkey set up a government in Syria's land.
- Afghanistan broke its line in January 1947 and no war followed. That is meant: a play that is given up leaves the line without a truce, at
  a high Tension, and Persia had the truce extended later.
- The AI offered none again. Neither game had more than one or two wars that lasted two years between the countries that began them, so
  a game from 1836 will say more about `te_cfl_w_base` than a third from 1946.

**A third time, December 25, 2026.** Three armistices were staged again.

- All three were signed the next day. Turkey and Bolivia had their truces extended in 1950 and 1951, and Syria's line was at Tension 84 after
  112 months. The AI offered none.
- Afghanistan's early break is the test script's own doing: it orders the break two months in. This time war followed by July 1947.
- Chile, put into the war on Bolivia's side with a war goal of its own, wasn't asked, and rightly: it had made its own peace by March 1,
  1947, a month before the armistice. So an ally's consent is still untested. Whoever fights beside a signer is now logged as the offer is
  taken (`TE_CFL ally`, with `must_agree` and why not).

In all three games:

- **Still untested**: the offer itself (the diplomatic action, its text and an AI's answer), allies that are asked, and the world war rule.

## The game of 2027-01-01

Four staged wars from February to July 1836, on the laptop (setups and steps: `docs/testing/probes/cease_fire_2027_01_01/`). No self-check was BROKEN and no error
named these files.

- **No infamy is refunded as `end_play` drops a goal**: Russia stood at 7.89 before and the day after, and paid nothing more for Tabriz, which its goal had paid for.
  A goal that script gives costs infamy like any other.
- **A third country's goal keeps the land**: Savoy, held by France and wanted by Austria in a war of its own, would have stayed, and the offer said so.
- **The offer reads well**: the states, the infamy, the line that stays, and the AI's reasons, which add up to the wish. (Its closing text promised a line in every
  case. Mended, not seen again.)
- **An ally with the larger army is asked**: Britain, fighting for Greece. It refused, the war went on, and nothing was left pending. Fourteen of its colonies were
  listed with it. Mended: a subject isn't asked when its overlord fights there too. Not seen again.
- **A play against a puppet names the overlord as its target** (Prussia's on Luxembourg: the Netherlands).
- The wishes: Sardinia toward France -20, France -120, Persia toward Russia -61, Russia -53.

## The game from 1836 to 1890 (2027-01-02)

Main cf91e975 with the switch on. `cfl_controller_read` OK in January 1837, and nothing of the system's read BROKEN.

- **1836 to 1860, the old wish, no log line: no armistice.** Five wars between two countries lasted over two years, by the yearly saves. Who held what in them wasn't read.
- **1860 to July 1878, the old wish with `TE_CFL wish`: none in 30 wars.** Most were over within a year and one-sided, and in most neither side held a state
  of the other outside its capital (`block=` with 2 in it). Persia and Bukhara, and Peru and Bolivia, both wished for an end and had no land to draw a line
  through. Turkey, a third occupied, wished for one in 1874, and Greece, winning, didn't. In no war did the wish alone stop an armistice that should have come.
- **July 1878 to 1890, the wish as it is now: one.** Britain and the Ottomans signed on February 12, 1888, a year into the war; the Ottomans kept Nejd and Hail. At the
  old figures both would have stood at about -5 and waited another year (worked out, not seen). `cfl_land_moved` OK, 22 countries beside them and none with a say, and the line
  still stood in January 1890, its Tension at 49.
- France and Britain (1879) and Jaipur and the Mughals (1885 to 1887) stood still for two years or more with nobody holding anything. An
  armistice has nothing to offer there: such a war is vanilla's to end.
- One armistice in under twelve years is too few to tune by. The figures stay.

## Questions for the next game

1. **Does an AI offer now, and how often?** Offers, answers and lines in each decade from 1836. The aim is under "What the AI does" below.
2. **An older line through a divided people**: a second armistice logs `TE_CFL no_line`, and the first line's entry is still there. Staged, but France won that
   war outright before the signing.
3. **Land the taker had no goal for** costs the full infamy the offer names.
4. **Who controls a state** that two allies took together? Whoever it is, only a signer keeps it.

## To look at

1. **An armistice between two countries with allies.** The offer lists the states and the infamy, and just those change hands. No
   capital does, the claims are on the right states, everything of an ally's goes back, and each ally has a truce with each
   enemy.
2. **A split state.** An armistice where the taker already owns part of the state region: the two parts merge, and the merged
   state neither carries Taken at the Armistice nor goes to a rival government.
3. **The rival government.** It is a puppet of the taker, has the loser's culture and a name that reads as a country, and the
   line runs between it and the loser. The taker's own entry is gone within a month.
4. **Asking for the other half.** The protector gets the question. If it agrees, the two are one country and nobody is at war.
5. **A UN cease-fire order.** The attacker signs, keeps nothing of the victim's, and the order counts as kept.
6. **A revolution on one side.** If the rebels win, both entries name the winner within a month.
7. **An ally with a say.** Be a great power with a war goal in a war that a smaller ally began. If the two who began it agree, the
   question comes to us. Refuse once: the war goes on. In another game, leave the war while it is open: the question goes, and the
   armistice is signed within three days.
8. **What the AI does.** In an unattended run, count armistices each decade. A few in a century of long wars is the aim. None in
   fifty years, or one in every war, means `te_cfl_w_base` needs tuning: `TE_CFL wish` lines show by how much, and `block=` what else stood in the way. If allies refuse nearly every one, it is
   `te_cfl_w_ally`. Then count extended truces, pretexts and recognitions.
9. **The switch, turned off mid-game**: both entries, the bar and both modifiers are gone within a month.
10. **Breaking a line, with International Organizations on.** The other side has fellow members in an organization for defense that
    fought in the first war: they are called when the play opens, and those that answer are on its side.
