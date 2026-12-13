import Shell from "@/components/shell/Shell";
import { requireUser, siteKey } from "@/server/auth";
import { grid } from "@/server/runs";
import { remaining } from "@/server/ai/limits";
export default async function Layout({
  children,
}: {
  children: React.ReactNode;
}) {
  const user = await requireUser();
  return (
    <Shell
      runs={await grid()}
      name={user.name}
      left={await remaining(user.id)}
      siteKey={user.id === "guest" ? siteKey : ""}
    >
      {children}
    </Shell>
  );
}
