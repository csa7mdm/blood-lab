// Drives Mizan's real singleFlight lock. Contract: a run whose lock has not expired is never overlapped.
import { assert, choice, host, test, type Choice } from "@anomaly/tear/mbt";
import fs from "node:fs"; import os from "node:os"; import path from "node:path"; import { pathToFileURL } from "node:url";
process.env.BRAIN_ROOT ??= fs.mkdtempSync(path.join(os.tmpdir(), "tear-brain-"));
const { singleFlight } = await import(pathToFileURL(process.env.WATCHDOG!).href);
type Act = { op: "start" | "finish"; w: string } | { op: "expire" };
type Reply = "running" | "busy" | "done" | "idle" | "aged";
class App {
  dir = fs.mkdtempSync(path.join(os.tmpdir(), "tear-lock-")); lock = path.join(this.dir, "a.lock");
  live = new Map<string, { end: () => void; run: Promise<unknown> }>();
  start(w: string): Promise<Reply> {
    if (this.live.has(w)) return Promise.resolve("idle");
    return new Promise((res) => {
      const run = singleFlight(this.lock, () => new Promise<void>((end) => { this.live.set(w, { end, run: Promise.resolve() }); res("running"); }));
      run.then(() => {}, () => res("busy"));
      queueMicrotask(() => { const l = this.live.get(w); if (l) l.run = run; });
    });
  }
  async finish(w: string): Promise<Reply> { const l = this.live.get(w); if (!l) return "idle"; this.live.delete(w); l.end(); await l.run; return "done"; }
  // Same effect as the clock passing the TTL: the lock on disk is now old.
  expire(): Reply { try { const j = JSON.parse(fs.readFileSync(this.lock, "utf8")); fs.writeFileSync(this.lock, JSON.stringify({ ...j, ts: 1 })); return "aged"; } catch { return "idle"; } }
}
const app = host<App, Act, Reply, { live: string[] }>({
  open: () => new App(), act: (a, x) => (x.op === "expire" ? a.expire() : x.op === "start" ? a.start(x.w) : a.finish(x.w)),
  observe: (a) => ({ live: [...a.live.keys()].sort() }), close: (a) => fs.rmSync(a.dir, { recursive: true, force: true }),
});
export default test<Act, { fresh: string[] }, { app: typeof app }>({
  id: "single-flight", maxSteps: 12, hosts: { app }, state: () => ({ fresh: [] }),
  choices: (): Choice<Act>[] => [...["A", "B", "C"].flatMap((w) => [choice<Act>({ op: "start", w }, 2), choice<Act>({ op: "finish", w })]), choice<Act>({ op: "expire" })],
  act(w, a) { w.hosts.app.send(a); },
  reply(w, sent, r) {
    const a = sent.action as Act;
    if (a.op === "expire") { if (r === "aged") w.state.fresh = []; return; }
    if (a.op === "finish") { w.state.fresh = w.state.fresh.filter((x) => x !== a.w); return; }
    if (r === "running") { assert(w.state.fresh.length === 0, "never-overlap-a-live-lock", `${a.w} started while ${w.state.fresh} still held an unexpired lock`); w.state.fresh = [a.w]; }
  },
});
