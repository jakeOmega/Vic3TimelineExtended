"""Political movements, journal entries and institutions of a save: save_country_probe.py's --movements, --journal and
--institutions (#1825). Run it through that command; its docstring has the usage.

Built for a balance study of vanilla's Reform or Revolution entry (PR #1824), which wrote three throwaway decoders for
what no mode read: each movement's backing and activism, the variables of a journal entry that belongs to no country,
and each country's institution levels.

Binary saves, raw gamestates and plain-text saves (debug mode) read alike. The names below are the plain-text save's;
the tokens were matched to them on 2026-12-22, a 1909 binary save against a 1900 plain-text one of the same mod.

BINARY LAYOUT (tokens as in save_country_probe.py; figures under 0x0167 are i64 fixed point x 1e5 unless a raw count)

  institutions={ database={ <id>={ } } }              0x4f43 = { 0x05ab = { u32:<id> = { } } }
            institution 0x4f3e   investment 0x52d6 (its level)   country 0x2840
            target 0x006b and growth 0x4f3f only while the level is moving: the level it is heading for, and how far
            it has got (0 to 1; below 0 on the way down).

  political_movement_manager                          0x555f
            country 0x2840   identity={ type= [culture=] [religion=] } 0x00db = { 0x00e1 0x27dd 0x27e3 }   ideology 0x2a0e   character_ideologies 0x5f7a
            start_date 0x0cf8   radicalism 0x2e9e (the game's Activism, 0 to 1)   pops 0x3160   variables 0x0555
            last_failed_civil_war_start_date 0x61b3 (1.1.1 for none)   characters 0x06e3   timed_modifiers 0x333b
            managed_status 0x4efe: suppressed is 0x4efd and promoted (Bolstered) 0x2fbc. The two values were told
            apart by what holds them: in both saves one goes to the radical, labor and nihilist movements (mean activism
            0.31 and 0.32) and the other to the religious, cultural and royalist ones (0.08 and 0.07).
            civil_war 0x4386: the id of the civil war it is raising, held only by an insurrectionary movement.
            No support figure is saved. `backers` and `strength` are worked out from the pops.

  pops                                                0x3160
            workforce 0x2fd5 and dependents 0x573a (raw counts under 0x0167)   location 0x2819 (a state id)
            political_strength 0x5368 (a raw count)   loyalists_and_radicals 0x5559 (a raw count, below 0 for more
            radicals; not read here)
            political_movement_support 0x5f73 = { <movement id> = <workforce that backs it> ... }

  journal_entry_manager                               0x4f0f
            type 0x00e1   country 0x2840, absent on an entry that belongs to no country   active 0x2ab2
            date_added 0x4f0a   baseline_value 0x4f11   goal_value 0x4f15   variables 0x0555   timed_modifiers 0x333b
            progress_bars={ { type= value= } } 0x5ef9 = { { 0x00e1 0x02d2 } }   involved_countries 0x6199
            concluded_journal_entries, beside the database: 0x5517 = { <country id> = { { type 0x00e1  date 0x06b5
            outcome 0x6441  desc 0x05e9 ... } ... } }. `outcome` is printed as saved; `desc`, the key of the text the
            player was shown, says which ending it was.
"""

import json
import re
import struct
from collections import defaultdict
from pathlib import Path

import pa_save_scan as pss
from check_save_history_order import read_gamestate
from save_country_probe import (
    FIXED, KEY_ACTIVE, KEY_DATABASE, KEY_KIND, KEY_OWNER, KEY_VAL, STATE_DB_HDR, country_headers, fixed_text,
    fmt_hours, get, parse_block, read_modifiers, save_date,
)

