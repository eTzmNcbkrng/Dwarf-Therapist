# Documentation localisation

Convention used in this repository:

| File | Meaning |
|------|---------|
| `NAME.md` | English (default; what GitHub shows) |
| `NAME.pt.md` | Original Brazilian Portuguese text |

Add other languages as `NAME.<language-code>.md` (ISO 639-1, e.g. `es`, `de`) and link them from the banner line
at the top of each file: `> 🌐 English | [Português](NAME.pt.md)`.

## Translated

- `FINAL_STRUCTURE.md`
- `ADAPTED_GITIGNORE.md`
- `python_implementation/README.md`
- `python_implementation/REORGANIZATION_SUMMARY.md`
- `python_implementation/data/README.md`

## Not yet translated (still Portuguese)

These files were renamed to English names so they can be found, but their content is still Portuguese, so they carry
the `.pt.md` suffix. They are generated analysis reports; the offset tables and numbers inside are language-neutral.

| Current name | Original Portuguese name |
|--------------|--------------------------|
| `THOUGHTS_ANALYSIS_20251029_001051.pt.md` | `ANALISE_THOUGHTS_...` |
| `FULL_OFFSETS_REPORT_20251029_001658.pt.md` | `RELATORIO_OFFSETS_COMPLETO_...` |
| `OFFSETS_DICTIONARY_20251028_234952.pt.md` | `DICIONARIO_OFFSETS_...` |
| `WORLD_DATA_REPORT.pt.md` | `RELATORIO_WORLD_DATA` |
| `MEMORY_LAYOUT_SYSTEM_ANALYSIS.pt.md` | `ANALISE_SISTEMA_MEMORY_LAYOUT` |
| `LOCATION_CAPABILITIES_ANALYSIS.pt.md` | `ANALISE_CAPACIDADES_LOCALIZACAO` |
| `python_implementation/docs/COMPLETE_STRUCTURE_MAPPING.pt.md` | `ESTRUTURA_COMPLETA_MAPEAMENTO` |
| `python_implementation/reports/FINAL_GEOGRAPHIC_REPORT.pt.md` | `RELATORIO_GEOGRAFICO_FINAL` |
| `python_implementation/reports/FINAL_DF_MEMORY_MAPPING_REPORT.pt.md` | `RELATORIO_FINAL_MAPEAMENTO_MEMORIA_DF` |
| `python_implementation/reports/FINAL_MISSION_COMPLETED_SUMMARY.pt.md` | `SUMARIO_FINAL_MISSAO_COMPLETADA` |
| `python_implementation/reports/DETAILED_STATISTICS.pt.md` | `ESTATISTICAS_DETALHADAS` |
| `python_implementation/reports/DETAILED_CATEGORY_ANALYSIS_*.pt.md` | `ANALISE_CATEGORIAS_DETALHADA_*` |

The translated files were also renamed: `FINAL_STRUCTURE.md` (was `ESTRUTURA_FINAL`) and
`ADAPTED_GITIGNORE.md` (was `GITIGNORE_ADAPTADO`). `docs/MEMORY_LAYOUT_MAPPING.md` and some files in
`python_implementation/reports/` are a mix of English and Portuguese and were left as they are.

## Not changed

- Log messages, comments and docstrings in the Python code are mostly Portuguese.
- Some generated data and file-name prefixes written by the scripts are Portuguese (e.g. `output/geographic/geografia_e_coordenadas_detalhado.json`).
  They are produced by code, so renaming them would change program behaviour.
