#!/usr/bin/env bash
# scripts/deploy.sh — copy game-required files from the WSL working copy
# to the Windows-side Paradox mod folder.
#
# Usage:
#   ./scripts/deploy.sh            # dry-run (prints what would change)
#   ./scripts/deploy.sh --apply    # actually syncs
#   ./scripts/deploy.sh --apply --checksum   # copy only files whose contents changed (into a running game)
#   ./scripts/deploy.sh --apply --release    # leave out your local edits: before a Workshop upload
#
# The source is this repo; the destination is the Paradox mod folder on the
# Windows side (reached from WSL via /mnt/c/...). Only files the Clausewitz
# engine actually needs are copied; Python tools, docs, tests, logs, and the
# .git directory stay behind.
#
# Localization for the ten non-English game languages is not in the repo. The
# game shows raw keys, not English, for a key the player's language lacks, so
# this script first stages an English copy per language into build/localization/
# (scripts/generators/gen_non_english_loc.py; build/ is gitignored and ignored
# by the deploy watcher) and syncs it to <mod>/localization/<language>/.
#
# Scripted effects called from one place are written into their caller
# (scripts/flatten_scripted_effects.py), because a player's game hangs on load
# past about 8,190 effects, vanilla's and every mod's together. The changed
# common/ and events/ files are staged into build/flat/ and shipped in place of
# the repo's; line numbers match the repo's, so a log line still points home.
#
# Your own changes to the deployed copy (a cheat, a value to try) are kept in
# <mod folder>.local_edits.json, beside the mod folder, and put into what each
# deploy ships (scripts/local_edits.py). --release leaves them out.
#
# The 1946 start (companions/late_start_1946) and the 2026 start
# (companions/modern_start_2026) are mods of their own. They go into the folders
# <mod folder>_1946Start and <mod folder>_2026Start beside the main mod's, since
# all three have to come from the same commit. The game loads one only where a
# playset has it switched on.
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

# Resolve the deploy target. Order: env var override → path_constants.py
# (which itself reads paths.local.json → env vars → autodetect). path_constants
# only uses stdlib so system python3 works even without .venv.
if [[ -n "${VIC3_MOD_DEPLOY_TARGET:-}" ]]; then
  DEST="$VIC3_MOD_DEPLOY_TARGET"
else
  DEST="$(python3 -c "import sys; sys.path.insert(0, '$REPO_ROOT'); from path_constants import mod_deploy_target; print(mod_deploy_target)" 2>/dev/null || true)"
fi

APPLY=0
CHECKSUM=0
RELEASE=0
for arg in "$@"; do
  case "$arg" in
    --apply) APPLY=1 ;;
    # Compare contents, not times: a branch checkout gives every file a new mtime, so a plain deploy then
    # rewrites the whole mod (139 MB on 2026-12-14) and a running game reloads all of it. Slower to compare,
    # but copies only what changed: use it for a deploy into a running game.
    --checksum) CHECKSUM=1 ;;
    --release) RELEASE=1; CHECKSUM=1 ;;  # by contents: no edited line may stay because a size and a time match
    *) echo "Unknown argument: $arg (expected --apply, --checksum, --release)" >&2; exit 2 ;;
  esac
done

RSYNC_FLAGS=(
  -rtv                  # recursive, preserve times, verbose (omit -a: no perms/owner on /mnt/c)
  --delete
  --prune-empty-dirs
  --no-perms
  --no-owner
  --no-group
)
[[ "$APPLY" -eq 0 ]] && RSYNC_FLAGS+=(--dry-run)
[[ "$CHECKSUM" -eq 1 ]] && RSYNC_FLAGS+=(--checksum)

if [[ -z "$DEST" ]]; then
  echo "No deploy target configured."
  echo "Run python3 scripts/setup.py to configure paths, or set VIC3_MOD_DEPLOY_TARGET."
  exit 1
fi
if [[ ! -d "$DEST" ]]; then
  echo "Deploy target does not exist: $DEST"
  echo "Create it first, or re-run python3 scripts/setup.py."
  exit 1
fi

