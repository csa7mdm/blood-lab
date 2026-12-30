# Contributing

The goal of this repository is measurements other people can repeat. Small changes are welcome.

## What helps most

- Run the benchmarks on another machine or OS and share the raw output.
- Report a plan where the Rust and Blood versions print different output.
- Report a number or claim you could not reproduce.

## Before you open a pull request

```bash
cd rust && cargo test --locked
```

If you changed the port, also run the steps under **Reproduce** in the README and attach the output.

- Keep one pull request to one change.
- A change in behaviour needs a test that fails without it.
- Add new logs under `log/`; do not edit old ones.
- Say which machine, OS and compiler versions produced any number.
