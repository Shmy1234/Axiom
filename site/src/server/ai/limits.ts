import { and, eq, sql, lt } from "drizzle-orm";
import { createHash } from "node:crypto";
import { db } from "../db";
import { usage } from "../db/schema";
export const limit = (id: string) =>
  id === "guest" ? Number(process.env.GUEST_DAILY_AI_LIMIT || 50) : 20;
const period = () => new Date().toISOString().slice(0, 10);
export async function remaining(id: string) {
  const [row] = await db
    .select()
    .from(usage)
    .where(and(eq(usage.key, id), eq(usage.period, period())));
  return Math.max(0, limit(id) - (row?.count ?? 0));
}
export async function take(key: string, max: number, window = period()) {
  if (!(max > 0)) return false;
  return (
    (
      await db
        .insert(usage)
        .values({ key, period: window, count: 1 })
        .onConflictDoUpdate({
          target: [usage.key, usage.period],
          set: { count: sql`${usage.count}+1` },
          setWhere: lt(usage.count, max),
        })
        .returning()
    ).length === 1
  );
}
export function ipAllowed(req: Request, action: string) {
  const ip = process.env.VERCEL
    ? req.headers.get("x-vercel-forwarded-for")
    : "local";
  const hash = createHash("sha256")
    .update(ip || "unknown")
    .digest("hex");
  return take(action + hash, 15, new Date().toISOString().slice(0, 16));
}
