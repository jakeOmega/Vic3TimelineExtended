"""Audit for a good whose consumers unlock before anything can make it (#2363).

Arcologies (Advanced Structural Engineering, era 10) took Advanced Materials,
whose fabricator comes with Modern Material Science in era 11. A country that
picked the method ran short of an input almost nobody could make (#2344 fixed
that one by hand, and `test_advanced_materials_era.py` holds that one good).
This audit asks the same of every good.

The check
---------
For every good, the audit works out two things, in technology eras:

- **When it can first be made.** The earliest era at which an *open* producer
  unlocks: a production method with a positive `goods_output_<good>_add`, in a
  building any country can put up. A company's flagship, a `unique = yes` or
  `buildable = no` building and a building only script places (its `potential`
  asks for itself with `has_building`) are not open: one company or one
  country has them, so the market at large cannot count on them.
- **When each consumer unlocks.** A production method with a positive
  `goods_input_<good>_add`, in the earliest of its buildings; a combat unit
  type, a mobilization option, a ship type, or a ship modification (in the
  earliest ship type that lists it).

A building in `PASS_THROUGH` (the Strategic Reserve Hub, which buys a good in
and sells it back later) is neither a producer nor a consumer. A consumer whose
own block asks the market for the good (`mg:<good>` in its `possible`, as the
Appliances mobilization option does with `market_goods_sell_orders > 0`) cannot
be switched on before the good is sold, and is not a consumer of it here.

A consumer whose era is earlier than the good's is flagged (`early_consumer`).
A good with consumers and no open producer at all is flagged once per consumer
too (`no_open_producer`).

Eras, and what is left out
--------------------------
An unlock era is a lower bound, the latest era among the gates the audit can
read, with era 1 for a thing no gate holds:

- `unlocking_technologies` of the block itself (every listed technology), and
  the `has_technology_researched` and `has_law` lines of its `possible`;
- for a production method, its building's `unlocking_technologies`, or the
  `has_technology_researched` and `has_law` lines of the building's
  `potential` and `possible` (an `OR` counts as its earliest branch, and a
  negated block as nothing);
- `unlocking_laws` (the earliest of the laws, each by its own technologies);
- `unlocking_production_methods` (the earliest of those methods the same
  building offers);
- for a company flagship, the earliest company that lists it, by the
  technologies its `attainable` and `potential` ask for.

Era is the grain, as in #2363: a consumer and a producer of one era pass, even
where the consumer's technology comes first inside the era.

A consumer is **not judged** where the audit cannot read its real gate: a
method behind `unlocking_principles`, `unlocking_identity`,
`unlocking_company_categories`, `unlocking_religions` or
`unlocking_geographic_regions`, an option behind `unlocking_principles`, and a
method of a building that is not open and shows no technology anywhere (a
monument, a script-placed megastructure). Those that would otherwise be
flagged are listed in the report's "Not judged" section, never counted.

Whether a producer is in the consumer's *market* is a fact of a running game,
not of the files. The audit answers the question the files can: whether any
country could be making the good by then.

A flag is **mod-relevant** when the mod defines the consumer, one of the
buildings it is flagged in, or the good. The rest (vanilla's own ordering) are
listed for information and never fail.

Suppression
-----------
A trailing `# REVIEWED YYYY-MM-DD (good_unlock_order): why` comment on the
consumer's opening line in the mod's file (the production method, unit type,
mobilization option, ship type or ship modification). It covers every good
that consumer is flagged for. A tagged comment that suppresses nothing is a
stale tag and fails `--strict`.

Data source
-----------
Merged vanilla + mod data: the server's ModState on a reload; from the command
line a small ModState of its own, with vanilla from the committed
`vanilla_parsed/` snapshot, so it needs no game install and runs in CI.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass, field

from audit_common import AuditResult as _AuditResult
from audit_common import StaleTag, cli_main, parse_reviewed, summary, write_text
from roster_membership_audit import scan_dir

# ModState entity type -> directory under common/.
ENTITY_TYPES = {
    "Buildings": "buildings",
    "PM Groups": "production_method_groups",
    "PMs": "production_methods",
    "Goods": "goods",
    "Technologies": "technology/technologies",
    "Laws": "laws",
    "Company Types": "company_types",
    "Combat Unit Types": "combat_unit_types",
    "Mobilization Options": "mobilization_options",
    "Ship Types": "ship_types",
    "Ship Modifications": "ship_modifications",
}
# The consumers that are not production methods: entity type -> what a flag calls it.
OTHER_CONSUMERS = {
    "Combat Unit Types": "combat unit",
    "Mobilization Options": "mobilization option",
    "Ship Types": "ship type",
    "Ship Modifications": "ship modification",
}
CONSUMER_TYPES = ("PMs",) + tuple(OTHER_CONSUMERS)

CHECK = "good_unlock_order"
REPORT_PATH = os.path.join("docs", "engine", "good_unlock_order_report.md")
KIND_ORDER = ("early_consumer", "no_open_producer")

# Buildings whose goods lines are neither production nor use: the Strategic
# Reserve Hub buys a good into the reserve and puts it back on the market later.
PASS_THROUGH = frozenset({"building_strategic_reserve_hub"})
# The building group of company flagships (vanilla's and the mod's).
FLAGSHIP_GROUP = "bg_company_buildings"
# Gates the files do not date: a consumer behind one is not judged.
OPAQUE_GATES = (
    "unlocking_principles", "unlocking_identity", "unlocking_company_categories",
    "unlocking_religions", "unlocking_geographic_regions",
)
_NEGATIONS = frozenset({"NOT", "NOR", "NAND"})
_INPUT = re.compile(r"goods_input_(\w+)_add")
_OUTPUT = re.compile(r"goods_output_(\w+)_add")
_OPERATORS = ("=", "?=", ">=", "<=", ">", "<", "!=", "==")


def _unwrap(value):
    while isinstance(value, tuple) and len(value) == 2 and value[0] in _OPERATORS:
        value = value[1]
    return value


def _names(value) -> list[str]:
    v = _unwrap(value)
    if v is None:
        return []
    if isinstance(v, list):
        return [str(_unwrap(x)) for x in v if not isinstance(_unwrap(x), (dict, list))]
    if isinstance(v, dict):
        return []
    return [str(v)]


def _bodies(data) -> dict:
    return {name: body for name, raw in (data or {}).items()
            if isinstance(body := _unwrap(raw), dict)}


def _is(body: dict, key: str, want: str) -> bool:
    return str(_unwrap(body.get(key))).strip('"') == want


def _goods(block, pattern: re.Pattern, into: dict) -> None:
    """Sum every `goods_input_<good>_add` / `goods_output_<good>_add` under a
    block, at any depth. A value that is not a number counts as positive."""
    block = _unwrap(block)
    if isinstance(block, list):
        for item in block:
            _goods(item, pattern, into)
    elif isinstance(block, dict):
        for key, value in block.items():
            m = pattern.fullmatch(key) if isinstance(key, str) else None
            if not m:
                _goods(value, pattern, into)
                continue
            for item in value if isinstance(value, list) else [value]:
                try:
                    amount = float(_unwrap(item))
                except (TypeError, ValueError):
                    amount = 1.0
                into[m.group(1)] = into.get(m.group(1), 0.0) + amount


def _positive(block, pattern: re.Pattern) -> list[str]:
    found: dict = {}
    _goods(block, pattern, found)
    return sorted(g for g, amount in found.items() if amount > 0)


def _mentions(block, key: str) -> bool:
    block = _unwrap(block)
    if isinstance(block, list):
        return any(_mentions(item, key) for item in block)
    if isinstance(block, dict):
        return any(k == key or _mentions(v, key) for k, v in block.items())
    return False


@dataclass(frozen=True)
class Gate:
    """A lower bound on when something unlocks. `era` is None when no gate was
    read; `opaque` when a gate the files do not date stands in front of it."""

    era: int | None = None
    opaque: bool = False

    @property
    def floor(self) -> int:
        return self.era or 1


def _latest(*eras: int | None) -> int | None:
    known = [e for e in eras if e is not None]
    return max(known) if known else None


class Eras:
    """Unlock eras over one merged data set."""

    def __init__(self, data: dict):
        self.buildings = _bodies(data.get("Buildings"))
        self.pms = _bodies(data.get("PMs"))
        self.laws = _bodies(data.get("Laws"))
        self.ship_types = _bodies(data.get("Ship Types"))
        groups = _bodies(data.get("PM Groups"))
        self.tech_era: dict[str, int] = {}
        for name, body in _bodies(data.get("Technologies")).items():
            m = re.fullmatch(r"era_(\d+)", str(_unwrap(body.get("era"))))
            if m:
                self.tech_era[name] = int(m.group(1))
        # Building -> its production methods, and the reverse.
        self.building_pms: dict[str, list[str]] = {}
        self.pm_buildings: dict[str, list[str]] = {}
        for name, body in self.buildings.items():
            pms: list[str] = []
            for group in _names(body.get("production_method_groups")):
                pms += _names(groups.get(group, {}).get("production_methods"))
            self.building_pms[name] = pms
            for pm in dict.fromkeys(pms):
                self.pm_buildings.setdefault(pm, []).append(name)
        # Flagship -> the companies that list it.
        self.flagship_companies: dict[str, list[dict]] = {}
        for body in _bodies(data.get("Company Types")).values():
            for building in _names(body.get("building_types")):
                if self.is_flagship(building):
                    self.flagship_companies.setdefault(building, []).append(body)
        # Ship modification -> the ship types that list it in a slot.
        self.mod_ships: dict[str, list[str]] = {}
        for name, body in self.ship_types.items():
            slots = _unwrap(body.get("modifications"))
            for mods in (slots.values() if isinstance(slots, dict) else ()):
                for mod in _names(mods):
                    self.mod_ships.setdefault(mod, []).append(name)
        self._building_gate: dict[str, Gate] = {}

    # -- single gates -------------------------------------------------------

    def techs(self, body: dict) -> int | None:
        """The latest era among a block's `unlocking_technologies`."""
        return _latest(*(self.tech_era.get(t) for t in _names(body.get("unlocking_technologies"))))

    def trigger(self, block) -> int | None:
        """The era a trigger block's `has_technology_researched` and `has_law` lines imply:
        every line of an AND, the earliest branch of an OR (none if a branch
        asks for no technology), nothing from a negated block."""
        block = _unwrap(block)
        if isinstance(block, list):
            return _latest(*(self.trigger(item) for item in block))
        if not isinstance(block, dict):
            return None
        eras: list[int | None] = []
        for key, value in block.items():
            if key in _NEGATIONS:
                continue
            if key == "has_technology_researched":
                eras += [self.tech_era.get(t) for t in _names(value)]
            elif key == "has_law":
                eras += [self.law(name.removeprefix("law_type:")) for name in _names(value)]
            elif key == "OR":
                branches = []
                for sub_key, sub in (_unwrap(value) or {}).items() if isinstance(_unwrap(value), dict) else ():
                    for item in sub if isinstance(sub, list) else [sub]:
                        branches.append(self.trigger({sub_key: item}))
                if branches and all(b is not None for b in branches):
                    eras.append(min(branches))
            else:
                eras.append(self.trigger(value))
        return _latest(*eras)

    def law(self, name: str) -> int:
        return self.techs(self.laws.get(name, {})) or 1

    # -- buildings ----------------------------------------------------------

    def is_flagship(self, building: str) -> bool:
        body = self.buildings.get(building, {})
        return _is(body, "building_group", FLAGSHIP_GROUP) or _mentions(body.get("potential"), "has_company")

    def is_open(self, building: str) -> bool:
        """Whether any country can put the building up, given the technology."""
        body = self.buildings.get(building, {})
        potential = _unwrap(body.get("potential"))
        script_placed = isinstance(potential, dict) and building in _names(potential.get("has_building"))
        return not (_is(body, "buildable", "no") or _is(body, "unique", "yes")
                    or self.is_flagship(building) or script_placed)

    def building(self, name: str) -> Gate:
        if name not in self._building_gate:
            body = self.buildings.get(name, {})
            era = _latest(self.techs(body), self.trigger(body.get("potential")),
                          self.trigger(body.get("possible")))
            if self.is_flagship(name):
                companies = [_latest(self.trigger(c.get("attainable")), self.trigger(c.get("potential")))
                             for c in self.flagship_companies.get(name, [])]
                if companies and all(c is not None for c in companies):
                    era = _latest(era, min(companies))
            self._building_gate[name] = Gate(era, opaque=era is None and not self.is_open(name))
        return self._building_gate[name]

    # -- consumers ----------------------------------------------------------

    def pm_in(self, pm: str, building: str, _seen: frozenset = frozenset()) -> Gate:
        """A production method's gate in one building."""
        body = self.pms.get(pm, {})
        own = self.techs(body)
        laws = _names(body.get("unlocking_laws"))
        if laws:
            own = _latest(own, min(self.law(law) for law in laws))
        needs = [p for p in _names(body.get("unlocking_production_methods"))
                 if p in self.building_pms.get(building, ()) and p not in _seen and p != pm]
        if needs:
            own = _latest(own, min(self.pm_in(p, building, _seen | {pm}).floor for p in needs))
        site = self.building(building)
        era = _latest(own, site.era)
        return Gate(era, opaque=any(k in body for k in OPAQUE_GATES) or (own is None and site.opaque))

    def other(self, entity_type: str, name: str, body: dict) -> list[tuple[Gate, str]]:
        """[(gate, where)] for a consumer that is not a production method."""
        gate = Gate(_latest(self.techs(body), self.trigger(body.get("possible"))),
                    opaque=any(k in body for k in OPAQUE_GATES))
        if entity_type != "Ship Modifications":
            return [(gate, "")]
        ships = self.mod_ships.get(name, [])
        return [(Gate(_latest(gate.era, self.techs(self.ship_types[s])), gate.opaque), s) for s in ships]


