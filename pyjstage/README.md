# pyjstage2

![Python 3.12](https://img.shields.io/badge/python-3.12-blue)
![License: MIT](https://img.shields.io/badge/license-MIT-green)
[![PyPI version](https://img.shields.io/pypi/v/pyjstage2.svg)](https://pypi.org/project/pyjstage2/)

**PyPI:** <https://pypi.org/project/pyjstage2/> · **GitHub:** <https://github.com/lanshi17/pyjstage> · **Changelog:** <https://github.com/lanshi17/pyjstage/blob/master/README.md#changelog>

## Overview

[J-STAGE WebAPI](https://www.jstage.jst.go.jp/static/pages/OtherJstageServices/TAB2/-char/ja) Wrapper for Python 3.

- J-STAGE is an electronic journal platform for science and technology information in Japan, developed and managed by the Japan Science and Technology Agency (JST).
- This package is a **Python 3.12 compatible fork** of [pyjstage](https://pypi.org/project/pyjstage/).

## Acknowledgments

This project is modified based on [matsurih/pyjstage](https://github.com/matsurih/pyjstage) (v0.0.2).

Special thanks to the original author [@matsurih](https://github.com/matsurih) for creating this useful J-STAGE API wrapper.

## What's Changed

| Package | Original | Forked |
|---------|----------|--------|
| lxml | 4.4.2 | >=5.0.0 |
| requests | 2.22.0 | >=2.31.0 |
| urllib3 | 1.25.7 | >=2.0.0 |
| certifi | 2019.11.28 | >=2023.0.0 |

- Fixed absolute imports to relative imports
- Fixed private method name mangling (`__finish_setup` → `_finish_setup`)
- Added `__init__.py` export for cleaner imports

## Prerequisites

- Python >= 3.12

## Installation

```shell
$ pip install pyjstage2
```

> **Note**: The distribution name is `pyjstage2`, but the import package remains `pyjstage` — kept identical to the original [pyjstage](https://pypi.org/project/pyjstage/) so existing code works unchanged. Install with `pip install pyjstage2`, import with `from pyjstage import Pyjstage`.

## Usage

### Basic Usage

```python
from pyjstage.pyjstage import Pyjstage

jstage = Pyjstage()

# Search by ISSN
ret_search = jstage.search(issn='2186-6619', count=3)

# List articles in a journal
ret_list = jstage.list(issn='2186-6619')
```

### Accessing Results

```python
for entry in ret_search.entries:
    print(f"Title: {entry.title}")
    print(f"Author: {', '.join(entry.author.get('ja', []))}")
    print(f"Journal: {entry.material_title.get('ja', '')}")
    print(f"Year: {entry.pubyear}")
    print(f"DOI: {entry.doi}")
    print(f"Link: {entry.link}")
```

### Search Parameters

```python
jstage.search(
    pubyearfrom=2020,      # Search from year
    pubyearto=2024,        # Search to year
    material='journal',    # Journal name contains
    article='title',       # Article title contains
    author='name',         # Author name contains
    keyword='AI',          # Keyword contains
    issn='2186-6619',      # ISSN
    count=10               # Number of results (max 1000)
)
```

## Important Notes

### What J-STAGE API Provides

- ✅ **Literature search** - Search by ISSN, keyword, author, year, etc.
- ✅ **Metadata** - Title, author, journal, year, DOI, page numbers
- ✅ **Article links** - Links to J-STAGE article pages

### What J-STAGE API Does NOT Provide

- ❌ **Full-text PDF download** - The API does not provide direct PDF downloads
- ❌ **Full-text content** - The API returns metadata, not full article text

To access full-text content, use the `link` or `doi` fields to visit the publisher's website.

## Changelog
### v0.1.5 (2026-12-10)

- **Docs**: README and the PyPI project page now link to each other; `pip install pyjstage2` is the documented install path

### v0.1.4 (2026-12-10)

- **Breaking**: `SearchEntry.author` values are now `list[str]` (one name per co-author); they previously kept only the first `<name>` and silently dropped co-authors documented in the J-STAGE API manual
- **Added**: typed `ListQuery`/`SearchQuery` dataclasses with `Pyjstage.list_with()`/`search_with()`; the legacy keyword-argument `list()`/`search()` remain as compatibility shims
- **Added**: configurable request `timeout` (default 30s); non-2xx HTTP responses now raise `requests.HTTPError` via `raise_for_status()` instead of surfacing as XML parse errors
- **Added**: `UnknownStatusError` and `UnknownServiceCodeError` replace bare `Exception` on undocumented API codes
- **Removed**: never-raised `JstageWarning`/`TooManyResultsError` and the empty `crawler` package
- **Tests**: HTTP calls are mocked against local XML fixtures; the live API test runs only with `JSTAGE_LIVE=1`
- **Added**: `tools/gauntlet.sh` verification gauntlet — contract/property tests, 100% line/branch coverage, mutation testing with an equivalence allowlist, a loopback smoke test, dependency audit, secret scan, and randomized-order runs
- **Changed**: full `Optional[...]` type annotations and an explicit `__all__` export; no runtime behavior change

### v0.1.3 (2026-08-30)

- **Fix**: `Pyjstage.list()` crashed with `AttributeError` when `volorder` was omitted — README's own example now works (same None-handling as `search()`)
- **Fix**: test suite is now runnable (`pyjstage.*` package imports, cwd-independent resource paths); CI actually discovers and runs all 20 tests
- **Build**: migrated to PEP 621 `pyproject.toml`; removed `setup.py`, `MANIFEST.in` and requirements files; dropped unused dependencies (`certifi`, `chardet`, `idna`)
- **CI**: publish workflow uses `python -m build` + `twine check`; test workflow runs on Python 3.12
- **Docs**: clarified distribution name (`pyjstage2`) vs import name (`pyjstage`)

### v0.1.2 (2026-06-16)

- **Fix**: Null-safe XML parsing in `SearchResult` and `ListResult` — handles missing/empty XML elements without raising `AttributeError`
- **Fix**: `WARN_002` (too many results) is now treated as a warning instead of raising an error, since the API still returns valid data

### v0.1.1 (2026-05-18)

- First PyPI release as `pyjstage2`
- Python 3.12 compatibility
- Updated dependencies (lxml >=5.0, requests >=2.31, urllib3 >=2.0)

## Source Code

- Repository: <https://github.com/lanshi17/pyjstage>
- README: <https://github.com/lanshi17/pyjstage#readme>
- Changelog: <https://github.com/lanshi17/pyjstage/blob/master/README.md#changelog>
- Issues: <https://github.com/lanshi17/pyjstage/issues>
- PyPI: <https://pypi.org/project/pyjstage2/>

## License

MIT License - see [LICENSE](https://github.com/lanshi17/pyjstage/blob/master/LICENSE) file.
