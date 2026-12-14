"use client";
import { useEffect, useRef, useState } from "react";
import { animate } from "motion";
export default function Count({ value }: { value: string }) {
  const ref = useRef<HTMLElement>(null);
  const [progress, setProgress] = useState(1);
  useEffect(() => {
    const el = ref.current!;
    if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    let stop = () => {};
    const watch = new IntersectionObserver(([entry]) => {
      if (!entry.isIntersecting) return;
      watch.disconnect();
      stop = animate(0, 1, {
        duration: 1.4,
        ease: [0.16, 1, 0.3, 1],
        onUpdate: setProgress,
      }).stop;
    });
    watch.observe(el);
    return () => {
      watch.disconnect();
      stop();
    };
  }, []);
  return (
    <span ref={ref} className="count">
      {value.replace(/\d+/g, (n) => String(Math.round(Number(n) * progress)))}
    </span>
  );
}
