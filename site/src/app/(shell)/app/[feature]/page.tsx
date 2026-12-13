import { notFound } from "next/navigation";
import { requireUser } from "@/server/auth";
import { features } from "@/server/runs/model";
import { grid } from "@/server/runs";
import Picker from "@/components/ui/Picker";
import Benchmark from "@/components/ui/Benchmark";
export default async function Page({
  params,
}: {
  params: Promise<{ feature: string }>;
}) {
  await requireUser();
  const { feature } = await params;
  if (!Object.hasOwn(features, feature)) notFound();
  return (
    <>
      <h1>{features[feature as keyof typeof features]}</h1>
      {feature === "runs" || feature === "run-replay" ? (
        <Picker runs={await grid()} feature={feature} />
      ) : (
        <Benchmark held={feature === "held-out-results"} />
      )}
    </>
  );
}
