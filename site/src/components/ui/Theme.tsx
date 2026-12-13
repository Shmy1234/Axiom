"use client";
import { Moon, Sun } from "lucide-react";
export default function Theme() {
  return (
    <button
      type="button"
      aria-label="Toggle light and dark theme"
      onClick={() => {
        const root = document.documentElement;
        root.dataset.theme = localStorage.theme =
          getComputedStyle(root).colorScheme === "dark" ? "light" : "dark";
      }}
    >
      <Sun className="sun" />
      <Moon className="moon" />
    </button>
  );
}
