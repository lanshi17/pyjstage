# pyjstage - Python 3.12 Compatible

![Python 3.12](https://img.shields.io/badge/python-3.12-blue)
![License: MIT](https://img.shields.io/badge/license-MIT-green)
[![PyPI version](https://img.shields.io/pypi/v/pyjstage2.svg)](https://pypi.org/project/pyjstage2/)

## Overview

[J-STAGE WebAPI](https://www.jstage.jst.go.jp/static/pages/OtherJstageServices/TAB2/-char/ja) Wrapper for Python 3.

- J-STAGE is an electronic journal platform for science and technology information in Japan, developed and managed by the Japan Science and Technology Agency (JST).
- This fork adds **Python 3.12 support** and updates dependencies to modern versions.

**Package:** [pyjstage2 on PyPI](https://pypi.org/project/pyjstage2/) · **Source:** [lanshi17/pyjstage](https://github.com/lanshi17/pyjstage)

## Acknowledgments

This project is modified based on [matsurih/pyjstage](https://github.com/matsurih/pyjstage) (v0.0.2).

Original PyPI package: [pyjstage 0.0.2](https://pypi.org/project/pyjstage/)

Special thanks to the original author [@matsurih](https://github.com/matsurih) for creating this useful J-STAGE API wrapper.

## What's New in This Fork

### Python 3.12 Compatibility

The original `pyjstage` (v0.0.2) was built for Python 3.6+ and cannot run on Python 3.12 due to:
1. Old `lxml==4.4.2` that fails to compile (removed `longintrepr.h` in Python 3.12)
2. Old `urllib3==1.25.7` incompatible with Python 3.12
3. Absolute imports that break in Python 3.12

This fork fixes all these issues:

| Package | Original | Forked |
|---------|----------|--------|
| lxml | 4.4.2 | >=5.0.0 |
| requests | 2.22.0 | >=2.31.0 |
| urllib3 | 1.25.7 | >=2.0.0 |
| certifi | 2019.11.28 | >=2023.0.0 |

### Code Changes

- **Relative imports**: Changed all absolute imports to relative imports (e.g., `from result import Result` → `from .result import Result`)
- **Private method name mangling**: Fixed `__finish_setup()` → `_finish_setup()` in `Result` class to work with Python 3.12's stricter name mangling
- **Added `__init__.py` export**: Added `from .pyjstage import Pyjstage` for cleaner imports

## Prerequisites

- Python >= 3.12

## Setup

### From PyPI

```shell
$ pip install pyjstage2
```

### Using uv (development, recommended)

```shell
$ uv sync
```

### Using pip (editable)

```shell
$ pip install -e ./pyjstage
```

## Usage

### Basic Usage

```python
from pyjstage.pyjstage import Pyjstage

jstage = Pyjstage()

# Search by ISSN
ret_search = jstage.search(issn='2186-6619', count=3)

# List articles in a journal
ret_list = jstage.list(issn='2186-6619')

# ret_(search/list) is a (Search/List)Result Object.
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

### Using Proxy (for restricted networks)

If you're behind a firewall or need a proxy:

```python
from pyjstage.pyjstage import Pyjstage
import requests

# Set proxy
proxies = {
    'http': 'http://127.0.0.1:7890',
    'https': 'http://127.0.0.1:7890'
}

# Monkey-patch requests to use proxy
original_get = requests.get
def proxied_get(*args, **kwargs):
    kwargs['proxies'] = proxies
    kwargs['timeout'] = 15
    return original_get(*args, **kwargs)

requests.get = proxied_get

jstage = Pyjstage()
result = jstage.search(keyword='人工知能', count=5)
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

## Testing

### Verification Gauntlet

`tools/gauntlet.sh` runs the full verification stack from the repository root:
the unit and contract tests, mypy, flake8, 100% line/branch coverage of the
library, mutation testing against a checked-in equivalence allowlist, property
tests, a loopback HTTP smoke test, a dependency vulnerability audit, a license
inventory, a secret scan, and two randomized-order suite runs. It needs one
`uv sync` and a clean git worktree; the approved contract is in `SPEC.md`.

```shell
$ uv sync
$ bash tools/gauntlet.sh
```

### Local Data Test (No Network Required)

```shell
$ uv run python test_jstage.py
```

Tests XML parsing with local test data.

### API Test (With Proxy)

```shell
$ uv run python test_api_with_proxy.py
```

Tests real API requests through proxy (default: port 7890).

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


### v0.1.2 (2026-06-16)

- **Fix**: Null-safe XML parsing in `SearchResult` and `ListResult` — handles missing/empty XML elements without raising `AttributeError`
- **Fix**: `WARN_002` (too many results) is now treated as a warning instead of raising an error, since the API still returns valid data

### v0.1.1 (2026-05-18)

- First PyPI release as `pyjstage2`
- Python 3.12 compatibility
- Updated dependencies (lxml >=5.0, requests >=2.31, urllib3 >=2.0)

## License

- MIT License, see [LICENSE](pyjstage/LICENSE) file.
