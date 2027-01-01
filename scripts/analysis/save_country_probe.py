"""Dump or diff per-country script state in a Victoria 3 save: variables, modifiers, journal entries, laws; states,
buildings, companies and script containers too.

Read-only, and needs nothing but the .v3 file, except for law groups (below).
Built for questions a save answers at once and a running game answers slowly;
the first was "what does the winner of a civil war inherit?"
(docs/guides/scripting_best_practices.md § "What a Civil War's Winner Inherits").

Usage:
    save_country_probe.py [save.v3] --tag GER
    save_country_probe.py [save.v3] --var '^(nuclear_|nd_)' --modifier '^nuclear_power$' --je je_nuclear_program
    save_country_probe.py [save.v3] --tag BYZ --laws
    save_country_probe.py [save.v3] --law '^law_penal_labor_camps$'
    save_country_probe.py [save.v3] --law-conflicts
    save_country_probe.py --diff before.v3 after.v3 --tag GER
    save_country_probe.py --diff before.v3 after.v3 --var '^nd_'
    save_country_probe.py [save.v3] --states --var '^gm_' --owner EUN
    save_country_probe.py [save.v3] --state 456 --state STATE_SUEZ
    save_country_probe.py --diff before.v3 after.v3 --states --var '^gm_(premigration|migrated)$'
    save_country_probe.py [save.v3] --buildings te_construction_market_site [--owner USA] [--json]
    save_country_probe.py --diff before.v3 after.v3 --buildings steel_mill --state STATE_RUHR
    save_country_probe.py [save.v3] --companies --var '^te_pa_(favor|goal|camp_law)$' [--sort te_pa_favor] [--json]
    save_country_probe.py [save.v3] --containers --owner BYZ --tag-re '^te_pa_ledger$' --var '^te_pa_l_'
    save_country_probe.py [save.v3] --tag BYZ --var '^te_pa_ledger_view$' --expand
    save_country_probe.py --diff before.v3 after.v3 --companies --type '^company_krupp$'
    save_country_probe.py [save.v3] --containers --tag-re '^iw_op_incite_autonomy$'
    save_country_probe.py [save.v3] --globals --var '^sr_site_(autonomy|pop|holder)_'
    save_country_probe.py --diff before.v3 after.v3 --globals --var '^sr_window_transit_'
    save_country_probe.py [save.v3] --movements [--owner GBR] [--type '^movement_(labor|socialist)$']
    save_country_probe.py [save.v3] --journal '^je_reform_or_revolution$' [--var '_var$']
    save_country_probe.py [save.v3] --institutions [--owner GBR] [--type police] [--json]

With no save named, the newest in the save folder is read. A country is shown if
it matches every filter given: --tag (repeatable), --var / --modifier (a regex; it
holds a matching variable / modifier), --je (it owns an entry of that type; any
exact name works, prefix or not), --law (a regex over law names and law group
names; it holds a matching active law).
--var / --modifier / --je / --law also choose what is printed: only the parts
they name, and only the matching names; --laws prints the laws part whole. With
--tag alone everything is printed, journal entries limited to the running ones
(every country holds an inactive record for each entry it could ever take) and
laws to the active ones (likewise). Each save takes a few seconds.

--law-conflicts lists every country holding two or more active laws in one law
group, the state behind the engine's "Assertion failed: Country X already has an
active law in group Y - two laws are active in the same group at once!" on load,
with counts by group, by law pair and by the date the newer law became active.
--tag narrows it; it exits 1 when it finds any. This, --laws and --law (with
--tag and --diff) read a plain-text save too, without the date a law became
active or the enactment under way. It was built for exactly that
assert: a save made before law_penal_labor_camps existed (PR #520), loaded after,
came back with 115 countries holding it beside
law_punishment_focused_criminal_justice, every one activated on the same day.

--states reads states instead of countries: each state's id, region, owner,
variables, variable lists and modifiers. A state is shown if it matches every
filter given: --owner (a tag, repeatable), --state (an id or a region name,
STATE_ optional, repeatable; a region split between owners is several states)
and --var / --modifier as for countries. --owner or --state alone implies
--states. With --diff, a state is compared if it matches in either save, by
id, in the parts the filters print; an owner change is a line of its own.
Built for #1061: three sessions had rebuilt a throwaway scanner to read state
variables (demographics late births, the census cohort slots, Grand Monuments'
migration of older saves). On a 2055 save of 758 states, a read takes 2-3 s
when the filters name few of them (56 held a gm_ variable) and 7 s for all.

--buildings TYPE reads the buildings of that type instead (#1788; `building_`
optional, repeatable): one row per building record with its id, state, owner,
level, staffing, employees, throughput, start date and age in weeks against the
save's date, production methods, input and output goods with their quantities,
goods cost and sales, and each timed modifier with its multiplier. --owner and
--state narrow it as for --states, --json writes the rows as JSON (a table to
keep or compare), and --diff follows the same building ids across two saves: a
building is compared if it matches in either. Two traps, both met on the
2026-11-13 triage (PR #1780): a row's throughput and its modifier's multiplier
come from different moments (the throughput from the last production update,
the multiplier from the last time script applied the modifier), and staffing is
over the CURRENT job count, so 2.0 is two employees on one job, not a building
twice staffed. A good is saved as an index into the goods database; the names
come from this checkout's goods in load order (goods_order), so a save from a
build with other goods reads the wrong names. Built for the triage that read
every Construction Site by age with a scratch scanner, the third session to
write one (#933, #1050). On a 1948 save of 16,959 buildings, one type reads in
about 10 s and 700 MB of memory (the 275 MB gamestate is read whole). A
plain-text save (debug mode, the harness's games) gives the same rows, read line
by line (#3341). Its keys for throughput, the start date and the two goods blocks
are inferred, no such save having been at hand: a WARNING names the keys used,
or, for a figure no building of the save holds under a known key, prints `-`,
lists the keys it did not know and leaves that figure out of --diff.

--companies reads the companies instead (#2159): each one's id, type, owner,
variables and variable lists, a company reference shown with the type it
resolves to and its owner (company#44(company_dmc/FRA): the mod's basic company
types recur from country to country) and a country reference with its tag.
--owner (a tag, repeatable), --type (a regex over company types) and --var
narrow it; with --var a company holding none of the names is not shown. When
--var names at most 12 variables and lists, they print as one table, a row a
company (owner, type, id, then a column a name, `-` where the company holds
none; a list's column ends `[]`); otherwise a block a company. Rows go by owner,
type and id, or with --sort VAR by that variable, highest first. --containers
reads the script containers that hold a tag the same way, each with its parent:
--owner is the parent country, --tag-re a regex over its tags. A container
holds every tag script gave it (a covert operation's is iw_op and
iw_op_<type>): all of them print, in saved order, and --tag-re shows a
container when any one matches (#2395). --json writes the
rows (script values as numbers, references resolved as printed) with the column
names; --diff follows the ids across two saves. Both read a binary .v3, the raw
gamestate out of one, or a plain-text save (debug mode writes these, the
harness's AI games among them), in
about 15 s for a 205 MB save (a few seconds for a binary one). --expand, with countries,
prints beneath each country every script container its shown variables and list
items name, a list's in saved order: `--tag BYZ --var '^te_pa_ledger_view$'`
is a country's Private Actors ledger, newest first. Built for Private Actors,
which keeps a firm's record as company variables and its tab's rows, ledger and
Abroad rows as containers on country lists; the decoders are pa_save_scan.py's,
so the two tools read every value alike.

--globals reads the global variables and global variable lists instead (#2395):
name and value, printed by kind as a company's are, with --var a regex over the
names, --json for the rows and --diff for what changed between two saves. They
are read from the global store's own block (the gamestate's first variables
block, at depth 0 in its head; a plain-text save's top-level `variables=`), so
a country's or a container's variable of the same name is never taken for a
global. Plain-text saves are read too. Built for the Space Race, which keeps
each world's state in globals (sr_site_autonomy_<key>, sr_site_holder_<key>,
sr_window_transit_*_<key>).

--movements, --journal RE and --institutions read those instead (#1825), each with
--owner, --json and --diff. A movement's row has its activism and stage, the
workforce that backs it and its share of the country's workforce and political
strength (the save holds no support figure: both are summed from the pops, and the
game's own Support also counts agitators), whether it is suppressed or promoted,
and whether it is raising a civil war. --journal reads the entries whose type the
regex matches, one that belongs to no country among them (je_reform_or_revolution,
whose variables no other mode reached; --owner none keeps to those): active or
not, progress bars, modifiers, involved countries, variables, and the endings of
past ones with the text key that says which ending it was. An institution's row has
its level and the level it is moving to. Plain-text saves are read too. The
layout and the code are in save_politics_probe.py.

Law groups are not in the save. They come from the `group =` of each law
definition, read with brace depth tracked: vanilla's common/laws (the game
install, or the committed vanilla_parsed snapshot when there is none), then the
mod's, where a file of the same name replaces vanilla's and an INJECT:/REPLACE:
block that states a group overrides it. A law none of them defines shows in
group ? and is never counted as a conflict.

In --diff mode a tag is compared if any of its objects matches in either save,
and then all of its objects are, so a civil war's two sides stay together. When
one of two objects has taken the tag and the other is gone or flagless — a civil
war that ended, either way — a MERGE section says which of the loser's variables
the survivor received and, where both held one, whose value it kept. Diff
against the first save after the war: a later one also counts what script put
back since (nuclear_power, restored by je_nuclear_program's weekly pulse, then
looks inherited).

BINARY LAYOUT (worked out on 1.14 saves, 2026-09-25; token names are unknown,
only their numbers). A non-ironman .v3 is a 24-byte header plus a zip whose
`gamestate` and `meta` entries are Clausewitz binary (read_gamestate in
check_save_history_order.py).

  tokens    0x0001 '='  0x0003 '{'  0x0004 '}'  0x000c i32  0x0014 u32
            0x000e bool (1 byte)  0x000d f32  0x0167 f64  0x029c i64  0x009c u64
            0x000f / 0x0017 string (u16 length + bytes). Any other 2-byte value
            is a bare token: a key, or an enum-like value.

  country   u32:<id> = { [<flag> = bool]*  0x07dd = "<TAG>"  ... }
            The top byte of an id is a reuse counter; the low 24 bits are the
            slot (0x0100005a is slot 90, reused once). The leading bool flags are
            not decoded, but a civil war shows two of them: 0x538b sat on the
            original during the war and moved to the revolutionary when it won
            (read it as "the object c:TAG resolves to"); 0x4386 sat on the
            revolutionary during the war and cleared on the win (read it as
            "revolutionary"). A normal country's block ends exactly where the
            next country header begins, which is the check that the tokenizer
            covers every value type present; a block that runs past it is
            reported as a WARNING.

  variables (a direct child of the country block)
            0x0555 = { 0x00f0 = { { 0x0384 = "<name>" [other keys]
                                     0x00f0 = { 0x00e1 = <kind> 0x00db = <value> } } ... } }
            Kind 0x02d2 is a script value: i64 fixed point, value * 1e5, and
            exactly 0 is saved with no 0x00db at all. Kind 0x333c is a country
            reference (the value is its id), printed as country#<id>(<TAG>), or
            (gone) when no country block has that id. Kind 0x0384 (the token of
            the name key itself) is a flag, `value = flag:x`, and keeps its text
            under 0x0384 instead of 0x00db: printed flag:x. Kind 0x0500 is a bool:
            a bare `set_variable = gm_seen` writes it, and all 1,022 on one
            2055 save's states held 1, printed yes. Kinds 0x0360, 0x01b7 and
            0x3345 (worked out 2026-10-19) are references, printed as
            container#<id>, state#<id> and character#<id>: gm_shadow holds a
            container, gm_name_char a character (one of three ids it held had a
            live character record; the script guards it with `exists`, as a
            monument's namesake can be dead). Kinds 0x5c7b and 0x3341 are a
            company and an interest group (pa_save_scan.py, #2159). A reference
            to id 0 is saved with no 0x00db, as a zero script value is (verified
            for a company: company 0's te_pa_row names a container whose
            te_pa_r_firm has no value), and prints <kind>#0. An entry with no
            0x00f0 at all (event names such as rubber_events.1) prints flag.
            Other kinds print raw, 0x....:<value>.
            0x0385 = i32, beside the name in every entry, is the days left on a
            timed variable (`set_variable = { name = x days = N }`) and 0 on one
            that never expires (inferred, #2742: Britain's
            colonial_empire_collapsed_recently, set for 3650 days, read 3650 on
            the save after its collapse, and the 15 countries freed on one day
            all held recently_decolonized with the same days left). A timed
            variable prints `(N days left)`; when the mod sets it with one
            literal duration it also prints the date that implies it was set,
            save date - (duration - days left), marked ~ as it is inferred.

  variable lists (in the same 0x0555 block, beside the variable data; worked out 2026-10-03 on a 1.14.5 save)
            0x0555 = { 0x00f0 = { ... }  0x0351 = { { 0x001b = "<name>"
                         0x0352 = { 0x00e1 = <kind> 0x00db = <id> }  ... 0x006d = { <n> ... } } ... }
                       0x0583 = { ... } }
            Items keep their saved order. Item kinds are the variables' own: 0x0360 a script container,
            0x01b7 a state, 0x333c a country, 0x3345 a character, 0x5c7b a company, 0x3341 an interest
            group; any other prints as `0x....#<id>`.
            0x0583 holds the maps (not decoded). A state id is the id of the state's record (below);
            a country's list of states prints `state#<id>`, and --state <id> reads one.

  modifiers (a direct child of the country block)
            0x333b = { 0x0d00 = { { 0x000b = u32:<instance>  0x0c1f = "<name>"
                                    0x0cf8 = i32:<start>  [0x0cf9 = i32:<end>] ... } ... } }

  journal entries (their own manager, outside the country blocks)
            u32:<id> = { 0x00e1 = "<type>"  0x2840 = u32:<owner country id>  [0x2ab2 = bool]
                         ...  0x333b = { <modifier list, laid out as a country's> } ... }
            0x2ab2 reads as "active": 1 on running entries, 0 on inactive ones
            (every country holds a record for each entry it could ever take).
            Other databases (combat units, …) share the type/owner keys, so
            records are told apart by name (is_journal_type): the je_ prefix,
            the few prefix-less vanilla entries (pinned against vanilla_parsed
            by the test), or whatever --je names exactly.

  laws      (their own database, outside the country blocks; worked out
            2026-09-27 on one 1.14 save of 154 countries, the source of every
            count below. One record per country and law type, for nearly every
            type in every country: 40542 records, so most are inactive.)
            0x5705 = { 0x05ab = { u32:<id> = { 0x2b0a = "<law type>"  0x2840 = u32:<country id>
                                               [0x2ab2 = yes]  [0x5fac = yes]  [0x2a86 = i32:<date>]
                                               [0x0632 = "<law type>"]  [0x56fc = i32:<date>] ... }
                                  u32:<id> = 0x0165 ... } }
            A record id bound to the bare token 0x0165 instead of a block (a
            free slot, presumably) is skipped.
            Verified: 0x2ab2 = yes marks an active law, and an inactive law
            carries no 0x2ab2 at all (a journal entry saves 0 instead). That
            save raised the engine's "Country Byzantium already has an active
            law in group lawgroup_criminal_justice" assert on load, and read
            this way Byzantium holds exactly one active law in every group but
            that one, where it holds two.
            Inferred: 0x2a86 is the date the law last became active, in hours
            as in meta (1836.1.1 on history-start laws; 896 of 11870 are not
            on a day boundary, so hours are dropped when printed). An inactive
            law keeps it from its last time in force. 0x0632 is the law this
            one replaced: every one of the 2334 active records that carried one
            named an inactive law of the same country and group with an
            earlier or equal 0x2a86. 0x56fc, another date, sat on at most one
            record per country (39 in all) and never on an active one; read as
            "being enacted since" and printed as enacting?. 0x5fac = yes sat on
            854 of the 9007 active records, always beside 0x0632 and never on
            an inactive one; meaning unknown, not decoded. Also not decoded:
            0x06b3, 0x28b4, 0x2a4f, 0x581a, 0x5b3f, 0x5b40, 0x5b48, 0x5ba9,
            seen mostly beside 0x56fc.
            The database is found by its header bytes and walked with the
            tokenizer, so keys are read by name, not by position. Coverage
            check: the gamestate's count of `0x2b0a = "<string>"` must equal
            the records decoded (40542 of 40542); a mismatch, or no database
            at all, is reported as a WARNING.

  states    (worked out 2026-10-19 on one 1.14.5 save of 758 states)
            0x09cd = { 0x05ab = { u32:<id> = { 0x27f3 = <int>  0x2840 = u32:<owner country id>
                                               ...  0x0555 = { <variables, laid out as a country's> }
                                               0x06bc = "<region, e.g. STATE_ILE_DE_FRANCE>"  ...
                                               0x333b = { <modifier list, laid out as a country's> } ... }
                                  u32:<id> = 0x0165 ... }  0x3360 = { ... }  0x3194 = ... }
            Verified: 0x06bc is the region (Paris, the European Union's
            capital, is state 456, STATE_ILE_DE_FRANCE), and 0x2840 is the
            owner: all 758 named a country block, Paris's the EU's. A region
            split between owners is one record each
            (STATE_MALAYA three times). Ids carry a reuse counter in the top
            byte, as countries' do. 0x27f3, always the first key, is not the
            region; meaning unknown. 0x57b4 is a tag string on 452 records and
            0x57b3 a country id on 372, but the tag matched 0x57b3's on only 17
            of 320, so neither is decoded. A record is found by its opening
            bytes, 14 00 <id> 01 00 03 00 f3 27, after the database header, and
            read to the next one; byte filters skip the rest unparsed, as for
            countries. Coverage check: every record of that shape in the
            gamestate is inside the database, and the last one's block is
            followed by the database's closing brace (758 of 758); otherwise,
            or with no database at all, a WARNING.

  interest groups (not decoded by this tool; worked out 2026-10-07 on one 1.14.5
            save of 313 countries, 2503 records)
            u32:<id> = { 0x001b = "<name, e.g. ig_zamindars>"  0x2840 = u32:<country id>
                         0x07dd = "<type, e.g. ig_landowners>"  [0x3160 = { <pop ids> }]
                         0x2856 = u32:<leader character id>  ... }
            Find them by their bytes: 14 00 <id, 4 bytes> 01 00 03 00 1b 00 01 00,
            then 0f 00 or 17 00 and a string starting ig_; parse_block at the
            first byte reads the record.
            Verified: 0x2856 is the leader. Every French group's 0x2856 named a
            character of France (its Armed Forces: Georges Boulanger). In
            Bengal, seven groups' 0x2856 named no character in the save, and
            they were exactly the seven the engine logged "Could not get
            leader of interest group" for. The eighth, which resolved, never
            logged it. No other group in the save dangled.

  characters
            u32:<id> = { 0x327a = "<first name>"  0x327b = "<last name>"
                         0x27dd = i32  0x2840 = u32:<country id>  0x30aa = i32
                         0x61cb = { "character_role_general" "character_role_ig_leader" ... } ... }
            Find them by their bytes: 14 00 <id, 4 bytes> 01 00 03 00 7a 32 01 00,
            then 0f 00 or 17 00 (0x327a right after the opening brace): 4307
            records in that save.
            A deleted character leaves no record, so a group whose 0x2856 is not
            among these ids points at a character that is gone (the
            Indian-revolution hack in docs/vanilla/vanilla_known_bugs.md).

  meta      0x3245 = i32 game date in hours: days = v // 24,
            year = days // 365 - 5000, day of year = days % 365.

  buildings (worked out 2026-11-27 on one 1.15.1 save of 1948, 16,959 buildings;
            the archived scanner of 2026-11-13 read the same keys on 1.14.5 and 1.15.1)
            u32:<id> = { 0x27f8 = "<type>"  0x3a52 = <levels>  0x01b7 = <state id>
                         0x5808 = i32:<built, hours>  0x2fce = { <inputs> }  0x2fcf = { <outputs> }
                         0x32ed = <staffing>  0x5607 = <employees>  0x2a6f = <throughput>
                         0x2d15 = <goods cost>  0x5606 = <goods sales>  0x5925 = { "<pm>" ... }
                         0x333b = { 0x0d00 = { { 0x000b = n  0x0c1f = "<modifier>"
                                                 0x0cf7 = <multiplier>  0x0cf8 = <start>  [0x0cf9 = <end>] } } } ... }
            Found by BUILDING_RE (as save_world_report.py), keeping records with a
            0x5925: other records carry `0x27f8 = "<type>"` too. The figures are
            written with the f64 token (0x0167) but hold an i64 fixed point x 1e5
            (parse_block(fx=True)); employees (0x5607, text name
            previous_staffing) is a raw count under the same token. A figure the
            record leaves out prints `-` (a site with no inputs has no 0x2fce).
            A state of 0xffffffff is none: such records are at level 0 (a
            building that has gone, or is going), and print `no state`.
            Goods: 0x2fce / 0x2fcf = { 0x56ec = <tok>  0x304f = { <good index> =
            { 0x02d2 = <quantity>  0x607c = { ... } } ... } }. Verified on that
            save against the goods in load order (vanilla's 54, then the mod's
            13): every coal mine's one output was coal, every steel mill's was
            steel with coal and iron among its inputs, every tooling workshop's
            was tools, and the sites' input was index 61, construction.
            The owner is the state's (0x2840 of its record); a building keeps none
            of its own that this tool decodes (0x2fd0 = { <id> } is not decoded).
            A plain-text save: building_manager={ database={ <id>={ building= levels= state= staffing=
            production_methods={ "<pm>" ... } timed_modifiers={ modifiers={ { id= modifier= multiplier= start_date=
            [end_date=] } } } ... } } }, names other readers take from real text saves (save_world_report.py,
            demographics_save_inputs.py), figures as plain decimals and dates as Y.M.D. previous_staffing (employees),
            goods_cost and goods_sales are the names econ_save_series.py records for 0x5607, 0x2d15 and 0x5606; no
            reader had taken them from a text save. A good's quantity is `value`, the text of token 0x02d2 in a
            variable's `type=value`. Not confirmed: the text names of 0x2a6f, 0x5808, 0x2fce and 0x2fcf
            (TEXT_BUILDING_INFERRED holds what is tried); 0x304f's is not needed, as it is its block's only block.

  companies, script containers (#2159; read on the owner's 1882 game, a 1.15.2 save, 2026-11-28)
            0x5c81 = { 0x05ab = { u32:<id> = { 0x2840 = u32:<owner>  0x5c80 = "<type>"  0x0555 = { ... } ... } } }
            0x6553 = { 0x05ab = { u32:<id> = { 0x0555 = { ... }  0x0087 = { 0x00e1 = <kind>  0x00db = <id> }
                                               0x01cf = { "<tag>" ["<tag>" ...] } ... } } }
            Variables and lists laid out as a country's. Checked by round trip on that save's 88 companies:
            each firm's te_pa_row names a container whose te_pa_r_firm names the firm back. Ids carry the
            reuse counter in the top byte, as countries' do (company#16777268). A parent of 0x333c is a
            country (5,142 of the save's 5,371 containers; 5 had a state, 224 none). The rest of the layout,
            and a plain-text save's names for the same keys (companies={ database={ <id>={ country=
            company_type= variables= } } }, script_container_manager={ database={ <id>={ variables= parent=
            tags= } } }), in pa_save_scan.py's BINARY LAYOUT and TEXT LAYOUT; its readers are the ones used.

  globals   (#2395) the gamestate's first 0x0555 block, at depth 0 in its head, laid out as a country's
            (variables under 0x00f0, lists under 0x0351); a plain-text save's top-level variables={ }.
            pa_save_scan.py's BINARY LAYOUT § globals has how it is found; read_global_scope reads it.

  More databases (treaty articles, treaties, technology, buildings), the
  gamestate's own date (autosaves have no meta) and the text-save names of
  their tokens: the BINARY LAYOUT of save_world_report.py.
"""

