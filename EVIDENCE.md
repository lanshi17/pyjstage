# Evidence Report — Verification gauntlet baseline for pyjstage2 (Tier 2)

- Spec approval: **obtained from the user** — the approval form was answered
  `{"approval": "approve"}` against `SPEC.md` as written.
- Source state: commit `ee89dfec92acb20dfdefb498f1397d4372f7488d`,
  tree `3c65097465d8ca502eca7ce818231e4df2146a87`.
  Computed by `tools/source_state.sh`, which fails on a dirty worktree.
- Toolchain: Python 3.12.13; pytest 9.2.0; coverage 7.18.0; mypy 2.4.1;
  flake8 7.5.0; mutmut 3.10.0; hypothesis 6.170.40; pytest-randomly 5.1.0;
  pip-audit 2.10.1. Exact versions are pinned by the committed `uv.lock`;
  pip-audit is invoked as `uvx pip-audit==2.10.1`.
- Entry point: `bash tools/gauntlet.sh`
- Independent verification: **not performed** — Tier 2 does not require the
  Tier 3 verifier protocol; no fresh-context verifier was run against this state.

## Spec → Test mapping

All rows were produced by the final fresh run at the source state above,
except the negative-control rows, which are one-time experiments recorded below.

| Scenario | Test / command | Status |
|---|---|---|
| gauntlet passes on a clean checkout | `bash tools/gauntlet.sh` → exit 0, `GAUNTLET PASSED` | pass |
| a failing test fails the entry point | temp `pyjstage/test/test_zz_fail.py`; gauntlet exited 1 and named `test/test_zz_fail.py:2: AssertionError` | pass (control) |
| existing behavior is preserved | `test/test_pyjstage.py`, `test/test_result.py`, `test/test_status.py` unchanged (`git diff master` is empty); final run `59 passed, 1 skipped` | pass |
| types are clean | `python -m mypy pyjstage` → 0 errors in 10 files | pass |
| lint is clean | `flake8 pyjstage test --max-complexity=10` and `flake8 --config pyjstage/setup.cfg --max-complexity=10 tools` → 0 findings | pass |
| coverage gate blocks untested library lines | `coverage report --fail-under=100` → 320/320 lines, 16/16 branches; `--fail-under=101` exited 1 | pass (control) |
| mutation gate blocks unclassified survivors | `tools/check_mutation.py` → 627/634 killed, 7 allowlisted equivalents, 0 timeouts; unlisted/mismatch/stale controls exit 1 | pass (control) |
| query parameters and parsed fields are contract-tested | `test/test_contract.py::TestQueryContract::*`, `::TestUrlContract::*`, `::TestParsedContract::*`, `::TestStatusContract::*` | pass |
| properties hold for encoding and tolerant parsing | `test/test_properties.py` → 6 tests × 50 examples; breaking `_encode_value` failed 1/6 | pass (control) |
| the library executes end to end over a socket | `tools/smoke.py` → 3 loopback requests, parsed search and list fixtures; wrong DOI exited 1 | pass (control) |
| supply chain is clean | `uvx pip-audit==2.10.1 --path <venv site-packages> --skip-editable` → 0 vulns; `tools/licenses.py` → 39 packages, no missing/copyleft; `check_secrets.sh` → no match; negative controls exit 1 | pass (control) |
| suite is order-independent | `pytest -p randomly --randomly-seed=12345` and `--randomly-seed=67890` → both pass | pass |
| source state is identifiable | `tools/source_state.sh` → commit/tree printed; dirty tree exited 1 | pass (control) |
| Must NOT: runtime behavior unchanged | existing tests untouched + exact-value contract tests over both fixtures | pass |
| Must NOT: existing assertions and live gate unchanged | `git diff master --` those test files is empty; live test still `skipUnless(JSTAGE_LIVE)` | pass |
| Must NOT: no runtime dependencies added | `git diff master -- pyjstage/pyproject.toml` changes only `[tool.*]` sections; package `dependencies` unchanged | pass |
| Must NOT: no gate suppressions | `grep -rnE '# noqa\|# type: ignore\|pragma: no cover'` over `pyjstage/pyjstage`, `pyjstage/test`, `tools` → no matches | pass |
| Must NOT: thresholds not lowered | coverage still 100%; mutation survivors require an allowlist reason | pass |
| Must NOT: flake8 config unchanged | `git diff master -- pyjstage/setup.cfg` is empty | pass |

## Gauntlet (final fresh run)

Run after the last code edit, on commit `ee89dfe`; output captured verbatim
from `bash tools/gauntlet.sh` (exit 0).

