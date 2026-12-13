"use client";
import { useEffect, useRef, useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { PanelLeft, Search, MessageCircle, X } from "lucide-react";
import { features, Summary } from "@/server/runs/model";
import { logout } from "@/app/actions";
import Theme from "../ui/Theme";
import Brand from "../brand/Brand";
import Ask from "../ai/Ask";
const links = {
  "": "Dashboard",
  library: "Library",
  ...features,
  ask: "Ask AI",
  settings: "Settings",
};
export default function Shell({
  children,
  runs,
  name,
  left,
  siteKey,
}: {
  children: React.ReactNode;
  runs: Summary[];
  name: string;
  left: number;
  siteKey: string;
}) {
  const path = usePathname();
  const [collapsed, toggle] = useState(false);
  const [query, search] = useState("");
  const [replayStep, setReplayStep] = useState<{
    id: string;
    step: number;
  } | null>(null);
  const palette = useRef<HTMLDialogElement>(null);
  const panel = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    function onStep(e: Event) {
      const detail = (e as CustomEvent<{ id: string; step: number }>).detail;
      if (detail?.id && typeof detail.step === "number") setReplayStep(detail);
    }
    window.addEventListener("axiom:step", onStep);
    return () => window.removeEventListener("axiom:step", onStep);
  }, []);
  useEffect(() => {
    function keys(e: KeyboardEvent) {
      if (!e.ctrlKey && !e.metaKey) return;
      const dialog =
        e.key === "k" ? palette.current : e.key === "j" ? panel.current : null;
      if (dialog) {
        e.preventDefault();
        if (dialog.open) dialog.close();
        else dialog.showModal();
      }
    }
    window.addEventListener("keydown", keys);
    return () => window.removeEventListener("keydown", keys);
  }, []);
  function nav(filter = "") {
    return Object.entries(links)
      .filter(([, text]) => text.toLowerCase().includes(filter.toLowerCase()))
      .map(([key, text]) => (
        <Link
          aria-current={(path.split("/")[2] || "") === key ? "page" : undefined}
          key={key}
          onClick={() => palette.current?.close()}
          href={"/app" + (key ? "/" + key : "")}
        >
          {text}
        </Link>
      ));
  }
  return (
    <div className={collapsed ? "shell collapsed" : "shell"}>
      <header className="row">
        <div className="buttons">
          <button
            aria-label="Toggle sidebar"
            onClick={() => toggle(!collapsed)}
          >
            <PanelLeft />
          </button>
          <Brand />
        </div>
        <div className="buttons">
          <button
            aria-label="Commands"
            title="Ctrl+K"
            onClick={() => palette.current?.showModal()}
          >
            <Search />
          </button>
          <Theme />
          <button
            aria-label="Ask about a step"
            title="Ctrl+J"
            onClick={() => panel.current?.showModal()}
          >
            <MessageCircle />
            Ask
          </button>
        </div>
      </header>
      <aside>
        <nav>{nav()}</nav>
        <p>
          {name} · {left} asks left
        </p>
        <form action={logout}>
          <button>Sign out</button>
        </form>
      </aside>
      <main key={path}>
        <p className="tag">Simulated growth · Pre-computed runs</p>
        {children}
        <p>
          For custom settings,{" "}
          <a href="https://github.com/Shmy1234/Axiom#60-second-interactive-demo">
            run the Python CLI
          </a>
          .
        </p>
      </main>
      <dialog ref={palette} aria-label="Commands">
        <button
          aria-label="Close commands"
          onClick={() => palette.current?.close()}
        >
          <X />
        </button>
        <input
          aria-label="Find page"
          placeholder="Find a page"
          value={query}
          onChange={(e) => search(e.target.value)}
        />
        <nav>{nav(query)}</nav>
      </dialog>
      <dialog className="panel" ref={panel} aria-label="Ask AI">
        <button aria-label="Close Ask" onClick={() => panel.current?.close()}>
          <X />
        </button>
        <h2>Ask AI</h2>
        <Ask
          key={
            path +
            ":" +
            (replayStep && replayStep.id === path.split("/")[3]
              ? replayStep.step
              : "")
          }
          runs={runs}
          initial={path.split("/")[3]}
          initialStep={
            replayStep && replayStep.id === path.split("/")[3]
              ? replayStep.step
              : undefined
          }
          siteKey={siteKey}
          close={() => panel.current?.close()}
        />
      </dialog>
    </div>
  );
}