import functools
import io
import json
import re
import struct
import sys
import zipfile
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_save_history_order import PlainTextSave, find_saves, read_gamestate  # noqa: E402

REPO = Path(__file__).resolve().parents[2]

FIXED = 100000.0
KEY_DEF, KEY_VARS, KEY_DATA, KEY_NAME, KEY_VAL, KEY_KIND = 0x07DD, 0x0555, 0x00F0, 0x0384, 0x00DB, 0x00E1
KEY_MODS, KEY_MODLIST, KEY_MODNAME = 0x333B, 0x0D00, 0x0C1F
# Variable lists: a sibling of the variable data, `0x0351 = { { 0x001b = "name" (0x0352 = { kind id })... 0x006d = {n} } }`.
KEY_LIST, KEY_LIST_NAME, KEY_LIST_ITEM = 0x0351, 0x001B, 0x0352
# Reference kinds, shared by list items and variables (a country variable keeps its own form, for the tag). A company
# and an interest group are pa_save_scan.py's (#2159).
LIST_KINDS = {0x0360: "container", 0x01B7: "state", 0x333C: "country", 0x3345: "character", 0x5C7B: "company",
              0x3341: "interest_group"}
KIND_VALUE, KIND_COUNTRY, KIND_BOOL = 0x02D2, 0x333C, 0x0500
KEY_DAYS_LEFT = 0x0385  # a timed variable's days left; 0 for one that never expires (inferred, #2742)
KIND_FLAG = KEY_NAME  # a `flag:x` value: its text sits under the name key's own token
FLAG_TAG_HOLDER, FLAG_REVOLUTIONARY = 0x538B, 0x4386
FLAG_GUESSES = {FLAG_TAG_HOLDER: "tag holder?", FLAG_REVOLUTIONARY: "revolutionary?"}
# Every mod journal entry and all but these vanilla ones (1.14) start with je_.
VANILLA_JE_WITHOUT_PREFIX = {"central_america_falls_apart", "ragamuffin_war", "ragamuffin_war_minors", "slave_owner_paranoia"}

DEF_RE = re.compile(rb"\xdd\x07\x01\x00(?:\x0f|\x17)\x00(..)", re.S)
HDR_RE = re.compile(rb"\x14\x00(....)\x01\x00\x03\x00", re.S)
JE_TYPE_RE = re.compile(rb"\xe1\x00\x01\x00(?:\x0f|\x17)\x00(..)", re.S)
JE_OWNER = b"\x40\x28\x01\x00\x14\x00"
JE_ACTIVE = b"\xb2\x2a\x01\x00\x0e\x00"
MONTHS = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)
DATE_KEY = b"\x45\x32\x01\x00\x0c\x00"  # 0x3245 = i32: the game date in hours (meta, and the gamestate's head)
# Laws (BINARY LAYOUT § laws). The owner and active keys are the journal entries' ones.
KEY_LAW_DB, KEY_DATABASE, KEY_LAW_TYPE, KEY_OWNER, KEY_ACTIVE = 0x5705, 0x05AB, 0x2B0A, 0x2840, 0x2AB2
KEY_LAW_SINCE, KEY_LAW_REPLACED, KEY_LAW_ENACTING = 0x2A86, 0x0632, 0x56FC
LAW_DB_HDR = struct.pack("<H", KEY_LAW_DB) + b"\x01\x00\x03\x00" + struct.pack("<H", KEY_DATABASE) + b"\x01\x00\x03\x00"
LAW_TYPE_RE = re.compile(re.escape(struct.pack("<H", KEY_LAW_TYPE)) + rb"\x01\x00(?:\x0f|\x17)\x00")
# States (BINARY LAYOUT § states).
KEY_STATE_DB, KEY_REGION, KEY_STATE_FIRST = 0x09CD, 0x06BC, 0x27F3
STATE_DB_HDR = struct.pack("<H", KEY_STATE_DB) + b"\x01\x00\x03\x00" + struct.pack("<H", KEY_DATABASE) + b"\x01\x00\x03\x00"
STATE_HDR_RE = re.compile(rb"\x14\x00(....)\x01\x00\x03\x00" + re.escape(struct.pack("<H", KEY_STATE_FIRST)), re.S)
CLOSE_BYTES = b"\x04\x00"
# Law definition text: a quoted string, a comment (dropped), a brace or '=', or a bare word.
SCRIPT_TOKEN_RE = re.compile(r'"[^"]*"|#[^\n]*|[{}=]|[^\s{}=#"]+')
DIRECTIVE_RE = re.compile(r"^[A-Z_]+:")  # INJECT:, REPLACE:, TRY_INJECT:, ...


# ---------------------------------------------------------------- decoding
def tokens(b, i, end, fx=False):
    """Yield (offset, kind, value) for every token in b[i:end]. With `fx`, 0x0167 comes back as ("fx", the raw
    i64): a building's figures are fixed point x 1e5 written under that token (BINARY LAYOUT § buildings)."""
    while i < end - 1:
        t = struct.unpack_from("<H", b, i)[0]
        o = i
        i += 2
        if t == 0x0003:
            yield o, "{", None
        elif t == 0x0004:
            yield o, "}", None
        elif t == 0x0001:
            yield o, "=", None
        elif t in (0x000F, 0x0017):
            n = struct.unpack_from("<H", b, i)[0]
            yield o, "str", b[i + 2 : i + 2 + n].decode("latin1")
            i += 2 + n
        elif t == 0x000C:
            yield o, "int", struct.unpack_from("<i", b, i)[0]
            i += 4
        elif t == 0x0014:
            yield o, "int", struct.unpack_from("<I", b, i)[0]
            i += 4
        elif t == 0x029C:
            yield o, "int", struct.unpack_from("<q", b, i)[0]
            i += 8
        elif t == 0x009C:
            yield o, "int", struct.unpack_from("<Q", b, i)[0]
            i += 8
        elif t == 0x000E:
            yield o, "bool", b[i]
            i += 1
        elif t == 0x000D:
            yield o, "float", struct.unpack_from("<f", b, i)[0]
            i += 4
        elif t == 0x0167:
            if fx:
                yield o, "fx", struct.unpack_from("<q", b, i)[0]
            else:
                yield o, "float", struct.unpack_from("<d", b, i)[0]
            i += 8
        else:
            yield o, "tok", t


def parse_block(b, start, fx=False):
    """Parse `<key> = { ... }` at `start`; return (items, end_offset).

    items is a list of (key, value): key is None for a bare value, and a value
    is a scalar (kind, v) or a nested items list.
    """
    stream = tokens(b, start, len(b), fx)
    next(stream), next(stream)  # the key and '='
    if next(stream)[1] != "{":
        raise ValueError(f"no block at 0x{start:x}")

    def parse_list():
        items, pending = [], None
        while True:
            o, k, v = next(stream)
            if k == "}":
                if pending is not None:
                    items.append((None, pending))
                return items, o + 2
            if k == "=":
                key, pending = pending, None
                _, k2, v2 = next(stream)
                items.append((key, parse_list()[0] if k2 == "{" else (k2, v2)))
                continue
            if pending is not None:
                items.append((None, pending))
                pending = None
            if k == "{":
                items.append((None, parse_list()[0]))
            else:
                pending = (k, v)

    return parse_list()


def get(items, key):
    for k, v in items:
        if k == ("tok", key):
            return v
    return None


