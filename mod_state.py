import copy
import logging
import os
from collections import defaultdict

from paradox_file_parser import ParadoxFileParser

# Parse/load diagnostics go through the logger rather than print() so the
# mod_state_server can route them into its console+file handlers (it attaches
# them to the "mod_state" logger at import time). CLI callers that want the
# per-file progress chatter can enable DEBUG on this logger.
logger = logging.getLogger(__name__)


def split_loc_line(line):
    r"""Return (key, value, trailing) for one Paradox localization line, or None.

    Accepts ` key:0 "value"`, ` key: "value"` and unindented forms. Returns
    None for blank lines, comment lines (first non-blank character `#`,
    indented or not), the `l_english:` header and any other line without a
    quoted value, lines whose key contains whitespace, and a quoted value
    that never closes (malformed). `value` is the exact source text between
    the opening quote and the first closing quote that is not escaped — a
    backslash escapes the character after it, so `\"` and `\n` are kept as
    written. `trailing` is everything after that closing quote (where
    `# REVIEWED ...` suppression comments live), without the line break. The
    old rule cut at the second `"` on the line, so `"He said \"go\""` read
    back as a lone backslash.
    """
    stripped = line.lstrip()
    if not stripped or stripped.startswith("#") or ":" not in stripped:
        return None
    key, rest = stripped.split(":", 1)
    key = key.strip()
    if not key or any(c.isspace() for c in key):
        return None
    start = rest.find('"')
    if start == -1:
        return None
    i = start + 1
    n = len(rest)
    while i < n:
        c = rest[i]
        if c == "\\":
            i += 2
            continue
        if c == '"':
            return key, rest[start + 1 : i], rest[i + 1 :].rstrip("\r\n")
        i += 1
    return None


def parse_loc_line(line):
    """Return (key, stripped value) for one localization line, or None — the
    rule ModState.add_localization and the server's loc parsers use. See
    split_loc_line for the line grammar."""
    parsed = split_loc_line(line)
    if parsed is None:
        return None
    key, value, _trailing = parsed
    return key, value.strip()


def iter_loc_lines(text):
    """Yield (key, value) for every parseable line of a loc file's text,
    using the same rule as ModState.add_localization (parse_loc_line)."""
    for line in text.splitlines():
        parsed = parse_loc_line(line)
        if parsed is not None:
            yield parsed


def iter_script_files(dir_path):
    """Yield the path of every `.txt` script file ModState parses under
    `dir_path`, recursing into subdirectories (e.g. events/), in sorted name
    order. Entries whose name starts with `_` (files or directories) and `.md`
    files are skipped. Sorted so the load order — and so the key order of the
    parsed data — is the same on every filesystem (`os.listdir` returns hash
    order on ext4); vanilla_parsed relies on this to build byte-identical
    snapshots on any machine."""
    for file_name in sorted(os.listdir(dir_path)):
        if file_name.startswith("_") or file_name.endswith(".md"):
            logger.debug("skipping file: %s", file_name)
            continue
        file_path = os.path.join(dir_path, file_name)
        if os.path.isdir(file_path):
            yield from iter_script_files(file_path)
        elif os.path.isfile(file_path) and file_name.endswith(".txt"):
            yield file_path


def iter_loc_files(loc_path):
    """Yield the path of every `.yml` file ModState.add_localization reads
    from `loc_path`, in sorted name order, recursing into subdirectories the
    way the engine does — vanilla keeps ~2,400 keys (state names, IG names,
    character names, ...) in english/map/, english/interest_groups/,
    english/character/, english/historical/ and english/frontend/. A `replace/`
    subdirectory is NOT descended into: its keys override every other file's,
    so callers load it separately, last."""
    for file_name in sorted(os.listdir(loc_path)):
        path = os.path.join(loc_path, file_name)
        if os.path.isdir(path):
            if file_name != "replace":
                yield from iter_loc_files(path)
        elif file_name.endswith(".yml"):
            yield path


