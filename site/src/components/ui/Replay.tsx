"use client";
import { useEffect, useState } from "react";
import { Run, pct, explain } from "@/server/runs/model";
import Plot from "./Plot";
import { plotData } from "./plot-data";
export default function Replay({ run, start }: { run: Run; start: number }) {
  const [i, set] = useState(start);
  const [truth, show] = useState(false);
  const [playing, play] = useState(false);
  const step = run.steps[i];
  const last = run.steps.length - 1;
  useEffect(() => {
    window.dispatchEvent(
      new CustomEvent("axiom:step", { detail: { id: run.id, step: i + 1 } }),
    );
  }, [run.id, i]);
  useEffect(() => {
    if (!playing) return;
    const timer = setTimeout(() => {
      if (i === last) play(false);
      else set(i + 1);
    }, 1200);
    return () => clearTimeout(timer);
  }, [i, last, playing]);
  function jump(n: number) {
    play(false);
    set(n);
  }
  return (
    <section>
      <div className="buttons">
        <button onClick={() => jump(0)}>Reset</button>
        <button
          onClick={() => {
            if (!playing && i === last) set(0);
            play(!playing);
          }}
        >
          {playing ? "Pause" : "Play"}
        </button>
        <button disabled={!i} onClick={() => jump(i - 1)}>
          Back
        </button>
        <button disabled={i === last} onClick={() => jump(i + 1)}>
          Next
        </button>
      </div>
      <label>
        Step {i + 1} of {last + 1} · Budget spent {step.spent} / {run.budget}
        <input
          type="range"
          min={0}
          max={last}
          value={i}
          onChange={(e) => jump(+e.target.value)}
        />
      </label>
      <div className="sheet">
        <h2>Population over time</h2>
        <Plot data={plotData(step)} truth={truth ? step.truth : undefined} />
        <label>
          <input
            type="checkbox"
            checked={truth}
            onChange={(e) => show(e.target.checked)}
          />{" "}
          Show hidden truth
        </label>
      </div>
      <p aria-live="polite">{explain(run, i)}</p>
      <h2>Experiment log</h2>
      <div className="scroll">
        <table>
          <thead>
            <tr>
              {[
                "Step",
                "Initial population",
                "Logistic",
                "Gompertz",
                "Fit",
                "Spent",
              ].map((t) => (
                <th key={t}>{t}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {run.steps.slice(0, i + 1).map((s, j) => (
              <tr key={j}>
                <td>
                  <button onClick={() => jump(j)}>{j + 1}</button>
                </td>
                <td>{s.experiment.n0.toFixed(2)}</td>
                <td>{pct(s.posterior.logistic)}</td>
                <td>{pct(s.posterior.gompertz)}</td>
                <td>{s.adequate ? "Pass" : "Fail"}</td>
                <td>{s.spent}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <details>
        <summary>Observations at step {i + 1}</summary>
        {step.experiment.times.map((t, j) => (
          <p key={t}>
            Time {t} · {step.observation.values[j].toFixed(2)}
          </p>
        ))}
      </details>
    </section>
  );
}
