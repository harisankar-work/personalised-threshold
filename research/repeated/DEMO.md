# Public synthetic schema smoke test

The four CSVs in `demo/` contain **50 invented people and 250 invented ratings**.
They are generated from a fixed seed, use synthetic identifiers, and contain no
copied participant records or fitted empirical response coefficients. The
manifest labels their purpose and records hashes of canonical LF CSV bytes;
the loader accepts Windows CRLF checkouts without changing the records. They demonstrate the same
input grains and core variable types as `SCHEMA.md` with a smaller sample.

From a clean clone, install the pinned research requirements into a new venv:

```sh
python -m venv .venv-research
# Linux/macOS:
.venv-research/bin/python -m pip install -r research/repeated/requirements.txt
.venv-research/bin/python research/repeated/demo_pipeline.py --output smoke-output
# Windows: replace .venv-research/bin/python with .venv-research/Scripts/python.exe.
```

The runner checks hashes, joins, complete profiles and outcome definitions; calls
the released fixed-effects contrast, response-profile and person-bootstrap code;
runs a 25-intersection respondent/creative-disjoint Ridge demonstration; and writes
aggregate JSON and a clearly labeled synthetic plot. It does not modify the
deployed model, operational decisions, primary exclusions, or research reference.
The empirical loader deliberately retains its strict original-study assertions.
Do not pass these examples to the original-study reproduction command or compare
their generated metrics with `49C_FINAL_RESEARCH_EVIDENCE.json`.

To regenerate the *same* synthetic inputs, add `--generate-fixture`; this option
writes only into `--input` (default `research/repeated/demo/`). Generated values
are assumptions for exercising software, not supplementary observations.

The GitHub workflow uses an Ubuntu runner, installs dependencies, runs the public
application tests, and executes this demonstration in an isolated research venv.
A passing workflow establishes a clean Linux **software smoke test**. Reproducing
the real study's numerical results still requires authorized originals and the
separate instructions in `49C_FINAL_REPRODUCIBILITY.md`. Neither step establishes
independent scientific validation of recruitment, consent or prediction transfer.
