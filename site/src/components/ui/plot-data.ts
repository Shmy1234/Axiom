import type { Step } from "../../server/runs/model";

export function plotData(step: Step) {
  const curves = Object.fromEntries(
    Object.entries(step.fits).map(([law, fit]) => [law, fit.curve]),
  );
  const maximum = Math.max(
    ...step.observation.values,
    ...Object.values(curves).flatMap((curve) => curve.values),
    ...step.truth.values,
  );
  return {
    times: step.experiment.times,
    values: step.observation.values,
    curves,
    top: Math.ceil(maximum / 100) * 100,
  };
}

export type PlotData = ReturnType<typeof plotData>;
