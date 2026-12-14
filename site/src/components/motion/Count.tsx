"use client";
import { useEffect, useRef } from "react";
const format = (value: string, progress: number) =>
  value.replace(/\d+/g, (n) => String(Math.round(Number(n) * progress)));
export default function Count({ value }: { value: string }) {
  const ref = useRef<HTMLSpanElement>(null);
  useEffect(() => {
    const el = ref.current!;
    if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    let frame = 0;
    const run = () => {
      const start = performance.now();
      const tick = (now: number) => {
        const t = Math.min((now - start) / 1400, 1);
        el.textContent = format(value, 1 - (1 - t) ** 4);
        if (t < 1) frame = requestAnimationFrame(tick);
      };
      frame = requestAnimationFrame(tick);
    };
    const watch = new IntersectionObserver(([entry]) => {
      if (!entry.isIntersecting) return;
      watch.disconnect();
      run();
    });
    const begin = () => watch.observe(el);
    const idle = setTimeout(begin, 1200);
    return () => {
      clearTimeout(idle);
      watch.disconnect();
      cancelAnimationFrame(frame);
    };
  }, [value]);
  return (
    <span ref={ref} className="count">
      {value}
    </span>
  );
}
