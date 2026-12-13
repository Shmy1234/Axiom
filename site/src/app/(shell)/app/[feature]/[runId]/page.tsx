import Link from "next/link";
import { notFound } from "next/navigation";
import { requireUser } from "@/server/auth";
import { features, title, explain } from "@/server/runs/model";
import { episode } from "@/server/runs";
import Replay from "@/components/ui/Replay";
import Benchmark from "@/components/ui/Benchmark";
import Save from "@/components/library/Save";
export default async function Page({
  params,
  searchParams,
}: {
  params: Promise<{ feature: string; runId: string }>;
  searchParams: Promise<{ step?: string; copy?: string }>;
}) {
  const user = await requireUser();
  const { feature, runId } = await params;
  const run = await episode(runId);
  if (!run || !Object.hasOwn(features, feature)) notFound();
  const query = await searchParams;
  const index = Number(query.step) - 1;
  const start = run.steps[index] ? index : run.steps.length - 1;
  return (
    <>
      <Link href={"/app/" + feature}>
        ← {features[feature as keyof typeof features]}
      </Link>
      <h1>{title(run)}</h1>
      <div className="buttons">
        <Save id={runId} guest={user.id === "guest"} copy={!!query.copy} />
        {feature !== "run-replay" && (
          <Link href={"/app/run-replay/" + runId}>Run replay →</Link>
        )}
      </div>
      {feature === "run-replay" ? (
        <Replay key={start} run={run} start={start} />
      ) : (
        <>
          <p>{explain(run, run.steps.length - 1)}</p>
          <p>
            Log-noise SD {run.noise} · Budget {run.budget}
          </p>
          {feature === "runs" ? (
            <Link
              href={
                "/app/" +
                (run.truth_kind === "held_out"
                  ? "held-out-results"
                  : "benchmark") +
                "/" +
                runId
              }
            >
              Compare selectors →
            </Link>
          ) : (
            <Benchmark
              held={feature === "held-out-results"}
              selected={run.selector}
            />
          )}
        </>
      )}
    </>
  );
}
