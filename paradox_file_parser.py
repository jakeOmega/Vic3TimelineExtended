import re
import codecs
import json
import copy
import logging


logger = logging.getLogger(__name__)

INDENT_SIZE = 4
# Every operator the engine accepts between a key and its value. `!=`
# (not equal), `?=` (scope exists and ...) and `==` all occur in vanilla and
# mod script; an operator missing here makes parse_object reject the key.
conditional_tokens = ["=", "<", ">", "<=", ">=", "!=", "?=", "=="]
_CONDITIONAL_TOKENS = frozenset(conditional_tokens)
# The engine's six merge directives, a key prefix such as `INJECT:law_x`. Source:
# Modding-Digests 1.12.0/inject_types.md (the engine docs dumps don't list
# them). INJECT and REPLACE error when the entry doesn't exist yet; the TRY_
# forms skip it silently, the _OR_CREATE forms create it. Vanilla and this mod
# use only INJECT, REPLACE and REPLACE_OR_CREATE; another mod may use the rest.
directive_prefixes = (
    "INJECT:", "REPLACE:", "TRY_INJECT:", "TRY_REPLACE:",
    "REPLACE_OR_CREATE:", "INJECT_OR_CREATE:",
)
INJECT_DIRECTIVES = frozenset({"INJECT", "TRY_INJECT", "INJECT_OR_CREATE"})
REPLACE_DIRECTIVES = frozenset({"REPLACE", "TRY_REPLACE", "REPLACE_OR_CREATE"})
# Directives that do nothing when the entry they name doesn't exist.
TRY_DIRECTIVES = frozenset({"TRY_INJECT", "TRY_REPLACE"})
# A directive key inside a block (`INJECT:x = { REPLACE:field = ... }`) gets
# the same treatment. That is this parser's convention, not engine-verified:
# the digest describes entry-level keys only, and neither vanilla nor the mod
# nests one.
# Entity fields that are one entry each time they appear, not one field: a
# 1.15 journal entry concludes through any of its `outcome = { }` blocks. The
# engine appends an INJECT block's keys to the entity, so an injected outcome
# is read as another outcome (the reading this parser takes; how the panel
# shows one is a play-test item), never merged into vanilla's or replacing
# them. Vanilla 1.15 uses the name only in common/journal_entries/.
REPEATED_ENTRY_FIELDS = frozenset({"outcome"})


# The keys a list of bare items may carry: vanilla's on-actions write
# `events = { a.1 delay = { days = 5 } a.2 }`, the delay applying to the items
# after it, and that is the only mix the engine documents
# (`common/on_actions/_on_actions.md`). Any other key beside a bare word is
# still an error, so a missing `=` (`{ is_at_war = yes has_law law_x }`)
# stays a parse failure rather than a silently different shape (#1697).
MIXED_LIST_KEYS = frozenset({"delay"})


class _BareItemError(ValueError):
    """A key in a `{ }` block is followed by no operator. `block` is the token
    index of the block's `{`, so only that block's own parse falls back to a
    mixed list (see ParadoxFileParser._parse_block_at); an error from a block
    nested inside it propagates as before."""

    def __init__(self, message, block):
        super().__init__(message)
        self.block = block


