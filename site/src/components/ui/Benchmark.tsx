import Link from "next/link";
import { grid, episode } from "@/server/runs";
import { label, pct, outcome } from "@/server/runs/model";
export default async function Benchmark({
  held,
  selected,
}: {
  held: boolean;
  selected?: string;
}) {
  const all = (await grid()).filter(
    (r) => held === (r.truth_kind === "held_out"),
  );
  const rows = await Promise.all(
    Array.from(new Set(all.map((r) => r.selector))).map(async (selector) => {
      const example = all.find((r) => r.selector === selector)!;
      const run = await episode(example.id);
      return {
        example,
        ...run.rows.find((row) => row.truth_kind === example.truth_kind)!,
      };
    }),
  );
  return (
    <section>
      <p>
        {held
          ? "Richards is absent from both candidate laws. Abstaining is the correct outcome."
          : "Identification on Logistic and Gompertz at budget " +
            all[0].budget +
            "."}{" "}
        Wilson intervals are wide. These simulations do not establish a winner.
      </p>
      <div className="scroll">
        <table>
          <thead>
            <tr>
              <th>Selector</th>
              <th>{held ? "Abstained" : "Identified"}</th>
              <th>95% interval</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.example.id}>
                <td>
                  <Link
                    href={
                      "/app/" +
                      (held ? "held-out-results" : "benchmark") +
                      "/" +
                      r.example.id
                    }
                  >
                    {label(r.example.selector)}
                  </Link>
                </td>
                <td>
                  {r.correct} / {r.episodes}
                </td>
                <td>
                  {pct(r.ci_low)} – {pct(r.ci_high)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <h2>Episode evidence</h2>
      {all
        .filter((r) => !selected || selected === r.selector)
        .map((r) => (
          <Link className="entry" href={"/app/run-replay/" + r.id} key={r.id}>
            {label(r.selector)} · {label(r.truth)} · Seed {r.seed}
            <small>{outcome(r)}</small>
          </Link>
        ))}
    </section>
  );
}