@dataclass
class Flag:
    kind: str
    good: str
    consumer: str
    what: str
    """"production method", "combat unit", ..."""
    era: int
    producer_era: int | None
    where: list[str] = field(default_factory=list)
    """The buildings (or ship types) it is early in, earliest first."""
    producer: str = ""
    """The earliest open producer, `pm in building`."""
    mod_relevant: bool = True
    file: str | None = None
    line: int | None = None
    exemption: dict | None = None

    @property
    def message(self) -> str:
        site = f" in {', '.join(f'`{w}`' for w in self.where[:3])}" if self.where else ""
        more = f" and {len(self.where) - 3} more" if len(self.where) > 3 else ""
        if self.kind == "no_open_producer":
            return (f"{self.what} `{self.consumer}`{site}{more} takes `{self.good}` from era {self.era}, "
                    f"and no building any country can put up makes it")
        return (f"{self.what} `{self.consumer}`{site}{more} takes `{self.good}` from era {self.era}; "
                f"the first open producer comes in era {self.producer_era} ({self.producer})")


@dataclass
class AuditResult(_AuditResult):
    goods_checked: int = 0
    consumers_checked: int = 0
    not_judged: list = field(default_factory=list)
    """(good, consumer, why) for a consumer that would be flagged but sits
    behind a gate the files do not date."""
    producer_eras: dict = field(default_factory=dict)
    """good -> (era, "pm in building") of its earliest open producer."""

    @property
    def failing(self) -> list:
        """What `--strict` fails on: a mod-relevant flag with no exemption (a
        vanilla-only flag never counts) and a stale tag."""
        return [f for f in self.unreviewed if f.mod_relevant] + list(self.stale)