class ParadoxFileParser:
    def __init__(self, script_values=False):
        """`script_values`: the entities are script values
        (common/script_values), whose keys are steps rather than fields, so
        an INJECT appends its steps to the entity's (see _inject_entity).
        ModState sets it for that entity type; nothing else merges INJECTs
        across files."""
        self.data = {}
        self.script_values = script_values

    def tokenize(self, text):
        # Typed-literal forms: rgb{ R G B }, hsv{ H S V }, hsv360{ H S V },
        # hex{ ... } are color literals in vanilla. Tokenized as ONE token
        # so parse_object doesn't mis-read the body as key/value pairs.
        # @[ident] is a script-time substitution expression (occupation_values.txt).
        # Allowing optional whitespace between the keyword and `{` matches
        # `hsv360 \t{ ... }` forms seen in some flag definitions.
        # Operator class covers !=, ?= and == as well as = < > <= >= — `!` and
        # `?` belong to no other token class, so before they were listed here
        # they were silently dropped and `x != 0` tokenized as `x = 0`.
        # `list "name"` is a named color list (`color = list
        # "rcw_breakaway_colors"` in two 1.15 vanilla scripted-effect files,
        # coat of arms and flag definitions): one token, or the bare word
        # `list` reads as a key with no operator and the whole file fails.
        token_pattern = (
            r'(?:rgb|hsv360|hsv|hex)\s*\{[^}]*\}'
            r'|@\[[^\]]+\]'
            r'|\blist\s+"[^"]*"'
            r'|\{|\}|\s*[!?><=]+\s*|"[^"]*"|[\w\-\.:\|/$@]+'
        )
        text = "\n".join(self._strip_comment(line) for line in text.split("\n"))
        tokens = re.findall(token_pattern, text.strip())
        return [t.strip() for t in tokens]

    @staticmethod
    def _strip_comment(line):
        """Drop a `# ...` comment from one line, but not a `#` that sits
        inside a quoted string (`desc = "Cost: #N 5 #!"`). Fast path when no
        quote precedes the first `#`. A line whose quote is never closed
        falls back to cutting at the first `#`, which is the old split() rule.
        """
        hash_pos = line.find("#")
        if hash_pos == -1:
            return line
        if '"' not in line[:hash_pos]:
            return line[:hash_pos]
        in_string = False
        for i, ch in enumerate(line):
            if ch == '"':
                in_string = not in_string
            elif ch == "#" and not in_string:
                return line[:i]
        if in_string:
            return line[:hash_pos]
        return line

    def calculate_depths(self, tokens):
        """
        Calculates and assigns a depth level to each token.
        Depth increments inside each '{' and decrements upon each '}'.
        """
        depths = []
        current_depth = 0

        for token in tokens:
            if token == "}":
                current_depth -= 1
            depths.append(current_depth)
            if token == "{":
                current_depth += 1

        return depths

    def extract_tokens_within_braces(self, tokens):
        extracted_tokens = []
        extraction_started = False
        depths = self.calculate_depths(tokens)
        for token, depth in zip(tokens, depths):
            if depth == 0 and token == "{":
                extraction_started = True
                continue
            if extraction_started:
                if depth == 0 and token == "}":
                    break
                extracted_tokens.append(token)

        return extracted_tokens

    def is_value_simple(self, tokens):
        return tokens[0] != "{"

    def is_value_dictionary(self, tokens):
        """A `{ ... }` block is a dictionary if a conditional (=, >=, etc.)
        appears at the OUTER depth — not inside a nested object.

        Old behavior: any conditional anywhere inside counted, which
        misclassified `{ { x = 1 } { x = 2 } }` (a list of anonymous
        objects) as a dict and broke parse_object. Now lists of objects
        route through parse_list instead.
        """
        value_tokens = self.extract_tokens_within_braces(tokens)
        depth = 0
        for tok in value_tokens:
            if tok == "{":
                depth += 1
                continue
            if tok == "}":
                depth -= 1
                continue
            if depth == 0 and tok in conditional_tokens:
                return True
        return False

    def next_token(self, tokens):
        if len(tokens) == 0:
            return None, []
        else:
            return tokens[0], tokens[1:]

    # -----------------------------------------------------------------
    # Parsing. The token-list methods below keep their historical
    # `(value, remaining_tokens)` contract, but the work happens in the
    # index-based `_*_at` core: one pass pairs every `{` with its `}`
    # (`_match_braces`), then the parse walks indices into that single token
    # list. The old implementation re-sliced `tokens[1:]` for every token and
    # recomputed brace depths over the whole remaining file for every nested
    # value (is_value_dictionary -> extract_tokens_within_braces ->
    # calculate_depths), which made a parse quadratic in file size — ~90% of
    # a mod_state_server load. The results are identical, quirks included:
    # a bare `}` in value position is taken as the value, a block left open
    # at the end of its range closes there, and text after an unmatched `}`
    # that closes a file's top level is dropped.
    # -----------------------------------------------------------------

    def parse_value(self, tokens):
        match = self._match_braces(tokens)
        value, pos = self._parse_value_at(tokens, match, 0, len(tokens))
        return value, tokens[pos:]

    def parse_list(self, tokens):
        """Walk top-level tokens of a list value. Bare `{ ... }` items
        recurse into parse_object so list-of-anonymous-objects shapes
        (vanilla ship_name_definitions, terrain textures, treaty articles_to_create)
        produce a list of dicts rather than raising.
        """
        return self._parse_list_at(tokens, self._match_braces(tokens), 0, len(tokens))

    def parse_simple_value(self, tokens):
        return tokens[0], tokens[1:]

    def parse_object(self, tokens):
        """Parse `{ key op value ... }` starting at the opening brace.

        Returns `{key: (op, value)}` when every key is unique. When any key
        repeats — `add_modifier = ...` chains, script-value `add`/`multiply`
        steps, `random_list` branches, a trigger listing several `has_law` —
        returns a list of single-key dicts, one per entry in source order, so
        each entry keeps its OWN operator (`gdp > 1000` next to two
        `has_law = ...` stays `>`) and identical duplicates survive
        (`add = 5 add = 5 add = 3` is three entries). `_normalize_data`
        later folds that list into `{key: [(op, v), ...]}`. A nested block
        of bare items with `delay` entries (`{ a.1 delay = { days = 5 } a.2
        }`) is a list (_parse_mixed_at); any other key with no operator after
        it, and at this outer level every one, is a ValueError.
        """
        match = self._match_braces(tokens)
        try:
            value, pos = self._parse_object_at(tokens, match, 0, len(tokens))
        except _BareItemError as err:
            # A bare word at the outer level, such as a file's top level:
            # still an error, reported as the ValueError it always was.
            raise ValueError(str(err)) from None
        return value, tokens[pos:]

    @staticmethod
    def _match_braces(tokens):
        """`match[i]` is the index of the `}` closing the `{` at `i`, or
        `len(tokens)` when it never closes (entries for other tokens are
        unused)."""
        n = len(tokens)
        match = [n] * n
        stack = []
        for i, tok in enumerate(tokens):
            if tok == "{":
                stack.append(i)
            elif tok == "}" and stack:
                match[stack.pop()] = i
        return match

    @staticmethod
    def _has_top_level_operator(tokens, match, start, stop):
        """True when an operator sits directly inside the block whose inner
        tokens are `tokens[start:stop]` (not inside a nested block) — what
        makes a `{ }` block a dict rather than a list (see is_value_dictionary)."""
        i = start
        while i < stop:
            tok = tokens[i]
            if tok == "{":
                i = match[i] + 1
            elif tok in _CONDITIONAL_TOKENS:
                return True
            else:
                i += 1
        return False

    def _parse_value_at(self, tokens, match, pos, end):
        if pos >= end:
            raise IndexError("list index out of range")
        tok = tokens[pos]
        if tok != "{":
            return tok, pos + 1
        inner_end = min(match[pos], end)
        if self._has_top_level_operator(tokens, match, pos + 1, inner_end):
            return self._parse_block_at(tokens, match, pos, end)
        items = self._parse_list_at(tokens, match, pos + 1, inner_end)
        return items, min(inner_end + 1, end)

    def _parse_list_at(self, tokens, match, start, stop):
        result = []
        i = start
        while i < stop:
            tok = tokens[i]
            if tok == "{":
                # The block's own range ends at its `}` (or at `stop`).
                j = min(match[i] + 1, stop)
                nested, _ = self._parse_block_at(tokens, match, i, j)
                result.append(nested)
                i = j
            else:
                result.append(tok)
                i += 1
        return result

    def _parse_block_at(self, tokens, match, pos, end):
        """A nested `{ }` block parsed as an object, or, when a key in it has
        no operator after it, as a mixed list (_parse_mixed_at). Only input
        the object parse rejects takes the second path, so every block that
        parsed before parses the same."""
        try:
            return self._parse_object_at(tokens, match, pos, end)
        except _BareItemError as err:
            if err.block != pos:
                raise
            bare_item = err
        return self._parse_mixed_at(tokens, match, pos, end, bare_item)

    def _parse_mixed_at(self, tokens, match, pos, end, bare_item):
        """A block of bare items, which may carry `delay = { }` entries
        (MIXED_LIST_KEYS), as vanilla's on-actions do: `events = { a.1 delay =
        { days = 5 } a.2 }` (the delay applies to the events after it), or a
        list of lists (`{ { p q } }`). Returns a list in source order: a bare
        item is its token, a keyed entry a single-key dict `{key: (op,
        value)}` (the shape of a repeated-key object's entries), an anonymous
        `{ }` block its parse, as in any list. A key outside MIXED_LIST_KEYS
        raises `bare_item`, the object parse's own error, which names the
        bare word: beside `key = value` entries that word is most likely a
        missing `=`. An operator where an item should be still raises: a
        parsed list never starts with an operator token (vanilla_parsed's
        JSON encoding relies on that)."""
        pos += 1
        result = []
        while True:
            token = tokens[pos] if pos < end else None
            if token is None or token == "}":
                if token is not None:
                    pos += 1
                return result, pos
            if token == "{":
                j = min(match[pos] + 1, end)
                nested, _ = self._parse_block_at(tokens, match, pos, j)
                result.append(nested)
                pos = j
                continue
            if token in _CONDITIONAL_TOKENS:
                raise ValueError(
                    f"Expected a key or an item in a list, got the operator '{token}'"
                )
            symbol = tokens[pos + 1] if pos + 1 < end else None
            if symbol in _CONDITIONAL_TOKENS:
                if token not in MIXED_LIST_KEYS:
                    raise bare_item
                value, pos = self._parse_value_at(tokens, match, pos + 2, end)
                result.append({token: (symbol, value)})
            else:
                result.append(token)
                pos += 1

    def _parse_object_at(self, tokens, match, pos, end):
        first_token = tokens[pos] if pos < end else None
        if first_token != "{":
            raise ValueError(
                f"Expected '{first_token}' to be '{{' when parsing object, got '{first_token}'"
            )
        block = pos
        pos += 1
        entries = []
        seen = set()
        has_repeat = False
        while True:
            token = tokens[pos] if pos < end else None
            if token is None or token == "}":
                if token is not None:
                    pos += 1
                if has_repeat:
                    return [{key: (op, value)} for key, op, value in entries], pos
                return {key: (op, value) for key, op, value in entries}, pos
            key = token
            pos += 1
            symbol = tokens[pos] if pos < end else None
            if symbol not in _CONDITIONAL_TOKENS:
                raise _BareItemError(
                    f"Expected a valid symbol after key in object, got: '{symbol}' after '{key}'",
                    block,
                )
            value, pos = self._parse_value_at(tokens, match, pos + 1, end)
            if key in seen:
                has_repeat = True
            seen.add(key)
            entries.append((key, symbol, value))

    def parse_file(self, file_path, apply_directives=True):
        # Update self.data with the parsed content
        with codecs.open(file_path, "r", "utf-8-sig") as f:
            text = f.read()
        tokens = self.tokenize("{" + text + "}")
        try:
            parsed = self.parse_object(tokens)[0]
            parsed = self._collapse_top_level_duplicates(parsed, file_path)
            if apply_directives:
                self.merge_data(parsed)
            else:
                for key, value in parsed.items():
                    self.data[key] = self._normalize_fully(value)
        except Exception as e:
            print(f"Error parsing file: {file_path}")
            raise e

    def _collapse_top_level_duplicates(self, parsed, file_path):
        """Fold the list of single-key dicts that parse_object returns for a
        file whose top level repeats a key back into a plain dict.

        Duplicates fold in file order with the rules merge_data applies when
        a later FILE repeats a key: an `INJECT:x` duplicate injects into the
        earlier copy (lossless — how the engine applies successive INJECT
        blocks, e.g. the phase-1/phase-2 blocks per company in
        common/company_types/extra_companies_vanilla_updates.txt), and a
        `REPLACE:` duplicate replaces the earlier copy. A plain duplicate is
        dropped, as the engine does (`Duplicated key X will not be created`),
        except that a script value keeps its last copy (#1191). Either way a
        definition was discarded, so the key is logged as a warning; folded
        INJECT keys at debug level. Previously the apply_directives=True branch passed the list to
        merge_data and the resulting AttributeError dropped the whole file.
        """
        if not isinstance(parsed, list):
            return parsed
        merged = {}
        discarded = []
        injected = []
        for item in parsed:
            for raw_key, value in item.items():
                if raw_key in merged:
                    directive, _ = self._split_directive(raw_key)
                    if directive in INJECT_DIRECTIVES:
                        merged[raw_key] = self._inject_entity(merged[raw_key], value)
                        if raw_key not in injected:
                            injected.append(raw_key)
                        continue
                    if raw_key not in discarded:
                        discarded.append(raw_key)
                    if directive is None and not self.script_values:
                        continue
                merged[raw_key] = value
        if injected:
            logger.debug(
                "%s: repeated INJECT: key(s) folded in file order: %s",
                file_path,
                ", ".join(injected),
            )
        if discarded:
            logger.warning(
                "%s: top-level key(s) defined more than once: %s "
                "(keeping one definition of each)",
                file_path,
                ", ".join(discarded),
            )
        return merged

    def merge_data(self, new_data):
        """Merge new data into self.data, new_data taking precedence. This is
        one layer over another; the engine's order across files is
        mod_state.merge_in_load_order's.

        self.data is kept fully normalized (see _normalize_fully), so only the
        keys this call writes are normalized. Re-normalizing the whole
        accumulated table after every file — what this did before — was
        quadratic in the number of files and most of a mod_state_server load
        once parsing itself was linear. Normalizing waits until every key is
        written, as it always has: an `INJECT:x` later in the same file
        injects into that file's raw `x`, not a normalized copy."""
        written = {}
        for raw_key, raw_value in new_data.items():
            directive, key = self._split_directive(raw_key)
            if directive in INJECT_DIRECTIVES and key in self.data:
                self.data[key] = self._inject_entity(self.data[key], raw_value)
            elif directive in TRY_DIRECTIVES and key not in self.data:
                # TRY_INJECT:/TRY_REPLACE: of an entry nobody defined: the
                # engine skips it without an error, so nothing is created.
                continue
            else:
                # Plain keys, the REPLACE family, and an INJECT:/
                # INJECT_OR_CREATE: with nothing to inject into all store the
                # new value as is.
                self.data[key] = raw_value
            written[key] = None
        for key in written:
            self.data[key] = self._normalize_fully(self.data[key])

    def _normalize_fully(self, value):
        """_normalize_data repeated until it changes nothing.

        One pass is not always enough: a list holding a list of repeated-key
        entries (`{ { a = 1 a = 2 } }`) folds the inner list on the first pass
        and the outer one on the second. The old whole-table re-normalization
        applied one pass per later file, so such an entity's shape depended on
        how many files loaded after it; a fixpoint does not. (Every entity in
        vanilla and the mod already sat at its fixpoint, so no parse changed.)"""
        for _ in range(8):
            normalized = self._normalize_data(value)
            if normalized == value:
                return normalized
            value = normalized
        return value

    def _split_directive(self, key):
        for prefix in directive_prefixes:
            if key.startswith(prefix):
                return prefix[:-1], key[len(prefix) :]
        return None, key

    def _inject_entity(self, base_value, injected_value):
        """Apply an INJECT block to the entity it names.

        The engine appends the block's keys to the entity, and each entity
        type reads a repeated key its own way: modifier blocks sum, a
        script-value field is read once (the later copy replaces it), and a
        script value runs every step in turn. A script value therefore keeps
        its own steps and gains the block's after them (_append_steps). Any
        other entity merges, with its script-value fields replaced
        (_inject_value with entity=True)."""
        if self.script_values:
            return self._append_steps(base_value, injected_value)
        return self._inject_value(base_value, injected_value, entity=True)

    def _append_steps(self, base_value, injected_value):
        """INJECT into a script value: every step the block repeats from the
        entity runs after the entity's own, so it is appended as another
        entry, never merged, summed or dropped as a duplicate (identical
        steps both run). `REPLACE:`/`INJECT:` keys inside the block keep
        their usual meaning.

        The AST keeps order only among entries of one key, so a step's place
        relative to steps of other keys is lost: an `if` the INJECT adds
        after vanilla's `else_if` chain reads as `if = [vanilla's, the
        INJECT's]` beside that chain."""
        base = self._normalize_fully(base_value)
        injected = self._normalize_fully(injected_value)
        if not (
            isinstance(base, tuple) and isinstance(base[1], dict)
            and isinstance(injected, tuple) and isinstance(injected[1], dict)
        ):
            # A one-line script value (`x = 0.5`) has no steps to add to.
            return self._inject_value(base_value, injected_value)
        merged = dict(base[1])  # _normalize_fully built it fresh
        for raw_key, injected_child in injected[1].items():
            directive, key = self._split_directive(raw_key)
            if key not in merged and directive in TRY_DIRECTIVES:
                continue
            if directive in REPLACE_DIRECTIVES or key not in merged:
                merged[key] = injected_child
            elif directive in INJECT_DIRECTIVES:
                merged[key] = self._inject_value(merged[key], injected_child)
            else:
                # A bare list here is a repeated key's entries (see parse_object).
                merged[key] = [
                    *(merged[key] if isinstance(merged[key], list) else [merged[key]]),
                    *(injected_child if isinstance(injected_child, list) else [injected_child]),
                ]
        return (base[0], merged, *base[2:])

    def _inject_value(self, base_value, injected_value, entity=False):
        """Merge `injected_value` into `base_value` the way an INJECT does.

        `entity` is true when the two are a whole entity and the INJECT block
        aimed at it, so their keys are the entity's fields. A script-value
        field there is replaced (see _is_script_value_field), and a
        `REPEATED_ENTRY_FIELDS` field gains the injected entries beside its
        own. Every other field merges: lists append, and numbers sum as a
        modifier block's lines do."""
        if (
            isinstance(base_value, dict) and isinstance(injected_value, list)
            and injected_value
            and all(isinstance(item, dict) and len(item) == 1 for item in injected_value)
        ):
            # An injected block that repeats a key arrives un-normalized (one
            # dict per entry, as parse_object returns it) when parse_file
            # applies directives itself. Read it as the block it is; with no
            # branch for it, the whole base was replaced by the injected keys.
            injected_value = self._normalize_fully(injected_value)
        if isinstance(base_value, tuple) and isinstance(injected_value, tuple):
            base_operator = base_value[0]
            base_right = base_value[1]
            base_tail = base_value[2:] if len(base_value) > 2 else ()
            injected_right = injected_value[1]
            merged_right = self._inject_value(base_right, injected_right, entity)
            return (base_operator, merged_right, *base_tail)

        if isinstance(base_value, dict) and isinstance(injected_value, dict):
            merged = copy.deepcopy(base_value)
            for raw_key, injected_child in injected_value.items():
                directive, key = self._split_directive(raw_key)
                if key not in merged and directive in TRY_DIRECTIVES:
                    continue
                if directive in REPLACE_DIRECTIVES:
                    merged[key] = injected_child
                elif directive in INJECT_DIRECTIVES:
                    if key in merged:
                        merged[key] = self._inject_value(merged[key], injected_child)
                    else:
                        merged[key] = injected_child
                elif key not in merged:
                    merged[key] = injected_child
                elif entity and key in REPEATED_ENTRY_FIELDS:
                    merged[key] = self._entries(merged[key]) + self._entries(injected_child)
                elif entity and self._is_script_value_field(merged[key], injected_child):
                    merged[key] = injected_child
                else:
                    merged[key] = self._inject_value(merged[key], injected_child)
            return merged

        if isinstance(base_value, list) and isinstance(injected_value, list):
            merged = list(base_value)
            for item in injected_value:
                if not any(item == existing for existing in merged):
                    merged.append(item)
            return merged
        if isinstance(base_value, list) and isinstance(injected_value, dict):
            merged = list(base_value)
            for raw_key, injected_child in injected_value.items():
                directive, key = self._split_directive(raw_key)
                matched_index = None
                for index, item in enumerate(merged):
                    if isinstance(item, dict) and key in item:
                        matched_index = index
                        break
                if matched_index is None:
                    if directive not in TRY_DIRECTIVES:
                        merged.append({key: injected_child})
                    continue
                if (entity and key in REPEATED_ENTRY_FIELDS
                        and directive not in REPLACE_DIRECTIVES | INJECT_DIRECTIVES):
                    merged.extend({key: e} for e in self._entries(injected_child))
                    continue

                existing_value = merged[matched_index][key]
                if directive in REPLACE_DIRECTIVES:
                    merged[matched_index][key] = injected_child
                elif directive in INJECT_DIRECTIVES:
                    merged[matched_index][key] = self._inject_value(
                        existing_value, injected_child
                    )
                elif entity and self._is_script_value_field(existing_value, injected_child):
                    merged[matched_index][key] = injected_child
                else:
                    merged[matched_index][key] = self._inject_value(
                        existing_value, injected_child
                    )
            return merged
        base_number = self._try_parse_number(base_value)
        injected_number = self._try_parse_number(injected_value)
        if base_number is not None and injected_number is not None:
            summed = base_number + injected_number
            return str(summed)

        return injected_value

    @staticmethod
    def _entries(value):
        """A field's entries as a list: one `(op, value)` per appearance. A
        repeated field is already a list of them; a single one is not."""
        return list(value) if isinstance(value, list) else [value]

    @staticmethod
    def _is_script_value_field(base_value, injected_value):
        """True when an INJECT's field is a script value: a block with a
        `value =` line on either side (a weight, a chance, an `ai_*`).

        The engine reads such a field once, so an injected copy replaces the
        one already there (read in game, 2026-10-10: a later INJECTed
        `female_commander_chance = { value = 0 }` overrode an earlier
        `value = 1`). Merged instead, the two `value` lines summed and the
        branches the INJECT restates from vanilla were dropped as
        duplicates. A bare number still sums, as a static modifier's
        flat key does. Only an entity's fields are tested: inside a script
        value the same keys are steps (see _append_steps)."""
        return any(
            ParadoxFileParser._has_value_line(side)
            for side in (base_value, injected_value)
        )

    @staticmethod
    def _has_value_line(value):
        if isinstance(value, tuple) and len(value) >= 2:
            value = value[1]
        if isinstance(value, dict):
            return "value" in value
        # A block with a repeated key, not yet normalized: one dict per entry.
        if isinstance(value, list) and value and all(
            isinstance(item, dict) and len(item) == 1 for item in value
        ):
            return any("value" in item for item in value)
        return False

    def _normalize_data(self, data):
        if isinstance(data, dict):
            normalized = {}
            for key, value in data.items():
                normalized[key] = self._normalize_data(value)
            return normalized
        if isinstance(data, list):
            if all(
                isinstance(item, dict) and len(item) == 1 for item in data
            ):
                merged = {}
                for item in data:
                    key = next(iter(item))
                    value = self._normalize_data(item[key])
                    if key in merged:
                        existing = merged[key]
                        if isinstance(existing, list):
                            existing.append(value)
                        else:
                            merged[key] = [existing, value]
                    else:
                        merged[key] = value
                return merged
            return [self._normalize_data(item) for item in data]
        if isinstance(data, tuple) and len(data) >= 2:
            operator = data[0]
            right_value = self._normalize_data(data[1])
            if len(data) > 2:
                return (operator, right_value, *data[2:])
            return (operator, right_value)
        return data

    def _try_parse_number(self, value):
        if isinstance(value, (int, float)):
            return value
        if isinstance(value, str):
            try:
                return float(value) if "." in value or "e" in value.lower() else int(value)
            except ValueError:
                return None
        return None

    def detect_modifications(self, base_parser):
        return self._compare_dicts(self.data, base_parser.data)

    def _compare_dicts(self, mod_dict, base_dict):
        changes = {}
        for key, mod_value in mod_dict.items():
            if key not in base_dict:
                changes[key] = {"change_type": "added", "change_value": mod_value}
            elif mod_value != base_dict[key]:
                if isinstance(mod_value, tuple) and isinstance(base_dict[key], tuple):
                    if isinstance(mod_value[1], dict) and isinstance(
                        base_dict[key][1], dict
                    ):
                        changes_in_nested_dict = self._compare_dicts(
                            mod_value[1], base_dict[key][1]
                        )
                        if changes_in_nested_dict:
                            changes[key] = {
                                "change_type": "modified",
                                "change_value": (mod_value[0], changes_in_nested_dict),
                            }
                    elif isinstance(mod_value[1], list) and isinstance(
                        base_dict[key][1], list
                    ):
                        changes_in_list = self._compare_lists(
                            mod_value[1], base_dict[key][1]
                        )
                        if changes_in_list:
                            changes[key] = {
                                "change_type": "modified",
                                "change_value": (mod_value[0], changes_in_list),
                            }
                    else:
                        changes[key] = {
                            "change_type": "modified",
                            "change_value": mod_value,
                        }
                else:
                    changes[key] = {
                        "change_type": "modified",
                        "change_value": mod_value,
                    }

        for key in base_dict:
            if key not in mod_dict:
                changes[key] = {
                    "change_type": "removed",
                    "change_value": base_dict[key],
                }

        return changes

    def _compare_lists(self, mod_list, base_list):
        list_changes = []
        added_items = [
            item
            for item in mod_list
            if not any(item == base_item for base_item in base_list)
        ]
        removed_items = [
            item
            for item in base_list
            if not any(item == mod_item for mod_item in mod_list)
        ]

        for item in added_items:
            list_changes.append({"change_type": "added", "change_value:": item})

        for item in removed_items:
            list_changes.append({"change_type": "removed", "change_value:": item})

        return list_changes if list_changes else None

    def save_changes_to_json(self, base_parser, file_path):
        changes = self.detect_modifications(base_parser)
        with open(file_path, "w") as json_file:
            json.dump(changes, json_file, indent=4)

    def set_data_from_changes_json(self, base_parser, changes_file_path):
        with open(changes_file_path, "r") as json_file:
            changes = json.load(json_file)
        data = copy.deepcopy(base_parser.data)
        self.data = self._apply_changes(data, changes)

    def _apply_changes(self, data, changes):
        changed_data = copy.deepcopy(data)
        for key, value in changes.items():
            change_type, change_value = value["change_type"], value["change_value"]
            if change_type == "added":
                operator, right_value = change_value[0], change_value[1]
                changed_data[key] = (operator, self._format_from_json(right_value))
            elif change_type == "removed" and key in changed_data:
                del changed_data[key]
            elif change_type == "modified":
                operator, right_value = change_value[0], change_value[1]
                if len(changed_data[key]) > 2:
                    original_value = changed_data[key][1:]
                else:
                    _, original_value = changed_data[key]
                if isinstance(right_value, dict) and isinstance(original_value, dict):
                    changed_data[key] = (
                        operator,
                        self._apply_changes(original_value, right_value),
                    )
                elif isinstance(right_value, list) and isinstance(original_value, list):
                    changed_data[key] = (
                        operator,
                        self._merge_lists(original_value, right_value),
                    )
                else:
                    changed_data[key] = (operator, self._format_from_json(right_value))
            else:
                raise ValueError(f"Invalid change type: {change_type}")

        return changed_data

    def _is_conditional_tuple(self, value):
        """json doesn't support tuples, so this checks for the tuples format as well"""
        if len(value) == 2 and value[0] in conditional_tokens:
            return True
        else:
            return False

    def _format_from_json(self, json_value):
        if isinstance(json_value, dict):
            result = {}
            for key, value in json_value.items():
                if self._is_conditional_tuple(value):
                    operator, right_value = value[0], value[1]
                    result[key] = (operator, self._format_from_json(right_value))
                elif isinstance(value, list):
                    result[key] = [self._format_from_json(item) for item in value]
                else:
                    result[key] = self.format_data_to_string(value)
            return result
        elif self._is_conditional_tuple(json_value):
            return (json_value[0], self._format_from_json(json_value[1]))
        elif isinstance(json_value, list):
            return [self._format_from_json(item) for item in json_value]
        else:
            return json_value

    def _merge_lists(self, base_list, changes):
        for change_type, item in changes:
            if change_type == "added":
                base_list.append(item)
            elif change_type == "removed" and item in base_list:
                base_list.remove(item)
        return base_list

    def __repr__(self):
        return self.format_data_to_string(self.data)

    def format_data_to_string(self, data, indent=0):
        # Convert self.data into the game's file format and write to file_path
        line_prefix = " " * indent
        if isinstance(data, list):
            return "\n".join(
                [self.format_data_to_string(item, indent) for item in data]
            )
        elif isinstance(data, dict):
            lines = []
            for key, value in data.items():
                done = False
                while not done:
                    if isinstance(value, tuple):
                        symbol, actual_value = value[0], value[1]
                        value = value[2:]
                        if isinstance(actual_value, dict) or isinstance(
                            actual_value, list
                        ):
                            lines.append(f"{line_prefix}{key} {symbol} {{")
                            lines.append(
                                self.format_data_to_string(
                                    actual_value, indent + INDENT_SIZE
                                )
                            )
                            lines.append(line_prefix + "}")
                        else:
                            lines.append(f"{line_prefix}{key} {symbol} {actual_value}")
                        if len(value) == 0:
                            done = True
                    else:
                        if isinstance(value, list):
                            for item in value:
                                lines.append(
                                    f"{line_prefix}{key} = "
                                    + self.format_data_to_string(
                                        item, indent + INDENT_SIZE
                                    )
                                )
                        else:
                            lines.append(f"{line_prefix}{key} = {value}")
                        done = True

            return "\n".join(lines)
        else:
            return line_prefix + str(data)

    def write_file(self, file_path, base_parser):
        modified_data = self._get_modified_data(self.data, base_parser)
        formatted_data = self.format_data_to_string(modified_data)
        with open(file_path, "w") as file:
            file.write(formatted_data)

    def _get_modified_data(self, mod_data, base_parser):
        changes = self.detect_modifications(base_parser)
        modified_data = {}
        for key in changes:
            modified_data[key] = mod_data[key]
        return modified_data


# Example usage
# parser = ParadoxFileParser()
# parser.parse_file(
#    "F:\Libraries\Documents\Paradox Interactive\Victoria 3\mod\Production Methods\common\production_methods\extra_pms.txt"
# )

# print(parser.format_dict_to_string(parser.data))
