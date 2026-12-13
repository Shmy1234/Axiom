import { eq } from "drizzle-orm";
import { db } from "../src/server/db";
import { usage } from "../src/server/db/schema";
import { resetGuest } from "../src/server/runs";

async function main() {
  await db.delete(usage).where(eq(usage.key, "guest"));
  await resetGuest();
  process.exit(0);
}

main();