def country_headers(b):
    """[(offset, id, tag, flags)] for every country block, in file order."""
    out = []
    for m in DEF_RE.finditer(b):
        n = struct.unpack("<H", m.group(1))[0]
        tag = b[m.end() : m.end() + n]
        if n > 6 or not re.fullmatch(rb"[A-Z0-9_]{3,6}", tag):
            continue
        window = b[max(0, m.start() - 48) : m.start()]
        heads = list(HDR_RE.finditer(window))
        if not heads:
            continue
        between = window[heads[-1].end() :]
        if len(between) % 7 or not all(
            between[i + 2 : i + 6] == b"\x01\x00\x0e\x00" for i in range(0, len(between), 7)
        ):
            continue
        flags = {struct.unpack("<H", between[i : i + 2])[0]: between[i + 6] for i in range(0, len(between), 7)}
        cid = struct.unpack("<I", heads[-1].group(1))[0]
        out.append((m.start() - len(window) + heads[-1].start(), cid, tag.decode(), flags))
    out.sort()
    return out


def read_variables(items):
    """{name: value}: floats for script values, ("country", id) for country refs, else text (BINARY LAYOUT § variables)."""
    out = {}
    block = get(items, KEY_VARS)
    data = get(block, KEY_DATA) if isinstance(block, list) else None
    for _, entry in data or []:
        if not isinstance(entry, list):
            continue
        name = get(entry, KEY_NAME)
        if not name or name[0] != "str":
            continue
        wrap = get(entry, KEY_DATA)
        kind = get(wrap, KEY_KIND) if isinstance(wrap, list) else None
        val = get(wrap, KEY_VAL) if isinstance(wrap, list) else None
        flag = get(wrap, KIND_FLAG) if isinstance(wrap, list) else None
        if kind == ("tok", KIND_VALUE):
            out[name[1]] = round(val[1] / FIXED, 3) if val and val[0] == "int" else 0.0
        elif kind == ("tok", KIND_FLAG) and flag and flag[0] == "str":
            out[name[1]] = f"flag:{flag[1]}"
        elif kind == ("tok", KIND_COUNTRY) and (val is None or val[0] == "int"):
            out[name[1]] = ("country", val[1] if val else 0)  # a reference to id 0 is saved with no value
        elif kind and kind[0] == "tok" and kind[1] in LIST_KINDS and val is None:
            out[name[1]] = f"{LIST_KINDS[kind[1]]}#0"
        elif val is None:
            out[name[1]] = "flag"
        elif kind == ("tok", KIND_BOOL) and val in (("int", 0), ("int", 1)):
            out[name[1]] = "yes" if val[1] else "no"
        elif kind and kind[0] == "tok" and kind[1] in LIST_KINDS and val[0] == "int":
            out[name[1]] = f"{LIST_KINDS[kind[1]]}#{val[1]}"
        else:
            kind_text = f"0x{kind[1]:04x}" if kind and kind[0] == "tok" else str(kind)
            out[name[1]] = f"{kind_text}:{val[1] if not isinstance(val, list) else '{...}'}"
    return out


def read_variable_days(items):
    """{name: days left} for the timed variables of a record's variable block (0x0385 above 0; BINARY LAYOUT)."""
    out = {}
    block = get(items, KEY_VARS)
    data = get(block, KEY_DATA) if isinstance(block, list) else None
    for _, entry in data or []:
        if not isinstance(entry, list):
            continue
        name, days = get(entry, KEY_NAME), get(entry, KEY_DAYS_LEFT)
        if name and name[0] == "str" and days and days[0] == "int" and days[1] > 0:
            out[name[1]] = days[1]
    return out


SET_VARIABLE_RE = re.compile(r"\bset_(?:global_)?variable\s*=\s*\{([^{}]*)\}")
DURATION_RE = re.compile(r"\b(days|months|years)\s*=\s*(\S+)")
SET_NAME_RE = re.compile(r"\bname\s*=\s*([\w.:]+)")
DAYS_PER = {"days": 1, "months": 365 / 12, "years": 365}


@functools.lru_cache(maxsize=None)
def timed_variable_durations(repo=REPO):
    """{variable name: days, or None where the mod sets it for different or computed durations} from every
    `set_variable = { name = x days|months|years = N }` in the mod's common/ and events/. A month counts as 365/12
    days, so a start dated from a duration in months can be a day or two out."""
    found = {}
    for folder in ("common", "events"):
        for path in sorted((Path(repo) / folder).rglob("*.txt")):
            text = re.sub(r"#[^\n]*", "", path.read_text(encoding="utf-8-sig", errors="replace"))
            for m in SET_VARIABLE_RE.finditer(text):
                name, length = SET_NAME_RE.search(m.group(1)), DURATION_RE.search(m.group(1))
                if not (name and length):
                    continue
                try:
                    days = round(float(length.group(2)) * DAYS_PER[length.group(1)])
                except ValueError:
                    days = None  # a script value: the length isn't known from the file
                found.setdefault(name.group(1), set()).add(days)
    return {name: next(iter(lengths)) if len(lengths) == 1 else None for name, lengths in found.items()}


def fmt_timer(name, days_left, timing):
    """` (N days left)`, and the date the variable was set when the mod gives it one literal duration (#2742).

    timing: (the save's date in hours, {name: duration in days}), or None for days left alone."""
    text = f"{days_left} days left"
    if timing:
        hours, durations = timing
        duration = durations.get(name)
        if hours is not None and duration and duration >= days_left:
            text += f" of {duration}, set ~{fmt_hours(hours - (duration - days_left) * 24)}"
    return f"  ({text})"


def read_lists(items):
    """{name: ["state#5", "container#2", ...]} for a country's variable lists, in saved order.

    An item whose kind token is not in LIST_KINDS prints the token: `0x1234#9`.
    """
    out = {}
    block = get(items, KEY_VARS)
    lists = get(block, KEY_LIST) if isinstance(block, list) else None
    for _, entry in lists or []:
        if not isinstance(entry, list):
            continue
        name = get(entry, KEY_LIST_NAME)
        if not name or name[0] != "str":
            continue
        found = []
        for key, item in entry:
            if key != ("tok", KEY_LIST_ITEM) or not isinstance(item, list):
                continue
            kind, val = get(item, KEY_KIND), get(item, KEY_VAL)
            label = LIST_KINDS.get(kind[1], f"0x{kind[1]:04x}") if kind and kind[0] == "tok" else "?"
            found.append(f"{label}#{val[1] if val and not isinstance(val, list) else '?'}")
        out[name[1]] = found
    return out


def read_modifiers(items):
    block = get(items, KEY_MODS)
    entries = get(block, KEY_MODLIST) if isinstance(block, list) else None
    names = []
    for _, entry in entries or []:
        if isinstance(entry, list):
            name = get(entry, KEY_MODNAME)
            if name and name[0] == "str":
                names.append(name[1])
    return sorted(names)


def is_journal_type(name, wanted=None):
    """Other databases (combat units, …) share the type/owner keys; tell entries apart by name."""
    return name == wanted or name.startswith("je_") or name in VANILLA_JE_WITHOUT_PREFIX


def journal_entries(b, wanted=None):
    """{owner id: [(type, active or None, record offset), ...]} for every journal-entry record."""
    out = {}
    for m in JE_TYPE_RE.finditer(b):
        n = struct.unpack("<H", m.group(1))[0]
        at = m.end() + n
        if b[at : at + 6] != JE_OWNER:
            continue
        name = b[m.end() : at].decode("latin1")
        if not is_journal_type(name, wanted):
            continue
        owner = struct.unpack_from("<I", b, at + 6)[0]
        active = b[at + 16] if b[at + 10 : at + 16] == JE_ACTIVE else None
        # The record opens `u32:<id> = {` ten bytes before its type key.
        out.setdefault(owner, []).append((name, active, m.start() - 10))
    return out


def law_records(b):
    """([record, ...], warning or None) for every country-law record in the save.

    A record is a dict: law, country (owner id), active (bool), and since /
    replaced / enacting, each None when the record lacks the key.
    """
    for m in re.finditer(re.escape(LAW_DB_HDR), b):
        try:
            entries = get(parse_block(b, m.start())[0], KEY_DATABASE)
        except (ValueError, StopIteration, struct.error):
            continue  # the header bytes turned up inside something else
        out = []
        for _, rec in entries if isinstance(entries, list) else []:
            if not isinstance(rec, list):
                continue  # a free slot: `<id> = 0x0165`
            law, owner = get(rec, KEY_LAW_TYPE), get(rec, KEY_OWNER)
            if not (law and law[0] == "str" and owner and owner[0] == "int"):
                continue
            since, replaced, enacting = get(rec, KEY_LAW_SINCE), get(rec, KEY_LAW_REPLACED), get(rec, KEY_LAW_ENACTING)
            out.append({
                "law": law[1],
                "country": owner[1],
                "active": get(rec, KEY_ACTIVE) == ("bool", 1),
                "since": since[1] if since and since[0] == "int" else None,
                "replaced": replaced[1] if replaced and replaced[0] == "str" else None,
                "enacting": enacting[1] if enacting and enacting[0] == "int" else None,
            })
        if not out:
            continue  # likewise
        anchors = len(LAW_TYPE_RE.findall(b))
        warning = None
        if anchors != len(out):
            warning = (
                f"{anchors} law-type keys in the gamestate but {len(out)} law records decoded"
                f" from the database at 0x{m.start():x}; some laws are missed"
            )
        return out, warning
    return [], "no law database (0x5705 = { 0x05ab = { ... } }) in the gamestate; laws not decoded"


def state_headers(b):
    """([(offset, id), ...] for every state record in file order, the last record's end, warning or None).

    Records are found by their opening bytes after the database header; the last
    one is parsed to find where the database closes (BINARY LAYOUT § states).
    """
    at = b.find(STATE_DB_HDR)
    if at == -1:
        return [], None, "no state database (0x09cd = { 0x05ab = { ... } }) in the gamestate; states not decoded"
    found = [(m.start(), struct.unpack("<I", m.group(1))[0]) for m in STATE_HDR_RE.finditer(b)]
    heads = [h for h in found if h[0] > at]
    if not heads:
        return [], None, f"a state database at 0x{at:x} but no state records in it; states not decoded"
    try:
        end = parse_block(b, heads[-1][0])[1]
    except (ValueError, StopIteration, struct.error):
        return heads, None, f"the last state record (at 0x{heads[-1][0]:x}) does not parse; it is skipped"
    warnings = []
    if len(heads) != len(found):
        warnings.append(f"{len(found) - len(heads)} state-shaped records before the database at 0x{at:x}")
    if b[end : end + 2] != CLOSE_BYTES:
        warnings.append(f"the last state record (id {heads[-1][1]}) is not followed by the database's closing brace;"
                        " a record of another kind may have been read as a state")
    return heads, end, "; ".join(warnings) or None


def top_level_fields(text, field):
    """{entity: value} for each top-level block of a script file that states `field = ...` at its own depth.

    Brace depth is tracked, and `field` must be a whole token: a naive regex
    also picks up nested trigger blocks and keys like has_ruling_interest_group.
    INJECT:/REPLACE: (any UPPER_CASE: prefix) is stripped from the entity name.
    A scalar value comes back as a string, quotes stripped; a `{ a b c }` value
    as the list of its bare words (anything nested inside it is skipped).
    Shared with save_world_report.py (technology eras, production method groups).
    """
    toks = [t for t in SCRIPT_TOKEN_RE.findall(text) if not t.startswith("#")]
    out, depth, entity = {}, 0, None
    for i, t in enumerate(toks):
        if t == "{":
            if depth == 0:
                entity = DIRECTIVE_RE.sub("", toks[i - 2]) if i >= 2 and toks[i - 1] == "=" else None
            depth += 1
        elif t == "}":
            depth = max(depth - 1, 0)
            if depth == 0:
                entity = None
        elif depth == 1 and entity and t == field and toks[i + 1 : i + 2] == ["="]:
            value = toks[i + 2] if i + 2 < len(toks) else "}"
            if value == "{":
                words, inner = [], 0
                for w in toks[i + 3 :]:
                    if w == "{":
                        inner += 1
                    elif w == "}":
                        if inner == 0:
                            break
                        inner -= 1
                    elif inner == 0 and w != "=":
                        words.append(w.strip('"'))
                out[entity] = words
            elif value not in ("}", "="):
                out[entity] = value.strip('"')
    return out


def law_groups_from_text(text):
    """{law: group} for each top-level block in a law file that states `group = <name>` at its own depth."""
    return {law: group for law, group in top_level_fields(text, "group").items() if isinstance(group, str)}


def law_groups(vanilla_dir=None, snapshot=None, mod_dir=None):
    """{law: group}: vanilla (its law files, else the vanilla_parsed laws.json), then the mod on top.

    Any argument may be None or a path that does not exist; that source is skipped.
    """
    groups = {}
    vanilla = Path(vanilla_dir) if vanilla_dir else None
    mod = Path(mod_dir) if mod_dir else None
    mod_files = {p.name: p for p in sorted(mod.glob("*.txt"))} if mod and mod.is_dir() else {}
    if vanilla and vanilla.is_dir():
        for p in sorted(vanilla.glob("*.txt")):
            if p.name not in mod_files:  # a mod file of the same name replaces vanilla's
                groups.update(law_groups_from_text(p.read_text(encoding="utf-8-sig", errors="replace")))
    elif snapshot and Path(snapshot).is_file():
        # vanilla_parsed layout: {law: ["=", {"group": ["=", "lawgroup_x"], ...}]}
        for law, entry in json.loads(Path(snapshot).read_text(encoding="utf-8")).items():
            body = entry[1] if isinstance(entry, list) and len(entry) == 2 else None
            group = body.get("group") if isinstance(body, dict) else None
            if isinstance(group, list) and len(group) == 2 and isinstance(group[1], str):
                groups[law] = group[1]
    for p in mod_files.values():
        groups.update(law_groups_from_text(p.read_text(encoding="utf-8-sig", errors="replace")))
    return groups


@functools.lru_cache(maxsize=1)
def known_law_groups():
    """law_groups() over this checkout's law files and the configured game install, if any."""
    vanilla = None
    try:
        sys.path.insert(0, str(REPO))
        from path_constants import base_game_path

        vanilla = Path(base_game_path) / "game" / "common" / "laws"
    except (ImportError, RuntimeError):
        pass
    return law_groups(vanilla, REPO / "vanilla_parsed" / "common" / "laws.json", REPO / "common" / "laws")


def law_conflicts(active, groups):
    """{country id: {group: [law record, ...]}} where a country holds two or more active laws in one group.

    active: {country id: [active law record, ...]}. A law with no known group is never counted.
    """
    out = {}
    for cid, recs in active.items():
        by_group = {}
        for r in recs:
            if groups.get(r["law"]):
                by_group.setdefault(groups[r["law"]], []).append(r)
        clash = {g: sorted(rs, key=lambda r: r["law"]) for g, rs in by_group.items() if len(rs) > 1}
        if clash:
            out[cid] = clash
    return out


def fmt_hours(hours):
    """A save date (hours since year -5000, 365-day years) as Y.M.D; the hour is dropped."""
    days = hours // 24
    year, day = days // 365 - 5000, days % 365
    month = 0
    while day >= MONTHS[month]:
        day -= MONTHS[month]
        month += 1
    return f"{year}.{month + 1}.{day + 1}"


def save_hours(save_path, blob=None):
    """The game date in hours from meta; an autosave has none, so then from the gamestate (`blob`), when given;
    None when neither has it."""
    raw = Path(save_path).read_bytes()
    with zipfile.ZipFile(io.BytesIO(raw[raw.find(b"PK\x03\x04") :])) as archive:
        meta = archive.read("meta") if "meta" in archive.namelist() else b""
    at = meta.find(DATE_KEY)
    if at != -1:
        return struct.unpack_from("<i", meta, at + 6)[0]
    at = blob.find(DATE_KEY, 0, 4096) if blob is not None else -1  # ~30 bytes in (save_world_report.gamestate_hours)
    return struct.unpack_from("<i", blob, at + 6)[0] if at != -1 else None


