#!/usr/bin/env python3
"""Private Actors balance readings from Victoria 3 saves, one column a save (#2159).

    python3 scripts/analysis/pa_save_scan.py <save.v3> [<save.v3> ...] [--tag TAG] [--csv OUT] [--json OUT]
    python3 scripts/analysis/pa_save_scan.py first=pa_extract.json run1=<autosave.v3> --tag BYZ
    python3 scripts/analysis/pa_save_scan.py <save.v3> --movements [--movements-csv OUT] [--tag TAG]
    python3 scripts/analysis/pa_save_scan.py <save.v3> --tag BYZ --power

Each input is a binary `.v3` save, a plain-text one (debug mode writes these), the raw `gamestate` out of a
binary one (as `unzip` leaves it), or an extract this tool wrote with --json. `LABEL=PATH` names its column; the default is the file's stem. The table holds the readings of
the second pass's balance test (docs/superpowers/specs/2026-11-28-private-actors-second-pass-design.md § 9: firms
seeking Dominance, goals held by at least 5% of firms, firms with a cartel, presses at 100, Boldness at 100,
Standing at exactly 50, petitions for protection), then § 2's (each holding's holders and how many at 100, charters,
secret holdings, sector share, concessions and their Trouble, the ledger's patronage lines) and the second pass's
own figures (Market Power and its parts, with the raw trade advantage and world share behind two of them on a save
that holds them, ceilings, unpaid and over-ceiling holdings, the headquarters, Funds and the year's income, points
bought). The save's date and the global te_pa_world_factor (the world's wealth against 1836,
which scales the price of strength) head the table. Quartile rows read min / q1 / median / q3 / max over the firms that hold the figure.

--tag TAG adds, under the table, that country's firms, a row each, for every input. --power (P1 of the 2026-12-03
play-test notes) adds under each a second table of its firms' Market Power: owned, in-market (issue #2289), held and
market levels, how many types the market held and how many were shared, the import share, Hold, Reach's three parts
with their raw readings, Reach and Power, the cartel's strength over its ceiling, and each of the eight goals'
pressure x weight = score. --csv OUT writes every firm of
every input, a row each: the input's label, company id, owner tag, company type, then every te_pa_ variable any of
them holds (a reference as kind#id, unset empty). --json OUT writes the one input's extract (its companies, the
script containers whose tag starts te_pa_, and the countries and states that hold a te_pa_ variable), which a later
run takes in place of the save; the 2026-11-28 balance read's pa_extract.json has the same shape.

--movements (the actor chassis S4, 2026-12-01) adds a second table: the movement actors (political movements that
hold a record, te_pa_init), by type, their Funds, dues, currencies, support, condition and posture, and the country
mirrors of records whose movement is gone (te_pa_mam_month_<type> with no movement actor of that type in the country)
and how long they have waited, then a line for each country holding two or more movements of one type (the actor
chassis S4's review: the mirror is keyed by type, so such a type must never be hosted), the types the host can hold
(the checkout's te_pa_gen_ma_listed_<type>; expect none) apart from the keyed and excluded ones (a culture or a
religion picked for each movement, or a cultural or religious type); --json writes the same as the extract's
movement_types_held_twice; and the organizations (A1a): how many, by stage, their militancy and those in an
uprising. With --tag, that country's movement actors a row each, with an organization's stage and militancy. --movements-csv OUT writes
every movement actor of every input, a row each (the input's label, movement id, owner tag, movement type, then every
te_pa_ variable any of them holds). An extract written before 2026-12-01 holds no movements and reads none.

Two limits. The ledger keeps a country's last 20 lines, so "petitions for protection" counts the ones still in a
ledger plus those under way, a floor on how many were made; the AI's roll out before most saves are taken (#2741), so
the rows after it count the firms an answer marked (te_pa_pr_again, set by each of the three answers and kept until
the firm's concession is gone) and the protection pledges running (te_pa_gp_until), and say whether any of the four
counts is above 0. And the names of goods (the --tag table's output good)
come from this checkout's generated tables (te_pa_gen_custom_loc.txt), numbered by the generator: a firm assessed
under another generator version (its te_pa_g_ver against this checkout's te_pa_gen_version) makes the tool print a
warning, since its numbers may name other goods. Company types are saved by name, so they are always right.

A binary gamestate is read whole and its company and script-container databases are parsed whole; countries and
states are parsed only where their bytes hold "te_pa_". A plain-text save is read line by line, never whole (205 MB
for a 46-year game, about 20 s): only each record's variables block and its depth-3 fields are kept, and a variables
block is parsed only where it holds "te_pa_" (a container: where its tag starts te_pa_).

BINARY LAYOUT (on top of save_country_probe.py's, whose decoder this uses; read on the 1.15.2 save of the owner's
1882 game, 2026-11-28, issue #2159):

  companies  0x5c81 = { 0x05ab = { u32:<id> = { 0x2840 = u32:<owner country id>  0x5c80 = "<company type>"
                                                0x0555 = { <variables and lists, laid out as a country's> } ... } } }
             Ids count from 0 (the save held 88, every one with a record). A record id bound to a bare token
             in place of a block, as a free slot is in the law database, is skipped. The record's other keys are
             not read (0x27f8, 0x3a54, 0x3771, 0x6087, 0x609f and more); six large blocks among them, 0x6097,
             0x6098, 0x6099, 0x609a, 0x609c and 0x609d, are about 39 KB of a 50 KB record.
  containers 0x6553 = { 0x05ab = { u32:<id> = { 0x0555 = { <variables and lists> }
                                                0x0087 = { 0x00e1 = <kind>  0x00db = <parent id> }
                                                0x01cf = { "<tag>" ["<tag>" ...] } ... } } }
             A container holds every tag script gave it, in the order given: a covert operation's is tagged
             iw_op and iw_op_<type> (#2395). A record's `tags` is all of them and its `tag` the first.
             The parent of every Private Actors container is a country (kind 0x333c: 1,177 ledger lines, 176
             Abroad rows, 88 roster rows and 82 Politics rows). 0x0555 comes first, the shape
             check_save_history_order.py finds a history container by.
  variables  as save_country_probe.py's, with two reference kinds more: 0x5c7b a company (checked by round trip on
             88 companies: each firm's te_pa_row names a container whose te_pa_r_firm names the firm back) and
             0x3341 an interest group (read from the script, which stores one in te_pa_bet_ig; no record was
             looked up). A reference to id 0 is saved with no value, as a script value of 0 is: read as kind#0.
             Script values keep their five decimals (save_country_probe.py rounds to three).
  movements  0x555f = { 0x05ab = { u32:<id> = { 0x2840 = u32:<owner country id>
                                                0x00db = { 0x00e1 = "<movement type>" } 0x0555 = { <variables> } ... } } }
             Read on a 1.15.3 autosave of 2026-12-01 (the actor chassis S4): the record's identity block holds its
             type as a reference's does (0x00db, 0x00e1); characters (0x06e3), pops (0x3160), ideology (0x2a0e) and
             the rest are not read. Not read either, found for #2302 (2026-12-02, 1.15.3): vanilla's suppression and
             promotion is 0x4efe = <token>, the text save's managed_status=suppressed|promoted, absent when neither;
             token 20221 is read as suppressed and 12220 as promoted, inferred from the types holding each (anarchist,
             fascist and anti-communist movements nearly all hold 20221, religious majorities only 12220).
  globals    the gamestate's first 0x0555 block, at depth 0 in its head after the counters (2.5 KB in, on the 1882
             save: 607 globals, the same first names in the same order as the plain-text save's top-level
             variables). Looked for in the first 64 KB only, and read only when the braces counted from the start
             put it at depth 0, so a gamestate with none reads none rather than a company's.

TEXT LAYOUT (a 1.15.2 debug-mode save of an AI game, 1836 to 1882, 2026-11-29). Braces are counted per line outside
quotes; a line may open with the braces that close the entry before it (`} {`). Top-level sections sit at depth 0:

  variables={ data={ { flag=<name> tick=0 data={ type=value identity=<value x 1e5> } } { ... } } list={ ... } }
  companies={ database={ <id>={ country=<owner id> company_type=<type> variables={ data={ ... } list={ { name="<list>"
      item={ type=company identity=44 } duration={ 1 0=0 } } } } ... } } }
  political_movement_manager={ database={ <id>={ ... country=<owner id> identity={ type=<movement type> } ...
      variables={ ... } } } }   (read on the 1900 fixture of 2026-12-01, the actor chassis S4)
  script_container_manager={ database={ <id>={ variables={ ... } parent={ type=ctry identity=<id> }
      tags={ "<tag>" ["<tag>" ...] } } } }
  country_manager={ database={ <id>={ definition="<TAG>" ... variables={ ... } } } }
  states={ database={ <id>={ country=<owner id> ... variables={ ... } region="<STATE_X>" ... } } }
  laws={ database={ <n>={ law=<type> country=<id> [active=yes] ... } } }   (read only when asked for: save_country_probe)

A record opens at depth 2 (`<id>={`, the engine writing it at column 0) and its own keys sit at depth 3. A zero is
saved with no `identity`, and a negative value as its 64-bit two's complement (2^64 - 50000 is -0.5). Reference
types are saved by name: ctry (country), com (a character), ig (an interest group), state, company, container;
read as the binary reader labels them. `type=flag flag="x"` is flag:x, `type=boolean` with no identity is no. The
date is the top-level `date=`.
"""