def scan_openers(mod_path: str) -> dict:
    """{entity type: {name: [Opener]}} for the mod's files of the consumer
    types, the buildings and the goods."""
    out: dict = {}
    for entity_type in CONSUMER_TYPES + ("Buildings", "Goods"):
        by_name: dict = {}
        for opener in scan_dir(mod_path, os.path.join("common", ENTITY_TYPES[entity_type])):
            by_name.setdefault(opener.name, []).append(opener)
        out[entity_type] = by_name
    return out


def check(data: dict, openers: dict | None = None) -> AuditResult:
    """Run the check over `{entity type: parsed data}`. `openers` is
    `scan_openers`'s result; without it every flag is mod-relevant and none
    can be suppressed."""
    eras = Eras(data)
    result = AuditResult()

    # The earliest open producer of each good.
    for building, pms in eras.building_pms.items():
        if building in PASS_THROUGH or not eras.is_open(building):
            continue
        for pm in dict.fromkeys(pms):
            made = _positive(eras.pms.get(pm), _OUTPUT)
            if not made:
                continue
            era = eras.pm_in(pm, building).floor
            for good in made:
                best = result.producer_eras.get(good)
                if best is None or (era, f"`{pm}` in `{building}`") < best:
                    result.producer_eras[good] = (era, f"`{pm}` in `{building}`")

    # Every consumer: (entity type, name, what, good) -> [(gate, where)].
    consumers: dict = {}
    for pm, body in eras.pms.items():
        for good in _positive(body, _INPUT):
            consumers[("PMs", pm, "production method", good)] = [
                (eras.pm_in(pm, b), b) for b in eras.pm_buildings.get(pm, []) if b not in PASS_THROUGH]
    for entity_type, what in OTHER_CONSUMERS.items():
        for name, body in _bodies(data.get(entity_type)).items():
            for good in _positive(body, _INPUT):
                if not _mentions(body.get("possible"), f"mg:{good}"):
                    consumers[(entity_type, name, what, good)] = eras.other(entity_type, name, body)

    openers = openers or {}
    mod_goods = openers.get("Goods")
    used: set[int] = set()
    for (entity_type, name, what, good), sites in sorted(consumers.items(), key=lambda kv: (kv[0][3], kv[0][1])):
        if not sites:
            continue  # a method no building offers, a module no ship lists: roster_membership_audit's
        result.consumers_checked += 1
        made = result.producer_eras.get(good)
        producer_era = made[0] if made else None
        early = sorted(((gate, where) for gate, where in sites
                        if producer_era is None or gate.floor < producer_era),
                       key=lambda pair: (pair[0].floor, pair[1]))
        if not early:
            continue
        judged = [(gate, where) for gate, where in early if not gate.opaque]
        if not judged:
            result.not_judged.append((good, name, early[0][0].floor, producer_era))
            continue
        own = openers.get(entity_type, {}).get(name, [])
        flag = Flag(
            "early_consumer" if made else "no_open_producer", good, name, what,
            judged[0][0].floor, producer_era, [where for _gate, where in judged if where],
            made[1] if made else "",
        )
        if openers:
            flag.mod_relevant = bool(
                own or (mod_goods and good in mod_goods)
                or (entity_type == "PMs" and any(w in openers["Buildings"] for w in flag.where)))
        if own:
            flag.file, flag.line = own[0].file, own[0].line
            for opener in own:
                reviewed = parse_reviewed(opener.comment, (CHECK,))
                if reviewed:
                    flag.exemption = reviewed
                    used.add(id(opener))
                    break
        result.flags.append(flag)

    result.goods_checked = len({key[3] for key in consumers})
    for entity_type in CONSUMER_TYPES:
        for group in openers.get(entity_type, {}).values():
            for opener in group:
                if parse_reviewed(opener.comment, (CHECK,)) and id(opener) not in used:
                    result.stale.append(StaleTag(opener.file, opener.line, CHECK))
    return result


