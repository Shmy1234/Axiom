import type { Run } from "../../server/runs/model";
import { plotData } from "../ui/plot-data";

export function notebookCase(run: Run) {
  const steps: Run["steps"] = JSON.parse(JSON.stringify(run.steps), (_, v) =>
    typeof v === "number" ? Number(v.toPrecision(4)) : v,
  );
  return {
    id: run.id,
    selector: run.selector,
    seed: run.seed,
    support: steps[steps.length - 1].posterior.gompertz,
    steps: steps.map(plotData),
  };
}

export type NotebookCase = ReturnType<typeof notebookCase>;
