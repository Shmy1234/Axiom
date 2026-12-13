"use client";
import Script from "next/script";
import { useRef, useEffect } from "react";
type Widget = {
  render: (
    el: HTMLElement,
    options: { sitekey: string; size: string },
  ) => string;
  remove: (id: string) => void;
};
export default function Challenge({ siteKey }: { siteKey: string }) {
  const ref = useRef<HTMLDivElement>(null);
  const widget = useRef<string | null>(null);
  const api = () => (window as Window & { turnstile?: Widget }).turnstile;
  function show() {
    if (ref.current && !widget.current)
      widget.current =
        api()?.render(ref.current, { sitekey: siteKey, size: "flexible" }) ??
        null;
  }
  useEffect(
    () => () => {
      if (widget.current) api()?.remove(widget.current);
      widget.current = null;
    },
    [],
  );
  return siteKey ? (
    <>
      <Script
        src="https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit"
        onReady={show}
      />
      <div ref={ref} />
    </>
  ) : null;
}