import argparse
import collections
import csv
import json
import re
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from check_save_history_order import PlainTextSave, read_gamestate  # noqa: E402
from save_country_probe import (  # noqa: E402
    DATE_KEY, FIXED, KEY_DATA, KEY_DATABASE, KEY_KIND, KEY_LIST, KEY_LIST_ITEM, KEY_LIST_NAME, KEY_NAME, KEY_OWNER,
    KEY_REGION, KEY_VAL, KEY_VARS, KIND_BOOL, KIND_COUNTRY, KIND_FLAG, KIND_VALUE, LIST_KINDS, country_headers,
    fmt_hours, get, parse_block, save_date, state_headers, tokens,
)

REPO = HERE.parents[1]
GEN_CUSTOM_LOC = REPO / "common" / "customizable_localization" / "te_pa_gen_custom_loc.txt"
GEN_VALUES = REPO / "common" / "script_values" / "te_pa_gen_values.txt"
CORE_VALUES = REPO / "common" / "script_values" / "te_pa_core_values.txt"
GEN_TRIGGERS = REPO / "common" / "scripted_triggers" / "te_pa_gen_triggers.txt"
# The trade advantage part's ends when the checkout's values cannot be read (te_pa_reach_adv_lo, _hi: the coordinator's
# provisional scale of 2026-11-29, which the raw reading's spread below is for sizing).
ADV_ENDS_DEFAULT = (-0.10, 0.30)

KEY_COMPANY_DB, KEY_COMPANY_TYPE = 0x5C81, 0x5C80
KEY_CONTAINER_DB, KEY_CONTAINER_TAG, KEY_PARENT = 0x6553, 0x01CF, 0x0087
KEY_MOVEMENT_DB = 0x555F  # political_movement_manager; a record's type sits in its identity block (KEY_VAL, KEY_KIND)
KIND_COMPANY, KIND_INTEREST_GROUP = 0x5C7B, 0x3341
REF_KINDS = {**LIST_KINDS, KIND_COMPANY: "company", KIND_INTEREST_GROUP: "interest_group"}


def db_header(key):
    """The bytes `<key> = { 0x05ab = {` that open a database."""
    return struct.pack("<H", key) + b"\x01\x00\x03\x00" + struct.pack("<H", KEY_DATABASE) + b"\x01\x00\x03\x00"


COMPANY_DB_HDR, CONTAINER_DB_HDR = db_header(KEY_COMPANY_DB), db_header(KEY_CONTAINER_DB)
MOVEMENT_DB_HDR = db_header(KEY_MOVEMENT_DB)

GOALS = {0: "none", 1: "Cheaper Inputs", 2: "A Protected Market", 3: "Security Abroad", 4: "A Friendly Law",
         5: "Dominance", 6: "Labor Peace", 7: "A Technical Lead", 8: "Survival"}
HOLDINGS = (("cartel", "Cartel"), ("reg", "Captured regulator"), ("press", "Press"), ("found", "Foundation"),
            ("town", "Company town"), ("lab", "Laboratory"))
POWER_PARTS = ("hold", "reach", "reach_tariff", "reach_world", "reach_adv")
WORLD_FACTOR = "te_pa_world_factor"
LEDGER_TAG = "te_pa_ledger"
VERB_PETITION, KIND_PROTECTION, VERB_CAMPAIGN, VERB_PATRONAGE = 30, 5, 43, 44
AT_100 = 99.95  # a strength at 100, its fixed point allowing


# ---------------------------------------------------------------- decoding
def read_vars(items):
    """{name: value} for a record's variables: a script value as a float, a reference as "kind#id" (kinds in
    REF_KINDS, others as their token), "flag:x", "yes"/"no" for a bool, "flag" for an entry with no data."""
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
        if not isinstance(wrap, list):
            out[name[1]] = "flag"
            continue
        kind, val, flag = get(wrap, KEY_KIND), get(wrap, KEY_VAL), get(wrap, KIND_FLAG)
        token = kind[1] if kind and kind[0] == "tok" else None
        number = val[1] if val and not isinstance(val, list) and val[0] == "int" else None
        if token == KIND_VALUE:
            out[name[1]] = round(number / FIXED, 5) if number is not None else 0.0
        elif token == KIND_FLAG:
            out[name[1]] = f"flag:{flag[1]}" if flag and flag[0] == "str" else "flag:?"
        elif token == KIND_BOOL:
            out[name[1]] = "yes" if number else "no"
        else:
            label = REF_KINDS.get(token, f"0x{token:04x}" if token is not None else "?")
            out[name[1]] = f"{label}#{number if number is not None else 0}"
    return out


def read_lists(items):
    """{name: ["company#34", "state#5", ...]} for a record's variable lists, in saved order: save_country_probe.py's
    read_lists with the reference kinds of REF_KINDS (a firm's te_pa_cn_rival_firms holds companies)."""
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
            label = REF_KINDS.get(kind[1], f"0x{kind[1]:04x}") if kind and kind[0] == "tok" else "?"
            found.append(f"{label}#{val[1] if val and not isinstance(val, list) else 0}")
        out[name[1]] = found
    return out


def database_records(blob, header, what, warnings, fx=False):
    """[(id, items)] for each block record of the database `header` opens; a warning when it is missing or twice. fx:
    a fixed-point figure (0x0167) as ("fx", its i64), as parse_block has it."""
    at = blob.find(header)
    if at == -1:
        warnings.append(f"no {what} database in the gamestate; {what} not read")
        return []
    if blob.find(header, at + 1) != -1:
        warnings.append(f"two {what} databases in the gamestate; the first is read")
    items, _ = parse_block(blob, at, fx)
    return [(k[1], v) for k, v in get(items, KEY_DATABASE) or [] if isinstance(v, list) and k and k[0] == "int"]


def read_companies(blob, tags, warnings):
    """{str(id): record} for every company: its type, owner (id and tag), variables and variable lists."""
    out = {}
    for cid, items in database_records(blob, COMPANY_DB_HDR, "company", warnings):
        ctype, owner = get(items, KEY_COMPANY_TYPE), get(items, KEY_OWNER)
        oid = owner[1] if owner and owner[0] == "int" else None
        out[str(cid)] = {"id": cid, "type": ctype[1] if ctype and ctype[0] == "str" else None, "owner": oid,
                         "tag": tags.get(oid), "vars": read_vars(items), "lists": read_lists(items)}
    return out


def container_tags(items):
    """A container record's tags, in saved order: `0x01cf = { "iw_op" "iw_op_incite_autonomy" }` is both (#2395)."""
    block = get(items, KEY_CONTAINER_TAG)
    return [v[1] for k, v in block if k is None and not isinstance(v, list) and v[0] == "str"] \
        if isinstance(block, list) else []


def text_container_tags(fields):
    """The same from a plain-text record's `tags={ "a" "b" }` line."""
    return re.findall(r'"([^"]*)"', fields.get("tags", ""))


def read_containers(blob, tags, warnings, prefix="te_pa_"):
    """{str(id): record} for every script container with a tag that starts with `prefix`, with its parent. `tags`
    is every tag it holds and `tag` the first of them."""
    out = {}
    for kid, items in database_records(blob, CONTAINER_DB_HDR, "script-container", warnings):
        held = container_tags(items)
        if not any(t.startswith(prefix) for t in held):
            continue
        parent = get(items, KEY_PARENT)
        pid = get(parent, KEY_VAL) if isinstance(parent, list) else None
        pkind = get(parent, KEY_KIND) if isinstance(parent, list) else None
        pid = pid[1] if pid and not isinstance(pid, list) else None
        out[str(kid)] = {"id": kid, "tag": held[0], "tags": held, "parent": pid,
                         "parent_kind": pkind[1] if pkind else None,
                         "parent_tag": tags.get(pid), "vars": read_vars(items), "lists": read_lists(items)}
    return out


