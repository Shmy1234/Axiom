import { expect, it } from "vitest";
import { readFileSync } from "node:fs";
import { notebookCase } from "../../src/components/scenery/notebook";
import { examples, type Run } from "../../src/server/runs/model";

it("keeps all notebook steps within a 36 KiB initial data budget", () => {
  const runs: Run[] = examples.map((id) =>
    JSON.parse(readFileSync(`data/runs/${id}.json`, "utf8")),
  );
  const cases = runs.map(notebookCase);
  expect(cases.map((c) => c.steps.length)).toEqual([6, 6, 6]);
  expect(Buffer.byteLength(JSON.stringify(cases))).toBeLessThan(36 * 1024);
});

it("preserves both fits, observations and the truth-aware scale at every step", () => {
  for (const id of examples) {
    const run: Run = JSON.parse(readFileSync(`data/runs/${id}.json`, "utf8"));
    const rounded = (n: number) => Number(n.toPrecision(4));
    notebookCase(run).steps.forEach((plot, index) => {
      const step = run.steps[index];
      expect(plot.times).toEqual(step.experiment.times.map(rounded));
      expect(plot.values).toEqual(step.observation.values.map(rounded));
      const values = [...step.observation.values, ...step.truth.values];
      for (const law of ["logistic", "gompertz"]) {
        const curve = step.fits[law].curve;
        expect(plot.curves[law].times).toEqual(curve.times.map(rounded));
        expect(plot.curves[law].values).toEqual(curve.values.map(rounded));
        values.push(...curve.values);
      }
      expect(plot.top).toBe(
        Math.ceil(Math.max(...values.map(rounded)) / 100) * 100,
      );
    });
  }
});
