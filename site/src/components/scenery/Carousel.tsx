"use client";
import { useState, useEffect } from "react";
import { ArrowLeft, ArrowRight, Pause, Play } from "lucide-react";
import type { NotebookCase } from "./notebook";
import { pct, label } from "@/server/runs/model";
import Plot from "../ui/Plot";
import Demo from "../ui/Demo";
export default function Carousel({ runs }: { runs: NotebookCase[] }) {
  const [index, select] = useState(0);
  const run = runs[index];
  const [step, set] = useState(run.steps.length - 1);
  const [playing, play] = useState(false);
  useEffect(() => {
    if (!playing) return;
    const timer = setInterval(
      () => set((s) => (s + 1) % run.steps.length),
      1600,
    );
    return () => clearInterval(timer);
  }, [run, playing]);
  function change(n: number) {
    select((index + n + runs.length) % runs.length);
    set(run.steps.length - 1);
    play(false);
  }
  return (
    <section className="wrap cases">
      <div className="row">
        <h2>From the notebook</h2>
        <div className="buttons">
          <button aria-label="Previous case" onClick={() => change(-1)}>
            <ArrowLeft />
          </button>
          {index + 1} / {runs.length}
          <button aria-label="Next case" onClick={() => change(1)}>
            <ArrowRight />
          </button>
        </div>
      </div>
      <div className="spread">
        <div className="sheet">
          <div className="row">
            <span>Population over time · Step {step + 1}</span>
            <button
              onClick={() => play(!playing)}
              aria-label={playing ? "Pause loop" : "Play loop"}
            >
              {playing ? <Pause /> : <Play />}
            </button>
          </div>
          <Plot data={run.steps[step]} />
        </div>
        <div aria-live="polite">
          <p>
            {label(run.selector)} · Seed {run.seed}
          </p>
          <h3>
            {
              [
                "Finding the right law",
                "Confident and wrong",
                "Knowing when to stop",
              ][index]
            }
          </h3>
          <p>
            {
              [
                "Gompertz was correctly identified with " +
                  pct(run.support) +
                  " support.",
                "The model chose Logistic after " +
                  run.steps.length +
                  " experiments. The true law was Richards.",
                "The fit check rejected Logistic after " +
                  run.steps.length +
                  " experiments, so the model abstained.",
              ][index]
            }
          </p>
          <Demo run={run.id} />
        </div>
      </div>
    </section>
  );
}
