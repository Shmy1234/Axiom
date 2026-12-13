import { notFound } from "next/navigation";
import { requireUser } from "@/server/auth";
import { library } from "@/server/runs";
import Library from "@/components/library/Library";
export default async function Page({
  params,
}: {
  params: Promise<{ folderId?: string[] }>;
}) {
  const user = await requireUser();
  const { folderId } = await params;
  const items = await library(user.id);
  const folder = folderId?.[0] ?? null;
  if (
    folderId &&
    (folderId.length > 1 || !items.some((i) => i.id === folder && !i.run))
  )
    notFound();
  return (
    <Library initial={items} guest={user.id === "guest"} folder={folder} />
  );
}