# Vanilla entity types ModState loads for the mod state server, as
# {entity_type: directory relative to <base_game_path>/game/common, with
# forward slashes}. entity_paths() builds the server's and mod_state_script's
# base_game_paths / mod_paths from this, and vanilla_parsed snapshots exactly
# these types — add a vanilla entity type here, not in either table.
VANILLA_COMMON_DIRS = {
    "Building Groups": "building_groups",
    "Buildings": "buildings",
    "Technologies": "technology/technologies",
    "PM Groups": "production_method_groups",
    "PMs": "production_methods",
    "Ideologies": "ideologies",
    "Political Movements": "political_movements",
    "Parties": "parties",
    "Battle Conditions": "battle_conditions",
    "Buy Packages": "buy_packages",
    "Character Interactions": "character_interactions",
    "Character Traits": "character_traits",
    "Combat Unit Groups": "combat_unit_groups",
    "Combat Unit Types": "combat_unit_types",
    "Company Types": "company_types",
    "Diplomatic Actions": "diplomatic_actions",
    "Diplomatic Plays": "diplomatic_plays",
    "Goods": "goods",
    "Government Types": "government_types",
    "Institutions": "institutions",
    "Interest Groups": "interest_groups",
    "Law Groups": "law_groups",
    "Laws": "laws",
    "Messages": "messages",
    "Mobilization Option Groups": "mobilization_option_groups",
    "Mobilization Options": "mobilization_options",
    "Modifier Types": "modifier_type_definitions",
    "Modifiers": "static_modifiers",
    "Pop Needs": "pop_needs",
    "Subject Types": "subject_types",
    "Script Values": "script_values",
    "Scripted Buttons": "scripted_buttons",
    "Ship Types": "ship_types",
    "Ship Groups": "ship_groups",
    "Ship Modifications": "ship_modifications",
    "Ship Modification Slots": "ship_modification_slots",
    "Ship Name Definitions": "ship_name_definitions",
    "Journal Entries": "journal_entries",
    "Journal Entry Groups": "journal_entry_groups",
    "Decisions": "decisions",
    "Country Formation": "country_formation",
    "Treaty Articles": "treaty_articles",
    "Religions": "religions",
    "Decrees": "decrees",
    "Principles": "power_bloc_principles",
    "Principle Groups": "power_bloc_principle_groups",
    "Amendments": "amendments",
    "Interest Group Traits": "interest_group_traits",
    "Harvest Condition Types": "harvest_condition_types",
    "Power Bloc Identities": "power_bloc_identities",
    # #2487: what a trait does after the mod's INJECTs (/state-traits).
    "State Traits": "state_traits",
    # Vocabularies the engine needs but the loader didn't include before:
    "Cultures": "cultures",
    "Country Ranks": "country_ranks",
    "Discrimination Traits": "discrimination_traits",
    "Pop Types": "pop_types",
    "Terrains": "terrain",
    "Game Concepts": "game_concepts",
    # 1.15: glossary entries (`[glossary_x]` / `Glossary('glossary_x', …)`
    # links, read by concept_reference_audit and check_gui_lint), regional
    # exile pools (`exile_character = { exile_pool = … }`), and the AI ship
    # categories every ship type must name (`ai_ship_category`).
    "Glossary": "glossary",
    "Regional Exile Pools": "regional_exile_pools",
    "AI Ship Categories": "ai_ship_categories",
    # Which state regions each strategic region holds (#917), a named
    # prestige good's base good (#749: the roster audit and the engine's cap
    # of three per base good), and vanilla's progress bars (#1403 item 4).
    "Strategic Regions": "strategic_regions",
    "Prestige Goods": "prestige_goods",
    "Scripted Progress Bars": "scripted_progress_bars",
    # Vanilla's game rules, so a cloud session can read what each base-game
    # setting carries (its flags and apply_modifier lines) without the game.
    "Game Rules": "game_rules",
    # The top-bar alerts (#2052): /placeholder-icons and /duplicate-images
    # read each alert's `texture`, loc_coverage_audit its five text keys.
    "Alert Types": "alert_types",
    "Alert Groups": "alert_groups",
}

