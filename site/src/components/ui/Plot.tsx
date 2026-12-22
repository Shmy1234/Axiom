import type { Curve } from "@/server/runs/model";
import type { PlotData } from "./plot-data";
export default function Plot({
  data: { times, values, curves, top },
  truth,
}: {
  data: PlotData;
  truth?: Curve;
}) {
  const end = Math.max(...times);
  const x = (t: number) => 46 + (438 * t) / end;
  const y = (v: number) => 215 - (190 * v) / top;
  const path = (c: Curve) =>
    c.times
      .map((t, i) => (i ? "L" : "M") + x(t) + " " + y(c.values[i]))
      .join("");
  return (
    <figure>
      <svg
        viewBox="0 0 510 255"
        role="img"
        aria-label="Population by time. Dots show observations against fitted growth curves."
      >
        {[0, 0.25, 0.5, 0.75, 1].map((n) => (
          <g key={n}>
            <path d={"M46 " + y(top * n) + "h438"} stroke="var(--line)" />
            <text x="38" y={y(n * top) + 5} textAnchor="end">
              {n * top}
            </text>
          </g>
        ))}
        {times.map((t) => (
          <text key={t} textAnchor="middle" x={x(t)} y="238">
            {t}
          </text>
        ))}
        {["logistic", "gompertz"].map((law, i) => (
          <path
            key={law}
            d={curves[law] ? path(curves[law]) : ""}
            stroke={i ? "var(--teal)" : "var(--accent)"}
            strokeDasharray={i ? "7 4" : ""}
            strokeWidth="3"
            fill="none"
            className="curve"
          />
        ))}
        {truth && (
          <path
            d={path(truth)}
            fill="none"
            stroke="currentColor"
            strokeWidth="2"
            strokeDasharray="2 4"
          />
        )}
        {values.map((v, i) => (
          <circle
            key={i}
            className="dot"
            r="5"
            cx={x(times[i])}
            cy={y(v)}
            fill="currentColor"
          />
        ))}
      </svg>
      <figcaption>
        ● Observed <b>━ Logistic</b> <strong>┄ Gompertz</strong>
        {truth && " ··· Truth"}
      </figcaption>
    </figure>
  );
}