def load_state(mod_path: str, vanilla_data: dict | None = None):
    """A ModState holding only the entity types this audit reads: vanilla from
    `vanilla_data` (default: the committed `vanilla_parsed/` snapshot), the mod
    from `mod_path`."""
    from mod_state import ModState

    if vanilla_data is None:
        import json

        import vanilla_parsed

        snap_dir = os.path.join(mod_path, "vanilla_parsed")
        manifest = vanilla_parsed.read_manifest(snap_dir) or {}
        vanilla_data = {}
        for et in ENTITY_TYPES:
            info = manifest.get("entity_types", {}).get(et)
            if not info:
                continue
            with open(os.path.join(snap_dir, info["file"]), "r", encoding="utf-8") as fh:
                vanilla_data[et] = vanilla_parsed.decode(json.load(fh))
    base = {et: "" for et in ENTITY_TYPES}
    mod = {et: os.path.join(mod_path, "common", d) for et, d in ENTITY_TYPES.items()}
    return ModState(base, mod, vanilla_data=vanilla_data)


def audit(mod_state=None, mod_path: str | None = None) -> AuditResult:
    if mod_path is None:
        from path_constants import mod_path as _default
        mod_path = _default
    if mod_state is None:
        mod_state = load_state(mod_path)
    data = {et: mod_state.get_data(et) or {} for et in ENTITY_TYPES}
    return check(data, scan_openers(mod_path))


