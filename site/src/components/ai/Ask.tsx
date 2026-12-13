"use client";
import Link from "next/link";
import { useState } from "react";
import { useRouter } from "next/navigation";
import { Summary, title, examples } from "@/server/runs/model";
import Challenge from "../ui/Challenge";
export default function Ask({
  runs,
  initial,
  initialStep,
  siteKey,
  close,
}: {
  runs: Summary[];
  initial?: string;
  initialStep?: number;
  siteKey: string;
  close?: () => void;
}) {
  const [id, set] = useState(
    runs.find((r) => r.id === initial)?.id ?? examples[2],
  );
  const selected = runs.find((r) => r.id === id) ?? runs[0];
  const [step, setStep] = useState(initialStep ?? selected.stepsCount);
  const [answer, write] = useState("");
  const [cite, link] = useState("");
  const [busy, wait] = useState(false);
  const [attempt, count] = useState(0);
  const router = useRouter();
  return (
    <form
      className="fields"
      onSubmit={async (e) => {
        e.preventDefault();
        const data = new FormData(e.currentTarget);
        const step = Number(data.get("step"));
        wait(true);
        write("");
        link("");
        try {
          const response = await fetch("/api/ask", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
              id,
              index: step - 1,
              question: data.get("question"),
              token: data.get("cf-turnstile-response"),
            }),
          });
          const reader = response
            .body!.pipeThrough(new TextDecoderStream())
            .getReader();
          link("/app/run-replay/" + id + "?step=" + step);
          while (true) {
            const { done, value } = await reader.read();
            if (done) break;
            write((old) => old + value);
          }
        } catch {
          write("Could not reach the notebook. Try again.");
        } finally {
          wait(false);
          count((a) => a + 1);
          router.refresh();
        }
      }}
    >
      <label>
        Episode
        <select
          value={id}
          disabled={busy}
          onChange={(e) => {
            const nextId = e.target.value;
            set(nextId);
            const nextRun = runs.find((r) => r.id === nextId);
            if (nextRun) setStep(nextRun.stepsCount);
          }}
        >
          {runs.map((r) => (
            <option key={r.id} value={r.id}>
              {title(r)}
            </option>
          ))}
        </select>
      </label>
      <label>
        Experiment step
        <input
          type="number"
          name="step"
          min="1"
          max={selected.stepsCount}
          value={step}
          onChange={(e) => setStep(Number(e.target.value))}
          required
        />
      </label>
      <label>
        Question
        <textarea
          name="question"
          required
          maxLength={500}
          defaultValue="Why did the model make this decision?"
        />
      </label>
      <Challenge key={attempt} siteKey={siteKey} />
      <button className="primary" disabled={busy}>
        {busy ? "Reading the step…" : "Explain step"}
      </button>
      <div role="status">{answer}</div>
      {cite && (
        <Link onClick={close} href={cite}>
          Source · {title(runs.find((r) => cite.includes("/" + r.id + "?"))!)} ·
          Step {cite.split("=").at(-1)}
        </Link>
      )}
    </form>
  );
}
