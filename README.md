<div align="center">

<img src="assets/flow.svg" alt="incidentkit animated workflow" width="100%">

# IncidentKit

**Turn scattered incident notes into a timestamped timeline and a useful post-incident review.**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB) ![Standard library](https://img.shields.io/badge/runtime-standard%20library-16A34A) ![MIT](https://img.shields.io/badge/license-MIT-8B5CF6)

</div>

Incident reviews often mix events, decisions and follow-up work in chat threads. IncidentKit keeps those records together in a small local database and produces a Markdown report that can be reviewed in Git.

## Features

- Create incidents with severity and lifecycle status.
- Append timestamped events and assign follow-up actions.
- Generate a Markdown report with timeline and action items.
- List open incidents without a hosted service.

## Quick start

Python 3.10 or newer. No third-party packages are required.

```bash
python3 main.py new "Checkout errors" --severity high
python3 main.py event 1 "Alert fired; error rate exceeded 5%" --kind detection
python3 main.py action 1 "Add a regression test" --owner "platform"
python3 main.py report 1 --output review.md
```

Run the built-in command reference with:

```bash
python3 main.py --help
```

## Verify

```bash
python3 main.py --self-test
python3 -m unittest discover -s tests -v
```

The tests use temporary files or databases and synthetic records. They do not modify your personal data.

## Data and privacy

The database is local. Reports contain only information entered by the operator; no telemetry or network access is used.

## Project layout

- main.py — application and built-in self-test.
- tests/test_main.py — automated core checks.
- assets/flow.svg — animated project workflow mark.
- LICENSE — MIT.

## Contributing

Bug reports should include the command, a small reproducible input and the observed output. Keep changes focused and run the test suite before opening a pull request.

## License

MIT. See [LICENSE](LICENSE).