# ---------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------


def render_report(result: AuditResult) -> str:
    mod_flags = [f for f in result.flags if f.mod_relevant]
    unrev = [f for f in mod_flags if not f.exemption]
    exemp = [f for f in mod_flags if f.exemption]
    vanilla = [f for f in result.flags if not f.mod_relevant]
    out = [
        "# Good unlock order audit report",
        "",
        "Auto-generated by `good_unlock_order_audit.py` on every full",
        "`POST /reload` of the mod state server. Do not hand-edit.",
        "",
        "Flagged: a production method, combat unit, mobilization option, ship",
        "type or ship modification that takes a good and unlocks in an earlier",
        "technology era than the first *open* producer of that good (a method",
        "that outputs it in a building any country can put up; a company",
        "flagship, a unique or unbuildable building and a script-placed one do",
        "not count). `no_open_producer`: nothing open makes the good at all.",
        "",
        "Fix: move the consumer's technology later, give it another input, or",
        "bring a producer earlier. Suppress an intended case with a trailing",
        f"`# REVIEWED YYYY-MM-DD ({CHECK}): why` on the consumer's opening line.",
        "",
        "## Unreviewed Flags",
        "",
    ]
    if not unrev:
        out += ["_None._", ""]
    for kind in KIND_ORDER:
        rows = [f for f in unrev if f.kind == kind]
        if not rows:
            continue
        out += [f"### {kind}", ""]
        for f in rows:
            where = f" ({f.file}:{f.line})" if f.file else ""
            out.append(f"- {f.message}{where}")
        out.append("")

    out += ["## Reviewed Exemptions", ""]
    if not exemp:
        out += ["_None._", ""]
    else:
        # No line numbers: an edit above one would otherwise churn the report.
        for f in exemp:
            out.append(f"- `{f.file}`: {f.message} — **{f.exemption['date']}**: {f.exemption['rationale']}")
        out.append("")

    if result.stale:
        out += ["## Stale tags", "",
                f"A `({CHECK})` comment where nothing is flagged any more. Remove it.", ""]
        out += [f"- `{t.file}:{t.line}`" for t in result.stale]
        out.append("")

    out += [
        "## Vanilla-only (informational)", "",
        "The consumer, its buildings and the good are all vanilla's. Not counted.", "",
    ]
    out += [f"- {f.message}" for f in vanilla] or ["_None._"]
    out += [
        "", "## Not judged", "",
        "Earlier than the good's first open producer by the gates the audit can",
        "read, but behind one it cannot date (a principle, a bloc identity, a",
        "company category, a monument or script-placed building). Not counted.",
        "Each good is followed by the era of its first open producer.", "",
    ]
    by_consumer: dict = {}
    for good, name, _era, producer in result.not_judged:
        by_consumer.setdefault(name, []).append(f"`{good}` (era {producer})" if producer else f"`{good}` (none)")
    out += [f"- `{name}`: {', '.join(goods)}" for name, goods in sorted(by_consumer.items())] or ["_None._"]
    out += [
        "", "## Coverage", "",
        f"- goods with a consumer: {result.goods_checked}",
        f"- consumer and good pairs checked: {result.consumers_checked}",
        f"- total flags: {len(result.flags)}",
        f"- mod-relevant unreviewed: {len(unrev)}",
        f"- mod-relevant exempted: {len(exemp)}",
        f"- vanilla-only: {len(vanilla)}",
        f"- not judged: {len(result.not_judged)}",
    ]
    if result.stale:
        out.append(f"- stale tags: {len(result.stale)}")
    out += ["", "## First open producer of each good", "", "| Good | Era | Producer |", "|---|---|---|"]
    out += [f"| `{good}` | {era} | {producer} |" for good, (era, producer) in sorted(result.producer_eras.items())]
    return "\n".join(out) + "\n"


def regenerate(mod_state=None) -> dict:
    """POST_LOAD_AUDITS hook: run the audit and write the report."""
    from path_constants import mod_path
    result = audit(mod_state, mod_path=mod_path)
    write_text(os.path.join(mod_path, REPORT_PATH), render_report(result))
    return summary(
        result,
        # A vanilla-only flag is information; a stale tag fails like a flag.
        unreviewed=len(result.failing),
        vanilla_only=sum(1 for f in result.flags if not f.mod_relevant),
        not_judged=len(result.not_judged),
        goods_checked=result.goods_checked,
        consumers_checked=result.consumers_checked,
    )


def main(argv=None, mod_path: str | None = None) -> int:
    """Print the report. With `--strict` (CI), exit 1 on a mod-relevant flag
    without a `# REVIEWED ...` exemption, or a stale tag."""
    if mod_path is None:
        from path_constants import mod_path
    return cli_main(lambda args: audit(mod_path=mod_path), lambda result, args: render_report(result),
                    argv=argv, description=__doc__.splitlines()[0],
                    strict_help="CI mode: exit 1 on an unreviewed mod-relevant flag or a stale tag.")


if __name__ == "__main__":
    raise SystemExit(main())
