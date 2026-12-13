import { auth, requireUser } from "@/server/auth";
import { headers } from "next/headers";
import Theme from "@/components/ui/Theme";
import { remaining, limit } from "@/server/ai/limits";
import { db } from "@/server/db";
import { usage, workspaces } from "@/server/db/schema";
import { eq } from "drizzle-orm";
import { logout } from "@/app/actions";
export default async function Page() {
  const user = await requireUser();
  const accounts =
    user.id === "guest"
      ? []
      : await auth.api.listUserAccounts({ headers: await headers() });
  const admin = user.id !== "guest" && user.id === process.env.ADMIN_ID;
  return (
    <>
      <h1>Settings</h1>
      <h2>{user.name}</h2>
      <p>{user.email || "Shared guest workspace"}</p>
      <p>
        Linked accounts ·{" "}
        {accounts
          .map((a) => (a.providerId === "credential" ? "Email" : a.providerId))
          .join(", ") || "None"}
      </p>
      <p>
        {await remaining(user.id)} of {limit(user.id)} questions left today
      </p>
      <div className="buttons">
        Theme <Theme />
        <form action={logout}>
          <button>Sign out</button>
        </form>
      </div>
      {admin && (
        <section>
          <h2>Administration</h2>
          <p>
            Last reset ·{" "}
            {(
              await db
                .select()
                .from(workspaces)
                .where(eq(workspaces.id, "guest"))
            )[0]?.updated.toISOString()}
          </p>
          {(
            await db
              .select()
              .from(usage)
              .where(eq(usage.period, new Date().toISOString().slice(0, 10)))
          ).map((row) => (
            <p key={row.key}>
              {row.key} · {row.count} questions
            </p>
          ))}
        </section>
      )}
    </>
  );
}
