import { it, expect } from "vitest";
import { readFileSync, readdirSync } from "node:fs";
import { Run, explain, examples, outcome } from "../../src/server/runs/model";
import { ancestors } from "../../src/server/runs/tree";
import type { Item } from "../../src/server/db/schema";
const runs: Run[] = readdirSync("data/runs").map((file) =>
  JSON.parse(readFileSync("data/runs/" + file, "utf8")),
);
it("reconciles the published comparison with every final decision", () => {
  expect(runs).toHaveLength(48);
  for (const run of runs) {
    const row = run.rows.find((r) => r.truth_kind === run.truth_kind)!;
    const peers = runs.filter(
      (r) => r.truth_kind === run.truth_kind && r.selector === run.selector,
    );
    expect(peers).toHaveLength(row.episodes);
    expect(
      peers.filter((r) =>
        r.truth_kind === "held_out" ? !r.decision : r.decision === r.truth,
      ),
    ).toHaveLength(row.correct);
    expect(run.steps.at(-1)?.spent).toBe(run.budget);
  }
});
it("grounds the three outcomes and distinguishes a rejected fit", () => {
  const cases = examples.map((id) => runs.find((r) => r.id === id)!);
  expect(cases.map(outcome)).toEqual(["Identified", "Wrong", "Abstained"]);
  expect(explain(cases[2], cases[2].steps.length - 1)).toContain("failed");
});
it("rejects missing and circular folder paths", () => {
  const folder = { id: "a", parent: "a" } as Item;
  expect(() => ancestors([folder], "a")).toThrow();
  expect(() => ancestors([], "missing")).toThrow();
});
