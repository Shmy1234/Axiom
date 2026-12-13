import Link from "next/link";
import { requireUser } from "@/server/auth";
import { grid, library } from "@/server/runs";
import Headline from "@/components/ui/Headline";
import { outcome } from "@/server/runs/model";
export default async function Page() {
  const user = await requireUser();
  const rows = (await library(user.id)).filter((i) => i.run);
  const all = await grid();
  const saved = rows.map((i) => all.find((r) => r.id === i.run)!);
  return (
    <>
      <h1>Dashboard</h1>
      <div className="sheet">
        <h2>Choose an experiment</h2>
        <p>
          Pick a selector, a hidden growth law and a seed. Replay how support
          shifts with each observation.
        </p>
        <Link className="primary" href="/app/runs">
          New run →
        </Link>
      </div>
      <p>
        {rows.length} saved runs ·{" "}
        {saved.filter((r) => outcome(r) === "Abstained").length} abstentions
      </p>
      <h2>Recent activity</h2>
      {rows.slice(0, 5).map((i) => (
        <Link className="entry" href={"/app/run-replay/" + i.run} key={i.id}>
          {i.name} <small>{i.updated.toISOString().slice(0, 10)}</small>
        </Link>
      ))}
      <Link href="/app/library">View library →</Link>
      <Headline />
    </>
  );
}