def save_date(save_path, blob=None):
    """The game date from meta; an autosave has none, so then from the gamestate (`blob`), when given."""
    hours = save_hours(save_path, blob)
    return fmt_hours(hours) if hours is not None else "?"


# ---------------------------------------------------------------- selection
class Filters:
    def __init__(self, tags=(), var=None, modifier=None, je=None, laws=False, law=None):
        self.tags = set(tags)
        self.var = re.compile(var) if var else None
        self.modifier = re.compile(modifier) if modifier else None
        self.je = je
        self.laws = laws  # print the laws part whole
        self.law = re.compile(law) if law else None

    def law_matches(self, law, group):
        return bool(self.law.search(law) or (group and self.law.search(group)))

    @staticmethod
    def _bytes_probe(pattern):
        """A bytes regex that matches the raw block whenever `pattern` can match a name in it, or None.

        Names sit in the block as plain length-prefixed strings, so the pattern
        works on the bytes once its outer ^ / $ anchors are dropped (which only
        widens it). A pattern with any other anchor gets no probe.
        """
        core = pattern[1:] if pattern.startswith("^") else pattern
        core = core[:-1] if core.endswith("$") and not core.endswith("\\$") else core
        if "^" in core.replace("[^", "") or "$" in core.replace("\\$", ""):
            return None
        try:
            return re.compile(core.encode("latin1"))
        except (re.error, UnicodeEncodeError):
            return None

    def prefilter(self, segment, tag):
        """Cheap test before decoding a block; False only when the country cannot match."""
        if self.tags and tag not in self.tags:
            return False
        return self.probes_pass(segment)

    def probes_pass(self, segment):
        """False only when a --var / --modifier pattern can match no name in the raw block."""
        for regex in (self.var, self.modifier):
            probe_re = self._bytes_probe(regex.pattern) if regex else None
            if probe_re and not probe_re.search(segment):
                return False
        return True

    def matches(self, rec):
        """Called on a trimmed record: does it hold something every content filter asked for?"""
        if self.var and not (rec["vars"] or rec["lists"]):
            return False
        if self.modifier and not rec["modifiers"]:
            return False
        if self.je and not rec["journal"]:
            return False
        if self.law and not rec["laws"]:
            return False
        return True

    def trim(self, rec):
        if self.var:
            rec["vars"] = {k: v for k, v in rec["vars"].items() if self.var.search(k)}
            rec["lists"] = {k: v for k, v in rec["lists"].items() if self.var.search(k)}
        if self.modifier:
            rec["modifiers"] = [m for m in rec["modifiers"] if self.modifier.search(m)]
        if self.je:
            rec["journal"] = [(t, a) for t, a in rec["journal"] if t == self.je]
        else:
            # Every country carries a record for each entry it could ever take;
            # without --je only the running ones are worth printing.
            rec["journal"] = [(t, a) for t, a in rec["journal"] if a]
        if self.law:
            rec["laws"] = [x for x in rec["laws"] if self.law_matches(x["law"], x["group"])]
        return rec

    def shows(self, part):
        """Print every part of a record, unless a content filter names the parts wanted."""
        if not (self.var or self.modifier or self.je or self.laws or self.law):
            return True
        if part == "laws":
            return bool(self.laws or self.law)
        return {"vars": self.var, "modifiers": self.modifier, "journal": self.je}[part] is not None


def region_name(text):
    """STATE_ILE_DE_FRANCE from STATE_ILE_DE_FRANCE, state_ile_de_france or ile_de_france."""
    name = text.upper()
    return name if name.startswith("STATE_") else "STATE_" + name


class StateFilters(Filters):
    """--states: --owner (tags) and --state (ids or region names) in place of --tag; --var and --modifier as for countries."""

    def __init__(self, owners=(), states=(), var=None, modifier=None):
        super().__init__(owners, var, modifier)
        states = [str(x) for x in states]
        self.ids = {int(x) for x in states if x.isdigit()}
        self.regions = {region_name(x) for x in states if not x.isdigit()}

    def prefilter(self, segment, sid):
        """Cheap test before decoding a record; False only when the state cannot match."""
        if (self.ids or self.regions) and not (
            sid in self.ids or any(r.encode("latin1") in segment for r in self.regions)
        ):
            return False
        return self.probes_pass(segment)

    def wants(self, rec):
        """The tests the bytes could not settle: the owner, and a region named (an id is exact already)."""
        if self.tags and rec["tag"] not in self.tags:
            return False
        if (self.ids or self.regions) and rec["id"] not in self.ids and rec["region"] not in self.regions:
            return False
        return self.matches(rec)

    def trim(self, rec):
        if self.var:
            rec["vars"] = {k: v for k, v in rec["vars"].items() if self.var.search(k)}
            rec["lists"] = {k: v for k, v in rec["lists"].items() if self.var.search(k)}
        if self.modifier:
            rec["modifiers"] = [m for m in rec["modifiers"] if self.modifier.search(m)]
        return rec


class StateSave:
    """One save's state records, read only where the filters can match (BINARY LAYOUT § states)."""

    def __init__(self, path, filters):
        self.path = Path(path)
        self.filters = filters
        self.blob = read_gamestate(path)
        self.tags = {cid: tag for _, cid, tag, _ in country_headers(self.blob)}
        heads, last_end, self.warning = state_headers(self.blob)
        self.extent = {}
        for pos, (start, sid) in enumerate(heads):
            nxt = heads[pos + 1][0] if pos + 1 < len(heads) else last_end
            if nxt is not None:
                self.extent[sid] = (start, nxt)

    def record(self, sid):
        start, nxt = self.extent[sid]
        items, end = parse_block(self.blob, start)
        owner, region = get(items, KEY_OWNER), get(items, KEY_REGION)
        oid = owner[1] if owner and owner[0] == "int" else None
        rec = {
            "id": sid,
            "region": region[1] if region and region[0] == "str" else None,
            "owner": oid,
            "tag": self.tags.get(oid, "gone") if oid is not None else "none",
            "vars": read_variables(items),
            "timers": read_variable_days(items),
            "lists": read_lists(items),
            "modifiers": read_modifiers(items),
            "warning": f"block ends at 0x{end:x}, past the next record at 0x{nxt:x}" if end > nxt else None,
        }
        return self.filters.trim(rec)

    def select(self):
        """{id: record} for every state that matches the filters."""
        out = {}
        for sid, (start, nxt) in self.extent.items():
            if not self.filters.prefilter(self.blob[start:nxt], sid):
                continue
            rec = self.record(sid)
            if self.filters.wants(rec):
                out[sid] = rec
        return out


class Save:
    """One save's gamestate, its country index, its journal-entry records and its law records."""

    def __init__(self, path, filters, groups=None):
        self.path = Path(path)
        self.filters = filters
        self.blob = read_gamestate(path)
        self.date = save_date(path, self.blob)
        heads = country_headers(self.blob)
        self.extent = {}
        for pos, (start, cid, tag, flags) in enumerate(heads):
            nxt = heads[pos + 1][0] if pos + 1 < len(heads) else len(self.blob)
            self.extent[cid] = (start, nxt, tag, flags)
        self.tags = {cid: e[2] for cid, e in self.extent.items()}
        self.journal = journal_entries(self.blob, filters.je)
        self.groups = known_law_groups() if groups is None else groups
        records, self.law_warning = law_records(self.blob)
        self.index_laws(records)

    def index_laws(self, records):
        self.active_laws, self.enacting = {}, {}
        for r in records:
            if r["active"]:
                self.active_laws.setdefault(r["country"], []).append(r)
            if r["enacting"] is not None:
                self.enacting[r["country"]] = r

    def laws_of(self, cid):
        """The country's active laws, sorted by group (unknown last), then name."""
        laws = [
            {"law": r["law"], "group": self.groups.get(r["law"]), "since": r["since"], "replaced": r["replaced"]}
            for r in self.active_laws.get(cid, [])
        ]
        return sorted(laws, key=lambda x: (x["group"] is None, x["group"] or "", x["law"]))

    def record(self, cid):
        start, nxt, tag, flags = self.extent[cid]
        items, end = parse_block(self.blob, start)
        enacting = self.enacting.get(cid)
        rec = {
            "id": cid,
            "tag": tag,
            "flags": flags,
            "vars": read_variables(items),
            "timers": read_variable_days(items),
            "lists": read_lists(items),
            "modifiers": read_modifiers(items),
            "journal": sorted((t, a) for t, a, _ in self.journal.get(cid, [])),
            "laws": self.laws_of(cid),
            "enacting": (enacting["law"], enacting["enacting"]) if enacting else None,
            "warning": f"block ends at 0x{end:x}, past the next header at 0x{nxt:x}" if end > nxt else None,
        }
        self.filters.trim(rec)
        # An entry record carries its own modifier block, laid out like a
        # country's. Decoded only for the entries that will be shown.
        shown = set(rec["journal"])
        rec["journal_modifiers"] = {}
        for t, a, at in self.journal.get(cid, []):
            if (t, a) in shown:
                rec["journal_modifiers"].setdefault(t, []).extend(read_modifiers(parse_block(self.blob, at)[0]))
        return rec

    def select(self):
        """{id: record} for every country block that matches the filters."""
        out = {}
        for cid, (start, nxt, tag, _) in self.extent.items():
            if self.filters.je and not any(e[0] == self.filters.je for e in self.journal.get(cid, ())):
                continue
            if self.filters.law and not any(
                self.filters.law_matches(r["law"], self.groups.get(r["law"])) for r in self.active_laws.get(cid, ())
            ):
                continue
            if not self.filters.prefilter(self.blob[start:nxt], tag):
                continue
            rec = self.record(cid)
            if self.filters.matches(rec):
                out[cid] = rec
        return out


# ---------------------------------------------------------------- output
def fmt_value(v, tags):
    """A country reference names its tag in the same save, or says it is gone."""
    if isinstance(v, tuple) and v[0] == "country":
        return f"country#{v[1]}({tags.get(v[1], 'gone')})"
    return str(v)


def fmt_flags(flags):
    if flags is None:
        return "not read"
    if not flags:
        return "none"
    return " ".join(
        f"0x{k:04x}={v}" + (f" ({FLAG_GUESSES[k]})" if k in FLAG_GUESSES else "") for k, v in sorted(flags.items())
    )


def fmt_journal(entries):
    return ", ".join(f"{t}({'active' if a else 'inactive' if a == 0 else '?'})" for t, a in entries) or "-"


def fmt_law(law):
    """`law_x (since 2020.2.1, replaced law_y)`; the date is when it last became active."""
    detail = [f"since {fmt_hours(law['since'])}"] if law["since"] is not None else []
    if law["replaced"]:
        detail.append(f"replaced {law['replaced']}")
    return law["law"] + (f" ({', '.join(detail)})" if detail else "")


def law_lines(laws, indent):
    """One line per law group; a known group holding two or more active laws is marked."""
    by_group = {}
    for law in laws:
        by_group.setdefault(law["group"], []).append(law)
    lines = []
    for group, members in by_group.items():
        mark = f"  <- {len(members)} ACTIVE IN ONE GROUP" if group and len(members) > 1 else ""
        lines.append(f"{indent}{group or '?'}: {'; '.join(fmt_law(x) for x in members)}{mark}")
    return lines


def script_lines(rec, tags, filters, indent, timing=None):
    """A country's or a state's modifiers, variables and variable lists, as far as the filters show them.

    A timed variable says its days left, and with timing (fmt_timer) the date it was set."""
    lines = []
    if filters.shows("modifiers"):
        lines.append(f"{indent}  modifiers ({len(rec['modifiers'])}): {', '.join(rec['modifiers']) or '-'}")
    if filters.shows("vars"):
        lines.append(f"{indent}  variables ({len(rec['vars'])}):")
        timers = rec.get("timers", {})
        lines += [f"{indent}    {k} = {fmt_value(v, tags)}" + (fmt_timer(k, timers[k], timing) if k in timers else "")
                  for k, v in sorted(rec["vars"].items())]
        if rec["lists"]:
            lines.append(f"{indent}  variable lists ({len(rec['lists'])}):")
            lines += [f"{indent}    {k} = {' '.join(v) or '(empty)'}" for k, v in sorted(rec["lists"].items())]
    return lines


def state_title(rec, tags):
    """`state#456 STATE_ILE_DE_FRANCE, owner country#4(EUN)`: a region can hold several states, so the id leads."""
    owner = fmt_value(("country", rec["owner"]), tags) if rec["owner"] is not None else "none"
    return f"state#{rec['id']} {rec['region'] or '(no region)'}, owner {owner}"


def describe_state(rec, tags, filters, indent="  ", timing=None):
    lines = [f"{indent}{state_title(rec, tags)}"]
    if rec["warning"]:
        lines.append(f"{indent}  WARNING: {rec['warning']}")
    return "\n".join(lines + script_lines(rec, tags, filters, indent, timing))


def describe(rec, tags, filters, indent="  ", timing=None):
    lines = [f"{indent}{rec['tag']} id={rec['id']} (slot {rec['id'] & 0xFFFFFF})  flags: {fmt_flags(rec['flags'])}"]
    if rec["warning"]:
        lines.append(f"{indent}  WARNING: {rec['warning']}")
    if filters.shows("journal"):
        label = "journal" if filters.je else "journal (active)"
        lines.append(f"{indent}  {label}: {fmt_journal(rec['journal'])}")
        for t, mods in sorted(rec["journal_modifiers"].items()):
            if mods:
                lines.append(f"{indent}    {t} modifiers ({len(mods)}): {', '.join(sorted(mods))}")
    lines += script_lines(rec, tags, filters, indent, timing)
    if filters.shows("laws"):
        label = "laws, active and matching" if filters.law else "laws, active"
        lines.append(f"{indent}  {label} ({len(rec['laws'])}):")
        lines += law_lines(rec["laws"], indent + "    ")
        if rec["enacting"]:
            law, since = rec["enacting"]
            lines.append(f"{indent}  enacting?: {law} (since {fmt_hours(since)})")
    return "\n".join(lines)


def save_timing(save_path, blob, recs):
    """fmt_timer's timing for the records shown: the mod's files are read only when one holds a timed variable."""
    if not any(rec.get("timers") for rec in recs.values()):
        return None
    return save_hours(save_path, blob), timed_variable_durations()


class TextLawSave(Save):
    """The country tags and laws of a plain-text save (debug mode writes these); nothing else of a country is read."""

    def __init__(self, path, filters, groups=None):  # not super's: there is no binary gamestate to decode
        self.path = Path(path)
        self.filters = filters
        self.blob, self.date, self.tags = None, "?", {}
        self.groups = known_law_groups() if groups is None else groups
        pss = _pss()
        records, unread = [], 0
        with open(path, "rb") as handle:
            for section, rid, fields, _ in pss.text_records(handle, {b"country_manager", b"laws"}):
                if section == "date":
                    self.date = rid
                elif section == "country_manager":
                    tag = fields.get("definition", "").strip('"')
                    if tag:
                        self.tags[rid] = tag
                else:
                    law, owner = fields.get("law", "").strip('"'), pss.text_int(fields, "country")
                    if not law or owner is None:
                        unread += 1
                        continue
                    records.append({"law": law, "country": owner, "active": fields.get("active") == "yes",
                                    "since": None, "replaced": None, "enacting": None})
        self.law_warning = None
        if not records:
            self.law_warning = "no law database (laws={ database={ ... } }) in the save; laws not read"
        elif unread:
            self.law_warning = f"{unread} law records without a law or a country; not read"
        self.index_laws(records)

    def record(self, cid):
        return self.filters.trim({
            "id": cid, "tag": self.tags[cid], "flags": None, "vars": {}, "timers": {}, "lists": {}, "modifiers": [],
            "journal": [], "journal_modifiers": {}, "laws": self.laws_of(cid), "enacting": None, "warning": None})

    def select(self):
        wanted = (self.record(cid) for cid, tag in self.tags.items() if not self.filters.tags or tag in self.filters.tags)
        return {rec["id"]: rec for rec in wanted if self.filters.matches(rec)}