# Vanilla types vanilla_parsed snapshots for lookup by name only (#1860), as
# {entity_type: directory relative to <base_game_path>/game/common}. ModState
# doesn't load them: scripted effects and triggers stay mod-only in the merged
# tables (MOD_ONLY_DIRS), and war goal types are not an entity table at all.
# `/scripted-effects/<id>?source=vanilla`, `/scripted-triggers/<id>?source=
# vanilla` and `/war-goal-types/<id>` read them (vanilla_parsed.load_lookup).
VANILLA_LOOKUP_DIRS = {
    "Scripted Triggers": "scripted_triggers",
    "Scripted Effects": "scripted_effects",
    "War Goal Types": "war_goal_types",
}

# Entity types ModState reads from the mod alone, as {entity_type: directory
# relative to the mod root, with forward slashes}. The server serves them
# mod-only and vanilla_parsed doesn't snapshot them.
MOD_ONLY_DIRS = {
    "Scripted Effects": "common/scripted_effects",
    "Scripted Triggers": "common/scripted_triggers",
    "Scripted GUIs": "common/scripted_guis",
    "On Actions": "common/on_actions",
    "Events": "events",
}


def entity_paths(base_game_path, mod_path):
    """(base_game_paths, mod_paths), the {entity_type: absolute directory}
    pair ModState takes: every VANILLA_COMMON_DIRS type on both sides, plus
    the MOD_ONLY_DIRS types on the mod side. The server and mod_state_script
    both build their tables here, so neither can fall behind the type list."""
    base_common = os.path.join(base_game_path, "game", "common")
    mod_common = os.path.join(mod_path, "common")
    base_game_paths = {
        entity_type: os.path.join(base_common, *rel.split("/"))
        for entity_type, rel in VANILLA_COMMON_DIRS.items()
    }
    mod_paths = {
        entity_type: os.path.join(mod_common, *rel.split("/"))
        for entity_type, rel in VANILLA_COMMON_DIRS.items()
    }
    for entity_type, rel in MOD_ONLY_DIRS.items():
        mod_paths[entity_type] = os.path.join(mod_path, *rel.split("/"))
    return base_game_paths, mod_paths


# Entity types whose entities are script values: an INJECT into one appends
# its steps instead of merging them (ParadoxFileParser.script_values).
SCRIPT_VALUE_TYPES = frozenset({"Script Values"})


def parser_for(entity_type):
    """A ParadoxFileParser set up for `entity_type`'s INJECT rules."""
    return ParadoxFileParser(script_values=entity_type in SCRIPT_VALUE_TYPES)


class EntityTable(dict):
    """One entity type's parsed vanilla data, {key: value}, which also knows
    where each key comes from: `files` is {key: path under the type's
    directory, forward slashes}. The engine orders vanilla's and the mod's
    files in one list by name, so which copy of a key it keeps can turn on
    vanilla's file (#1191). A plain dict works in its place: vanilla's file is
    then unknown and taken to sort before the mod's."""

    def __init__(self, data=(), files=None):
        super().__init__(data)
        self.files = files if files is not None else {}


# Mod-only types whose repeated keys the load-order model gives no rule for
# (an on_action's lists add up across files): ModState keeps the last file's.
_KEEP_LAST_TYPES = frozenset({"On Actions"})


def _load_model(entity_type):
    """(external_mod_overlap, bare-duplicate rule) for `entity_type`. The
    probed load order lives in external_mod_overlap, which imports this
    module, hence the late import."""
    import external_mod_overlap as emo

    if entity_type in _KEEP_LAST_TYPES:
        return emo, emo.LAST_WINS
    db = VANILLA_COMMON_DIRS.get(entity_type)
    if db is None:
        db = MOD_ONLY_DIRS.get(entity_type, "").removeprefix("common/")
    # A folder nobody probed: the engine's own message for a repeated key is
    # "Duplicated key X will not be created", so the first is kept there too.
    rule = emo.BARE_DUPLICATE_RULES.get(db, emo.FIRST_WINS)
    return emo, emo.FIRST_WINS if rule == emo.UNKNOWN else rule