def read_movements(blob, tags, warnings, prefix="te_pa_"):
    """{str(id): record} for every political movement: its type, owner (id and tag) and its `prefix` variables."""
    out = {}
    for mid, items in database_records(blob, MOVEMENT_DB_HDR, "political-movement", warnings):
        owner, ident = get(items, KEY_OWNER), get(items, KEY_VAL)
        mtype = get(ident, KEY_KIND) if isinstance(ident, list) else None
        oid = owner[1] if owner and owner[0] == "int" else None
        out[str(mid)] = {"id": mid, "type": mtype[1] if mtype and mtype[0] == "str" else None, "owner": oid,
                         "tag": tags.get(oid),
                         "vars": {k: v for k, v in read_vars(items).items() if k.startswith(prefix)}}
    return out


def read_countries(blob, heads, prefix="te_pa_"):
    """{tag: record} for every country block holding a `prefix` variable or list (a second block of a tag is
    keyed TAG#<id>)."""
    out = {}
    needle = prefix.encode()
    for pos, (start, cid, tag, flags) in enumerate(heads):
        nxt = heads[pos + 1][0] if pos + 1 < len(heads) else len(blob)
        if needle not in blob[start:nxt]:
            continue
        items, _ = parse_block(blob, start)
        vs = {k: v for k, v in read_vars(items).items() if k.startswith(prefix)}
        ls = {k: v for k, v in read_lists(items).items() if k.startswith(prefix)}
        if vs or ls:
            out[tag if tag not in out else f"{tag}#{cid}"] = {"id": cid, "tag": tag, "vars": vs, "lists": ls}
    return out


def read_states(blob, tags, warnings, prefix="te_pa_"):
    """{str(id): record} for every state holding a `prefix` variable or list: region, owner, both."""
    heads, last_end, warning = state_headers(blob)
    if warning:
        warnings.append(warning)
    out = {}
    needle = prefix.encode()
    for pos, (start, sid) in enumerate(heads):
        nxt = heads[pos + 1][0] if pos + 1 < len(heads) else last_end
        if nxt is None or needle not in blob[start:nxt]:
            continue
        items, _ = parse_block(blob, start)
        vs = {k: v for k, v in read_vars(items).items() if k.startswith(prefix)}
        ls = {k: v for k, v in read_lists(items).items() if k.startswith(prefix)}
        if not (vs or ls):
            continue
        owner, region = get(items, KEY_OWNER), get(items, KEY_REGION)
        oid = owner[1] if owner and owner[0] == "int" else None
        out[str(sid)] = {"id": sid, "region": region[1] if region and region[0] == "str" else None, "owner": oid,
                         "tag": tags.get(oid), "vars": vs, "lists": ls}
    return out


def blob_date(blob):
    """The game date from the gamestate's head (an autosave has no meta, and a raw gamestate none either)."""
    at = blob.find(DATE_KEY, 0, 4096)
    return fmt_hours(struct.unpack_from("<i", blob, at + 6)[0]) if at != -1 else "?"


GLOBALS_HDR, GLOBALS_WITHIN = struct.pack("<H", KEY_VARS) + b"\x01\x00\x03\x00", 65536


def at_top_level(blob, at):
    """Whether the token at `at` sits at depth 0, the gamestate's braces counted from its start."""
    depth = 0
    for offset, kind, _ in tokens(blob, 0, at + 2):  # it reads while offset < end - 1
        if offset >= at:
            return depth == 0 and offset == at
        depth += (kind == "{") - (kind == "}")
    return False


def read_global_scope(blob):
    """({name: value}, {list name: [items]}) of the global variables and global variable lists, or None when the
    gamestate has no global block: the gamestate's first variables block, in its head and at depth 0 (a gamestate
    cut from the middle, as the test fixture is, has none). The block's own store, so a country's or a container's
    variable of the same name is never read for a global (#2395)."""
    at = blob.find(GLOBALS_HDR, 0, GLOBALS_WITHIN)
    if at == -1 or not at_top_level(blob, at):
        return None
    record = [(("tok", KEY_VARS), parse_block(blob, at)[0])]
    return read_vars(record), read_lists(record)


def read_globals(blob, prefix="te_pa_"):
    """{name: value} of the `prefix` global variables (read_global_scope)."""
    scope = read_global_scope(blob)
    return {k: v for k, v in scope[0].items() if k.startswith(prefix)} if scope else {}


def extract(blob):
    """Every Private Actors record of one gamestate, in the shape --json writes."""
    warnings = []
    heads = country_headers(blob)
    tags = {cid: tag for _, cid, tag, _ in heads}
    return {
        "date": blob_date(blob),
        "globals": read_globals(blob),
        "companies": read_companies(blob, tags, warnings),
        "containers": read_containers(blob, tags, warnings),
        "movements": read_movements(blob, tags, warnings),
        "countries": read_countries(blob, heads),
        "states": read_states(blob, tags, warnings),
        "warnings": warnings,
        "n_country_blocks": len(heads),
    }


# ---------------------------------------------------------------- plain-text saves
TEXT_SECTIONS = {b"variables", b"country_manager", b"states", b"companies", b"script_container_manager",
                 b"political_movement_manager"}
TEXT_RECORD = re.compile(rb"(\d+)=\{$")
TEXT_TOKEN = re.compile(r'"[^"]*"|[{}=]|[^\s{}="]+')
TEXT_QUOTED = re.compile(rb'"[^"]*"')
TEXT_KINDS = {"ctry": "country", "com": "character", "ig": "interest_group"}  # state, company, container as saved
TEXT_KEPT_BLOCKS = (b"variables", b"parent", b"identity")  # a record's depth-3 blocks the reader keeps
U63, U64 = 1 << 63, 1 << 64


def is_text_save(head):
    """A plain-text save's head: `SAV0...`, then `meta_data={` on the next line, and no zip after it."""
    first, _, rest = head.partition(b"\n")
    return first.startswith(b"SAV0") and rest.startswith(b"meta_data={") and b"PK\x03\x04" not in head


def parse_text(text):
    """[(key | None, value)] for Clausewitz text: a value is a string or a nested list; `{ { } { } }` nests."""
    tokens, at = TEXT_TOKEN.findall(text), 0

    def block():
        nonlocal at
        items = []
        while at < len(tokens):
            token = tokens[at]
            at += 1
            if token == "}":
                return items
            if token == "{":
                items.append((None, block()))
            elif at < len(tokens) and tokens[at] == "=":
                value = tokens[at + 1] if at + 1 < len(tokens) else ""
                at += 2
                items.append((token, block() if value == "{" else value.strip('"')))
            else:
                items.append((None, token.strip('"')))
        return items

    return block()


def text_child(items, key):
    return next((v for k, v in items if k == key), None) if isinstance(items, list) else None


def text_value(data):
    """One variable's `data={ }` (or a list's `item={ }`) as read_vars reads its binary twin."""
    kind, ident = text_child(data, "type"), text_child(data, "identity")
    if kind == "value":
        number = int(ident or 0)
        return round((number - U64 if number >= U63 else number) / FIXED, 5)
    if kind == "boolean":
        return "yes" if ident not in (None, "0") else "no"
    if kind == "flag":
        return "flag:" + (text_child(data, "flag") or "?")
    key = text_child(data, "key")
    if key is not None and ident is None:
        return f"{kind}:{key}"  # a technology, a law type: saved by name
    return f"{TEXT_KINDS.get(kind, kind or '?')}#{ident or 0}"


def read_text_vars(items):
    """({name: value}, {list name: [items]}) from the children of a record's `variables={ }`."""
    variables, lists = {}, {}
    for key, value in items or []:
        if key == "data" and isinstance(value, list):
            for _, entry in value:
                name = text_child(entry, "flag")
                if name:
                    data = text_child(entry, "data")
                    variables[name] = text_value(data) if isinstance(data, list) else "flag"
        elif key == "list" and isinstance(value, list):
            for _, entry in value:
                name = text_child(entry, "name")
                if name:
                    lists[name] = [text_value(item) for k, item in entry if k == "item" and isinstance(item, list)]
    return variables, lists


