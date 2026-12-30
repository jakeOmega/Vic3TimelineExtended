# AI-only game from 1836, Jake's PC, 2026-12-30

Mod at e74891c10, run 20261230T094835Z, played January 1836 to November 24, 1885. The target was January 1886; the harness ended the game at its time limit. No crash and no freeze. Rules of the last lobby (Demographics Full, organizations and air war enabled), rebellions by the new default.

About 0.74 s a game day over the whole run, 4.1 minutes a game year at first and about 5 in the 1880s.

- `summary.txt`: rebellions and organizations, by `read_onl.py` (the TE_ONL variant was not loaded, so its tables are empty).
- `ai_probe_report.md`: `scripts/analysis/ai_probe_report.py report`.
- `te_lines.txt.gz`: every log line with `TE_` in it, except the AI probe's 615,837 TE_AIP lines, which stay on the PC.
- `self_checks.txt`: all TE_SELF_CHECK lines.
- `script_errors.txt`: script errors by file, our files first. `script_error_messages.txt`: the same by message.
