"use client";
export default function ErrorView({ reset }: { reset: () => void }) {
  return (
    <section>
      <h1>Notebook unavailable</h1>
      <button onClick={reset}>Try again</button>
    </section>
  );
}