def is_plain_text(path):
    with open(path, "rb") as handle:
        return _pss().is_text_save(handle.read(4096))


def open_save(path, filters, groups=None, laws_only=False):
    """The save's reader. A plain-text save has one only where laws are all that is asked for; else PlainTextSave."""
    laws_only = laws_only or bool((filters.laws or filters.law) and not (filters.var or filters.modifier or filters.je))
    return (TextLawSave if laws_only and is_plain_text(path) else Save)(path, filters, groups)


def report(save_path, filters, groups=None, expand=False):
    """expand: print beneath each country the script containers its shown variables and lists name (#2159)."""
    save = open_save(save_path, filters, groups)
    recs = save.select()
    world = ScriptWorld(save_path, blob=save.blob) if expand and filters.shows("vars") else None
    print(f"{save_path}  [{save.date}]  {len(save.tags)} country blocks, {len(recs)} shown")
    if save.law_warning and filters.shows("laws"):
        print(f"  WARNING: {save.law_warning}")
    for warning in world.warnings if world else ():
        print(f"  WARNING: {warning}")
    timing = save_timing(save_path, save.blob, recs)
    for rec in sorted(recs.values(), key=lambda r: (r["tag"], r["id"])):
        print(describe(rec, save.tags, filters, timing=timing))
        if world:
            print("\n".join(expand_lines(rec, world)))


def state_order(rec):
    return rec["tag"], rec["region"] or "", rec["id"]


def report_states(save_path, filters):
    save = StateSave(save_path, filters)
    recs = save.select()
    print(f"{save_path}  [{save_date(save_path, save.blob)}]  {len(save.extent)} state records, {len(recs)} shown")
    if save.warning:
        print(f"  WARNING: {save.warning}")
    timing = save_timing(save_path, save.blob, recs)
    for rec in sorted(recs.values(), key=state_order):
        print(describe_state(rec, save.tags, filters, timing=timing))


def conflict_report(save_path, filters, groups=None):
    """Print every country holding two or more active laws in one group; return how many do."""
    save = open_save(save_path, filters, groups, laws_only=True)
    active = {cid: recs for cid, recs in save.active_laws.items()
              if not filters.tags or save.tags.get(cid) in filters.tags}
    found = law_conflicts(active, save.groups)
    total = sum(len(recs) for recs in active.values())
    print(f"{save_path}  [{save.date}]  {len(active)} countries with active laws ({total} laws),"
          f" {len(found)} with two or more active in one group")
    if save.law_warning:
        print(f"  WARNING: {save.law_warning}")
    by_group, by_set, by_date = Counter(), Counter(), Counter()
    for cid in sorted(found, key=lambda c: (save.tags.get(c, "~"), c)):
        for group, recs in sorted(found[cid].items()):
            laws = [{**r, "group": group} for r in recs]
            print(f"  {save.tags.get(cid, '(gone)')} id={cid}: {group}: {'; '.join(fmt_law(x) for x in laws)}")
            by_group[group] += 1
            by_set[" + ".join(r["law"] for r in recs)] += 1
            dates = [r["since"] for r in recs if r["since"] is not None]
            by_date[fmt_hours(max(dates)) if dates else "?"] += 1
    if found:
        print("  by group: " + ", ".join(f"{g} {n}" for g, n in by_group.most_common()))
        print("  by law set: " + ", ".join(f"{s} {n}" for s, n in by_set.most_common()))
        print("  by the date the newer law became active: " + ", ".join(f"{d} {n}" for d, n in by_date.most_common(8))
              + (f", ... {len(by_date) - 8} more dates" if len(by_date) > 8 else ""))
    unknown = sorted({r["law"] for recs in active.values() for r in recs if not save.groups.get(r["law"])})
    if unknown:
        print(f"  not checked, no known group ({len(unknown)}): {', '.join(unknown)}")
    return len(found)


def merge_section(loser, survivor_before, survivor_after, tags):
    """What a civil war's survivor did with the loser's variables and modifiers (within the filters)."""
    lv, sb, sa = loser["vars"], survivor_before["vars"], survivor_after["vars"]
    both = [k for k in lv if k in sb and lv[k] != sb[k]]
    inherited = sorted(k for k in lv if k not in sb and k in sa)
    kept = sorted(k for k in both if sa.get(k) == sb[k])
    took = sorted(k for k in both if sa.get(k) == lv[k])
    moved = sorted(k for k in both if sa.get(k) not in (sb[k], lv[k]))
    dropped = sorted(k for k in lv if k not in sa)
    mods = sorted(set(loser["modifiers"]) - set(survivor_before["modifiers"]))
    arrived = [m for m in mods if m in survivor_after["modifiers"]]
    laws = sorted({x["law"] for x in loser["laws"]} - {x["law"] for x in survivor_before["laws"]})
    laws_now = [x for x in laws if x in {y["law"] for y in survivor_after["laws"]}]
    je_lines = []
    for t, loser_mods in sorted(loser["journal_modifiers"].items()):
        if loser_mods:
            kept_mods = set(survivor_after["journal_modifiers"].get(t, [])) & set(loser_mods)
            je_lines.append(f"       {t}: {len(loser_mods)} on the loser, {len(kept_mods)} of them on the survivor now")
    lines = [
        f"   MERGE: loser id {loser['id']} -> survivor id {survivor_after['id']}",
        f"     inherited (the loser's only, now on the survivor): {len(inherited)}",
        f"     both held, differing: survivor kept its own {len(kept)}, took the loser's {len(took)},"
        f" neither (moved since) {len(moved)}",
        f"     the loser's variables not on the survivor: {len(dropped)} {dropped[:10]}",
        f"     the loser's own modifiers: {len(mods)}, also on the survivor now: {len(arrived)} {arrived}",
        f"     the loser's own active laws: {len(laws)}, also active on the survivor now: {len(laws_now)} {laws_now}",
    ]
    if je_lines:
        lines.append("     the loser's journal-entry modifiers (shown entries only):")
        lines += je_lines
    lines += [f"       took the loser's: {k} = {fmt_value(lv[k], tags)}" for k in took]
    return "\n".join(lines)


def civil_war_outcome(ra, rz):
    """(survivor id, loser id) when a tag had two objects before and the war between them has ended.

    Ended means one of the two now holds the tag (FLAG_TAG_HOLDER) and the other
    is gone or has lost every flag — its dead record lingers for a couple of
    weeks. Covers either side winning.
    """
    if len(ra) != 2 or any(r["flags"] is None for r in (*ra.values(), *rz.values())):
        return None
    for survivor in ra:
        loser = next(cid for cid in ra if cid != survivor)
        holds = survivor in rz and FLAG_TAG_HOLDER in rz[survivor]["flags"]
        dead = loser not in rz or not rz[loser]["flags"]
        if holds and dead:
            return survivor, loser
    return None


def script_changes(p, q, tags_p, tags_q, filters=None):
    """What changed between two records of one country or state: variables, variable lists, modifiers.

    With filters, only the parts they print are compared (the state diff); the
    country diff passes none and compares every part, as it always has.
    """
    ch = []
    if filters is None or filters.shows("vars"):
        ch += variable_changes(p, q, tags_p, tags_q)
    if filters is None or filters.shows("modifiers"):
        ch += [f"+modifier {m}" for m in q["modifiers"] if m not in p["modifiers"]]
        ch += [f"-modifier {m}" for m in p["modifiers"] if m not in q["modifiers"]]
    return ch


def variable_changes(p, q, tags_p, tags_q):
    ch = [
        f"{k}: {fmt_value(p['vars'].get(k, '-'), tags_p)} -> {fmt_value(q['vars'].get(k, '-'), tags_q)}"
        for k in sorted(set(p["vars"]) | set(q["vars"]))
        if p["vars"].get(k) != q["vars"].get(k)
    ]
    ch += [
        f"list {k}: {' '.join(p['lists'].get(k, ['-']))} -> {' '.join(q['lists'].get(k, ['-']))}"
        for k in sorted(set(p["lists"]) | set(q["lists"]))
        if p["lists"].get(k) != q["lists"].get(k)
    ]
    return ch


def diff_states(before, after, filters):
    """Per state id: gone, new, or what changed on it (its owner, variables, variable lists, modifiers)."""
    a, z = StateSave(before, filters), StateSave(after, filters)
    # A state is in if it matches in either save; then it is compared in both.
    wanted = set(a.select()) | set(z.select())
    print(f"BEFORE {before}  [{save_date(before, a.blob)}]\nAFTER  {after}  [{save_date(after, z.blob)}]\n")
    for label, save in (("BEFORE", a), ("AFTER", z)):
        if save.warning:
            print(f"WARNING ({label}): {save.warning}\n")
    recs = {sid: (a.record(sid) if sid in a.extent else None, z.record(sid) if sid in z.extent else None)
            for sid in wanted}
    changed = 0
    for sid, (p, q) in sorted(recs.items(), key=lambda kv: state_order(kv[1][1] or kv[1][0])):
        if q is None:
            print(f"== {state_title(p, a.tags)}\n   gone (no longer in the save)\n")
            changed += 1
            continue
        if p is None:
            print("\n".join([f"== {state_title(q, z.tags)}", "   new:", *script_lines(q, z.tags, filters, "   ")]) + "\n")
            changed += 1
            continue
        ch = []
        if p["owner"] != q["owner"]:
            ch.append(f"owner: {fmt_value(('country', p['owner']), a.tags)} -> {fmt_value(('country', q['owner']), z.tags)}")
        if p["region"] != q["region"]:
            ch.append(f"region: {p['region']} -> {q['region']}")
        ch += script_changes(p, q, a.tags, z.tags, filters)
        if ch:
            changed += 1
            print(f"== {state_title(q, z.tags)}\n" + "\n".join(f"     {c}" for c in ch) + "\n")
    print(f"{len(wanted)} states compared, {changed} changed")


def diff(before, after, filters, groups=None):
    """Per tag: objects gone and new, and what changed on each that survived."""
    a, z = open_save(before, filters, groups), open_save(after, filters, groups)
    if (a.blob is None) != (z.blob is None):
        raise PlainTextSave("one save is plain text and the other binary: only laws are read from the first kind, so "
                            "--diff would show the rest as lost. Print each with --laws instead.")
    # A tag is in if any of its objects matches in either save; then all of its
    # objects are compared, so a civil war's two sides stay together even when
    # only one of them holds what the filters ask for.
    wanted = {r["tag"] for r in a.select().values()} | {r["tag"] for r in z.select().values()}
    print(f"BEFORE {before}  [{a.date}]\nAFTER  {after}  [{z.date}]\n")
    for label, save in (("BEFORE", a), ("AFTER", z)):
        if save.law_warning:
            print(f"WARNING ({label}): {save.law_warning}\n")
    for tag in sorted(wanted):
        ra = {cid: a.record(cid) for cid, t in a.tags.items() if t == tag}
        rz = {cid: z.record(cid) for cid, t in z.tags.items() if t == tag}
        lines = []
        for cid in sorted(set(ra) - set(rz)):
            lines.append(f"   gone: id {cid} (no longer in the save)")
        for cid in sorted(set(rz) - set(ra)):
            lines.append("   new:\n" + describe(rz[cid], z.tags, filters, "     "))
        for cid in sorted(set(ra) & set(rz)):
            p, q = ra[cid], rz[cid]
            ch = script_changes(p, q, a.tags, z.tags)
            p_laws, q_laws = {x["law"]: x for x in p["laws"]}, {x["law"]: x for x in q["laws"]}
            ch += [f"+law {fmt_law(q_laws[k])} [{q_laws[k]['group'] or '?'}]" for k in sorted(set(q_laws) - set(p_laws))]
            ch += [f"-law {k} [{p_laws[k]['group'] or '?'}]" for k in sorted(set(p_laws) - set(q_laws))]
            if p["journal"] != q["journal"]:
                ch.append(f"journal: {fmt_journal(p['journal'])} -> {fmt_journal(q['journal'])}")
            for t in sorted(set(p["journal_modifiers"]) | set(q["journal_modifiers"])):
                before_mods = set(p["journal_modifiers"].get(t, []))
                after_mods = set(q["journal_modifiers"].get(t, []))
                ch += [f"+{t} modifier {m}" for m in sorted(after_mods - before_mods)]
                ch += [f"-{t} modifier {m}" for m in sorted(before_mods - after_mods)]
            if p["flags"] != q["flags"]:
                ch.append(f"flags: {fmt_flags(p['flags'])} -> {fmt_flags(q['flags'])}")
            if ch:
                lines.append(f"   id {cid} changed:\n" + "\n".join(f"     {c}" for c in ch))
        ended = civil_war_outcome(ra, rz)
        if ended:
            survivor, loser = ended
            lines.append(merge_section(ra[loser], ra[survivor], rz[survivor], a.tags))
        if lines:
            print(f"== {tag}: ids {sorted(ra)} -> {sorted(rz)}")
            print("\n".join(lines) + "\n")


# ---------------------------------------------------------------- buildings (#1788)
# BINARY LAYOUT § buildings. The header regex is save_world_report.BUILDING_RE's (that module imports this one).
BUILDING_RE = re.compile(rb"(?:\x0c|\x14)\x00(....)\x01\x00\x03\x00\xf8\x27\x01\x00(?:\x0f|\x17)\x00", re.S)
KEY_BUILDING_TYPE, KEY_LEVELS, KEY_BUILDING_STATE, KEY_PMS, KEY_BUILT = 0x27F8, 0x3A52, 0x01B7, 0x5925, 0x5808
KEY_STAFFING, KEY_EMPLOYEES, KEY_THROUGHPUT, KEY_GOODS_COST, KEY_GOODS_SALES = 0x32ED, 0x5607, 0x2A6F, 0x2D15, 0x5606
KEY_INPUTS, KEY_OUTPUTS, KEY_GOODS, KEY_QUANTITY = 0x2FCE, 0x2FCF, 0x304F, 0x02D2
KEY_MOD_MULT, KEY_MOD_START, KEY_MOD_END = 0x0CF7, 0x0CF8, 0x0CF9
PARSE_ERRORS = (ValueError, StopIteration, struct.error, IndexError)
HOURS_A_WEEK = 24 * 7
NO_STATE = 0xFFFFFFFF   # a building in no state (level 0: 8 of 108 steel mills on the 1948 save)
BUILDING_TRAPS = ("A row's throughput and its modifier's multiplier come from different moments (the last production "
                  "update, the last time script applied the modifier); staffing is over the current job count, so "
                  "2.0 is two employees on one job.")


def top_level_names(text):
    """The top-level entity names of a script file, in file order, an INJECT:/REPLACE: prefix stripped."""
    toks = [t for t in SCRIPT_TOKEN_RE.findall(text) if not t.startswith("#")]
    out, depth = [], 0
    for i, t in enumerate(toks):
        if t == "{":
            if depth == 0 and i >= 2 and toks[i - 1] == "=":
                out.append(DIRECTIVE_RE.sub("", toks[i - 2]))
            depth += 1
        elif t == "}":
            depth = max(depth - 1, 0)
    return out


def goods_order(vanilla_dir=None, snapshot=None, mod_dir=None):
    """The goods in the order the game indexes them, which a building's goods are saved by: the files of vanilla's
    and the mod's common/goods sorted by name (a mod file of the same name replaces vanilla's), each one's goods in
    file order, a good already named keeping its place (an INJECT:). With no install, the vanilla_parsed snapshot's
    goods.json stands in for vanilla's files and comes first. Any argument may be None or missing."""
    vanilla = Path(vanilla_dir) if vanilla_dir else None
    mod = Path(mod_dir) if mod_dir else None
    order, files = [], {}
    if vanilla and vanilla.is_dir():
        files = {p.name: p for p in vanilla.glob("*.txt")}
    elif snapshot and Path(snapshot).is_file():
        order = list(json.loads(Path(snapshot).read_text(encoding="utf-8")))
    if mod and mod.is_dir():
        files.update({p.name: p for p in mod.glob("*.txt")})
    for name in sorted(files):
        for good in top_level_names(files[name].read_text(encoding="utf-8-sig", errors="replace")):
            if good not in order:
                order.append(good)
    return order