KINDS = ("movements", "journal", "institutions")
INSTITUTION_DB, JOURNAL_DB, POP_DB = (pss.db_header(k) for k in (0x4F43, 0x4F0F, 0x3160))
KEY_INSTITUTION, KEY_INVESTMENT, KEY_TARGET, KEY_GROWTH = 0x4F3E, 0x52D6, 0x006B, 0x4F3F
KEY_CULTURE, KEY_RELIGION = 0x27DD, 0x27E3
KEY_START, KEY_RADICALISM, KEY_MANAGED, KEY_CIVIL_WAR = 0x0CF8, 0x2E9E, 0x4EFE, 0x4386
MANAGED = {0x4EFD: "suppressed", 0x2FBC: "promoted"}
KEY_ADDED, KEY_BASELINE, KEY_GOAL, KEY_BARS, KEY_INVOLVED = 0x4F0A, 0x4F11, 0x4F15, 0x5EF9, 0x6199
KEY_CONCLUDED, KEY_DATE, KEY_OUTCOME, KEY_DESC, KEY_BAR_VALUE = 0x5517, 0x06B5, 0x6441, 0x05E9, 0x02D2
# A pop's workforce, dependents (each left out at 0) and state, and its backing of movements; a state's owner.
_F64 = rb"\x01\x00\x67\x01(.{8})"
POP_RE = re.compile(rb"(?:\xd5\x2f" + _F64 + rb")?(?:\x3a\x57" + _F64 + rb")?\x19\x28\x01\x00\x14\x00(.{4})", re.S)
POP_STRENGTH_RE = re.compile(rb"\x68\x53" + _F64, re.S)
SUPPORT_RE = re.compile(rb"\x73\x5f\x01\x00\x03\x00((?:\x14\x00.{4}\x01\x00\x67\x01.{8})+)\x04\x00", re.S)
SUPPORT_PAIR = struct.Struct("<2xI4xq")
STATE_OWNER_RE = re.compile(rb"\x14\x00(.{4})\x01\x00\x03\x00\xf3\x27\x01\x00[\x0c\x14]\x00.{4}\x40\x28\x01\x00\x14\x00(.{4})",
                            re.S)
# game/common/defines/00_defines.txt (1.15.3): RADICALISM_AGITATING / PROTESTING / MILITANT_THRESHOLD
STAGES = ((0.75, "militant"), (0.50, "protesting"), (0.25, "agitating"))


def _scalar(items, key, default=None):
    """A record's plain value under `key`: an fx figure as saved (its i64), a token as its number."""
    v = get(items, key)
    return default if v is None or isinstance(v, list) else v[1]


def _figure(items, key):
    raw = _scalar(items, key)
    return None if raw is None else raw / FIXED


def _date(hours):
    return None if not hours or hours < 0 else fmt_hours(hours)


