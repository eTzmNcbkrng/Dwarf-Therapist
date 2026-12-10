# Data Directory

> 🌐 English | [Português](README.pt.md)

This folder holds data extracted from, and analysed about, Dwarf Fortress.

## Structure

```
data/
├── README.md                                    # This file
├── complete_dwarves_data.json                   # Main dataset (IGNORED)
├── complete_memory_layout_analysis.json         # Layout analysis (IGNORED)
└── dwarves_data.json                           # Earlier dataset (IGNORED)
```

## Main Files

### `complete_dwarves_data.json`
- **Size**: ~2.3MB (104,192 lines)
- **Contents**: 243 dwarves with complete data
- **Structure**: JSON with metadata + array of dwarves
- **Data points**: 8,280 unique points
- **Categories**: skills, attributes, equipment, wounds

### `complete_memory_layout_analysis.json`
- **Size**: ~195KB
- **Contents**: Complete analysis of the memory layouts
- **Coverage**: 77 different Dwarf Fortress versions
- **Platforms**: Windows, Linux, macOS

## Git Ignore

The JSON files are ignored by git because of their size and sensitive nature (process data).

To generate the data:
```bash
python ../src/complete_dwarf_reader.py
```

To analyse the data:
```bash
python ../analysis/analyze_json_simple.py
```

## Supported Formats

- **JSON**: main interchange format
- **CSV**: export available through the analysis scripts
- **Pickle**: cache for complex analyses (not committed)

## Security

⚠️ **Important**: These files contain data extracted from the memory of the Dwarf Fortress process. They should not be shared publicly for privacy and security reasons.