@functools.lru_cache(maxsize=1)
def known_goods():
    """goods_order() over this checkout's goods files and the configured game install, if any."""
    vanilla = None
    try:
        sys.path.insert(0, str(REPO))
        from path_constants import base_game_path

        vanilla = Path(base_game_path) / "game" / "common" / "goods"
    except (ImportError, RuntimeError):
        pass
    return goods_order(vanilla, REPO / "vanilla_parsed" / "common" / "goods.json", REPO / "common" / "goods")


def building_type(text):
    """The type names --buildings TYPE stands for: the name itself, and with `building_` before it."""
    return {text, text if text.startswith("building_") else "building_" + text}


def _fx(v):
    return v[1] / FIXED if isinstance(v, tuple) and v[0] == "fx" else None


def _float(text):
    number = _number(text)
    return None if number is None else float(number)


def _count(v):
    return v[1] if isinstance(v, tuple) and v[0] in ("fx", "int") else None


def _int(v):
    return v[1] if isinstance(v, tuple) and v[0] == "int" else None


class BuildingFilters:
    """--buildings: the types, and --owner (tags) and --state (ids or region names) as for --states."""

    def __init__(self, types, owners=(), states=()):
        self.asked = list(types)
        self.types = set().union(*(building_type(t) for t in types)) if types else set()
        self.tags = set(owners)
        states = [str(x) for x in states]
        self.ids = {int(x) for x in states if x.isdigit()}
        self.regions = {region_name(x) for x in states if not x.isdigit()}

    def wants(self, row):
        if self.tags and row["tag"] not in self.tags:
            return False
        if (self.ids or self.regions) and row["state"] not in self.ids and row["region"] not in self.regions:
            return False
        return True


# A building's figures in a plain-text save: the field, then the keys tried for it. The inferred ones have not been seen
# in a text save, so the reader says which it used and, where none is there, which keys it did not know (#3341).
TEXT_BUILDING_KEYS = {"levels": ("levels",), "staffing": ("staffing",), "employees": ("previous_staffing",),
                      "goods_cost": ("goods_cost",), "goods_sales": ("goods_sales",)}
TEXT_BUILDING_INFERRED = {"throughput": ("throughput",),
                          "started": ("construction_date", "creation_date", "built_date", "start_date"),
                          "inputs": ("input_goods", "inputs"), "outputs": ("output_goods", "outputs")}


class BuildingSave:
    """One save's buildings of the asked types (BINARY LAYOUT § buildings). Records of other types are skipped by
    the type string right after their header, unparsed."""

    unread = frozenset()    # fields the reader found no key for (TextBuildingSave)

    def __init__(self, path, filters, goods=None):
        self.path = Path(path)
        self.filters = filters
        self.blob = read_gamestate(path)
        self.hours = save_hours(path, self.blob)
        self.date = save_date(path, self.blob)
        self.tags = {cid: tag for _, cid, tag, _ in country_headers(self.blob)}
        heads, _end, self.warning = state_headers(self.blob)
        self._state_at = {sid: start for start, sid in heads}
        self._states = {}
        self.goods = known_goods() if goods is None else list(goods)
        self.failed = 0
        self._rows = None

    def state(self, sid):
        """(region, owner id) of a state record, (None, None) when there is none."""
        if sid not in self._states:
            region = owner = None
            if sid in self._state_at:
                items = parse_block(self.blob, self._state_at[sid])[0]
                reg, own = get(items, KEY_REGION), get(items, KEY_OWNER)
                region = reg[1] if reg and reg[0] == "str" else None
                owner = own[1] if own and own[0] == "int" else None
            self._states[sid] = (region, owner)
        return self._states[sid]

    def good(self, index):
        return self.goods[index] if isinstance(index, int) and 0 <= index < len(self.goods) else f"good#{index}"

    def goods_of(self, items, key):
        """{good: quantity} of an inputs or outputs block, in saved order; None when the record has none."""
        block = get(items, key)
        listed = get(block, KEY_GOODS) if isinstance(block, list) else None
        if not isinstance(listed, list):
            return None
        out = {}
        for k, entry in listed:
            if k is not None and k[0] == "int" and isinstance(entry, list):
                out[self.good(k[1])] = _fx(get(entry, KEY_QUANTITY))
        return out

    def row(self, bid, items):
        sid = _int(get(items, KEY_BUILDING_STATE))
        sid = None if sid == NO_STATE else sid
        region, owner = self.state(sid)
        built = _int(get(items, KEY_BUILT))
        block = get(items, KEY_MODS)
        modifiers = []
        for _, entry in (get(block, KEY_MODLIST) if isinstance(block, list) else None) or []:
            if not isinstance(entry, list):
                continue
            name, start, end = get(entry, KEY_MODNAME), _int(get(entry, KEY_MOD_START)), _int(get(entry, KEY_MOD_END))
            modifiers.append({"name": name[1] if name and name[0] == "str" else None,
                              "multiplier": _fx(get(entry, KEY_MOD_MULT)),
                              "start": fmt_hours(start) if start is not None else None,
                              "end": fmt_hours(end) if end is not None else None})
        kind = get(items, KEY_BUILDING_TYPE)
        return {
            "id": bid,
            "type": kind[1] if kind and kind[0] == "str" else None,
            "state": sid,
            "region": region,
            "tag": self.tags.get(owner, "gone") if owner is not None else "none",
            "levels": _count(get(items, KEY_LEVELS)),
            "staffing": _fx(get(items, KEY_STAFFING)),
            "employees": _count(get(items, KEY_EMPLOYEES)),
            "throughput": _fx(get(items, KEY_THROUGHPUT)),
            "started": fmt_hours(built) if built is not None else None,
            "age_weeks": round((self.hours - built) / HOURS_A_WEEK, 1)
            if built is not None and self.hours is not None else None,
            "pms": [v[1] for k, v in get(items, KEY_PMS) or [] if k is None and isinstance(v, tuple) and v[0] == "str"],
            "inputs": self.goods_of(items, KEY_INPUTS),
            "outputs": self.goods_of(items, KEY_OUTPUTS),
            "goods_cost": _fx(get(items, KEY_GOODS_COST)),
            "goods_sales": _fx(get(items, KEY_GOODS_SALES)),
            "modifiers": modifiers,
        }

    def rows(self):
        """{id: row} for every building of the asked types, the owner and state filters not applied."""
        if self._rows is None:
            self._rows, blob = {}, self.blob
            for m in BUILDING_RE.finditer(blob):
                at = m.end()
                n = struct.unpack_from("<H", blob, at)[0]
                if blob[at + 2 : at + 2 + n].decode("latin1") not in self.filters.types:
                    continue
                try:
                    items = parse_block(blob, m.start(), fx=True)[0]
                except PARSE_ERRORS:
                    self.failed += 1
                    continue
                if get(items, KEY_PMS) is None:      # not a building: another record naming a building type
                    continue
                bid = struct.unpack("<I", m.group(1))[0]
                self._rows[bid] = self.row(bid, items)
        return self._rows

    def select(self):
        return {bid: row for bid, row in self.rows().items() if self.filters.wants(row)}

    def warnings(self):
        out = [self.warning] if self.warning else []
        if self.failed:
            out.append(f"{self.failed} building records of the type failed to parse")
        return out


def _number(text):
    """A plain-text figure as the binary reader gives it: an int where it is whole, else a float; None for none."""
    try:
        value = float(text)
    except (TypeError, ValueError):
        return None
    return int(value) if value.is_integer() else value


class TextBuildingSave(BuildingSave):
    """BuildingSave's rows from a plain-text save (#3341), read line by line in one pass."""

    def __init__(self, path, filters, goods=None):  # not super's: there is no binary gamestate to decode
        from save_world_report import date_hours  # imports this module

        self._date_hours = date_hours
        self.path, self.filters = Path(path), filters
        self.goods = known_goods() if goods is None else list(goods)
        self.hours, self.date, self.tags, self._states, self._rows = None, "?", {}, {}, {}
        found, keys, self.count = {}, set(), 0
        sections = {b"country_manager", b"states", b"building_manager"}
        pss = _pss()
        with open(path, "rb") as handle:
            for section, rid, fields, blocks in pss.text_records(handle, sections, (), every_block={b"building_manager"}):
                if section == "date":
                    self.date, self.hours = rid, date_hours(rid)
                elif section == "country_manager":
                    tag = fields.get("definition", "").strip('"')
                    if tag:
                        self.tags[rid] = tag
                elif section == "states":
                    self._states[rid] = (fields.get("region", "").strip('"') or None, pss.text_int(fields, "country"))
                elif "production_methods" in blocks:    # as in a binary save, what makes the record a building
                    self.count += 1
                    keys.update(fields, blocks)
                    if fields.get("building", "").strip('"') in filters.types:
                        found[rid] = (fields, blocks)
        known = {**TEXT_BUILDING_KEYS, **TEXT_BUILDING_INFERRED}
        self.key_of = {name: next((k for k in tried if k in keys), None) for name, tried in known.items()}
        self.unread = frozenset(name for name, key in self.key_of.items() if key is None) if self.count else frozenset()
        self.unknown_keys = sorted(keys - {k for tried in known.values() for k in tried}
                                   - {"building", "state", "production_methods", "timed_modifiers"})
        for bid, (fields, blocks) in found.items():
            self._rows[bid] = self.text_row(bid, fields, {k: pss.parse_text(v)[0][1] for k, v in blocks.items()})

    def state(self, sid):
        return self._states.get(sid, (None, None))

    def text_goods(self, block):
        """goods_of's {good: quantity}: the goods are the one block inside an inputs or outputs block."""
        listed = next((v for k, v in block or [] if k is not None and isinstance(v, list)), None)
        if listed is None:
            return None
        child = _pss().text_child
        return {self.good(int(k)) if k.isdigit() else k: _float(child(entry, "value"))
                for k, entry in listed if k is not None and isinstance(entry, list)}

    def text_date(self, text):
        hours = self._date_hours(text.strip('"')) if text else None
        return hours, fmt_hours(hours) if hours is not None else None

    def text_row(self, bid, fields, blocks):
        child = _pss().text_child
        sid = _pss().text_int(fields, "state")
        sid = None if sid in (NO_STATE, -1) else sid
        region, owner = self.state(sid)
        value = {name: fields.get(key) for name, key in self.key_of.items()}
        built, started = self.text_date(value["started"])
        modifiers = [{"name": child(entry, "modifier"), "multiplier": _float(child(entry, "multiplier")),
                      "start": self.text_date(child(entry, "start_date"))[1],
                      "end": self.text_date(child(entry, "end_date"))[1]}
                     for _, entry in child(blocks.get("timed_modifiers"), "modifiers") or [] if isinstance(entry, list)]
        return {
            "id": bid,
            "type": fields["building"].strip('"'),
            "state": sid,
            "region": region,
            "tag": self.tags.get(owner, "gone") if owner is not None else "none",
            "levels": _number(value["levels"]),
            "staffing": _float(value["staffing"]),
            "employees": _number(value["employees"]),
            "throughput": _float(value["throughput"]),
            "started": started,
            "age_weeks": round((self.hours - built) / HOURS_A_WEEK, 1)
            if built is not None and self.hours is not None else None,
            "pms": [v for k, v in blocks["production_methods"] if k is None and isinstance(v, str)],
            "inputs": self.text_goods(blocks.get(self.key_of["inputs"])),
            "outputs": self.text_goods(blocks.get(self.key_of["outputs"])),
            "goods_cost": _float(value["goods_cost"]),
            "goods_sales": _float(value["goods_sales"]),
            "modifiers": modifiers,
        }

    def warnings(self):
        if not self.count:
            return ["no building database (building_manager={ database={ ... } }) in the save; buildings not read"]
        out = [] if self._states else ["no state database (states={ database={ ... } }) in the save; owners not read"]
        inferred = [f"{name} from `{self.key_of[name]}`" for name in TEXT_BUILDING_INFERRED if name not in self.unread]
        if inferred:
            out.append("plain-text keys inferred, not checked against a binary save: " + ", ".join(inferred))
        if self.unread:
            out.append(f"no building of the save holds a known key for {', '.join(sorted(self.unread))}; not read. "
                       f"Keys not known: {', '.join(self.unknown_keys) or 'none'}")
        return out


def open_buildings(path, filters, goods=None):
    return (TextBuildingSave if is_plain_text(path) else BuildingSave)(path, filters, goods)


def building_order(row):
    return row["tag"], row["region"] or "", row["id"]


def _num(x):
    return "-" if x is None else f"{x:.6g}"


def _goods_text(goods):
    return "-" if not goods else ", ".join(f"{good} {_num(q)}" for good, q in goods.items())


def _modifier_text(mod):
    span = f" from {mod['start']}" if mod["start"] else ""
    span += f" to {mod['end']}" if mod["end"] else ""
    mult = f" x{_num(mod['multiplier'])}" if mod["multiplier"] is not None else ""
    return f"{mod['name']}{mult}{span}"


def building_title(row):
    where = "no state" if row["state"] is None else f"{row['region'] or '?'} (state {row['state']})"
    return f"id {row['id']}  {row['tag']}  {where}  {row['type']}"


def building_lines(row, indent="  "):
    age = f" ({_num(row['age_weeks'])} weeks)" if row["age_weeks"] is not None else ""
    lines = [
        f"{indent}{building_title(row)}",
        f"{indent}  level {_num(row['levels'])}  staffing {_num(row['staffing'])}  employees {_num(row['employees'])}"
        f"  throughput {_num(row['throughput'])}  started {row['started'] or '-'}{age}"
        f"  cost {_num(row['goods_cost'])}  sales {_num(row['goods_sales'])}",
        f"{indent}  pms: {', '.join(row['pms']) or '-'}",
        f"{indent}  inputs: {_goods_text(row['inputs'])}   outputs: {_goods_text(row['outputs'])}",
    ]
    if row["modifiers"]:
        lines.append(f"{indent}  modifiers: " + "; ".join(_modifier_text(m) for m in row["modifiers"]))
    return lines


def report_buildings(save_path, filters, as_json=False, goods=None):
    save = open_buildings(save_path, filters, goods)
    rows = sorted(save.select().values(), key=building_order)
    if as_json:
        print(json.dumps({"save": str(save_path), "date": save.date, "hours": save.hours,
                          "types": filters.asked, "warnings": save.warnings(), "traps": BUILDING_TRAPS,
                          "buildings": rows}, indent=1))
        return
    print(f"{save_path}  [{save.date}]  {', '.join(filters.asked)}: "
          f"{len(save.rows())} buildings, {len(rows)} shown")
    for warning in save.warnings():
        print(f"  WARNING: {warning}")
    for row in rows:
        print("\n".join(building_lines(row)))
    if rows:
        print(f"\n  {BUILDING_TRAPS}")