def brace_delta(line):
    """(the closing braces the line opens with, its net change in depth, the line after them): `} {` closes one
    entry, then opens the next. Braces inside quotes are not counted."""
    bare = TEXT_QUOTED.sub(b"", line) if b'"' in line else line
    rest = line.strip()
    lead = 0
    while rest[:1] == b"}":
        lead += 1
        rest = rest[1:].lstrip()
    return lead, bare.count(b"{") - bare.count(b"}"), rest


def text_records(handle, sections=TEXT_SECTIONS, kept_blocks=TEXT_KEPT_BLOCKS, whole=(), every_block=()):
    """(section, record id, {depth-3 field: value}, {kept block: its text}) for each record of the wanted database
    `sections`, with the depth-3 blocks named in `kept_blocks`; ("variables", None, {}, {"variables": text}) for the
    top-level variables where they are asked for; ("date", value, ...) once; and, for a section's depth-1 block named in
    `whole` (concluded_journal_entries), (that name, None, {}, {name: text}). A section in `every_block` keeps every
    depth-3 block of its records, whatever its name."""
    depth, section, rec, fields, blocks = 0, None, None, {}, {}
    kept, block_name, whole_name = None, None, None
    for line in handle:
        lead, delta, rest = brace_delta(line)
        before, at, depth = depth, depth - lead, depth + delta
        if before == 0:
            key, _, value = rest.partition(b"=")
            section = key if delta > 0 and key in sections else None
            if key == b"date" and delta == 0:
                yield "date", value.strip().decode(), {}, {}
            if section == b"variables":
                kept = [line]
            continue
        if section is None:
            continue
        if section == b"variables":
            kept.append(line)
            if depth <= 0:
                yield "variables", None, {}, {"variables": b"".join(kept).decode("utf-8", "replace")}
                section = None
            continue
        if rec is not None and at == 2 and rest:  # `} 12={`: the line closes this record and opens the next
            yield (section.decode(), rec, fields,
                   {k.decode(): b"".join(v).decode("utf-8", "replace") for k, v in blocks.items()})
            rec, block_name = None, None
        if whole_name is not None:
            kept.append(line)
            if depth <= 1:
                name, whole_name = whole_name.decode(), None
                yield name, None, {}, {name: b"".join(kept).decode("utf-8", "replace")}
        elif rec is None:
            if at == 1 and delta > 0 and rest.partition(b"=")[0] in whole:
                whole_name, kept = rest.partition(b"=")[0], [line]
                continue
            match = TEXT_RECORD.match(rest) if at == 2 and depth > at else None
            if match:
                rec, fields, blocks, block_name = int(match.group(1)), {}, {}, None
        else:
            if block_name is not None:
                blocks[block_name].append(line)
                if depth <= 3:
                    block_name = None
            elif at == 3 and b"=" in rest:
                key, _, value = rest.partition(b"=")
                wanted = key in kept_blocks or (section in every_block and value.lstrip().startswith(b"{"))
                if wanted and key not in blocks:  # a block on one line, `parent={ ... }`, too
                    blocks[key] = [rest + b"\n"]
                    block_name = key if delta > 0 else None
                elif delta == 0:
                    fields.setdefault(key.decode(), value.strip().decode("utf-8", "replace"))
            if depth <= 2:
                yield (section.decode(), rec, fields,
                       {k.decode(): b"".join(v).decode("utf-8", "replace") for k, v in blocks.items()})
                rec, block_name = None, None
        if depth <= 0:
            section = None


def text_int(fields, key):
    value = fields.get(key, "")
    return int(value) if value.lstrip("-").isdigit() else None


def extract_text(path, prefix="te_pa_"):
    """Every Private Actors record of a plain-text save, in the shape extract() gives a binary one."""
    out = {"date": "?", "globals": {}, "companies": {}, "containers": {}, "movements": {}, "countries": {},
           "states": {}}
    seen, tags, pending = set(), {}, {"containers": [], "states": [], "companies": [], "movements": []}

    def parsed(text, name):
        return text_child(parse_text(text), name) if text else None

    with open(path, "rb") as handle:
        for section, rid, fields, blocks in text_records(handle):
            seen.add(section)
            if section == "date":
                out["date"] = rid
                continue
            text = blocks.get("variables", "")
            if section == "variables":
                vs, _ = read_text_vars(parsed(text, "variables"))
                out["globals"] = {k: v for k, v in vs.items() if k.startswith(prefix)}
            elif section == "country_manager":
                tag = fields.get("definition", "").strip('"')
                if tag:
                    tags[rid] = tag
                    if prefix in text:
                        vs, ls = read_text_vars(parsed(text, "variables"))
                        vs = {k: v for k, v in vs.items() if k.startswith(prefix)}
                        ls = {k: v for k, v in ls.items() if k.startswith(prefix)}
                        if vs or ls:
                            out["countries"][tag if tag not in out["countries"] else f"{tag}#{rid}"] = {
                                "id": rid, "tag": tag, "vars": vs, "lists": ls}
            elif section == "companies":
                vs, ls = read_text_vars(parsed(text, "variables"))
                pending["companies"].append({"id": rid, "type": fields.get("company_type", "").strip('"') or None,
                                             "owner": text_int(fields, "country"), "vars": vs, "lists": ls})
            elif section == "political_movement_manager":
                identity = parsed(blocks.get("identity", ""), "identity")
                vs, _ = read_text_vars(parsed(text, "variables")) if prefix in text else ({}, {})
                pending["movements"].append({"id": rid, "type": text_child(identity, "type"),
                                             "owner": text_int(fields, "country"),
                                             "vars": {k: v for k, v in vs.items() if k.startswith(prefix)}})
            elif section == "script_container_manager":
                held = text_container_tags(fields)
                if any(t.startswith(prefix) for t in held):
                    parent = parsed(blocks.get("parent", ""), "parent")
                    pid, pkind = text_child(parent, "identity"), text_child(parent, "type")
                    vs, ls = read_text_vars(parsed(text, "variables"))
                    pending["containers"].append({"id": rid, "tag": held[0], "tags": held,
                                                  "parent": int(pid or 0) if parent else None,
                                                  "parent_kind": KIND_COUNTRY if pkind == "ctry" else pkind,
                                                  "vars": vs, "lists": ls})
            elif section == "states" and prefix in text:
                vs, ls = read_text_vars(parsed(text, "variables"))
                vs = {k: v for k, v in vs.items() if k.startswith(prefix)}
                ls = {k: v for k, v in ls.items() if k.startswith(prefix)}
                if vs or ls:
                    pending["states"].append({"id": rid, "region": fields.get("region", "").strip('"') or None,
                                              "owner": text_int(fields, "country"), "vars": vs, "lists": ls})
    # Countries come before companies and containers in the save, but take the tags only once all are read.
    for c in pending["companies"]:
        out["companies"][str(c["id"])] = {"id": c["id"], "type": c["type"], "owner": c["owner"],
                                          "tag": tags.get(c["owner"]), "vars": c["vars"], "lists": c["lists"]}
    for c in pending["containers"]:
        out["containers"][str(c["id"])] = {"id": c["id"], "tag": c["tag"], "tags": c["tags"], "parent": c["parent"],
                                           "parent_kind": c["parent_kind"], "parent_tag": tags.get(c["parent"]),
                                           "vars": c["vars"], "lists": c["lists"]}
    for m in pending["movements"]:
        out["movements"][str(m["id"])] = {"id": m["id"], "type": m["type"], "owner": m["owner"],
                                          "tag": tags.get(m["owner"]), "vars": m["vars"]}
    for s in pending["states"]:
        out["states"][str(s["id"])] = {"id": s["id"], "region": s["region"], "owner": s["owner"],
                                       "tag": tags.get(s["owner"]), "vars": s["vars"], "lists": s["lists"]}
    names = {"companies": "company", "script_container_manager": "script-container", "states": "state",
             "country_manager": "country", "political_movement_manager": "political-movement"}
    out["warnings"] = [f"no {what} database in the save; {what} not read" for key, what in names.items()
                       if key not in seen]
    out["n_country_blocks"] = len(tags)
    return out


def load_input(path):
    """The extract of one input: a --json extract read back, else a save or a raw gamestate decoded."""
    path = Path(path)
    if path.suffix == ".json":
        data = json.loads(path.read_text(encoding="utf-8"))
        data.setdefault("warnings", [w for w in [data.get("state_warning")] if w])
        return data
    with open(path, "rb") as handle:
        head = handle.read(4096)
    if is_text_save(head):
        return extract_text(path)
    if b"PK\x03\x04" not in head and b"meta_data={" not in head:
        return extract(path.read_bytes())  # a raw gamestate
    blob = read_gamestate(path)
    data = extract(blob)
    data["date"] = save_date(path, blob)  # meta's, else the gamestate's
    return data


