# blood-lab in one page

**Question.** What happens when a real 900-line Rust command-line tool is ported to Blood 0.0.26?

**Answer on one Windows 11 machine.**

- Same output as Rust on 1,524 random plans, and 13 of 13 shared command-line tests pass.
- Rust at `-O3` was about 1.5x faster on the simulation.
- Release rebuild after a one-line edit: 3.2 s for Blood, 7.3 s for Rust with fat LTO.
- 40 planted bugs: the written tests caught 17, comparing with the original caught 34.

**Why it matters.** Passing tests are not enough evidence that a port or rewrite behaves like the original.

**Limits.** One program, one machine, one Blood version. Blood is pre-alpha. The project is unofficial.

Details and raw logs: [README](../README.md).