def merge_in_load_order(entity_type, vanilla, mod_files, *, vanilla_known=True):
    """The table the engine ends up with: `vanilla` ({key: value}, an
    EntityTable when each key's file is known) and the mod's files on top.

    `mod_files` is [(path under the type's directory, {raw key: value})] in
    name order, each file's directives still on its keys. The rules are
    external_mod_overlap's (scripting_best_practices.md § Load Order): one
    name-ordered list of files, one bare definition per key (the first; a
    script value: the last), then the directives in phases. A mod file at a
    vanilla file's path replaces that file. A directive whose key nothing
    defines does nothing, as in the engine, unless `vanilla_known` is false:
    then vanilla may well define it, and the directive's body is kept.

    Keys keep vanilla's order, then the order the mod's files add them in.
    `vanilla`'s values are shared, not copied: pass a copy to edit the result."""
    emo, bare_rule = _load_model(entity_type)
    parser = parser_for(entity_type)
    files = getattr(vanilla, "files", {})
    shipped = {path.casefold() for path, _data in mod_files}
    parser.data = {
        key: value for key, value in vanilla.items()
        if files.get(key, "").casefold() not in shipped
    }
    definitions = {}
    for path, data in mod_files:
        for index, (raw_key, value) in enumerate(data.items()):
            directive, key = emo.split_directive(raw_key)
            op = emo.Op(emo.OURS, path, index, directive)
            definitions.setdefault(key, []).append((op, value))

    reading = emo.load_readings()[0]
    for key, found in definitions.items():
        if len(found) == 1 and found[0][0].directive is None and key not in parser.data:
            parser.data[key] = found[0][1]
            continue
        values = dict(found)
        if key in parser.data:
            values[emo.Op(emo.VANILLA, files.get(key), 0)] = parser.data[key]
        ordered = emo.order_for_reading(
            list(values), emo.file_orders()[0], reading,
            emo.or_create_phases()[0], emo.try_phases()[0])
        _surviving, trace = emo.simulate(ordered, bare_rule)
        for op, step in zip(ordered, trace):
            effect = step["effect"]
            if effect == "error_no_entry":
                if vanilla_known:
                    logger.warning(
                        "%s: %s:%s has no entry to act on, so the engine drops it",
                        op.path, op.directive, key)
                    continue
                injects = op.directive == "INJECT" and key in parser.data
                effect = "injected" if injects else "replaced"
            if effect == "injected":
                parser.merge_data({f"INJECT:{key}": values[op]})
            elif effect in ("created", "redefined", "replaced"):
                # Writing over the key keeps its place in the table.
                parser.data[key] = values[op]
    # A key redefined in a file that replaces vanilla's keeps vanilla's place.
    return {**{key: parser.data[key] for key in vanilla if key in parser.data}, **parser.data}