# ---------------------------------------------------------------- the checkout's tables
def custom_loc_table(text, name, var):
    """{number: loc key} of one generated custom loc block, `trigger = { var:<var> ?= N } localization_key = K`."""
    at = text.find(f"\n{name} = {{")
    if at == -1:
        return {}
    block = text[at : text.find("\n}", at)]
    return {int(n): k for n, k in re.findall(r"var:" + re.escape(var) + r" \?= (\d+) \}\s*localization_key = (\S+)",
                                             block)}


def checkout_tables(repo=REPO):
    """(goods by number, the generator version) from the checkout's generated files; ({}, None) without them."""
    gen_loc = repo / GEN_CUSTOM_LOC.relative_to(REPO)
    gen_values = repo / GEN_VALUES.relative_to(REPO)
    goods = custom_loc_table(gen_loc.read_text(encoding="utf-8-sig"), "te_pa_ledger_good", "te_pa_l_good") \
        if gen_loc.exists() else {}
    m = re.search(r"^te_pa_gen_version = (\d+)", gen_values.read_text(encoding="utf-8-sig"), re.M) \
        if gen_values.exists() else None
    return goods, int(m.group(1)) if m else None


def adv_ends(repo=REPO):
    """(te_pa_reach_adv_lo, te_pa_reach_adv_hi) from the checkout's te_pa_core_values.txt, ADV_ENDS_DEFAULT without."""
    path = repo / CORE_VALUES.relative_to(REPO)
    text = path.read_text(encoding="utf-8-sig") if path.exists() else ""
    ends = []
    for name, default in zip(("te_pa_reach_adv_lo", "te_pa_reach_adv_hi"), ADV_ENDS_DEFAULT):
        m = re.search(rf"^{name} = (-?[0-9.]+)\s*$", text, re.M)
        ends.append(float(m.group(1)) if m else default)
    return tuple(ends)


# ---------------------------------------------------------------- readings
def numeric(vs):
    """The numeric variables of a record."""
    return {k: v for k, v in vs.items() if isinstance(v, (int, float)) and not isinstance(v, bool)}


def firms(data):
    """[(company record, numeric variables)] for every company with a record (te_pa_init), by id."""
    out = []
    for c in sorted(data["companies"].values(), key=lambda c: c["id"]):
        if "te_pa_init" in c["vars"]:
            out.append((c, numeric(c["vars"])))
    return out


def fmt(x):
    return f"{x:,.0f}" if abs(x) >= 1000 else f"{x:.3g}"


def quartiles(xs):
    """min / q1 / median / q3 / max by nearest rank, or '-' with none."""
    xs = sorted(xs)
    if not xs:
        return "-"

    def at(p):
        return xs[min(len(xs) - 1, int(p * (len(xs) - 1) + 0.5))]

    return " / ".join(fmt(x) for x in (xs[0], at(0.25), at(0.5), at(0.75), xs[-1]))


def spread(xs):
    """min / p10 / p25 / p50 / p75 / p90 / p95 / max by nearest rank, or '-' with none."""
    xs = sorted(xs)
    if not xs:
        return "-"

    def at(p):
        return xs[min(len(xs) - 1, int(p * (len(xs) - 1) + 0.5))]

    return " / ".join(fmt(x) for x in (xs[0], at(0.1), at(0.25), at(0.5), at(0.75), at(0.9), at(0.95), xs[-1]))


def pct(n, d):
    return f"{n} ({100 * n / d:.0f}%)" if d else f"{n}"


def concession_slots(data):
    """[{field: value}] for every concession slot on a state (te_pa_c1_*, te_pa_c2_*), its prefix dropped."""
    out = []
    for s in data["states"].values():
        sv = s["vars"]
        for n in ("1", "2"):
            prefix = f"te_pa_c{n}_"
            if any(k in sv for k in (prefix + "str", prefix + "firm", prefix + "type")):
                out.append({k[len(prefix):]: v for k, v in sv.items() if k.startswith(prefix)})
    return out


def ledgers(data):
    """{parent country id: [numeric variables of each ledger line]}."""
    out = collections.defaultdict(list)
    for c in data["containers"].values():
        if LEDGER_TAG in (c.get("tags") or [c.get("tag")]):  # an extract written before #2395 has no `tags`
            out[c.get("parent")].append(numeric(c["vars"]))
    return out


