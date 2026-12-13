"use client";
import { useState } from "react";
import { Folder, BookOpen, Star } from "lucide-react";
import Link from "next/link";
import type { Item } from "@/server/db/schema";
import { ancestors } from "@/server/runs/tree";
export default function Library({
  initial,
  folder,
  guest,
}: {
  initial: Item[];
  folder: string | null;
  guest: boolean;
}) {
  const [items, set] = useState(initial);
  const [grid, toggle] = useState(true);
  const [recent, filter] = useState(false);
  const [error, report] = useState(false);
  const [busy, wait] = useState(false);
  const rows = recent
    ? items.filter((i) => i.run).slice(0, 10)
    : items.filter((i) => i.parent === folder);
  async function save(data: Partial<Item>) {
    if (guest || busy) return;
    const old = items;
    report(false);
    wait(true);
    const id = data.id ?? "pending";
    const rest = old.filter((i) => i.id !== id);
    set([{ ...data, id } as Item, ...rest]);
    try {
      const res = await fetch("/api/library", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ ...data, run: null }),
      });
      if (!res.ok) throw Error();
      set([await res.json(), ...rest]);
    } catch {
      set(old);
      report(true);
    } finally {
      wait(false);
    }
  }
  function drop(event: React.DragEvent, parent: string | null) {
    event.preventDefault();
    const item = items.find(
      (i) => i.id === event.dataTransfer.getData("text/plain"),
    );
    if (item && !ancestors(items, parent).some((i) => i.id === item.id))
      save({ ...item, parent });
  }
  return (
    <>
      <h1>Library</h1>
      <nav>
        {[{ id: "", name: "Library" }, ...ancestors(items, folder)].map((i) => (
          <Link
            key={i.id}
            href={"/app/library" + (i.id ? "/" + i.id : "")}
            onDragOver={(e) => e.preventDefault()}
            onDrop={(e) => drop(e, i.id || null)}
          >
            {i.name} /
          </Link>
        ))}
      </nav>
      <div className="buttons">
        <button aria-pressed={recent} onClick={() => filter(!recent)}>
          Recent
        </button>
        <button onClick={() => toggle(!grid)}>
          {grid ? "List view" : "Grid view"}
        </button>
      </div>
      {guest ? (
        <p>Read-only demo. Open a run to duplicate it into your workspace.</p>
      ) : (
        <form
          className="buttons"
          onSubmit={(e) => {
            e.preventDefault();
            const form = e.currentTarget;
            save({
              name: String(new FormData(form).get("folder")),
              parent: folder,
            });
            form.reset();
            filter(false);
          }}
        >
          <input
            name="folder"
            aria-label="Folder name"
            placeholder="Folder name"
            maxLength={100}
            required
          />
          <button disabled={busy}>New folder</button>
        </form>
      )}
      {error && <p role="alert">Change was not saved. Please try again.</p>}
      {!rows.length && <Link href="/app/runs">Choose a run to save →</Link>}
      <div className={grid ? "gridview" : ""}>
        {rows.map((i) => (
          <section
            className="item"
            key={i.id}
            draggable={!guest}
            onDragStart={(e) => e.dataTransfer.setData("text/plain", i.id)}
            onDragOver={(e) => e.preventDefault()}
            onDrop={(e) => {
              if (!i.run) drop(e, i.id);
            }}
          >
            <Link href={i.run ? "/app/runs/" + i.run : "/app/library/" + i.id}>
              {i.run ? <BookOpen /> : <Folder />}
              {i.name}
            </Link>
            {!guest && (
              <>
                <button
                  disabled={busy}
                  aria-label={"Star " + i.name}
                  aria-pressed={!!i.star}
                  onClick={() => save({ ...i, star: !i.star })}
                >
                  <Star fill={i.star ? "currentColor" : "none"} />
                </button>
                <details>
                  <summary>Edit</summary>
                  <form
                    key={i.name + i.parent}
                    onSubmit={(e) => {
                      e.preventDefault();
                      const data = new FormData(e.currentTarget);
                      save({
                        ...i,
                        name: String(data.get("name")),
                        parent: String(data.get("parent")) || null,
                      });
                    }}
                  >
                    <label>
                      Name
                      <input
                        name="name"
                        defaultValue={i.name}
                        required
                        maxLength={100}
                      />
                    </label>
                    <label>
                      Move to
                      <select name="parent" defaultValue={i.parent ?? ""}>
                        <option value="">Library</option>
                        {items
                          .filter(
                            (f) =>
                              !f.run && !ancestors(items, f.id).includes(i),
                          )
                          .map((f) => (
                            <option key={f.id} value={f.id}>
                              {ancestors(items, f.id)
                                .map((p) => p.name)
                                .join(" / ")}
                            </option>
                          ))}
                      </select>
                    </label>
                    <button disabled={busy}>Save</button>
                  </form>
                </details>
              </>
            )}
          </section>
        ))}
      </div>
    </>
  );
}
