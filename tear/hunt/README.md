# Lock hunt, 2026-12-30

Question: can two processes hold the same file lock? `hunt.tear.ts` pauses real lock code before each file call and lets tear pick which process moves next. `real.ts` then runs three normal processes with nothing paused.

| Lock | tear (Bun 1.5.0, Windows) | Three real processes | Verdict |
|---|---|---|---|
| gbrain `installer.ts` @04e06cc | fails in 8 steps | overlap in about 60% of holds, under heavy load | Real, but the command that used it was removed in v0.33 |
| gbrain `file-lock.ts` (in use) | 100 of 100 pass | 0 overlaps in 766 holds | No problem found |
| oh-my-openagent `claude-tasks/storage.ts` @562af34 | fails in 10 steps | 0 overlaps in 1,188 holds | Real but rare; that area is already in their issue 18153 |
| ruflo `policy-runtime.ts` @781dc15 | 100 of 100 pass | 0 overlaps in 709 holds (Node 24) | No problem found |
| Control: plain exclusive create | not run | 0 overlaps in 5,510 holds | The measurement works |

The oh-my-openagent path: creating the lock file and writing its owner are two steps. Another process can read the empty file in between, treat it as broken, and delete a live lock.

## False alarm we caught

ruflo first failed too. The cause was our setup: tear picked an old Bun (1.3.9), where Windows ignores the "must be new" flag in numeric form. With Bun 1.5.0 it passes. Check which Bun tear uses before you report anything.

## Limits

Windows only. We tested the lock functions cut out of each project with small stand-ins for their imports, not the whole apps. The copied code is not included here; the commits are pinned above. One comment was posted, on oh-my-openagent issue 18153.
