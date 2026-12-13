import Ask from "@/components/ai/Ask";
import { requireUser, siteKey } from "@/server/auth";
import { grid } from "@/server/runs";
export default async function Page() {
  const user = await requireUser();
  return (
    <>
      <h1>Ask AI</h1>
      <p>
        Trace a decision back to the fit check, posterior weights and experiment
        cost.
      </p>
      <Ask runs={await grid()} siteKey={user.id === "guest" ? siteKey : ""} />
    </>
  );
}
