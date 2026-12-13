import { migrate } from "drizzle-orm/postgres-js/migrator";
import { drizzle } from "drizzle-orm/postgres-js";
migrate(drizzle(process.env.DATABASE_URL!), {
  migrationsFolder: "drizzle",
}).then(() => process.exit(0));
