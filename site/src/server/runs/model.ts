export type Curve = { times: number[]; values: number[] };
export type Step = {
  spent: number;
  adequate: boolean;
  posterior: Record<string, number>;
  experiment: { times: number[]; n0: number };
  observation: { values: number[]; cost: number };
  truth: Curve;
  fits: Record<string, { curve: Curve; log_rss: number }>;
};
export type Run = {
  id: string;
  selector: string;
  seed: number;
  truth: string;
  truth_kind: string;
  threshold: number;
  decision: string | null;
  budget: number;
  noise: number;
  steps: Step[];
  rows: {
    truth_kind: string;
    episodes: number;
    correct: number;
    ci_low: number;
    ci_high: number;
  }[];
};
export type Summary = { stepsCount: number } & Pick<
  Run,
  "id" | "selector" | "seed" | "truth" | "decision" | "truth_kind" | "budget"
>;
export const outcome = (r: Pick<Run, "decision" | "truth">) =>
  !r.decision ? "Abstained" : r.decision === r.truth ? "Identified" : "Wrong";
export const label = (s: string) =>
  s.charAt(0).toUpperCase() + s.slice(1).replaceAll("_", " ");
export const title = (r: Pick<Run, "truth" | "selector" | "seed">) =>
  label(r.truth) + " · " + label(r.selector) + " · Seed " + r.seed;
export const pct = (n: number) => (100 * n).toFixed(1) + "%";
export const examples = [
  "growth-expected_information_gain-gompertz-0",
  "growth-expected_information_gain-richards-0",
  "growth-space_filling-richards-0",
];
export const features = {
  runs: "Runs",
  "run-replay": "Run replay",
  benchmark: "Benchmark",
  "held-out-results": "Held-out results",
};
export function explain(run: Run, index: number) {
  const step = run.steps[index];
  const [law, p] = Object.entries(step.posterior).sort(
    (a, b) => b[1] - a[1],
  )[0];
  const final = index === run.steps.length - 1;
  return (
    (final ? outcome(run) + ". " : "") +
    label(law) +
    " led at " +
    pct(p) +
    " against a " +
    pct(run.threshold) +
    " threshold. " +
    (!step.adequate
      ? "The fit failed the adequacy screen. "
      : p < run.threshold
        ? "Support fell short of the decision threshold. "
        : "The fit passed the adequacy screen. ") +
    (run.truth_kind === "held_out"
      ? "The true law, Richards, was outside the candidate library. "
      : "The simulated law was " + label(run.truth) + ". ") +
    "Cost so far was " +
    step.spent +
    " of " +
    run.budget +
    "."
  );
}