LOC_GEN="$REPO_ROOT/scripts/generators/gen_non_english_loc.py"
LOC_STAGE="$REPO_ROOT/build/localization"
mapfile -t LOC_LANGS < <(python3 "$LOC_GEN" --list-languages)
if [[ ${#LOC_LANGS[@]} -eq 0 ]]; then
  echo "Could not list languages from $LOC_GEN" >&2
  exit 1
fi
# The main sync must leave the staged language folders alone, or its --delete
# would remove them from the target on every run.
LOC_EXCLUDES=()
LOC_INCLUDES=()
for lang in "${LOC_LANGS[@]}"; do
  LOC_EXCLUDES+=(--exclude="/localization/$lang/")
  LOC_INCLUDES+=(--include="/$lang/***")
done

FLAT_GEN="$REPO_ROOT/scripts/flatten_scripted_effects.py"
FLAT_STAGE="$REPO_ROOT/build/flat"
# Stage the flattened files; the main sync must skip the repo's copies of them
# (an excluded file is also safe from its --delete).
# Captured first: a failure inside <( ) would not stop the script, and the last
# pass would then lay an earlier run's stage over the repo's files.
FLAT_LIST="$(python3 "$FLAT_GEN" --out "$FLAT_STAGE" --list)"
FLAT_FILES=()
[[ -n "$FLAT_LIST" ]] && mapfile -t FLAT_FILES <<< "$FLAT_LIST"
FLAT_EXCLUDES=()
for rel in "${FLAT_FILES[@]}"; do
  [[ -n "$rel" ]] && FLAT_EXCLUDES+=(--exclude="/$rel")
done

# The files your local edits change, taken from what would ship and staged with
# the edits in. An edit that no longer fits stops the deploy here.
LOCAL_STAGE="$REPO_ROOT/build/local"
LOCAL_FILES=()
if [[ "$RELEASE" -eq 0 ]]; then
  LOCAL_LIST="$(python3 "$REPO_ROOT/scripts/local_edits.py" --target "$DEST" --out "$LOCAL_STAGE" --list)"
  [[ -n "$LOCAL_LIST" ]] && mapfile -t LOCAL_FILES <<< "$LOCAL_LIST"
fi
LOCAL_EXCLUDES=()
for rel in "${LOCAL_FILES[@]}"; do
  LOCAL_EXCLUDES+=(--exclude="/$rel")
done

# Include only game-required top-level entries; exclude everything else.
# Trailing /*** means "this directory and everything under it".
INCLUDES=(
  "${LOCAL_EXCLUDES[@]}"
  "${FLAT_EXCLUDES[@]}"
  --include=/common
  --include=/common/***
  --include=/events
  --include=/events/***
  --include=/localization
  "${LOC_EXCLUDES[@]}"
  --include=/localization/***
  --include=/gui
  --include=/gui/***
  --include=/gfx
  --include=/gfx/***
  --include=/map_data
  --include=/map_data/***
  --include=/.metadata
  --include=/.metadata/***
  # The launcher's picture. LICENSE and README stay in the repo: the engine
  # reads neither (#255).
  --include=/thumbnail.png
  --exclude=/*
  --exclude=*.pyc
  --exclude=__pycache__/
  --exclude=.DS_Store
)

# Stage the non-English copies first, so a misnamed English loc file stops the
# deploy before anything is synced. Only changed files are rewritten, so the
# staged mtimes stay put for rsync -t.
python3 "$LOC_GEN" --out "$LOC_STAGE" --quiet

# The 1946 and 2026 starts, staged whole, in every language. This too stops the
# deploy before anything is synced: when a start's folder beside the main mod's
# holds something else, which the --delete below would remove.
STARTS=()  # <folder under companions/>:<its year>
for start in late_start_1946:1946 modern_start_2026:2026; do
  START_BUILD="$REPO_ROOT/companions/${start%:*}/tools/build_mod.py"
  [[ -f "$START_BUILD" ]] || continue
  python3 "$START_BUILD" "$REPO_ROOT/build/${start%:*}" --into "${DEST%/}_${start#*:}Start"
  STARTS+=("$start")
done

rsync "${RSYNC_FLAGS[@]}" "${INCLUDES[@]}" "$REPO_ROOT/" "$DEST/"

# Sync just the staged language folders; --exclude=/* keeps this pass's
# --delete away from localization/english/.
rsync "${RSYNC_FLAGS[@]}" "${LOC_INCLUDES[@]}" --exclude='/*' "$LOC_STAGE/" "$DEST/localization/"

for start in "${STARTS[@]}"; do
  START_DEST="${DEST%/}_${start#*:}Start"
  echo
  echo "The ${start#*:} start, a mod of its own: $START_DEST"
  rsync "${RSYNC_FLAGS[@]}" "$REPO_ROOT/build/${start%:*}/" "$START_DEST/"
done

if [[ "$APPLY" -eq 0 ]]; then
  echo
  echo "DRY RUN. Re-run with --apply to copy files."
fi

# Ship the flattened copies over the files the main sync skipped. No --delete:
# this pass names only the staged files, and the main sync owns the rest.
FLAT_FLAGS=()
for flag in "${RSYNC_FLAGS[@]}"; do
  [[ "$flag" != "--delete" ]] && FLAT_FLAGS+=("$flag")
done
rsync "${FLAT_FLAGS[@]}" "${LOCAL_EXCLUDES[@]}" "$FLAT_STAGE/" "$DEST/"

if [[ ${#LOCAL_FILES[@]} -gt 0 ]]; then
  rsync "${FLAT_FLAGS[@]}" "$LOCAL_STAGE/" "$DEST/"
  echo
  echo "Your local edits are in ${#LOCAL_FILES[@]} of the deployed files. Before a Workshop upload, deploy with --apply --release."
fi
