import Auth from "@/components/ui/Auth";
import { social, siteKey } from "@/server/auth";
export default async function Page({
  searchParams,
}: {
  searchParams: Promise<{ copy?: string }>;
}) {
  return (
    <Auth
      signup={false}
      providers={Object.keys(social)}
      siteKey={siteKey}
      copy={(await searchParams).copy ?? ""}
    />
  );
}