class PoliticsSave:
    """One save's records of one kind: `rows`, {id: record}. A record has `id`, `owner` (a country id or None), `tag`
    ("none" for no owner, "gone" for one with no country block) and the kind's own fields."""

    def __init__(self, path, kind):
        if kind not in KINDS:
            raise ValueError(f"unknown kind {kind!r}")
        self.path, self.kind = Path(path), kind
        self.rows, self.tags, self.warnings, self.concluded = {}, {}, [], []
        self.date, self.format = "?", "binary"
        with open(path, "rb") as handle:
            head = handle.read(4096)
        if pss.is_text_save(head):
            self.format = "text"
            self._read_text()
        else:
            if b"PK\x03\x04" not in head and b"meta_data={" not in head:
                self.format, blob = "gamestate", self.path.read_bytes()
                self.date = pss.blob_date(blob)
            else:
                blob = read_gamestate(path)
                self.date = save_date(path, blob)
            self.tags = {cid: tag for _, cid, tag, _ in country_headers(blob)}
            getattr(self, f"_binary_{kind}")(blob)
        for rec in [*self.rows.values(), *self.concluded]:
            rec["tag"] = "none" if rec["owner"] is None else self.tags.get(rec["owner"], "gone")
        if kind == "journal":
            for rec in self.rows.values():
                rec["involved"] = sorted(self.tags.get(c, "gone") for c in rec["involved"])

    # ---- binary
    def _records(self, blob, header, what):
        return pss.database_records(blob, header, what, self.warnings, fx=True)

    def _binary_institutions(self, blob):
        for rid, items in self._records(blob, INSTITUTION_DB, "institution"):
            self.rows[rid] = _institution(rid, _scalar(items, KEY_OWNER), _scalar(items, KEY_INSTITUTION),
                                          _scalar(items, KEY_INVESTMENT, 0), _scalar(items, KEY_TARGET),
                                          _figure(items, KEY_GROWTH))

    def _binary_movements(self, blob):
        for rid, items in self._records(blob, pss.MOVEMENT_DB_HDR, "political-movement"):
            identity = get(items, KEY_VAL)
            identity = identity if isinstance(identity, list) else []
            managed = _scalar(items, KEY_MANAGED)
            self.rows[rid] = _movement(
                rid, _scalar(items, KEY_OWNER), _scalar(identity, KEY_KIND),
                _scalar(identity, KEY_CULTURE) or _scalar(identity, KEY_RELIGION),
                _figure(items, KEY_RADICALISM), _date(_scalar(items, KEY_START)),
                MANAGED.get(managed, managed if managed is None else f"0x{managed:04x}"),
                _scalar(items, KEY_CIVIL_WAR))
        start, end = blob.find(POP_DB), blob.find(STATE_DB_HDR)
        if start == -1 or end < start:
            self.warnings.append("no pop database before the states'; backers not read")
            return
        owners = {struct.unpack("<I", m.group(1))[0]: struct.unpack("<I", m.group(2))[0]
                  for m in STATE_OWNER_RE.finditer(blob, end)}
        self._add_backers(self._binary_pops(blob, start, end), owners)

    @staticmethod
    def _binary_pops(blob, start, end):
        """(workforce, strength, state, {movement: backers}) for each pop."""
        found = list(POP_RE.finditer(blob, start, end))
        for m, nxt in zip(found, [*(m.start() for m in found[1:]), end]):
            work = struct.unpack("<q", m.group(1))[0] if m.group(1) else 0
            backing = SUPPORT_RE.search(blob, m.end(), nxt)
            pairs = dict(SUPPORT_PAIR.iter_unpack(backing.group(1))) if backing else {}
            strength = POP_STRENGTH_RE.search(blob, m.end(), nxt)
            yield (work, struct.unpack("<q", strength.group(1))[0] if strength else 0,
                   struct.unpack("<I", m.group(3))[0], pairs)

    def _binary_journal(self, blob):
        at = blob.find(JOURNAL_DB)
        if at == -1:
            self.warnings.append("no journal-entry database in the gamestate; journal entries not read")
            return
        manager, _ = parse_block(blob, at, fx=True)
        for key, items in get(manager, KEY_DATABASE) or []:
            if not isinstance(items, list) or not key:
                continue
            bars = [(_scalar(bar, KEY_KIND), _figure(bar, KEY_BAR_VALUE) or 0.0) for _, bar in get(items, KEY_BARS) or []
                    if isinstance(bar, list)]
            involved = get(items, KEY_INVOLVED)
            self.rows[key[1]] = _journal(
                key[1], _scalar(items, KEY_OWNER), _scalar(items, KEY_KIND), bool(_scalar(items, KEY_ACTIVE)),
                _date(_scalar(items, KEY_ADDED)), _figure(items, KEY_BASELINE), _figure(items, KEY_GOAL), bars,
                pss.read_vars(items), pss.read_lists(items), read_modifiers(items),
                [v[1] for _, v in involved] if isinstance(involved, list) else [])
        for key, entries in get(manager, KEY_CONCLUDED) or []:
            for _, item in entries if key and isinstance(entries, list) else []:
                if isinstance(item, list):
                    self.concluded.append(_ending(key[1], _scalar(item, KEY_KIND), _date(_scalar(item, KEY_DATE)),
                                                  _scalar(item, KEY_OUTCOME, 0), _scalar(item, KEY_DESC)))

    # ---- plain text
    def _read_text(self):
        section = {"movements": b"political_movement_manager", "journal": b"journal_entry_manager",
                   "institutions": b"institutions"}[self.kind]
        owners, seen = {}, set()
        blocks_kept = (b"variables", b"identity", b"progress_bars", b"timed_modifiers", b"involved_countries")

        def child(blocks, name):
            return pss.text_child(pss.parse_text(blocks.get(name, "")), name) or []

        with open(self.path, "rb") as handle:
            for name, rid, fields, blocks in pss.text_records(
                    handle, {section, b"country_manager", b"states"}, blocks_kept, (b"concluded_journal_entries",)):
                seen.add(name)
                owner = pss.text_int(fields, "country")
                number = lambda key, f=fields: float(f[key]) if key in f else None  # noqa: E731
                if name == "date":
                    self.date = rid
                elif name == "country_manager":
                    self.tags[rid] = fields.get("definition", "").strip('"')
                elif name == "states":
                    owners[rid] = owner
                elif name == "institutions":
                    self.rows[rid] = _institution(rid, owner, fields.get("institution"),
                                                  pss.text_int(fields, "investment") or 0,
                                                  pss.text_int(fields, "target"), number("growth"))
                elif name == "political_movement_manager":
                    identity = child(blocks, "identity")
                    self.rows[rid] = _movement(rid, owner, pss.text_child(identity, "type"),
                                               pss.text_child(identity, "culture") or pss.text_child(identity, "religion"),
                                               number("radicalism"), fields.get("start_date"),
                                               fields.get("managed_status"), pss.text_int(fields, "civil_war"))
                elif name == "journal_entry_manager" and "type" in fields:
                    bars = [(pss.text_child(bar, "type"), float(pss.text_child(bar, "value") or 0))
                            for _, bar in child(blocks, "progress_bars") if isinstance(bar, list)]
                    timed = pss.text_child(child(blocks, "timed_modifiers"), "modifiers") or []
                    self.rows[rid] = _journal(
                        rid, owner, fields["type"], fields.get("active") == "yes", fields.get("date_added"),
                        number("baseline_value"), number("goal_value"), bars,
                        *pss.read_text_vars(child(blocks, "variables")),
                        sorted(pss.text_child(m, "modifier") or "?" for _, m in timed if isinstance(m, list)),
                        [int(v) for _, v in child(blocks, "involved_countries") if str(v).isdigit()])
                elif name == "concluded_journal_entries":
                    for key, entries in child(blocks, name):
                        for _, item in entries if isinstance(entries, list) else []:
                            if isinstance(item, list):
                                self.concluded.append(_ending(
                                    int(key), pss.text_child(item, "type"), pss.text_child(item, "date"),
                                    int(pss.text_child(item, "outcome") or 0), pss.text_child(item, "desc")))
        if section.decode() not in seen:
            self.warnings.append(f"no {section.decode()} records in the save; {self.kind} not read")
        if self.kind == "movements":
            self._add_backers(_text_pops(self.path), owners)

    # ---- backers
    def _add_backers(self, pops, owners):
        """Each movement's backers (the workforce that supports it) and strength (that share of each pop's political
        strength), each with its share of the owner's total. The game's own Support starts from the strength and adds
        its agitators' popularity, which isn't read here."""
        work, strength = defaultdict(int), defaultdict(float)
        for workforce, power, state, pairs in pops:
            owner = owners.get(state)
            work[owner] += workforce
            strength[owner] += power
            for mid, backers in pairs.items():
                if mid in self.rows:
                    self.rows[mid]["backers"] += backers
                    self.rows[mid]["strength"] += power * backers / workforce if workforce else 0.0
        for rec in self.rows.values():
            rec["backers_share"] = _share(rec["backers"], work.get(rec["owner"], 0))
            rec["strength_share"] = _share(rec["strength"], strength.get(rec["owner"], 0.0))
            rec["strength"] = round(rec["strength"], 1)


