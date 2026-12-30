# blood-lab: a real 900-line Rust tool, ported to Blood on Windows 11

[![ci](https://github.com/csa7mdm/blood-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/csa7mdm/blood-lab/actions/workflows/ci.yml)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/csa7mdm/blood-lab/badge)](https://scorecard.dev/viewer/?uri=github.com/csa7mdm/blood-lab)
[![OpenSSF Best Practices](https://www.bestpractices.dev/projects/19089/badge)](https://www.bestpractices.dev/projects/19089)
[![License: Apache 2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
![Blood 0.0.26](https://img.shields.io/badge/Blood-0.0.26-dc1f3a)

We ported [mizan-dag](https://github.com/csa7mdm/mizan-dag), a scheduler for parallel coding agents, from Rust to [Blood](https://github.com/anomalyco/blood) 0.0.26. Same input, same output, same tests. Every script and log is here.

> Unofficial. Not affiliated with Anomaly. Blood is early pre-alpha and its authors say not to use it in production. We keep shipping the Rust version.

## Start here

| You want | Go to |
|---|---|
| The speed and size numbers | [Result](#result) |
| What passing tests failed to catch | [40 planted bugs](#would-your-tests-notice-40-planted-bugs) |
| The Blood code, next to the Rust original | [`port/main.blood`](port/main.blood), [`rust/src/main.rs`](rust/src/main.rs) |
| To run it yourself | [Reproduce](#reproduce) |
| To share a result or report a problem | [CONTRIBUTING.md](CONTRIBUTING.md) |

## Result

| Question | Rust 1.100.1 | Blood 0.0.26 |
|---|---|---|
| Simulation, 30 tasks x 100k runs, `-O3` | **62 to 74 ms** | 91 to 113 ms |
| Same, Rust as we ship it (`opt-level=z`) | 119 to 122 ms | **91 to 113 ms** |
| Process start to exit, tiny plan | 10 to 11 ms | 10 to 11 ms |
| Check after a one-line edit | 400 ms | 340 ms |
| Release build after a one-line edit | 7.3 s (`z`, fat LTO) | **3.2 s** |
| Binary size | **314 KiB** (`z`), 362 KiB (`-O3`) | 500 KiB |
| Shared command-line tests | 13 of 13 | 13 of 13 |
| Random plans with identical output | reference | 1,524 of 1,524 |

Simulation ranges are the medians of two separate benchmark runs of 9 samples each. Rust at `-O3` was about 1.5x faster in both.

## What the tests missed

The first Blood version passed all 13 command-line tests and was still wrong. It printed `3000.0` where Rust prints `3000`. Comparing 824 plans byte for byte found 576 mismatches, all runs that printed that field. One fix later: 1,524 plans, 0 mismatches.

## Would your tests notice? 40 planted bugs

![40 planted bugs: 17 caught by the tests and the comparison, 17 only by the comparison, 6 by neither](content/40-bugs/card-en.png)

One missed bug is an anecdote, so we planted 40 more in the Rust version: one operator or constant changed each time, picked by a fixed random seed from 173 candidates.

| Check | Bugs caught | Median time |
|---|---|---|
| 19 written tests (6 unit, 13 command-line) | 17 of 40 | 1.0 s |
| 324 generated plans compared with the original | **34 of 40** | 7.4 s |

The comparison caught everything the tests caught, plus 17 more. Six got past both. At least two of those cannot change the output (`>` to `>=` when tracking a maximum), and one only affects the timing field, which the comparison skips on purpose. Comparing the original with itself gives 0 mismatches.

The catch: this needs a trusted original to compare with. It fits ports, rewrites and refactors, not new features.

For a ready-made tool, see [rust-anything](https://github.com/erkamyaman/rust-anything), [behave](https://github.com/emirmrkaljevic/behave) or [port-anything](https://github.com/karolkulesza/port-anything). Our script is specific to this program.

## A race in our own lock

We pointed [tear](https://github.com/anomalyco/tear) 0.4.0 at the lock Mizan uses to stop two verification runs from overlapping. It failed on run 33 and shrank the failure to five steps: a run that outlives its time limit deletes the next run's lock, so a third run starts beside the second. The existing test for that lock was passing. With the fix, 2,000 runs pass. Test and output are in [`tear/`](tear).

We found this in testing. We have no evidence it ever happened in real use.

## Input and options

Both builds take one plan file: `mizan-dag <tasks.json> [--runs 5000] [--prefix 3000] [--paid-factor 1.0] [--log <file.jsonl>]`.

The file is a JSON array of tasks, or `{"tasks": [...]}`. Each task has an `id` and may have `est_tokens`, `est_secs`, `read_files`, `write_files`, `depends_on`, `non_pii`, `deterministic_local`, `needs_frontier` and `needs_local_gpu`. The result is JSON on standard output. Exit code 1 means the plan was rejected, 2 means wrong arguments.

## Reproduce

```bash
cd port && blood check && blood build --release -o ../blood.exe
cd ../rust && cargo build --release && DAG_BIN=../blood.exe cargo test --test cli
cd .. && python bench/diff.py <rust-exe> <blood-exe> 1500
python bench/bench.py rust=<rust-exe> blood=<blood-exe>
python bench/mutate.py <rust-exe> 40 <empty-work-dir> > log/mutate.json   # several minutes
```

Windows needs Clang 16+ and the Visual Studio C++ tools. Use absolute paths for `DAG_BIN`.

## Limits

- The 40 planted bugs are simple operator changes in one program. Real AI mistakes may look different.
- One machine (Intel, Windows 11), one program, one Blood version.
- An AI agent (Claude Opus 5.6) wrote the port with the Rust source and Blood's bundled guide open. This is not a test of writing from scratch.
- The six Rust unit tests were not ported. Their plans run through the comparison script instead.
- `inner_ms` for startup is not comparable: Blood starts its clock after reading the file, Rust before.

Apache-2.0, like the original.

## More from this workshop

| Project | What it does |
|---|---|
| [mizan-dag](https://github.com/csa7mdm/mizan-dag) | The scheduler ported here: no two agents edit the same file |
| [mizan](https://github.com/csa7mdm/mizan) | Local-first control plane for coding agents |
| [a2a-gateway](https://github.com/csa7mdm/a2a-gateway) | Rust edge gateway for agent-to-agent traffic |
| [DotNetDevMCP](https://github.com/csa7mdm/DotNetDevMCP) | Compiler-backed MCP tools for .NET agents |
