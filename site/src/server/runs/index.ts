import { eq, sql, desc } from "drizzle-orm";
import { db } from "../db";
import { runs, items, workspaces } from "../db/schema";
import { examples, title } from "./model";
export async function grid() {
  return db
    .select({
      id: runs.id,
      stepsCount: sql<number>`jsonb_array_length(data->'steps')`,
      truth: sql<string>`data->>'truth'`,
      selector: sql<string>`data->>'selector'`,
      seed: sql<number>`(data->>'seed')::int`,
      budget: sql<number>`(data->>'budget')::int`,
      truth_kind: sql<string>`data->>'truth_kind'`,
      decision: sql<string | null>`data->>'decision'`,
    })
    .from(runs)
    .orderBy(runs.id);
}
export async function episode(id: string) {
  return (await db.select().from(runs).where(eq(runs.id, id)))[0]?.data;
}
export async function resetGuest() {
  const all = await grid();
  if (!all.length) throw Error("Seed the grid first");
  await db.insert(workspaces).values({ id: "guest" }).onConflictDoNothing();
  await db
    .insert(items)
    .values(
      all.map((r) => ({
        id: "guest-" + r.id,
        owner: "guest",
        name: title(r),
        run: r.id,
      })),
    )
    .onConflictDoUpdate({
      target: items.id,
      set: { name: sql.raw("excluded.name"), star: false, parent: null },
    });
  await db
    .update(workspaces)
    .set({ updated: new Date() })
    .where(eq(workspaces.id, "guest"));
}
export async function library(owner: string) {
  return db
    .select()
    .from(items)
    .where(eq(items.owner, owner))
    .orderBy(desc(items.updated), items.name);
}
export async function welcome(owner: string) {
  const folder = crypto.randomUUID();
  const samples = (await grid()).filter((r) => examples.includes(r.id));
  await db.execute(sql`with fresh as (insert into workspaces(id) values (${owner}) on conflict do nothing returning id)
insert into items(id,name,parent,run,owner)
select s.*,fresh.id from fresh cross join (values (${folder},'Getting started',null,null),${sql.join(
    samples.map(
      (r) => sql`(${crypto.randomUUID()},${title(r)},${folder},${r.id})`,
    ),
    sql`,`,
  )}) s`);
}