def _share(part, whole):
    return round(part / whole, 4) if whole else 0.0


def _text_pops(path):
    """(workforce, strength, state, {movement: backers}) for each pop of a plain-text save, its `pops` section only."""
    inside, support = False, False
    work = power = 0
    state, pairs = None, {}
    with open(path, "rb", buffering=16 * 1024 * 1024) as handle:
        for line in handle:
            if not inside:
                inside = line == b"pops={\n"
            elif support:
                if line == b"\t}\n":
                    support = False
                else:
                    mid, _, backers = line.strip().partition(b"=")
                    pairs[int(mid)] = int(backers)
            elif line.startswith(b"\tworkforce="):
                work = int(line[11:])
            elif line.startswith(b"\tlocation="):
                state = int(line[10:])
            elif line.startswith(b"\tpolitical_strength="):
                power = float(line[20:])
            elif line == b"\tpolitical_movement_support={\n":
                support = True
            elif line == b"}\n":
                if state is None:   # the section's own closing brace, not a pop's
                    return
                yield work, power, state, pairs
                work = power = 0
                state, pairs = None, {}


def _institution(rid, owner, name, level, target, progress):
    return {"id": rid, "owner": owner, "type": name, "level": level, "target": target,
            "progress": None if progress is None else round(progress, 3)}


