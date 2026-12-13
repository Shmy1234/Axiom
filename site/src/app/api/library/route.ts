import { and, eq } from "drizzle-orm";
import { viewer } from "@/server/auth";
import { db } from "@/server/db";
import { items } from "@/server/db/schema";
import { episode, library } from "@/server/runs";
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
  if (parent && !(await library(owner)).some((i) => i.id === parent && !i.run))
    return bad();
  if (run) {
    const data = typeof run === "string" && (await episode(run));
    if (!data) return bad();
    return Response.json(
      (
        await db
          .insert(items)
          .values({
            owner,
            id: crypto.randomUUID(),
            name: title(data),
            parent,
            run,
          })
          .returning()
      )[0],
    );
  }
  if (typeof name !== "string" || !name.trim() || name.length > 100)
    return bad();
  if (!id)
    return Response.json(
      (
        await db
          .insert(items)
          .values({ owner, id: crypto.randomUUID(), parent, name: name.trim() })
          .returning()
      )[0],
    );
  if (typeof id !== "string" || typeof star !== "boolean") return bad();
  const all = await library(owner);
  if (
    !all.some((i) => i.id === id) ||
    ancestors(all, parent).some((i) => i.id === id)
  )
    return bad();
  const [saved] = await db
    .update(items)
    .set({ name: name.trim(), parent, star, updated: new Date() })
    .where(and(eq(items.owner, owner), eq(items.id, id)))
    .returning();
  return saved ? Response.json(saved) : bad();
}
