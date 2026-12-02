# Vendored Vale packages

Rules of thumb for machine-written prose, kept by others and read by the mod's
localization style lint (`scripts/analysis/vale_rules.py`). No Vale binary is
used. Each folder is one package, copied unmodified by
`python3 scripts/analysis/vale_sync.py fetch`:

| Folder | Source | License |
|---|---|---|
| `AiTells/` | [krishnasunkam/vale-ai-tells](https://github.com/krishnasunkam/vale-ai-tells) | MIT |
| `signs-of-ai-writing/` | [ammil-industries/vale-signs-of-ai-writing](https://github.com/ammil-industries/vale-signs-of-ai-writing), built from Wikipedia's [Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing) | CC BY-SA 4.0 |

Each folder keeps its own `LICENSE`, and its files stay under that license; the
rest of the repository is MIT. `SOURCE.json` records the commit and date of the
copy. Never edit these files: whether a rule is used, where, and with what local
exceptions is decided in `scripts/analysis/loc_style_rules.json`.