def readings(data, gen_version=None, ends=None):
    """[(reading, text)] for one input, in the table's order. `ends`, the trade advantage part's (lo, hi), defaults to
    the checkout's."""
    rows = []

    def put(label, text):
        rows.append((label, text))

    fs = firms(data)
    n = len(fs)
    V = [v for _, v in fs]
    raw = [c["vars"] for c, _ in fs]
    put("Date", data.get("date", "?"))
    world = data.get("globals", {}).get(WORLD_FACTOR)
    put("World factor (global te_pa_world_factor)", f"{world:.3g}" if isinstance(world, (int, float)) else "-")
    put("Firms (countries with firms)", f"{n} ({len({c['tag'] for c, _ in fs})})")
    goals = collections.Counter(int(v.get("te_pa_goal", 0)) for v in V)
    by_count = sorted(goals.items(), key=lambda gc: (-gc[1], gc[0]))
    put("§ 9: firms seeking Dominance", pct(goals.get(5, 0), n))
    common = [(g, c) for g, c in by_count if g and c >= 0.05 * n]
    put("§ 9: goals held by at least 5% of firms",
        f"{len(common)}: " + ", ".join(f"{GOALS.get(g, g)} {c}" for g, c in common) if common else "0")
    put("§ 9: firms with a cartel", pct(sum(v.get("te_pa_cartel", 0) > 0 for v in V), n))
    presses = [v["te_pa_press"] for v in V if v.get("te_pa_press", 0) > 0]
    put("§ 9: presses at 100, of all presses", pct(sum(x >= AT_100 for x in presses), len(presses)))
    bold = [v["te_pa_ladder_bold"] for v in V if "te_pa_ladder_bold" in v]
    put("§ 9: firms with Boldness 100", f"{pct(sum(x >= AT_100 for x in bold), len(bold))} of {len(bold)} read")
    stand = [v.get("te_pa_stand", 50) for v in V]
    put("§ 9: firms with Standing exactly 50", pct(sum(x == 50 for x in stand), n))  # at its anchor; 49.99897 is not
    led = ledgers(data)
    lines = [line for entries in led.values() for line in entries]
    asked = sum(int(line.get("te_pa_l_verb", 0)) == VERB_PETITION and int(line.get("te_pa_l_kind", 0)) == KIND_PROTECTION
                for line in lines)
    running = sum(int(numeric(c["vars"]).get("te_pa_move_kind", 0)) == KIND_PROTECTION
                  for c in data["countries"].values())
    put("§ 9: petitions for protection (in ledgers / under way)", f"{asked} / {running}")
    # #2741: the ledger's lines roll out (20 to 22 kept a country), so a save can read 0 above where AI firms do ask.
    # Every answer marks the firm with its wait before another petition (te_pa_pr_again: Not Now, Forbid and Back,
    # te_pa_protect_effects.txt), kept until its concession is gone; a Back on a country's concession also opens a
    # protection pledge (te_pa_gp_until).
    answered = sum("te_pa_pr_again" in r for r in raw)
    pledged = sum("te_pa_gp_until" in r for r in raw)
    put("§ 9: firms answered on protection (te_pa_pr_again) / pledges running (te_pa_gp_until)",
        f"{pct(answered, n)} / {pct(pledged, n)}")
    put("§ 9: petitions for protection seen (any of the four above 0)",
        "yes" if asked + running + answered + pledged > 0 else "no")

    put("All goals", ", ".join(f"{GOALS.get(g, g)} {c}" for g, c in by_count) or "-")
    for h, name in HOLDINGS:
        held = [v for v in V if v.get(f"te_pa_{h}", 0) > 0]
        s = [v[f"te_pa_{h}"] for v in held]
        put(f"{name}: holders", pct(len(s), n))
        put(f"{name}: at 100 / 80 or more, of holders",
            f"{pct(sum(x >= AT_100 for x in s), len(s))} / {pct(sum(x >= 80 for x in s), len(s))}")
        put(f"{name}: strength", quartiles(s))
        put(f"{name}: ceiling", quartiles([v[f"te_pa_{h}_ceil"] for v in held if f"te_pa_{h}_ceil" in v]))
        put(f"{name}: unpaid / above its ceiling, last quarter",
            f"{sum(v.get(f'te_pa_{h}_st', 0) == 1 for v in held)} / {sum(v.get(f'te_pa_{h}_st', 0) == 2 for v in held)}")
    put("Monopoly charters", pct(sum(v.get("te_pa_charter", 0) == 1 for v in V), n))
    # pa7: a cartel is always known; what it can lack is proof (te_pa_cartel_proven; a save from before pa7 holds the
    # same mark as te_pa_cartel_known, which the scan reads in its place).
    put("Unproven cartels (no suit can be brought yet)",
        str(sum(v.get("te_pa_cartel", 0) > 0 and v.get("te_pa_cartel_proven", v.get("te_pa_cartel_known", 0)) != 1
                for v in V)))
    put("Secret regulators (captured, the state doesn't know)",
        str(sum(v.get("te_pa_reg", 0) > 0 and v.get("te_pa_reg_known", 0) != 1 for v in V)))
    share = [v.get("te_pa_share", 0) for v in V]
    put("Sector share 0.4 or more / exactly 1",
        f"{pct(sum(x >= 0.4 for x in share), n)} / {pct(sum(x >= 0.9995 for x in share), n)}")
    power = [v["te_pa_power"] for v in V if "te_pa_power" in v]
    put("Market Power: read on", f"{len(power)} firms")
    put("Market Power", quartiles(power))
    put("Market Power 0.5 or more / 0.4 or more",
        f"{pct(sum(x >= 0.5 for x in power), len(power))} / {pct(sum(x >= 0.4 for x in power), len(power))}"
        if power else "-")
    for part in POWER_PARTS:
        put(f"  {part}", quartiles([v[f"te_pa_{part}"] for v in V if f"te_pa_{part}" in v]))
    put("  untradeable output (Reach 1)", str(sum(v.get("te_pa_reach_local", 0) == 1 for v in V)))
    # The raw readings behind two parts (2026-11-29), on a save made after the build that stores them: the trade
    # advantage's spread, to size te_pa_reach_adv_lo and _hi so that few firms read full, and the world share's.
    adv = [v["te_pa_export_adv"] for v in V if "te_pa_export_adv" in v]
    if adv:
        lo, hi = ends if ends is not None else adv_ends()
        put("  trade advantage, raw: min / p10 / p25 / p50 / p75 / p90 / p95 / max; full / nothing",
            f"{spread(adv)}; {pct(sum(x >= hi for x in adv), len(adv))} at {hi:+g} or more / "
            f"{pct(sum(x <= lo for x in adv), len(adv))} at {lo:+g} or less")
    world_share = [v["te_pa_world_share"] for v in V if "te_pa_world_share" in v]
    if world_share:
        put("  world share, raw: min / p10 / p25 / p50 / p75 / p90 / p95 / max", spread(world_share))
    put("Headquarters found / its state is the seat",
        f"{sum('te_pa_hq_state' in r for r in raw)} / {sum(v.get('te_pa_seat_hq', 0) == 1 for v in V)}")
    put("Boldness", quartiles(bold))
    put("Standing", quartiles(stand))
    put("Connections", quartiles([v.get("te_pa_conn", 0) for v in V]))
    put("Funds", quartiles([v.get("te_pa_funds", 0) for v in V]))
    income = [sum(x for k, x in v.items() if k.startswith("te_pa_inc_") and k.endswith("_y")) for v in V]
    put("Income over the last turn-year, of firms with any", quartiles([x for x in income if x > 0]))
    put("Firms that bought points over the last turn-year", pct(sum(v.get("te_pa_out_points_y", 0) > 0 for v in V), n))
    put("Record age in quarters", quartiles([v.get("te_pa_age_q", 0) for v in V]))
    slots = concession_slots(data)
    put("Concessions (at 100)", f"{len(slots)} ({sum(c.get('str', 0) >= AT_100 for c in slots)})")
    put("Concession strength", quartiles([c.get("str", 0) for c in slots]))
    put("Concession Trouble", quartiles([c.get("trouble", 0) for c in slots]))
    put("Concessions at Trouble 60 or more", str(sum(c.get("trouble", 0) >= 60 for c in slots)))
    verbs = collections.Counter(int(line.get("te_pa_l_verb", 0)) for line in lines)
    put("Ledger lines (patronage 44 / campaign 43)",
        f"{len(lines)} ({verbs.get(VERB_PATRONAGE, 0)} / {verbs.get(VERB_CAMPAIGN, 0)})")
    fullest = max(led.values(), key=lambda entries: sum(int(e.get("te_pa_l_verb", 0)) == VERB_PATRONAGE
                                                        for e in entries), default=[])
    put("Most patronage lines in one ledger",
        f"{sum(int(e.get('te_pa_l_verb', 0)) == VERB_PATRONAGE for e in fullest)} of {len(fullest)}")
    versions = sorted({int(v["te_pa_g_ver"]) for v in V if "te_pa_g_ver" in v})
    put("Generator version (the firms' / this checkout's)",
        f"{', '.join(map(str, versions)) or '-'} / {gen_version if gen_version is not None else '-'}")
    return rows


def version_warnings(data, gen_version):
    """A warning when a firm was assessed under another generator version than this checkout's."""
    if gen_version is None:
        return ["this checkout has no te_pa_gen_version: names of goods not checked against the save"]
    stale = sorted({int(v["te_pa_g_ver"]) for _, v in firms(data) if v.get("te_pa_g_ver", gen_version) != gen_version})
    return [f"firms assessed under generator version {', '.join(map(str, stale))}, this checkout's is {gen_version}: "
            "numbered names (goods) may be wrong"] if stale else []


def table(header, rows):
    """Text table: `header` and `rows` are lists of cells, columns padded and joined by ' | '."""
    widths = [max(len(str(r[i])) for r in [header] + rows) for i in range(len(header))]
    return "\n".join(" | ".join(str(c).ljust(w) for c, w in zip(r, widths)).rstrip() for r in [header] + rows)


def readings_table(columns, gen_version=None):
    """The readings of several inputs side by side: columns is [(label, extract)]."""
    per = [readings(data, gen_version) for _, data in columns]
    # every input's labels in order, so a line only some inputs have (the raw readings, 2026-11-29) still shows
    labels = []
    for p in per:
        at = 0
        for k, _ in p:
            if k in labels:
                at = labels.index(k) + 1
            else:
                labels.insert(at, k)
                at += 1
    looked = [dict(p) for p in per]
    return table(["Reading"] + [label for label, _ in columns], [[k] + [p.get(k, "-") for p in looked] for k in labels])


def holding_cell(v, h):
    """A holding's strength, `/ceiling` when it has one, `*` for a cartel the state cannot prove or a regulator it
    doesn't know of; '-' with none."""
    s = v.get(f"te_pa_{h}", 0)
    if s <= 0:
        return "-"
    cell = f"{s:.0f}"
    if f"te_pa_{h}_ceil" in v:
        cell += f"/{v[f'te_pa_{h}_ceil']:.0f}"
    if h == "cartel" and v.get("te_pa_cartel_proven", v.get("te_pa_cartel_known", 0)) != 1:
        cell += "*"
    if h == "reg" and v.get("te_pa_reg_known", 0) != 1:
        cell += "*"
    return cell


FIRM_HEADER = ["firm", "id", "goal", "why", "good", "power", "hold", "reach", "share", "funds", "income", "conn",
               "stand", "bold"] + [h for h, _ in HOLDINGS] + ["conc"]


def firm_rows(data, tag, goods):
    """The --tag table's rows: one a firm of `tag`, by company type."""
    rows = []
    for c, v in sorted((f for f in firms(data) if f[0]["tag"] == tag), key=lambda f: f[0]["type"] or ""):
        good = int(v.get("te_pa_g_out_good", 0))
        income = sum(x for k, x in v.items() if k.startswith("te_pa_inc_") and k.endswith("_y"))
        rows.append([
            (c["type"] or "?").removeprefix("company_"), c["id"], GOALS.get(int(v.get("te_pa_goal", 0)), "?"),
            f"{v.get('te_pa_reason', 0):.0f}", goods.get(good, good or "-"),
            *(f"{v[k]:.2f}" if k in v else "-" for k in ("te_pa_power", "te_pa_hold", "te_pa_reach", "te_pa_share")),
            fmt(v.get("te_pa_funds", 0)), fmt(income), f"{v.get('te_pa_conn', 0):.0f}",
            f"{v.get('te_pa_stand', 50):.0f}", f"{v['te_pa_ladder_bold']:.0f}" if "te_pa_ladder_bold" in v else "-",
            *(holding_cell(v, h) for h, _ in HOLDINGS),
            f"{v.get('te_pa_cn_n', 0):.0f}",
        ])
    return rows


