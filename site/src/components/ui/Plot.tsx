import { Curve, Step } from "@/server/runs/model";
export default function Plot({
  step,
  truth = false,
}: {
  step: Step;
  truth?: boolean;
}) {
  const curves = Object.values(step.fits).map((f) => f.curve);
  const end = Math.max(...step.experiment.times);
  const top =
    Math.ceil(
      Math.max(
        ...step.observation.values,
        ...curves.flatMap((c) => c.values),
        ...step.truth.values,
      ) / 100,
    ) * 100;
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
        {step.experiment.times.map((t) => (
          <text key={t} textAnchor="middle" x={x(t)} y="238">
            {t}
          </text>
        ))}
        {["logistic", "gompertz"].map((law, i) => (
          <path
            key={law}
            d={step.fits[law] ? path(step.fits[law].curve) : ""}
            stroke={i ? "var(--teal)" : "var(--accent)"}
            strokeDasharray={i ? "7 4" : ""}
            strokeWidth="3"
            fill="none"
            className="curve"
          />
        ))}
        {truth && (
          <path
            d={path(step.truth)}
            fill="none"
            stroke="currentColor"
            strokeWidth="2"
            strokeDasharray="2 4"
          />
        )}
        {step.observation.values.map((v, i) => (
          <circle
            key={i}
            className="dot"
            r="5"
            cx={x(step.experiment.times[i])}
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