def building_changes(p, q, unread=frozenset()):
    """What changed on one building between two rows, as lines; the fields one of the saves could not give left out."""
    ch = []
    for field in ("type", "tag", "region", "levels", "staffing", "employees", "throughput", "started", "goods_cost",
                  "goods_sales"):
        if field not in unread and p[field] != q[field]:
            ch.append(f"{field}: {_num(p[field]) if not isinstance(p[field], str) else p[field]} -> "
                      f"{_num(q[field]) if not isinstance(q[field], str) else q[field]}")
    ch += [f"+pm {x}" for x in q["pms"] if x not in p["pms"]] + [f"-pm {x}" for x in p["pms"] if x not in q["pms"]]
    for side in ("inputs", "outputs"):
        if side in unread:
            continue
        a, z = p[side] or {}, q[side] or {}
        for good in [*a, *(g for g in z if g not in a)]:
            if good not in z:
                ch.append(f"-{side[:-1]} {good} {_num(a[good])}")
            elif good not in a:
                ch.append(f"+{side[:-1]} {good} {_num(z[good])}")
            elif a[good] != z[good]:
                ch.append(f"{side[:-1]} {good}: {_num(a[good])} -> {_num(z[good])}")
    a = {m["name"]: m for m in p["modifiers"]}
    z = {m["name"]: m for m in q["modifiers"]}
    for name in [*a, *(n for n in z if n not in a)]:
        if name not in z:
            ch.append(f"-modifier {_modifier_text(a[name])}")
        elif name not in a:
            ch.append(f"+modifier {_modifier_text(z[name])}")
        elif a[name] != z[name]:
            ch.append(f"modifier {_modifier_text(a[name])} -> {_modifier_text(z[name])}")
    return ch


def diff_buildings(before, after, filters, goods=None):
    """Per building id: gone, new, or what changed on it; a building is compared if it matches in either save."""
    a, z = open_buildings(before, filters, goods), open_buildings(after, filters, goods)
    wanted = set(a.select()) | set(z.select())
    print(f"BEFORE {before}  [{a.date}]\nAFTER  {after}  [{z.date}]\n")
    for label, save in (("BEFORE", a), ("AFTER", z)):
        for warning in save.warnings():
            print(f"WARNING ({label}): {warning}\n")
    pa, pz = a.rows(), z.rows()
    changed = gone = new = 0
    for bid in sorted(wanted, key=lambda i: building_order(pz.get(i) or pa[i])):
        p, q = pa.get(bid), pz.get(bid)
        if q is None:
            gone += 1
            print(f"== {building_title(p)}\n   gone (no longer in the save)\n")
        elif p is None:
            new += 1
            print("\n".join([f"== {building_title(q)}", "   new:", *building_lines(q, "   ")[1:]]) + "\n")
        else:
            ch = building_changes(p, q, a.unread | z.unread)
            if ch:
                changed += 1
                print(f"== {building_title(q)}\n" + "\n".join(f"     {c}" for c in ch) + "\n")
    print(f"{len(wanted)} buildings compared: {changed} changed, {gone} gone, {new} new")


# ---------------------------------------------------------------- companies and script containers (#2159)
# The decoders are pa_save_scan.py's, which reads both databases for Private Actors' balance table, so the two tools
# read every value alike (its BINARY LAYOUT and TEXT LAYOUT). That module imports this one, so it is imported on use.
WORLD_KINDS = ("companies", "containers")
WORLD_REF_RE = re.compile(r"^(company|country)#(\d+)$")
TABLE_MAX_COLUMNS = 12  # --var naming more variables and lists than this prints a block a record, not a table


def _pss():
    import pa_save_scan

    return pa_save_scan


def fixed_text(x):
    """A script value as text: its five decimals, trailing zeros dropped (12.5, 954885.704, -1, 0)."""
    text = f"{x:.5f}".rstrip("0").rstrip(".")
    return "0" if text in ("", "-0") else text


def owner_text(cid, tags):
    """`country#5(BYZ)`, `country#9(gone)`, or `none`."""
    return "none" if cid is None else fmt_value(("country", cid), tags)


class WorldFilters:
    """--companies and --containers: --owner (a tag, repeatable: a company's owner, a container's parent country),
    --type (a regex over company types), --tag-re (over container tags: any one of a container's tags), --var (over
    variable and list names: it picks what is printed, and a record holding none of them is not shown) and --sort (a
    variable, highest first)."""

    def __init__(self, owners=(), type_re=None, tag_re=None, var=None, sort=None):
        self.tags = set(owners)
        self.type = re.compile(type_re) if type_re else None
        self.tag = re.compile(tag_re) if tag_re else None
        self.var = re.compile(var) if var else None
        self.sort = sort

    def as_dict(self):
        return {"owner": sorted(self.tags), "type": self.type.pattern if self.type else None,
                "tag_re": self.tag.pattern if self.tag else None, "var": self.var.pattern if self.var else None,
                "sort": self.sort}

    def trim(self, rec):
        """A copy of the record holding only the variables and lists --var names."""
        if not self.var:
            return rec
        return {**rec, "vars": {k: v for k, v in rec["vars"].items() if self.var.search(k)},
                "lists": {k: v for k, v in rec["lists"].items() if self.var.search(k)}}

    def wants(self, rec, kind):
        owner = rec["tag"] if kind == "companies" else rec["parent_tag"]
        if self.tags and owner not in self.tags:
            return False
        names, regex = ([rec["type"]], self.type) if kind == "companies" else (rec["tags"], self.tag)
        if regex and not any(name and regex.search(name) for name in names):
            return False
        trimmed = self.trim(rec)
        return not self.var or bool(trimmed["vars"] or trimmed["lists"])


def world_order(kind):
    """Print order: by owner tag (a container's parent country; none last), then type or tags, then id."""
    if kind == "companies":
        return lambda r: (r["tag"], r["type"] or "", r["id"])
    return lambda r: (r["parent_tag"] is None, r["parent_tag"] or "", r["tags"], r["id"])


def sort_value(value):
    """--sort's key: a script value, highest first; anything else, or none, after them."""
    return (0, -value) if isinstance(value, float) else (1, 0)


class ScriptWorld:
    """One save's companies and script containers, with its countries' tags (#2159): a binary .v3, the raw
    `gamestate` out of one, or a plain-text save (debug mode writes these; the harness's games do).

    A binary save's two databases are parsed whole (the 1882 save's 88 companies in 0.3 s, its 5,371 containers in
    1.5 s). A plain-text one is read line by line: a company's variables only for --companies, and a container's only
    where one of its tags matches. Only containers that hold a tag are read; a record's `tags` is every tag it holds
    and `tag` the first (#2395). `count` is how many of each the save holds. `globals` is the global scope's
    variables and lists, read from its own block (#2395); None when the save has none."""

    def __init__(self, path, companies=True, containers=True, tag_re=None, blob=None):
        self.path = path
        self.warnings, self.tags, self.companies, self.containers = [], {}, {}, {}
        self.count = {"companies": 0, "containers": 0}
        self.globals = None
        self.date, self.format = "?", "binary"
        pss = _pss()
        if blob is None:
            with open(path, "rb") as handle:
                head = handle.read(4096)
            if pss.is_text_save(head):
                self.format = "text"
                self._read_text(companies, containers, tag_re)
                self._finish()
                return
            if b"PK\x03\x04" not in head and b"meta_data={" not in head:
                self.format = "gamestate"
                blob = Path(path).read_bytes()
                self.date = pss.blob_date(blob)
            else:
                blob = read_gamestate(path)
                self.date = save_date(path, blob)
        self._read_binary(blob, containers)
        self._finish()

    def _read_binary(self, blob, containers):
        pss = _pss()
        self.tags = {cid: tag for _, cid, tag, _ in country_headers(blob)}
        scope = pss.read_global_scope(blob)
        self.globals = {"vars": scope[0], "lists": scope[1]} if scope else None
        for c in pss.read_companies(blob, self.tags, self.warnings).values():
            self.companies[c["id"]] = {"id": c["id"], "type": c["type"], "owner": c["owner"], "tag": None,
                                       "vars": c["vars"], "lists": c["lists"]}
        if not containers:
            return
        for c in pss.read_containers(blob, self.tags, self.warnings, prefix="").values():
            kind = c["parent_kind"]
            label = pss.REF_KINDS.get(kind, f"0x{kind:04x}") if isinstance(kind, int) else None
            parent = c["parent"] if c["parent"] is not None or label is None else 0  # id 0 is saved with no value
            self.containers[c["id"]] = {"id": c["id"], "tag": c["tag"], "tags": c["tags"], "parent": parent,
                                        "parent_kind": label, "parent_tag": None, "vars": c["vars"],
                                        "lists": c["lists"]}

    def _read_text(self, companies, containers, tag_re):
        pss = _pss()

        def parsed(text, name):
            return pss.text_child(pss.parse_text(text), name) if text else None

        seen, kept = set(), 0
        with open(self.path, "rb") as handle:
            for section, rid, fields, blocks in pss.text_records(handle):
                seen.add(section)
                if section == "date":
                    self.date = rid
                elif section == "variables":
                    vs, ls = pss.read_text_vars(parsed(blocks.get("variables", ""), "variables"))
                    self.globals = {"vars": vs, "lists": ls}
                elif section == "country_manager":
                    tag = fields.get("definition", "").strip('"')
                    if tag:
                        self.tags[rid] = tag
                elif section == "companies":
                    vs, ls = pss.read_text_vars(parsed(blocks.get("variables", ""), "variables")) if companies \
                        else ({}, {})
                    self.companies[rid] = {"id": rid, "type": fields.get("company_type", "").strip('"') or None,
                                           "owner": pss.text_int(fields, "country"), "tag": None, "vars": vs,
                                           "lists": ls}
                elif section == "script_container_manager" and containers:
                    held = pss.text_container_tags(fields)
                    if not held:
                        continue
                    kept += 1
                    if tag_re and not any(tag_re.search(tag) for tag in held):
                        continue
                    parent = parsed(blocks.get("parent", ""), "parent")
                    kind, ident = pss.text_child(parent, "type"), pss.text_child(parent, "identity")
                    vs, ls = pss.read_text_vars(parsed(blocks.get("variables", ""), "variables"))
                    self.containers[rid] = {"id": rid, "tag": held[0], "tags": held,
                                            "parent": int(ident or 0) if parent else None,
                                            "parent_kind": pss.TEXT_KINDS.get(kind, kind) if parent else None,
                                            "parent_tag": None, "vars": vs, "lists": ls}
        self.count["containers"] = kept
        wanted = (("country_manager", "country"), ("companies", "company"))
        wanted += (("script_container_manager", "script-container"),) if containers else ()
        self.warnings += [f"no {what} database in the save; {what} not read" for key, what in wanted if key not in seen]

    def _finish(self):
        self.count["companies"] = len(self.companies)
        if self.format != "text":
            self.count["containers"] = len(self.containers)
        for c in self.companies.values():
            c["tag"] = "none" if c["owner"] is None else self.tags.get(c["owner"], "gone")
        for c in self.containers.values():
            if c["parent_kind"] == "country":
                c["parent_tag"] = self.tags.get(c["parent"], "gone")

    def resolved(self, value):
        """A company reference with the type it resolves to and its owner's tag (`company#44(company_dmc/FRA)`: the
        mod's basic company types recur from country to country), a country's with its tag, `(gone)` where the save
        holds no such record; any other value as it is."""
        m = WORLD_REF_RE.match(value) if isinstance(value, str) else None
        if not m:
            return value
        n = int(m.group(2))
        if m.group(1) == "country":
            return f"{value}({self.tags.get(n, 'gone')})"
        firm = self.companies.get(n)
        return f"{value}({firm['type']}/{firm['tag']})" if firm else f"{value}(gone)"

    def show(self, value):
        """A value as printed: references resolved, a script value with its decimals, a list's items joined."""
        if isinstance(value, list):
            return " ".join(self.show(v) for v in value) or "(empty)"
        return fixed_text(value) if isinstance(value, float) else str(self.resolved(value))

    def json_record(self, rec):
        """A record for --json: a script value a number, a reference resolved as printed, a list a list."""
        out = {k: v for k, v in rec.items() if k not in ("vars", "lists")}
        out["vars"] = {k: self.resolved(v) for k, v in sorted(rec["vars"].items())}
        out["lists"] = {k: [self.resolved(x) for x in v] for k, v in sorted(rec["lists"].items())}
        return out

    def select(self, kind, filters):
        """The records of `kind` the filters show, trimmed to what --var names, in print order (--sort first)."""
        recs = sorted((r for r in getattr(self, kind).values() if filters.wants(r, kind)), key=world_order(kind))
        if filters.sort:
            recs.sort(key=lambda r: sort_value(r["vars"].get(filters.sort)))
        return [filters.trim(r) for r in recs]


def load_world(path, kind, filters):
    return ScriptWorld(path, companies=kind == "companies", containers=kind == "containers", tag_re=filters.tag)


def parent_text(rec, world):
    if rec["parent"] is None:
        return "none"
    if rec["parent_kind"] == "country":
        return owner_text(rec["parent"], world.tags)
    return f"{rec['parent_kind'] or '?'}#{rec['parent']}"


def world_title(rec, world, kind):
    """`company#44 company_dmc, owner country#5(BYZ)` or `container#2 te_pa_ledger, parent country#5(BYZ)`; a
    container's tags all print (`container#7 iw_op iw_op_incite_autonomy, parent country#3(RUS)`)."""
    if kind == "companies":
        return f"company#{rec['id']} {rec['type'] or '(no type)'}, owner {owner_text(rec['owner'], world.tags)}"
    return f"container#{rec['id']} {' '.join(rec['tags']) or '(no tag)'}, parent {parent_text(rec, world)}"


def world_lines(rec, world, kind, indent="  "):
    lines = [f"{indent}{world_title(rec, world, kind)}", f"{indent}  variables ({len(rec['vars'])}):"]
    lines += [f"{indent}    {k} = {world.show(v)}" for k, v in sorted(rec["vars"].items())]
    if rec["lists"]:
        lines.append(f"{indent}  variable lists ({len(rec['lists'])}):")
        lines += [f"{indent}    {k} = {world.show(v)}" for k, v in sorted(rec["lists"].items())]
    return lines


def world_columns(recs):
    """(the variable names, the list names) any of the records holds, each sorted."""
    return sorted({k for r in recs for k in r["vars"]}), sorted({k for r in recs for k in r["lists"]})


def world_table(recs, world, kind):
    """One row a record: owner, type, id (a container: parent, tags, id), then a column a variable and a list (its
    name ending `[]`), `-` where the record holds none."""
    names, lists = world_columns(recs)
    head = ["owner", "type", "id"] if kind == "companies" else ["parent", "tags", "id"]
    rows = []
    for r in recs:
        lead = [r["tag"], r["type"] or "-"] if kind == "companies" else [r["parent_tag"] or parent_text(r, world),
                                                                          " ".join(r["tags"]) or "-"]
        rows.append(lead + [r["id"]] + [world.show(r["vars"][k]) if k in r["vars"] else "-" for k in names]
                    + [world.show(r["lists"][k]) if k in r["lists"] else "-" for k in lists])
    return _pss().table(head + names + [f"{k}[]" for k in lists], rows)


def report_world(save_path, kind, filters, as_json=False):
    world = load_world(save_path, kind, filters)
    recs = world.select(kind, filters)
    names, lists = world_columns(recs)
    if as_json:
        print(json.dumps({"save": str(save_path), "format": world.format, "date": world.date, "kind": kind,
                          "filters": filters.as_dict(), "warnings": world.warnings, "in_save": world.count[kind],
                          "columns": names, "list_columns": lists,
                          kind: [world.json_record(r) for r in recs]}, indent=1))
        return
    print(f"{save_path}  [{world.date}]  {world.count[kind]} {kind}, {len(recs)} shown")
    for warning in world.warnings:
        print(f"  WARNING: {warning}")
    if filters.var and recs and len(names) + len(lists) <= TABLE_MAX_COLUMNS:
        print(world_table(recs, world, kind))
        return
    for rec in recs:
        print("\n".join(world_lines(rec, world, kind)))


