# Documentation localisation

Convention used in this repository:

| File | Meaning |
|------|---------|
| `NAME.md` | English (default; what GitHub shows) |
| `NAME.pt.md` | Original Brazilian Portuguese text |

Add other languages as `NAME.<language-code>.md` (ISO 639-1, e.g. `es`, `de`) and link them from the banner line
at the top of each file: `> 🌐 English | [Português](NAME.pt.md)`.

## Translated

- `ESTRUTURA_FINAL.md`
- `GITIGNORE_ADAPTADO.md`
- `python_implementation/README.md`
- `python_implementation/REORGANIZATION_SUMMARY.md`
- `python_implementation/data/README.md`

## Not yet translated (still Portuguese)

Generated analysis reports. Their file names are Portuguese too (`RELATORIO` = report, `ANALISE` = analysis,
`DICIONARIO` = dictionary, `ESTRUTURA` = structure, `SUMARIO` = summary); the tables of offsets and numbers
inside them are language-neutral.

- Root: `ANALISE_THOUGHTS_*.md`, `RELATORIO_OFFSETS_COMPLETO_*.md`, `RELATORIO_WORLD_DATA.md`,
  `ANALISE_SISTEMA_MEMORY_LAYOUT.md`, `ANALISE_CAPACIDADES_LOCALIZACAO.md`, `DICIONARIO_OFFSETS_*.md`
- `docs/MEMORY_LAYOUT_MAPPING.md` (mixed English/Portuguese)
- `python_implementation/docs/ESTRUTURA_COMPLETA_MAPEAMENTO.md`
- `python_implementation/reports/*` (several are mixed English/Portuguese)

## Code

Log messages, comments and docstrings in `python_implementation/` are mostly Portuguese. They were not changed.