# The --power table (P1 of the 2026-12-03 play-test notes, "Every firm wants Dominance"): a firm's Market Power and what
# it is made of, and its eight goals' pressure x weight = score, so a save shows which goal won and by how much.
GOAL_KEYS = (("inputs", "inp"), ("market", "prot"), ("abroad", "abr"), ("law", "law"), ("dominance", "dom"),
             ("labor", "lab"), ("tech", "tech"), ("survival", "surv"))
POWER_HEADER = ["firm", "goal", "own", "in", "held", "mkt", "capped", "shared", "imp", "hold", "tariff", "world (share)",
                "adv (raw)", "reach", "power", "cartel/ceil"] + [short for _, short in GOAL_KEYS]


def power_rows(data, tag):
    """The --power table's rows: one a firm of `tag`, by company type. own is its worldwide owned levels of its types,
    in its count of them in its market (issue #2289: split as its country's investors' levels are), held what Hold
    counts (each type's count in the market held to the market's levels and shared out; "-" on a save from before
    P1), mkt its market's levels; capped and shared count its types held to the market and shared with the country's
    other firms; world and adv carry their raw reading in brackets; cartel/ceil its cartel's strength over its ceiling
    (Dominance's pressure eases toward it); each goal reads pressure x weight = score, "-" unread."""
    def num(v, k, f="{:.2f}"):
        return f.format(v[k]) if k in v else "-"

    rows = []
    for c, v in sorted((f for f in firms(data) if f[0]["tag"] == tag), key=lambda f: f[0]["type"] or ""):
        goals = []
        for g, _short in GOAL_KEYS:
            if f"te_pa_p_{g}" in v:
                goals.append(f"{v[f'te_pa_p_{g}']:.0f}x{v.get(f'te_pa_w_{g}', 0):.2f}={v.get(f'te_pa_s_{g}', 0):.0f}")
            else:
                goals.append("-")
        rows.append([
            (c["type"] or "?").removeprefix("company_"), GOALS.get(int(v.get("te_pa_goal", 0)), "?"),
            num(v, "te_pa_own_levels", "{:.0f}"), num(v, "te_pa_in_levels", "{:.0f}"), num(v, "te_pa_held_levels", "{:.0f}"),
            num(v, "te_pa_mkt_levels", "{:.0f}"), num(v, "te_pa_hold_capped", "{:.0f}"),
            num(v, "te_pa_hold_shared", "{:.0f}"), num(v, "te_pa_imp_share"), num(v, "te_pa_hold"),
            num(v, "te_pa_reach_tariff"), f"{num(v, 'te_pa_reach_world')} ({num(v, 'te_pa_world_share', '{:.3f}')})",
            f"{num(v, 'te_pa_reach_adv')} ({num(v, 'te_pa_export_adv', '{:+.2f}')})", num(v, "te_pa_reach"),
            num(v, "te_pa_power"),
            f"{v['te_pa_cartel']:.0f}/{v.get('te_pa_cartel_ceil', 0):.0f}" if v.get("te_pa_cartel", 0) > 0 else "-",
            *goals,
        ])
    return rows


# ---------------------------------------------------------------- movement actors (the actor chassis S4)
MA_CONDITIONS = {1: "growing", 0: "steady", -1: "weakening"}
POSTURES = {1: "Favored", 0: "Tolerated", -1: "Restrained"}
MIRROR_MONTH = "te_pa_mam_month_"


def movement_actors(data):
    """[(movement record, numeric variables)] for every political movement with a record (te_pa_init), by id. An
    extract from before the actor chassis S4 holds no movements."""
    return [(m, numeric(m["vars"])) for m in sorted(data.get("movements", {}).values(), key=lambda m: m["id"])
            if "te_pa_init" in m["vars"]]


def month_index(date):
    """te_history_month_index of a save's date `Y.M.D` (year x 12 + month), or None."""
    parts = str(date).split(".")
    return int(parts[0]) * 12 + int(parts[1]) if len(parts) >= 2 and parts[0].isdigit() and parts[1].isdigit() \
        else None


def waiting_mirrors(data):
    """[(tag, movement type, months waited or None)] for each country mirror (te_pa_mam_month_<type>) with no movement
    actor of that type in that country: a record whose movement is gone, waiting whole for one to form again."""
    live = {(m["tag"], m["type"]) for m, _ in movement_actors(data)}
    now = month_index(data.get("date"))
    out = []
    for c in data.get("countries", {}).values():
        for name, value in c["vars"].items():
            if name.startswith(MIRROR_MONTH) and isinstance(value, (int, float)):
                mtype = name[len(MIRROR_MONTH):]
                if (c["tag"], mtype) not in live:
                    out.append((c["tag"], mtype, now - int(value) if now is not None else None))
    return sorted(out, key=lambda w: (w[0] or "", w[1]))


def hostable_types(repo=REPO):
    """The movement types the host can hold, from the checkout's generated triggers: one te_pa_gen_ma_listed_<type>
    for each type te_pa_gen_ma_type_do knows (none keyed by a culture or a religion, none cultural or religious). An
    empty set without the file, so every type held twice counts with the keyed and excluded ones."""
    path = repo / GEN_TRIGGERS.relative_to(REPO)
    if not path.exists():
        return frozenset()
    return frozenset(re.findall(r"^te_pa_gen_ma_listed_(\w+) = \{", path.read_text(encoding="utf-8-sig"), re.M))


def types_held_twice(data, hostable):
    """{"hostable": [...], "keyed_or_excluded": [...]}, each {"tag", "owner", "type", "ids"}: every country holding two
    or more movements of one type, a type in `hostable` apart from the rest. The mirror is keyed by type, so a hostable
    type held twice would give the second movement the first's record (the actor chassis S4's review): expect none.
    A country is its id, not its tag: two countries can share a tag (the 2026-12-01 run's 1900 save holds two ACE and
    two SIL), and their movements are not one country's."""
    groups = collections.defaultdict(list)
    for m in data.get("movements", {}).values():
        groups[(m.get("owner"), m.get("type") or "?")].append(m)
    out = {"hostable": [], "keyed_or_excluded": []}
    for (owner, mtype), ms in sorted(groups.items(), key=lambda g: (g[1][0].get("tag") or "?", str(g[0][0]), g[0][1])):
        if len(ms) > 1:
            out["hostable" if mtype in hostable else "keyed_or_excluded"].append(
                {"tag": ms[0].get("tag") or "?", "owner": owner, "type": mtype, "ids": sorted(m["id"] for m in ms)})
    return out


def held_twice_lines(data, hostable):
    """The --movements lines under the table: each country holding two or more movements of one type."""
    twice = types_held_twice(data, hostable)
    lines = []
    for side, label in (("hostable", "hostable (expect none)"), ("keyed_or_excluded", "keyed or excluded")):
        lines.append(f"Types held twice in a country, {label}: {len(twice[side])}")
        lines += [f"  {t['tag']} ({t['owner']}) {t['type'].removeprefix('movement_')} x{len(t['ids'])} "
                  f"({', '.join(str(i) for i in t['ids'])})" for t in twice[side]]
    return lines