def _movement(rid, owner, name, people, activism, since, managed, civil_war):
    activism = round(activism or 0.0, 4)
    stage = next((label for floor, label in STAGES if activism >= floor), "passive")
    return {"id": rid, "owner": owner, "type": name, "of": people, "activism": activism, "stage": stage,
            "since": since,
            "managed": managed, "civil_war": civil_war, "backers": 0, "backers_share": 0.0, "strength": 0.0,
            "strength_share": 0.0}


def _journal(rid, owner, name, active, added, baseline, goal, bars, variables, lists, modifiers, involved):
    return {"id": rid, "owner": owner, "type": name, "active": active, "added": added, "baseline": baseline or 0.0,
            "goal": goal or 0.0, "bars": {k: v for k, v in bars}, "vars": variables, "lists": lists,
            "modifiers": modifiers, "involved": involved}


def _ending(owner, name, date, outcome, desc):
    return {"owner": owner, "type": name, "date": date, "outcome": outcome, "desc": desc}


# ---------------------------------------------------------------- filters and printing
class PoliticsFilters:
    """--owner (a tag, repeatable; `none` for a journal entry of no country), --type (a regex over movement types or
    institutions; --journal's own argument for journal entries) and --var (journal entries: over the variables and
    lists printed)."""

    def __init__(self, owners=(), type_re=None, var=None):
        self.owners = set(owners)
        self.type = re.compile(type_re) if type_re else None
        self.var = re.compile(var) if var else None

    def as_dict(self):
        return {"owner": sorted(self.owners), "type": self.type.pattern if self.type else None,
                "var": self.var.pattern if self.var else None}

    def wants(self, rec):
        return (not self.owners or rec["tag"] in self.owners) and (not self.type or bool(self.type.search(rec["type"] or "")))

    def trim(self, rec):
        if not self.var or "vars" not in rec:
            return rec
        return {**rec, **{part: {k: v for k, v in rec[part].items() if self.var.search(k)} for part in ("vars", "lists")}}


def select(save, filters):
    """(the records shown, how many inactive journal entries were left out), in print order. Every country holds an
    inactive record for each entry it could ever take, so those are only counted, unless they belong to no country or
    hold a variable."""
    recs = [filters.trim(r) for r in save.rows.values() if filters.wants(r)]
    quiet = 0
    if save.kind == "journal":
        kept = [r for r in recs if r["active"] or r["owner"] is None or r["vars"] or r["lists"]]
        quiet, recs = len(recs) - len(kept), kept
    if save.kind == "movements":
        return sorted(recs, key=lambda r: (r["tag"], -r["activism"], r["type"] or "", r["id"])), quiet
    return sorted(recs, key=lambda r: (r["tag"], r["type"] or "", r["id"])), quiet


def _percent(x):
    return f"{100 * x:.1f}%"


def facts(rec, kind):
    """{column: text} of one record: a table's row, and what --diff compares."""
    if kind == "institutions":
        moving = rec["target"] is not None and rec["target"] != rec["level"]
        return {"level": str(rec["level"]), "moving to": str(rec["target"]) if moving else "-"}
    if kind == "movements":
        return {"of": rec["of"] or "-", "activism": _percent(rec["activism"]), "stage": rec["stage"],
                "backers": str(rec["backers"]),
                "of workforce": _percent(rec["backers_share"]), "of strength": _percent(rec["strength_share"]),
                "status": rec["managed"] or "-", "insurrectionary": "yes" if rec["civil_war"] is not None else "-",
                "since": rec["since"] or "-"}
    out = {"active": "yes" if rec["active"] else "no", "added": rec["added"] or "-"}
    if rec["goal"] or rec["baseline"]:
        out["baseline, goal"] = f"{fixed_text(rec['baseline'])}, {fixed_text(rec['goal'])}"
    out.update({f"bar {k}": fixed_text(v) for k, v in rec["bars"].items()})
    out.update({f"modifier {name}": "yes" for name in rec["modifiers"]})
    if rec["involved"]:
        out["involved"] = " ".join(rec["involved"])
    out.update({k: fixed_text(v) if isinstance(v, float) else str(v) for k, v in sorted(rec["vars"].items())})
    out.update({f"list {k}": " ".join(map(str, v)) or "(empty)" for k, v in sorted(rec["lists"].items())})
    return out


