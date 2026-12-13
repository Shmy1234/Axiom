import { nextCookies } from "better-auth/next-js";
import { betterAuth } from "better-auth";
import { drizzleAdapter } from "better-auth/adapters/drizzle";
import { cookies, headers } from "next/headers";
import { redirect } from "next/navigation";
import { createHmac } from "node:crypto";
import { db } from "../db";
import * as schema from "../db/schema";
import { welcome } from "../runs";
const env = process.env;
const providers = {
  github: {
    clientId: env.GITHUB_CLIENT_ID!,
    clientSecret: env.GITHUB_CLIENT_SECRET!,
  },
  google: {
    clientId: env.GOOGLE_CLIENT_ID!,
    clientSecret: env.GOOGLE_CLIENT_SECRET!,
  },
};
export const social = Object.fromEntries(
  Object.entries(providers).filter(([, v]) => v.clientId && v.clientSecret),
);
export const auth = betterAuth({
  plugins: [nextCookies()],
  baseURL: env.BETTER_AUTH_URL || undefined,
  database: drizzleAdapter(db, { provider: "pg", schema }),
  emailAndPassword: { enabled: true },
  socialProviders: social,
  databaseHooks: {
    user: { create: { after: async (user) => welcome(user.id) } },
  },
  rateLimit: { enabled: false },
});
export const guestToken = () =>
  createHmac("sha256", env.BETTER_AUTH_SECRET!)
    .update("axiom-demo")
    .digest("hex");
export async function viewer() {
  const session = await auth.api.getSession({ headers: await headers() });
  if (session) return session.user;
  if ((await cookies()).get("demo")?.value === guestToken())
    return { id: "guest", name: "Guest", email: "" };
  return null;
}
export async function requireUser() {
  return (await viewer()) ?? redirect("/sign-in");
}
export const siteKey =
  env.TURNSTILE_SITE_KEY && env.TURNSTILE_SECRET_KEY
    ? env.TURNSTILE_SITE_KEY
    : "";
export async function challenge(token: unknown) {
  if (!siteKey) return true;
  if (typeof token !== "string" || !token) return false;
  const response = await fetch(
    "https://challenges.cloudflare.com/turnstile/v0/siteverify",
    {
      method: "POST",
      body: new URLSearchParams({
        secret: env.TURNSTILE_SECRET_KEY!,
        response: token,
      }),
    },
  );
  return (await response.json()).success === true;
}
