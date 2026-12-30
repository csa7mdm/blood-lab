//! Any text given as a plan must be accepted or rejected, never crash the parser or the graph builder.
#![no_main]
use libfuzzer_sys::fuzz_target;

#[allow(dead_code)]
#[path = "../../rust/src/main.rs"]
mod dag;

fuzz_target!(|raw: &str| dag::fuzz_one(raw));