def title(rec, kind):
    owner = {"none": "no country"}.get(rec["tag"], rec["tag"])
    return f"{owner} {rec['type']}" + ("" if kind == "institutions" else f" #{rec['id']}")


def key(rec, kind):
    return rec["tag"], rec["type"], None if kind == "institutions" else rec["id"]


def ending_text(e):
    return f"{e['date'] or '?'}  {e['tag']}  {e['type']}  outcome {e['outcome']}  {e['desc'] or ''}".rstrip()


def report(path, kind, filters, as_json=False):
    save = PoliticsSave(path, kind)
    recs, quiet = select(save, filters)
    ended = [e for e in save.concluded if filters.wants(e)]
    if as_json:
        out = {"save": str(path), "format": save.format, "date": save.date, "kind": kind, "filters": filters.as_dict(),
               "warnings": save.warnings, "in_save": len(save.rows), kind: recs}
        if kind == "journal":
            out.update(inactive_left_out=quiet, concluded=ended)
        print(json.dumps(out, indent=1))
        return
    print(f"{path}  [{save.date}]  {len(save.rows)} {'journal entries' if kind == 'journal' else kind}, {len(recs)} shown"
          + (f" ({quiet} inactive with no variables left out)" if quiet else ""))
    for warning in save.warnings:
        print(f"  WARNING: {warning}")
    if kind != "journal":
        if recs:
            columns = list(facts(recs[0], kind))
            print(pss.table(["owner", "type", *columns],
                            [[r["tag"], r["type"] or "-", *facts(r, kind).values()] for r in recs]))
        return
    for rec in recs:
        print("\n".join([f"  {title(rec, kind)}", *(f"    {k} = {v}" for k, v in facts(rec, kind).items())]))
    if ended:
        print(f"  concluded ({len(ended)}):")
        print("\n".join(f"    {ending_text(e)}" for e in ended))


def diff(before, after, kind, filters):
    """What changed on each record that matches in either save; an institution is followed by country and name, a
    movement and a journal entry by id (an id given to another type or country reads as one gone and one new)."""
    a, z = PoliticsSave(before, kind), PoliticsSave(after, kind)
    print(f"BEFORE {before}  [{a.date}]\nAFTER  {after}  [{z.date}]\n")
    for label, save in (("BEFORE", a), ("AFTER", z)):
        for warning in save.warnings:
            print(f"WARNING ({label}): {warning}\n")

    def keyed(save):
        # an entry a filter leaves out as inactive still counts as there, so it isn't reported as gone
        return {key(r, kind): filters.trim(r) for r in save.rows.values() if filters.wants(r)}

    p, q = keyed(a), keyed(z)
    shown = {key(r, kind) for save in (a, z) for r in select(save, filters)[0]}
    changed = gone = new = 0
    for k in sorted(shown, key=lambda k: (k[0], k[1] or "", k[2] or 0)):
        old, now = p.get(k), q.get(k)
        if now is None or old is None:
            gone, new = gone + (now is None), new + (old is None)
            print(f"== {title(old or now, kind)}: {'gone' if now is None else 'new'}")
            if now is not None:
                print("\n".join(f"     {n} = {v}" for n, v in facts(now, kind).items()))
            continue
        was, now_facts = facts(old, kind), facts(now, kind)
        lines = [f"     {n}: {was.get(n, '-')} -> {now_facts.get(n, '-')}" for n in {**was, **now_facts}
                 if was.get(n, "-") != now_facts.get(n, "-")]
        if lines:
            changed += 1
            print("\n".join([f"== {title(now, kind)}", *lines]))
    known = {(e["tag"], e["type"], e["date"]) for e in a.concluded}
    ended = [e for e in z.concluded if filters.wants(e) and (e["tag"], e["type"], e["date"]) not in known]
    if ended:
        print(f"concluded since ({len(ended)}):\n" + "\n".join(f"     {ending_text(e)}" for e in ended))
    print(f"\n{len(shown)} {'journal entries' if kind == 'journal' else kind} compared: {changed} changed, {gone} gone, "
          f"{new} new")