def movement_readings(data, hostable=None):
    """[(reading, text)] of the movement actors of one input."""
    actors = movement_actors(data)
    n = len(actors)
    every = data.get("movements", {})

    def vals(name, default=None):
        return [v.get(name, default) for _, v in actors if v.get(name, default) is not None]

    by_type = collections.Counter(m["type"] for m, _ in actors)
    conds = collections.Counter(int(v.get("te_pa_cond", 0)) for _, v in actors if v.get("te_pa_turns", 0) > 0)
    postures = collections.Counter(int(v.get("te_pa_posture", 0)) for _, v in actors)
    waiting = waiting_mirrors(data)
    twice = types_held_twice(data, hostable_types() if hostable is None else hostable)
    # Organizations (A1a, the organizations design § 6): the movement actors with a stage, by stage, their militancy
    # and those in their movement's uprising.
    orgs = [v for _, v in actors if "te_pa_stage" in v]
    stages = collections.Counter(int(v["te_pa_stage"]) for v in orgs)
    rows = [
        ("Date", data.get("date", "?")),
        ("Political movements (with a record)", f"{len(every)} ({n})"),
        ("Movement actors' countries", str(len({m["tag"] for m, _ in actors}))),
        ("Most in one country", " ".join(f"{k} ({t})" for t, k in
                                         collections.Counter(m["tag"] for m, _ in actors).most_common(3)) or "0"),
        ("By type", ", ".join(f"{(t or '?').removeprefix('movement_')} {k}" for t, k in by_type.most_common()) or "-"),
        ("Not yet turned", pct(sum(1 for _, v in actors if v.get("te_pa_turns", 0) == 0), n)),
        ("Condition at the last turn (growing / steady / weakening)",
         " / ".join(str(conds.get(k, 0)) for k in (1, 0, -1))),
        ("Posture (Favored / Tolerated / Restrained)", " / ".join(str(postures.get(k, 0)) for k in (1, 0, -1))),
        ("With a voice (te_pa_exec)", pct(sum(1 for m, _ in actors if "te_pa_exec" in m["vars"]), n)),
        ("Support at the last turn", quartiles(vals("te_pa_ma_sup_last"))),
        ("Funds", quartiles(vals("te_pa_funds", 0))),
        ("Dues, the year to the last turn (te_pa_inc_dues_y)", quartiles(vals("te_pa_inc_dues_y", 0))),
        ("Connections", quartiles(vals("te_pa_conn", 0))),
        ("Standing", quartiles(vals("te_pa_stand", 50))),
        ("Favor", quartiles(vals("te_pa_fv", 0))),
        ("Turns taken", quartiles(vals("te_pa_turns", 0))),
        ("Records waiting (a mirror, no movement of its type)", str(len(waiting))),
        ("Months waited", quartiles([w for _, _, w in waiting if w is not None])),
        ("Types held twice in a country (hostable / keyed or excluded)",
         " / ".join(str(len(v)) for v in twice.values())),
        ("Organizations (a stage)", str(len(orgs))),
        ("Stage (Moderate / Militant / Underground / Armed)", " / ".join(str(stages.get(k, 0)) for k in (1, 2, 3, 4))),
        ("Militancy", quartiles([v.get("te_pa_mil", 0) for v in orgs])),
        ("In their movement's uprising", str(sum(1 for v in orgs if v.get("te_pa_org_cw") == 1))),
    ]
    return rows


def movements_table(columns):
    """The movement actors' readings of several inputs side by side."""
    per = [dict(movement_readings(data)) for _, data in columns]
    labels = [k for k, _ in movement_readings(columns[0][1])]
    return table(["Movement actors"] + [label for label, _ in columns], [[k] + [p.get(k, "-") for p in per]
                                                                          for k in labels])


MA_HEADER = ["movement", "id", "turns", "support", "cond", "posture", "voice", "funds", "dues_y", "conn", "stand", "fv",
             "born", "stage", "mil"]
# An organization's stage by number (the organizations design § 8.2).
ORG_STAGES = {1: "Moderate", 2: "Militant", 3: "Underground", 4: "Armed"}


def movement_rows(data, tag):
    """The --movements --tag table's rows: one a movement actor of `tag`, by type."""
    rows = []
    for m, v in sorted((a for a in movement_actors(data) if a[0]["tag"] == tag), key=lambda a: a[0]["type"] or ""):
        rows.append([
            (m["type"] or "?").removeprefix("movement_"), m["id"], f"{v.get('te_pa_turns', 0):.0f}",
            f"{v['te_pa_ma_sup_last']:.4f}" if "te_pa_ma_sup_last" in v else "-",
            MA_CONDITIONS.get(int(v.get("te_pa_cond", 0)), "?") if v.get("te_pa_turns", 0) > 0 else "-",
            POSTURES.get(int(v.get("te_pa_posture", 0)), "?"), "yes" if "te_pa_exec" in m["vars"] else "no",
            fmt(v.get("te_pa_funds", 0)), fmt(v.get("te_pa_inc_dues_y", 0)), f"{v.get('te_pa_conn', 0):.1f}",
            f"{v.get('te_pa_stand', 50):.1f}", f"{v.get('te_pa_fv', 0):.0f}",
            f"{v['te_pa_ma_born']:.0f}" if "te_pa_ma_born" in v else "-",
            ORG_STAGES.get(int(v["te_pa_stage"]), "?") if "te_pa_stage" in v else "-",
            f"{v['te_pa_mil']:.1f}" if "te_pa_mil" in v else "-",
        ])
    return rows


def movement_csv_rows(columns):
    """(header, rows) of --movements-csv: every movement actor of every input, every te_pa_ variable any holds."""
    names = sorted({k for _, data in columns for m, _ in movement_actors(data) for k in m["vars"]})
    header = ["save", "id", "tag", "type"] + names
    rows = [[label, m["id"], m["tag"], m["type"]] + [m["vars"].get(k, "") for k in names]
            for label, data in columns for m, _ in movement_actors(data)]
    return header, rows


def csv_rows(columns):
    """(header, rows) of --csv: every firm of every input, every te_pa_ variable any of them holds."""
    names = sorted({k for _, data in columns for c, _ in firms(data) for k in c["vars"]})
    header = ["save", "id", "tag", "type"] + names
    rows = [[label, c["id"], c["tag"], c["type"]] + [c["vars"].get(k, "") for k in names]
            for label, data in columns for c, _ in firms(data)]
    return header, rows


# ---------------------------------------------------------------- the command
def split_label(arg):
    """(label, path) from LABEL=PATH or PATH (the label then the file's stem, `.gamestate` dropped too)."""
    label, sep, path = arg.partition("=")
    if sep and label and not Path(arg).exists():
        return label, Path(path)
    path = Path(arg)
    return path.name.split(".")[0], path


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("inputs", nargs="+", metavar="[LABEL=]SAVE",
                        help="a binary or plain-text .v3 save, a raw gamestate, or a --json extract")
    parser.add_argument("--tag", action="append", default=[], help="add a table of this country's firms (repeatable)")
    parser.add_argument("--csv", type=Path, metavar="OUT", help="write every firm of every input, a row each")
    parser.add_argument("--json", type=Path, metavar="OUT", help="write the one input's extract")
    parser.add_argument("--power", action="store_true",
                        help="with --tag, add that country's firms' Market Power parts and eight goals' pressures")
    parser.add_argument("--movements", action="store_true",
                        help="add the movement actors' table (and, with --tag, that country's movement actors)")
    parser.add_argument("--movements-csv", type=Path, metavar="OUT",
                        help="write every movement actor of every input, a row each")
    args = parser.parse_args(argv)
    if args.json and len(args.inputs) != 1:
        parser.error("--json writes one input's extract: give one input")
    goods, gen_version = checkout_tables()
    columns = []
    for arg in args.inputs:
        label, path = split_label(arg)
        try:
            columns.append((label, load_input(path)))
        except (PlainTextSave, ValueError) as exc:  # a debug-mode or ironman save: say what it is, not a traceback
            print(exc)
            return 1
    print(readings_table(columns, gen_version))
    for label, data in columns:
        for w in data.get("warnings", []) + version_warnings(data, gen_version):
            print(f"WARNING ({label}): {w}")
    for tag in args.tag:
        for label, data in columns:
            print(f"\n{tag} in {label} ({data.get('date', '?')}); strength/ceiling, * an unproven cartel or a secret regulator")
            rows = firm_rows(data, tag, goods)
            print(table(FIRM_HEADER, rows) if rows else "no firms")
            if args.power and rows:
                print(f"\n{tag}'s Market Power and goals in {label}: levels owned (worldwide), in the market, held (by "
                      "type, held to the market and shared out) and the market's; each goal pressure x weight = score")
                print(table(POWER_HEADER, power_rows(data, tag)))
    if args.movements:
        print()
        print(movements_table(columns))
        for tag in args.tag:
            for label, data in columns:
                print(f"\n{tag}'s movement actors in {label} ({data.get('date', '?')})")
                rows = movement_rows(data, tag)
                print(table(MA_HEADER, rows) if rows else "no movement actors")
        for label, data in columns:
            print(f"\n{label} ({data.get('date', '?')})")
            print("\n".join(held_twice_lines(data, hostable_types())))
    if args.movements_csv:
        header, rows = movement_csv_rows(columns)
        with open(args.movements_csv, "w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(header)
            writer.writerows(rows)
    if args.csv:
        header, rows = csv_rows(columns)
        with open(args.csv, "w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(header)
            writer.writerows(rows)
    if args.json:
        extract = dict(columns[0][1], movement_types_held_twice=types_held_twice(columns[0][1], hostable_types()))
        args.json.write_text(json.dumps(extract, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
