import { drizzle } from "drizzle-orm/postgres-js";
import { drizzle as serverless } from "drizzle-orm/neon-serverless";
import { Pool } from "@neondatabase/serverless";
import * as schema from "./schema";
const url = process.env.DATABASE_URL!;
export const local = ["localhost", "127.0.0.1", "[::1]"].includes(
  new URL(url).hostname,
);
export const db = local
  ? drizzle(url, { schema })
  : serverless(new Pool({ connectionString: url }), { schema });
