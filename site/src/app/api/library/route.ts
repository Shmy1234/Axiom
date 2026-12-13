import { and, eq } from "drizzle-orm";
import { viewer } from "@/server/auth";
import { db } from "@/server/db";
import { items, workspaces } from "@/server/db/schema";
import { episode } from "@/server/runs";
import { ancestors } from "@/server/runs/tree";
import { title } from "@/server/runs/model";
export async function POST(req: Request) {
  const user = await viewer();
  if (
    !user ||
    user.id === "guest" ||
    req.headers.get("content-type") !== "application/json"
  )
    return new Response(null, { status: 403 });
  const owner = user.id;
  const { id, name, parent, star, run } = await req.json();
  const bad = () => new Response(null, { status: 400 });
  if (parent !== null && typeof parent !== "string") return bad();
  if (run) {
    const data = typeof run === "string" && (await episode(run));
    if (!data) return bad();
    const saved = await db.transaction(async (tx) => {
      await tx
        .select({ id: workspaces.id })
        .from(workspaces)
        .where(eq(workspaces.id, owner))
        .for("update");
      const all = await tx.select().from(items).where(eq(items.owner, owner));
      if (parent && !all.some((i) => i.id === parent && !i.run)) return null;
      return (
        await tx
          .insert(items)
          .values({
            owner,
            id: crypto.randomUUID(),
            name: title(data),
            parent,
            run,
          })
          .returning()
      )[0];
    });
    return saved ? Response.json(saved) : bad();
  }
  if (typeof name !== "string" || !name.trim() || name.length > 100)
    return bad();
  if (!id) {
    const saved = await db.transaction(async (tx) => {
      await tx
        .select({ id: workspaces.id })
        .from(workspaces)
        .where(eq(workspaces.id, owner))
        .for("update");
      const all = await tx.select().from(items).where(eq(items.owner, owner));
      if (parent && !all.some((i) => i.id === parent && !i.run)) return null;
      return (
        await tx
          .insert(items)
          .values({ owner, id: crypto.randomUUID(), parent, name: name.trim() })
          .returning()
      )[0];
    });
    return saved ? Response.json(saved) : bad();
  }
  if (typeof id !== "string" || typeof star !== "boolean") return bad();
  const saved = await db.transaction(async (tx) => {
    await tx
      .select({ id: workspaces.id })
      .from(workspaces)
      .where(eq(workspaces.id, owner))
      .for("update");
    const all = await tx.select().from(items).where(eq(items.owner, owner));
    if (parent && !all.some((i) => i.id === parent && !i.run)) return null;
    if (
      !all.some((i) => i.id === id) ||
      ancestors(all, parent).some((i) => i.id === id)
    )
      return null;
    const [row] = await tx
      .update(items)
      .set({ name: name.trim(), parent, star, updated: new Date() })
      .where(and(eq(items.owner, owner), eq(items.id, id)))
      .returning();
    return row ?? null;
  });
  return saved ? Response.json(saved) : bad();
}
