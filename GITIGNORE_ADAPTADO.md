# 🛡️ Adapted .gitignore - Dwarf Therapist

> 🌐 English | [Português](GITIGNORE_ADAPTADO.pt.md)

## ✅ Adaptation Complete

The `.gitignore` setup was **fully adapted** for Dwarf Therapist with its Python implementation, covering both the original C++/Qt5 code and the new Python code.

## 📁 .gitignore Layout

```
Dwarf-Therapist/
├── .gitignore                    # 🆕 MASTER GITIGNORE
└── python_implementation/
    └── .gitignore               # 🆕 PYTHON-SPECIFIC
```

## 🔧 **Categories Covered**

### 📦 **C++/Qt5 build system**
```gitignore
build*/
CMakeCache.txt
CMakeFiles/
*.cmake
*.pro.user
moc_*.cpp
qrc_*.cpp
ui_*.h
*.qm
```

### 🐍 **Python implementation**
```gitignore
__pycache__/
*.py[cod]
build/
dist/
*.egg-info/
venv/
.venv/
env/
```

### 🎮 **Dwarf Fortress specific**
```gitignore
saves/
*.dat
*.sav
world*.sav
*.dmp
*.bin
memory_dumps/
df_memory_*.bin
```

### 📊 **Project data & analysis**
```gitignore
data/*.json
!data/sample_*.json
!data/README.md
analysis/output/
*.pkl
*.pickle
*.log
logs/*.log
!logs/README.md
```

### 💻 **Development tools**
```gitignore
.vscode/
.idea/
*.swp
.pytest_cache/
.coverage
htmlcov/
docs/_build/
```

### 🔒 **Security & configuration**
```gitignore
.env
.env.local
secrets.json
api_keys.txt
*.key
*.pem
config_local.*
settings_local.*
```

## 🎯 **Specific Features**

### ✅ Sensitive data protection
- **Large JSONs** ignored (complete_dwarves_data.json ~2.3MB)
- **Memory dumps** protected
- **Debug logs** not committed
- **Local configuration** preserved

### ✅ Structure preservation
- **READMEs** always included (`!*/README.md`)
- **Samples** preserved (`!data/sample_*.json`)
- **Documentation** protected

### ✅ Multi-platform support
- **Windows**: Thumbs.db, *.lnk, [Dd]esktop.ini
- **macOS**: .DS_Store, .AppleDouble, Icon?
- **Linux**: *~, .fuse_hidden*, .Trash-*

### ✅ Performance & monitoring
- **Profiling**: *.prof, *.pstats
- **Benchmarks**: benchmark_*.json
- **Memory usage**: memory_usage_*.csv
- **Performance logs**: performance.log

## 📋 **Ignored vs Included**

### 🚫 **IGNORED** (not committed)
- `data/*.json` - large datasets
- `logs/*.log` - execution logs
- `build*/` - build files
- `__pycache__/` - Python cache
- `venv/` - virtual environment
- `*.tmp` - temporary files

### ✅ **INCLUDED** (committed)
- `data/README.md` - data documentation
- `logs/README.md` - log documentation
- `src/*.py` - Python source code
- `docs/` - project documentation
- `requirements.txt` - dependencies
- `setup.py` - package configuration

## 🎉 **Benefits**

| Aspect | ❌ Before | ✅ After |
|--------|----------|----------|
| **Coverage** | Basic C++ only | C++ + Python + DF-specific |
| **Protection** | Builds ignored | Sensitive data + builds + logs |
| **Organisation** | Simple list | Categorised and documented |
| **Multi-platform** | Basic Windows | Windows + macOS + Linux |
| **Security** | No secrets protection | APIs, keys, envs protected |

The project now has robust protection against accidentally committing:
- Large datasets (2.3MB+ JSONs)
- Development logs
- Local configuration
- Secrets and API keys
- Temporary files
- Builds and caches
