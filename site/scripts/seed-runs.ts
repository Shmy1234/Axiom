import { readFileSync, readdirSync } from "node:fs";
import { db } from "../src/server/db";
import { runs } from "../src/server/db/schema";
import { resetGuest } from "../src/server/runs";
import { sql } from "drizzle-orm";
async function seed() {
  const grid = readdirSync("data/runs")
    .filter((f) => f.endsWith(".json"))
    .map((f) => {
      const data = JSON.parse(readFileSync("data/runs/" + f, "utf8"));
      return { id: data.id, data };
    });
  await db
    .insert(runs)
    .values(grid)
    .onConflictDoUpdate({
      target: runs.id,
      set: { data: sql.raw("excluded.data") },
    });
  await resetGuest();
  console.log("Seeded", grid.length, "episodes");
}
seed().then(() => process.exit(0));
