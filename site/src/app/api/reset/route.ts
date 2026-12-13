import { resetGuest } from "@/server/runs";
export async function GET(req: Request) {
  if (
    !process.env.CRON_SECRET ||
    req.headers.get("authorization") !== "Bearer " + process.env.CRON_SECRET
  )
    return new Response(null, { status: 401 });
  await resetGuest();
  return Response.json({ ok: true });
}
