"use client";
import { useEffect, useRef } from "react";
const points = [
  [75, 258],
  [166, 183],
  [244, 207],
  [314, 117],
  [417, 149],
  [498, 61],
  [560, 113],
  [468, 243],
  [372, 219],
  [306, 300],
];
const clouds = [
  "M-60 465Q60 427 167 467Q221 425 296 459Q359 421 447 442Q511 384 594 403Q666 333 730 360Q795 270 884 309Q968 224 1076 266Q1150 159 1264 203Q1300 122 1520 140",
  "M-60 384Q57 342 149 406Q232 397 319 466Q441 413 543 464Q646 396 776 420Q867 349 915 375Q932 319 1066 331Q1163 262 1243 310Q1349 215 1520 248",
  "M-60 459Q73 406 172 479Q251 433 356 502Q458 471 566 507Q657 462 810 477Q959 411 1028 433Q1119 373 1214 399Q1354 306 1520 342",
];
function starField() {
  const fixed = Array.from({ length: 10 }, (_, i) => ({
    radius: i < 5 ? 0.8 : 1.6,
    opacity: 0.35 + (i % 5) * 0.12,
    path: "",
  }));
  const twinkling = [];
  for (let i = 0; i < 115; i++) {
    const x = (i * 453.1) % 640;
    const y = ((i + 11) ** 3 * 7.3) % 380;
    const group = fixed[(i % 5) + (i % 7 === 0 ? 5 : 0)];
    if (i % 8 !== 0) {
      group.path += `M${x.toFixed(1)} ${y.toFixed(1)}h0`;
      continue;
    }
    twinkling.push(
      <circle
        key={i}
        cx={x}
        cy={y}
        r={group.radius}
        fill="#fff1d4"
        opacity={group.opacity}
        className="twinkle"
        style={{ animationDelay: `${4 + ((i * 0.37) % 5)}s` }}
      />,
    );
  }
  return { fixed, twinkling };
}
const { fixed, twinkling } = starField();
const field = (
  <>
    {fixed.map(({ path, radius, opacity }, i) => (
      <path
        key={i}
        d={path}
        stroke="#fff1d4"
        strokeLinecap="round"
        strokeWidth={radius * 2}
        opacity={opacity}
      />
    ))}
    {twinkling}
  </>
);
export default function Sky({ still = false }: { still?: boolean }) {
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const el = ref.current!;
    if (still || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const move = () =>
      el.style.setProperty("--offset", Math.min(scrollY * 0.12, 65) + "px");
    const check = new IntersectionObserver(([entry]) => {
      el.classList.toggle("moving", entry.isIntersecting);
      if (entry.isIntersecting)
        window.addEventListener("scroll", move, { passive: true });
      else window.removeEventListener("scroll", move);
    });
    check.observe(el);
    return () => {
      check.disconnect();
      window.removeEventListener("scroll", move);
    };
  }, [still]);
  return (
    <div className="sky" ref={ref} aria-hidden="true">
      <svg className="stars" viewBox="0 0 640 380">
        {field}
        <path
          d="M75 258 166 183 244 207 314 117 417 149 498 61 560 113 468 243 372 219 306 300 244 207M417 149 372 219 314 117"
          fill="none"
          stroke="#edc598"
          strokeWidth="1.3"
          pathLength={1}
          className="trace"
        />
        <path
          className="comet"
          d="M600 30 520 70"
          stroke="url(#comet)"
          strokeWidth="1.6"
          strokeLinecap="round"
        />
        <defs>
          <linearGradient id="comet" x1="1" x2="0">
            <stop offset="0" stopColor="#fff4ce" stopOpacity="0" />
            <stop offset="1" stopColor="#fff4ce" />
          </linearGradient>
        </defs>
        {points.map(([x, y], i) => (
          <g
            key={x}
            transform={`translate(${x} ${y}) scale(${i % 3 === 0 ? 1.5 : 0.75})`}
          >
            <g
              className="node"
              style={{ animationDelay: `${0.25 + i * 0.16}s` }}
            >
              <circle r="10" fill="none" stroke="#f1d4aa" opacity=".4" />
              <path
                d="M0 -13Q1 -1 10 0Q1 1 0 13Q-1 1 -10 0Q-1 -1 0 -13"
                fill="#fff4ce"
              />
            </g>
          </g>
        ))}
        <path d="M175 40a44 44 0 1 0 53 61 41 41 0 0 1-53-61" fill="#ffe0a9" />
      </svg>
      <svg className="clouds" viewBox="0 0 1440 540" preserveAspectRatio="none">
        {clouds.map((path, i) => (
          <g key={i}>
            <path
              d={path + "V600H-60Z"}
              fill={["#465266", "#6c7380", "#ac9386"][i]}
              stroke="#ebc49e"
              strokeWidth="2"
            />
            {Array.from({ length: 13 }, (_, j) => (
              <path
                key={j}
                d={path}
                transform={`translate(${-j * 2} ${j * 5 + 4})`}
                stroke="#ffe1bf"
                strokeWidth=".9"
                opacity={0.45 - j * 0.03}
                fill="none"
              />
            ))}
          </g>
        ))}
      </svg>
    </div>
  );
}