def world_changes(p, q, a, z, kind):
    """What changed on one company or container between two saves, as lines."""
    ch = []
    if kind == "companies":
        if p["type"] != q["type"]:
            ch.append(f"type: {p['type']} -> {q['type']}")
        if p["owner"] != q["owner"]:
            ch.append(f"owner: {owner_text(p['owner'], a.tags)} -> {owner_text(q['owner'], z.tags)}")
    else:
        if p["tags"] != q["tags"]:
            ch.append(f"tags: {' '.join(p['tags']) or '-'} -> {' '.join(q['tags']) or '-'}")
        if (p["parent_kind"], p["parent"]) != (q["parent_kind"], q["parent"]):
            ch.append(f"parent: {parent_text(p, a)} -> {parent_text(q, z)}")
    for part, label in (("vars", ""), ("lists", "list ")):
        before, after = p[part], q[part]
        ch += [f"{label}{k}: {a.show(before[k]) if k in before else '-'} -> {z.show(after[k]) if k in after else '-'}"
               for k in sorted(set(before) | set(after)) if before.get(k) != after.get(k)]
    return ch


def diff_world(before, after, kind, filters):
    """Per id: gone, new, or what changed on it; a record is compared if it matches in either save."""
    a, z = load_world(before, kind, filters), load_world(after, kind, filters)
    wanted = {r["id"] for r in a.select(kind, filters)} | {r["id"] for r in z.select(kind, filters)}
    print(f"BEFORE {before}  [{a.date}]\nAFTER  {after}  [{z.date}]\n")
    for label, world in (("BEFORE", a), ("AFTER", z)):
        for warning in world.warnings:
            print(f"WARNING ({label}): {warning}\n")
    ra, rz, order = getattr(a, kind), getattr(z, kind), world_order(kind)
    changed = gone = new = 0
    for rid in sorted(wanted, key=lambda i: order(rz.get(i) or ra[i])):
        p, q = ra.get(rid), rz.get(rid)
        if q is None:
            gone += 1
            print(f"== {world_title(p, a, kind)}\n   gone (no longer in the save)\n")
        elif p is None:
            new += 1
            print("\n".join([f"== {world_title(q, z, kind)}", "   new:",
                             *world_lines(filters.trim(q), z, kind, "   ")[1:]]) + "\n")
        else:
            ch = world_changes(filters.trim(p), filters.trim(q), a, z, kind)
            if ch:
                changed += 1
                print(f"== {world_title(q, z, kind)}\n" + "\n".join(f"     {c}" for c in ch) + "\n")
    print(f"{len(wanted)} {kind} compared: {changed} changed, {gone} gone, {new} new")


# ---------------------------------------------------------------- global variables (#2395)
NO_GLOBALS = "no global variables block in the save; globals not read"


def load_globals(path, var=None):
    """(the save's ScriptWorld, its global scope trimmed to the names `var` matches, how many variables and lists
    the scope holds in all). A save with no global block reads as an empty scope, with a warning."""
    world = ScriptWorld(path, containers=False)
    if world.globals is None:
        world.warnings.append(NO_GLOBALS)
    scope = world.globals or {"vars": {}, "lists": {}}
    shown = {part: {k: v for k, v in sorted(scope[part].items()) if not var or var.search(k)}
             for part in ("vars", "lists")}
    return world, shown, (len(scope["vars"]), len(scope["lists"]))


def report_globals(save_path, var=None, as_json=False):
    world, shown, (n_vars, n_lists) = load_globals(save_path, var)
    if as_json:
        print(json.dumps({"save": str(save_path), "format": world.format, "date": world.date, "kind": "globals",
                          "filters": {"var": var.pattern if var else None}, "warnings": world.warnings,
                          "in_save": {"vars": n_vars, "lists": n_lists},
                          "vars": {k: world.resolved(v) for k, v in shown["vars"].items()},
                          "lists": {k: [world.resolved(x) for x in v] for k, v in shown["lists"].items()}},
                         indent=1))
        return
    print(f"{save_path}  [{world.date}]  {n_vars} global variables and {n_lists} global lists, "
          f"{len(shown['vars'])} and {len(shown['lists'])} shown")
    for warning in world.warnings:
        print(f"  WARNING: {warning}")
    print(f"  variables ({len(shown['vars'])}):")
    for k, v in shown["vars"].items():
        print(f"    {k} = {world.show(v)}")
    if shown["lists"]:
        print(f"  variable lists ({len(shown['lists'])}):")
        for k, v in shown["lists"].items():
            print(f"    {k} = {world.show(v)}")


def diff_globals(before, after, var=None):
    """Each global variable and list that differs between two saves: `name: old -> new`, `-` where a save has none."""
    (a, p, _), (z, q, _) = load_globals(before, var), load_globals(after, var)
    print(f"BEFORE {before}  [{a.date}]\nAFTER  {after}  [{z.date}]\n")
    for label, world in (("BEFORE", a), ("AFTER", z)):
        for warning in world.warnings:
            print(f"WARNING ({label}): {warning}\n")
    compared = changed = 0
    for part, label in (("vars", ""), ("lists", "list ")):
        old, new = p[part], q[part]
        for k in sorted(set(old) | set(new)):
            compared += 1
            # Compared as printed, so a reference whose record changed its type or owner shows too.
            was, now = (a.show(old[k]) if k in old else "-"), (z.show(new[k]) if k in new else "-")
            if was != now:
                changed += 1
                print(f"  {label}{k}: {was} -> {now}")
    print(f"{compared} globals compared: {changed} changed")


def expand_lines(rec, world, indent="  "):
    """--expand: each script container a country's shown variables and list items name (a list's in saved order,
    counted from 0), with its tag, parent, variables and lists."""
    refs = [(k, v) for k, v in sorted(rec["vars"].items()) if isinstance(v, str) and v.startswith("container#")]
    refs += [(f"{k}[{i}]", item) for k, items in sorted(rec["lists"].items()) for i, item in enumerate(items)
             if item.startswith("container#")]
    if not refs:
        return [f"{indent}  containers named above: none"]
    lines = [f"{indent}  containers named above ({len(refs)}):"]
    for where, ref in refs:
        found = world.containers.get(int(ref.split("#", 1)[1])) if ref.split("#", 1)[1].isdigit() else None
        if found is None:
            lines.append(f"{indent}    {where} = {ref} (gone)")
            continue
        lines.append(f"{indent}    {where} = {world_title(found, world, 'containers')}")
        lines += [f"{indent}      {k} = {world.show(v)}" for k, v in sorted(found["vars"].items())]
        lines += [f"{indent}      list {k} = {world.show(v)}" for k, v in sorted(found["lists"].items())]
    return lines


def main(argv):
    import argparse

    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("saves", nargs="*", type=Path)
    parser.add_argument("--diff", action="store_true", help="compare two saves: before after")
    parser.add_argument("--tag", action="append", default=[], help="country tag (repeatable)")
    parser.add_argument("--var", help="regex over variable names")
    parser.add_argument("--modifier", help="regex over modifier names")
    parser.add_argument("--je", help="journal-entry type")
    parser.add_argument("--laws", action="store_true", help="print every active law")
    parser.add_argument("--law", help="regex over active law names and their law group names")
    parser.add_argument("--law-conflicts", action="store_true",
                        help="list countries with two or more active laws in one group (--tag narrows it)")
    parser.add_argument("--states", action="store_true", help="read states instead of countries")
    parser.add_argument("--owner", action="append", default=[],
                        help="with --states, --buildings or --companies: owner tag; with --containers: the parent "
                             "country's (repeatable)")
    parser.add_argument("--state", action="append", default=[],
                        help="with --states or --buildings: a state id or region name, STATE_ optional (repeatable)")
    parser.add_argument("--buildings", action="append", default=[], metavar="TYPE",
                        help="read the buildings of this type instead (building_ optional, repeatable; #1788), with "
                             "--owner, --state, --json and --diff; plain-text saves too. Two traps: " + BUILDING_TRAPS.replace("%", "%%"))
    parser.add_argument("--companies", action="store_true",
                        help="read the companies instead (#2159): type, owner, variables and lists, with --owner, "
                             "--type, --var, --sort, --json and --diff; plain-text saves too")
    parser.add_argument("--containers", action="store_true",
                        help="read the script containers instead (#2159): tag, parent, variables and lists, with "
                             "--owner (the parent country), --tag-re, --var, --sort, --json and --diff; plain-text "
                             "saves too")
    parser.add_argument("--type", metavar="RE", help="with --companies, --movements or --institutions: regex over "
                                                     "their types")
    parser.add_argument("--tag-re", metavar="RE", help="with --containers: regex over container tags; a container "
                                                       "is shown when any of its tags matches")
    parser.add_argument("--globals", action="store_true",
                        help="read the global variables and global variable lists instead (#2395), with --var, "
                             "--json and --diff; plain-text saves too")
    parser.add_argument("--movements", action="store_true",
                        help="read the political movements instead (#1825): activism, backers, status, with --owner, "
                             "--type, --json and --diff; plain-text saves too")
    parser.add_argument("--journal", metavar="RE",
                        help="read the journal entries of the types this regex matches instead (#1825), one that belongs "
                             "to no country among them: status, bars, variables and endings, with --owner, --var, "
                             "--json and --diff; plain-text saves too")
    parser.add_argument("--institutions", action="store_true",
                        help="read each country's institutions and their levels instead (#1825), with --owner, --type, "
                             "--json and --diff; plain-text saves too")
    parser.add_argument("--sort", metavar="VAR", help="with --companies or --containers: rows by this variable, "
                                                      "highest first")
    parser.add_argument("--expand", action="store_true",
                        help="with countries: print each script container a shown variable or list item names")
    parser.add_argument("--json", action="store_true",
                        help="with --buildings, --companies, --containers, --globals, --movements, --journal or "
                             "--institutions: the rows as JSON")
    args = parser.parse_args(argv)
    try:
        return run_args(args, parser)
    except PlainTextSave as exc:  # a debug-mode save: say what it is, not a traceback
        print(f"{exc}\n--buildings, --companies, --containers, --globals, --movements, --journal and --institutions read "
              "plain-text saves, and so do --laws, --law and --law-conflicts.")
        return 1


def run_args(args, parser):
    if args.movements or args.journal is not None or args.institutions:
        return run_politics(args, parser)
    if args.globals:
        return run_globals(args, parser)
    if args.companies or args.containers:
        return run_world(args, parser)
    if args.type or args.tag_re or args.sort:
        parser.error("--type goes with --companies, --movements or --institutions, --tag-re with --containers, --sort with either")
    if args.expand and (args.buildings or args.states or args.owner or args.state or args.law_conflicts or args.diff):
        parser.error("--expand goes with countries (--tag, --var), not with --states, --buildings, --law-conflicts "
                     "or --diff")
    if args.buildings:
        return run_buildings(args, parser)
    if args.json:
        parser.error("--json goes with --buildings, --companies, --containers, --globals, --movements, --journal or "
                     "--institutions")
    if args.states or args.owner or args.state:
        return run_states(args, parser)
    filters = Filters(args.tag, args.var, args.modifier, args.je, args.laws, args.law)
    if args.law_conflicts and (args.diff or args.var or args.modifier or args.je or args.laws or args.law):
        parser.error("--law-conflicts takes only --tag")
    if args.diff:
        if len(args.saves) != 2:
            parser.error("--diff takes exactly two saves: before after")
        diff(*args.saves, filters)
        return 0
    saves = args.saves or find_saves()[:1]
    if not saves:
        print("no save found")
        return 1
    if args.law_conflicts:
        return 1 if sum(conflict_report(save, filters) for save in saves) else 0
    for save in saves:
        report(save, filters, expand=args.expand)
    return 0


def run_politics(args, parser):
    """--movements, --journal or --institutions (#1825): save_politics_probe.py."""
    import save_politics_probe as politics

    kinds = [k for k, on in (("movements", args.movements), ("journal", args.journal is not None),
                             ("institutions", args.institutions)) if on]
    if len(kinds) > 1:
        parser.error("--movements, --journal and --institutions are read one at a time")
    kind = kinds[0]
    if (args.tag or args.modifier or args.je or args.laws or args.law or args.law_conflicts or args.states or args.state
            or args.buildings or args.companies or args.containers or args.globals or args.tag_re or args.sort
            or args.expand or (args.type if kind == "journal" else args.var)):
        parser.error(f"--{kind} takes --owner, {'--var' if kind == 'journal' else '--type'}, --json and --diff")
    filters = politics.PoliticsFilters(args.owner, args.journal if kind == "journal" else args.type, args.var)
    if args.diff:
        if len(args.saves) != 2:
            parser.error("--diff takes exactly two saves: before after")
        if args.json:
            parser.error("--diff prints its changes as text; write each save's --json to compare tables")
        politics.diff(*args.saves, kind, filters)
        return 0
    saves = args.saves or find_saves()[:1]
    if not saves:
        print("no save found")
        return 1
    for save in saves:
        politics.report(save, kind, filters, args.json)
    return 0


def run_globals(args, parser):
    """--globals (#2395)."""
    if (args.tag or args.modifier or args.je or args.laws or args.law or args.law_conflicts or args.states
            or args.owner or args.state or args.buildings or args.companies or args.containers or args.type
            or args.tag_re or args.sort or args.expand):
        parser.error("--globals takes --var, --json and --diff")
    var = re.compile(args.var) if args.var else None
    if args.diff:
        if len(args.saves) != 2:
            parser.error("--diff takes exactly two saves: before after")
        if args.json:
            parser.error("--diff prints its changes as text; write each save's --json to compare tables")
        diff_globals(*args.saves, var)
        return 0
    saves = args.saves or find_saves()[:1]
    if not saves:
        print("no save found")
        return 1
    for save in saves:
        report_globals(save, var, args.json)
    return 0


def run_world(args, parser):
    """--companies or --containers (#2159)."""
    if args.companies and args.containers:
        parser.error("--companies and --containers are read one at a time")
    kind = "companies" if args.companies else "containers"
    own = "--type" if args.companies else "--tag-re"
    if (args.tag or args.modifier or args.je or args.laws or args.law or args.law_conflicts or args.states
            or args.state or args.buildings or args.expand or (args.tag_re if args.companies else args.type)):
        parser.error(f"--{kind} takes --owner, {own}, --var, --sort, --json and --diff")
    filters = WorldFilters(args.owner, args.type, args.tag_re, args.var, args.sort)
    if args.diff:
        if len(args.saves) != 2:
            parser.error("--diff takes exactly two saves: before after")
        if args.json or args.sort:
            parser.error("--diff prints its changes by id as text; write each save's --json to compare tables")
        diff_world(*args.saves, kind, filters)
        return 0
    saves = args.saves or find_saves()[:1]
    if not saves:
        print("no save found")
        return 1
    for save in saves:
        report_world(save, kind, filters, args.json)
    return 0


def run_states(args, parser):
    if args.tag or args.je or args.laws or args.law or args.law_conflicts:
        parser.error("--states takes --owner, --state, --var, --modifier and --diff")
    filters = StateFilters(args.owner, args.state, args.var, args.modifier)
    if args.diff:
        if len(args.saves) != 2:
            parser.error("--diff takes exactly two saves: before after")
        diff_states(*args.saves, filters)
        return 0
    saves = args.saves or find_saves()[:1]
    if not saves:
        print("no save found")
        return 1
    for save in saves:
        report_states(save, filters)
    return 0


def run_buildings(args, parser):
    if args.tag or args.var or args.modifier or args.je or args.laws or args.law or args.law_conflicts or args.states:
        parser.error("--buildings takes --owner, --state, --json and --diff")
    filters = BuildingFilters(args.buildings, args.owner, args.state)
    if args.diff:
        if len(args.saves) != 2:
            parser.error("--diff takes exactly two saves: before after")
        if args.json:
            parser.error("--diff prints its changes as text; write each save's --json to compare tables")
        diff_buildings(*args.saves, filters)
        return 0
    saves = args.saves or find_saves()[:1]
    if not saves:
        print("no save found")
        return 1
    for save in saves:
        report_buildings(save, filters, args.json)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
