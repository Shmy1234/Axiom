"use client";
import { useState } from "react";
import Link from "next/link";
export default function Save({
  id,
  guest,
  copy,
}: {
  id: string;
  guest: boolean;
  copy: boolean;
}) {
  const [state, set] = useState("");
  if (guest)
    return <Link href={"/sign-up?copy=" + id}>Duplicate to my workspace</Link>;
  if (state === "saved")
    return <Link href="/app/library">Saved · Open library</Link>;
  return (
    <button
      disabled={state === "saving"}
      onClick={async () => {
        set("saving");
        try {
          const res = await fetch("/api/library", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ run: id, parent: null }),
          });
          set(res.ok ? "saved" : "error");
        } catch {
          set("error");
        }
      }}
    >
      {state === "error"
        ? "Try saving again"
        : copy
          ? "Duplicate to my workspace"
          : "Save to library"}
    </button>
  );
}