class ModState:
    def __init__(self, base_game_dir, mod_dir, diff=False, vanilla_data=None):
        """Parse vanilla (`base_game_dir`, {entity_type: dir}) and layer the
        mod (`mod_dir`, same shape) on top.

        `vanilla_data` ({entity_type: parsed data}, e.g. from
        vanilla_parsed.load) replaces the vanilla parse: `base_game_dir` then
        only names the entity types to set up, and no vanilla file is read. A
        type missing from `vanilla_data` loads with empty vanilla data."""
        self.base_parsers = {}
        self.mod_parsers = {}
        self.localization = {}
        self._reverse_loc = None
        # Files that failed to parse during the most recent load, as
        # [{"file", "error", "source"}] with source in {"vanilla", "mod"}.
        # Surfaced by mod_state_server in /status and the POST /reload body so
        # a broken file can't hide behind an otherwise-successful reload (#242).
        self.parse_failures = []
        self.load_directory_files(base_game_dir, mod_dir, diff, vanilla_data)

    def add_localization(self, loc_path):
        for file_path in iter_loc_files(loc_path):
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    for line in f:
                        parsed = parse_loc_line(line)
                        if parsed is None:
                            continue
                        key, value = parsed
                        self.localization[key] = value
            except Exception as e:
                logger.warning(f"Failed to read localization file {file_path}: {e}")
        # Invalidate reverse localization cache when new loc is added
        self._reverse_loc = None

    def load_directory_files(self, base_game_dir, mod_dir, diff=False, vanilla_data=None):
        for entity_type, dir_path in base_game_dir.items():
            self.base_parsers[entity_type] = parser_for(entity_type)
            self.mod_parsers[entity_type] = parser_for(entity_type)
            if vanilla_data is not None:
                self.base_parsers[entity_type].data = vanilla_data.get(entity_type) or {}
            elif not os.path.isdir(dir_path):
                logger.warning(f"Base game directory not found: {dir_path}")
                continue
            else:
                self.base_parsers[entity_type].data = self.load_vanilla_directory(
                    entity_type, dir_path)

            if diff:
                self.mod_parsers[entity_type].data = copy.deepcopy(
                    self.base_parsers[entity_type].data)
                self.mod_parsers[entity_type].set_data_from_changes_json(
                    self.base_parsers[entity_type],
                    mod_dir + os.sep + entity_type + ".json",
                )
            else:
                # No mod directory for a type is expected: a vanilla type is
                # registered in mod_paths whether or not the mod touches it.
                self._layer_mod(entity_type, mod_dir.get(entity_type))

        # Load mod-only entity types (not in base game)
        if not diff and isinstance(mod_dir, dict):
            for entity_type, dir_path in mod_dir.items():
                if entity_type not in base_game_dir:
                    self.base_parsers[entity_type] = parser_for(entity_type)
                    if not os.path.isdir(dir_path):
                        logger.warning(f"Mod-only directory not found: {dir_path}")
                    self._layer_mod(entity_type, dir_path)

    def reload_mod(self, mod_dir):
        # Re-parse mod files in place, reusing the cached vanilla parse in
        # self.base_parsers. Caller is responsible for resetting/repopulating
        # self.localization (vanilla loc is cached at the server layer).
        # Drop the previous run's mod-side parse failures; every mod file is
        # about to be re-read. Vanilla entries stay — reload_mod reuses the
        # cached vanilla parse and never revisits those files.
        self.parse_failures = [
            f for f in self.parse_failures if f.get("source") != "mod"
        ]
        dirs = mod_dir if isinstance(mod_dir, dict) else {}
        for entity_type, dir_path in dirs.items():
            if entity_type not in self.base_parsers and os.path.isdir(dir_path):
                # Mod-only entity type with no vanilla side.
                self.base_parsers[entity_type] = parser_for(entity_type)
        for entity_type in self.base_parsers:
            self._layer_mod(entity_type, dirs.get(entity_type))

    def _layer_mod(self, entity_type, dir_path):
        """Set the type's merged table: its vanilla data with the mod's files
        under `dir_path` (None or missing: none) on top, in load order."""
        parser = parser_for(entity_type)
        base = self.base_parsers[entity_type].data
        vanilla = EntityTable(copy.deepcopy(dict(base)), getattr(base, "files", {}))
        mod_files = []
        if dir_path and os.path.isdir(dir_path):
            mod_files = self._parse_directory(entity_type, dir_path, "mod")
        parser.data = merge_in_load_order(
            entity_type, vanilla, mod_files, vanilla_known=bool(vanilla))
        self.mod_parsers[entity_type] = parser

    def _parse_directory(self, entity_type, dir_path, source):
        """[(path under dir_path, {raw key: value})] for each script file, in
        name order. A file that doesn't parse is recorded in parse_failures;
        it stays in the list, empty, since its path still replaces vanilla's."""
        out = []
        for file_path in iter_script_files(dir_path):
            logger.debug("reading file: %s", file_path)
            data = {}
            try:
                data = self.parse_mod_file(file_path, entity_type)
            except Exception as e:
                logger.warning(
                    f"skipping file due to parse error: {file_path}: "
                    f"{type(e).__name__}: {e}"
                )
                self.parse_failures.append({
                    "file": file_path,
                    "error": f"{type(e).__name__}: {e}",
                    "source": source,
                })
            out.append((os.path.relpath(file_path, dir_path).replace(os.sep, "/"), data))
        return out

    def load_vanilla_directory(self, entity_type, dir_path):
        """Vanilla's own files for one type as an EntityTable, merged by the
        same rules as the mod's; a key's file is the one whose bare copy the
        engine keeps."""
        parsed = self._parse_directory(entity_type, dir_path, "vanilla")
        _emo, bare_rule = _load_model(entity_type)
        files = {}
        for path, data in parsed:
            for key in data:
                if bare_rule == _emo.LAST_WINS or key not in files:
                    files[key] = path
        data = merge_in_load_order(entity_type, {}, parsed, vanilla_known=False)
        return EntityTable(data, {key: files.get(key, "") for key in data})

    def parse_mod_file(self, file_path, entity_type=None):
        # One file's {raw key: value}, directives still on the keys.
        # entity_type picks the INJECT rules for a block the file repeats.
        parser = parser_for(entity_type)
        parser.parse_file(file_path, apply_directives=False)
        return parser.data

    def get_data(self, entity_type):
        return (
            self.mod_parsers[entity_type].data
            if entity_type in self.mod_parsers
            else None
        )

    def get_string_form(self, entity_type):
        return (
            str(self.mod_parsers[entity_type])
            if entity_type in self.mod_parsers
            else None
        )

    def update_and_write_file(self, entity_type, file_path):
        if entity_type in self.mod_parsers:
            self.mod_parsers[entity_type].write_file(
                file_path, self.base_parsers[entity_type]
            )
        else:
            raise Exception(f"entity_type {entity_type} not found")

    def save_changes_to_json(self, file_path, entity_type=None):
        if entity_type is None:
            for entity_type in self.mod_parsers:
                self.mod_parsers[entity_type].save_changes_to_json(
                    self.base_parsers[entity_type],
                    file_path + os.sep + entity_type + ".json",
                )
        else:
            if entity_type in self.mod_parsers:
                self.mod_parsers[entity_type].save_changes_to_json(
                    self.base_parsers[entity_type], file_path
                )
            else:
                raise Exception(f"entity_type {entity_type} not found")

    def has_localization(self, text):
        return text in self.localization

    def localize(self, text):
        if text in self.localization:
            return self.localization[text]
        return text

    def get_description(self, text):
        desc_key = text + "_desc"
        if desc_key in self.localization:
            return self.localization[desc_key]
        return None

    def build_reverse_localization(self):
        """Build reverse mapping from display text (lowercase) to list of keys."""
        self._reverse_loc = defaultdict(list)
        for key, value in self.localization.items():
            self._reverse_loc[value.lower()].append(key)

    def unlocalize(self, text):
        """Find all localization keys that map to the given display text (case-insensitive)."""
        if self._reverse_loc is None:
            self.build_reverse_localization()
        return list(self._reverse_loc.get(text.lower(), []))

    def search_localization(self, query, limit=50):
        """Search localization keys and values for a substring (case-insensitive).

        Returns a list of {"key": ..., "value": ...} dicts.
        """
        query_lower = query.lower()
        results = []
        for key, value in self.localization.items():
            if query_lower in key.lower() or query_lower in value.lower():
                results.append({"key": key, "value": value})
                if len(results) >= limit:
                    break
        return results
