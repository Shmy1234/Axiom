import {
  pgTable,
  text,
  timestamp,
  integer,
  boolean,
  jsonb,
  primaryKey,
} from "drizzle-orm/pg-core";
import type { Run } from "../runs/model";
const id = () => text("id").primaryKey();
const required = (key: string) => text(key).notNull();
const date = (key: string) =>
  timestamp(key, { withTimezone: true }).notNull().defaultNow();
const stamps = () => ({
  createdAt: date("created_at"),
  updatedAt: date("updated_at"),
});
export const user = pgTable("users", {
  id: id(),
  name: required("name"),
  email: required("email").unique(),
  emailVerified: boolean("email_verified").default(false).notNull(),
  image: text("image"),
  ...stamps(),
});
const uid = () =>
  required("user_id").references(() => user.id, { onDelete: "cascade" });
export const session = pgTable("sessions", {
  id: id(),
  userId: uid(),
  token: required("token").unique(),
  expiresAt: date("expires_at"),
  ipAddress: text("ip_address"),
  userAgent: text("user_agent"),
  ...stamps(),
});
export const account = pgTable("accounts", {
  id: id(),
  userId: uid(),
  providerId: required("provider_id"),
  accountId: required("account_id"),
  accessToken: text("access_token"),
  refreshToken: text("refresh_token"),
  idToken: text("id_token"),
  accessTokenExpiresAt: timestamp("access_token_expires_at"),
  refreshTokenExpiresAt: timestamp("refresh_token_expires_at"),
  scope: text("scope"),
  password: text("password"),
  ...stamps(),
});
export const verification = pgTable("verification", {
  id: id(),
  identifier: required("identifier"),
  value: required("value"),
  expiresAt: date("expires_at"),
  ...stamps(),
});
export const workspaces = pgTable("workspaces", {
  id: id(),
  updated: date("updated"),
});
export const runs = pgTable("runs", {
  id: id(),
  data: jsonb("data").$type<Run>().notNull(),
});
export const items = pgTable("items", {
  id: id(),
  owner: required("owner").references(() => workspaces.id),
  parent: text("parent"),
  name: required("name"),
  run: text("run").references(() => runs.id),
  star: boolean("star").notNull().default(false),
  updated: date("updated"),
});
export type Item = typeof items.$inferSelect;
export const usage = pgTable(
  "usage",
  {
    key: required("key"),
    period: required("period"),
    count: integer("count").notNull(),
  },
  (t) => [primaryKey({ columns: [t.key, t.period] })],
);