| Layer | Command | Result |
|---|---|---|
| Tests | `pytest -q -p no:randomly` | 59 passed, 1 skipped, 69 subtests |
| Types | `mypy pyjstage` | 0 errors in 10 source files |
| Lint | `flake8 pyjstage test --max-complexity=10`; `flake8 --config pyjstage/setup.cfg --max-complexity=10 tools` | 0 findings |
| Coverage | `coverage run --branch -m pytest`; `coverage report --fail-under=100` | 320/320 statements, 16/16 branches, 100% (the `if __name__ == '__main__':` demo block is excluded by `[tool.coverage.report]`) |
| Mutation | `mutmut run`; `mutmut export-cicd-stats`; `tools/check_mutation.py` | 627/634 killed (98.9%), 7 equivalent survivors, 0 timeouts, 0 no-tests, 0 suspicious, 0 segfaults |
| Property-based | `pytest -q -p no:randomly test/test_properties.py` | 6 tests, 50 examples each |
| Real execution | `tools/smoke.py` | 3 loopback requests; parsed search and list fixtures |
| Supply chain | `uvx pip-audit==2.10.1 --path <site-packages> --skip-editable`; `tools/licenses.py`; `tools/check_secrets.sh` | 0 known vulnerabilities; 39 packages, no missing/copyleft; no secret match |
| Suite health | `pytest -p randomly --randomly-seed=12345`; seed 67890 | both pass |
| Source state | `tools/source_state.sh` | commit `ee89dfe…`, tree `3c65097…` |

The 7 allowlisted survivors are codec-alias/omitted-default mutants in
`Pyjstage._request` and `Pyjstage.build_query`; each entry in
`tools/mutmut_allowlist.txt` carries its reason (UTF-8 codec names are
case-insensitive and `urllib.parse.quote` defaults to UTF-8).

## Negative controls (checkers proven to fail before trusting their pass)

| Checker | Known-bad input | Result |
|---|---|---|
| coverage gate | `coverage report --fail-under=101` | exit 1 |
| mypy | `/tmp/type_error.py` with `x: int = "s"` | 1 error, exit 1 |
| flake8 | `/tmp/lint_error.py` with unused `import os` | F401, exit 1 |
| `check_mutation.py` | survivor absent from allowlist | exit 1 |
| `check_mutation.py` | stats say 1 survivor, results list none | exit 1 |
| `check_mutation.py` | allowlist entry that no longer survives | exit 1 |
| `check_mutation.py` | empty survivor list with stats agreeing | exit 0 (pass path) |
| `check_secrets.sh` | temp file containing an AWS-key-shaped string (`AKIA` + 16 uppercase letters) | exit 1 |
| `tools/licenses.py` | synthetic `fake-1.0.dist-info` with `License: GPL-3.0` | exit 1 |
| `tools/source_state.sh` | dirty worktree | exit 1 |
| property suite | `_encode_value` mutated to `return str(raw_value)` | 1 failed, 5 passed |
| `tools/smoke.py` | expected DOI changed to `wrong-doi` | exit 1 |
| gauntlet entry point | temp test `assert 1 == 2` | exit 1, failure named |

Each control was a one-time experiment; the mutated file was restored, and
`git status` was clean before the final run. The entry-point control's temp
test file was deleted.

## Layers not run as specified

- **N-A:** none — every layer in the spec applies to this project.
- **UNAVAILABLE:** none.
- **SUBSTITUTED:** changed-line coverage → whole-library line+branch coverage
  at 100%. The library's changed lines are annotations only, so a diff-scoped
  gate would have been vacuous. This substitute cannot detect an untested line
  that exists only outside the measured `pyjstage/pyjstage` tree; the gate
  measures the package, not test or tool code.
- **SUBSTITUTED (scope limit, not a pass claim):** `check_secrets.sh` is a
  three-pattern tracked-file grep (AWS access key, PEM private key, GitHub
  token), not a general secret scanner; it cannot recognize formats outside
  those patterns. `tools/licenses.py` fails on missing metadata and
  GPL/AGPL, but does not evaluate full license compatibility.

## Independent verification

- Verifier: none.
- Rounds: 0 of 2.
- Grading: n/a.
- Attacked: the adversarial work done here was the negative-control table
  above plus mutation testing; that is self-attack, not independent review.
- Findings: none from a verifier.
- Fixed after the last verified state: not applicable — no verified state exists.

## Dismissed review findings

- none — no external review was run. Two defects found during development were
  fixed, not dismissed: an incorrect `article_link` default assertion in
  `test_contract.py`, and a synthetic feed missing the `prism` namespace
  declaration. `check_mutation.py` also initially rejected an empty survivor
  list; it now accepts one when the stats agree, and both paths are controls.

## Structural blind spot

- The suite and smoke test never call the live J-STAGE service; the gated
  `test_live_list_and_search` was skipped. All parsing evidence comes from two
  fixtures and synthetic feeds, so real-service drift is not covered.
- `lxml` is untyped under mypy via a module-scoped override; parser element
  access is therefore not type-checked. The override is the only suppression
  in the change.
- Mutation kills are attributed by mutmut to the first failing test, so
  627/634 validates the suite as a whole, not each individual test. The
  property suite was separately exercised by a direct negative control.
- The gauntlet needs network access for `pip-audit`; an offline run fails
  closed rather than skipping the layer.

## Honest notes

- Baseline mutation on the pre-existing suite was 332/634 killed (52.4%).
  It is now 627/634 (98.9%); the 7 survivors are classified equivalents in the
  allowlist, not silently ignored.
- The first dependency audit found 11 known vulnerabilities in `certifi`,
  `idna`, and `urllib3`. The pinned runtime versions were upgraded in
  `uv.lock` (certifi 2026.11.20, idna 3.21, urllib3 2.8.0) and the audit now
  reports 0. No runtime dependency was added.
- `uv sync` was run after adding the dev group; `uv.lock` is committed.
- EVIDENCE.md is written after the final run, so the cited commit is the code
  state that ran; this file itself is committed separately and is not part of
  the measured state.
