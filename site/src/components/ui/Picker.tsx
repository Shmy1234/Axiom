"use client";
import { useState } from "react";
import Link from "next/link";
import { Summary, label, outcome } from "@/server/runs/model";
export default function Picker({
  runs,
  feature,
}: {
  runs: Summary[];
  feature: string;
}) {
  const [choice, set] = useState(runs[0]);
  return (
    <section>
      <div className="fields">
        {(["selector", "truth", "seed"] as const).map((k) => (
          <label key={k}>
            {k === "truth" ? "Hidden law" : label(k)}
            <select
              value={choice[k]}
              onChange={(e) =>
                set(
                  runs.find(
                    (r) =>
                      r.selector ===
                        (k === "selector" ? e.target.value : choice.selector) &&
                      r.truth ===
                        (k === "truth" ? e.target.value : choice.truth) &&
                      r.seed === (k === "seed" ? +e.target.value : choice.seed),
                  )!,
                )
              }
            >
              {Array.from(new Set(runs.map((r) => r[k]))).map((v) => (
                <option key={v} value={v}>
                  {label(String(v))}
                </option>
              ))}
            </select>
          </label>
        ))}
      </div>
      <p>
        Budget {choice.budget} · {choice.stepsCount} experiments ·{" "}
        {outcome(choice)}
      </p>
      <Link className="primary" href={"/app/" + feature + "/" + choice.id}>
        {feature === "runs" ? "Open run" : "Open replay"} →
      </Link>
    </section>
  );
}
