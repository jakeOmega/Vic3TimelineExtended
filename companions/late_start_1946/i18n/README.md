# Translations of the 1946 start

`localization/english/` is the only text the repository holds. `tools/build_mod.py` writes a copy for each of the game's ten other languages, and swaps in the translations kept here for the six the main mod is translated into: German, Spanish, Russian, Simplified Chinese, Japanese and Korean, all machine-translated. A line without a translation ships in English, and so does one whose English has changed since, apart from small changes of wording.

| Path | What |
|---|---|
| `BRIEF.md` | What a translator needs to know about this mod, on top of the main mod's brief for the language (`i18n/<language>/BRIEF.md`) |
| `<language>/terms.json` | Names and terms of this mod, English → translation. They are added to the main mod's list and win where the two differ |
| `<language>/tm/<file>.json` | The translations, one file per English file. Each key maps to the English it was made from and the translation |

The method, the markup check and the commands are the main mod's (`i18n/README.md`, repository root), with `--companion late_start_1946` before the command:

```
python3 scripts/i18n/translate_loc.py --companion late_start_1946 --language spanish outdated
```

**`outdated` is the check after English text changes.** It lists every line whose English is no longer the one its translation was made from, with both versions, and every line that has none; its exit code is 1 if there are any. `status` only counts them. `test_late_start_translations.py` checks that each translation committed here keeps the markup of the English it was made from. It doesn't fail on outdated lines, so the English can go on changing between passes, and `merge` drops the translations of keys that are gone.

## Running a pass

1. `prepare --set names`, then `prepare`, with `VIC3_BASE_GAME` pointing at a folder that holds the game's `game/localization` (or `--no-vanilla`). Glossaries also draw on the main mod's memory, and `tools/loc_context.py` puts a `# CONTEXT:` line above each name or label saying where it is used.
2. One agent per chunk, with the prompt `prompt <chunk>` prints. `merge` checks each line and saves what passes.
3. `check-terms`, then the corrections. Commit each language's folder as it is done.

