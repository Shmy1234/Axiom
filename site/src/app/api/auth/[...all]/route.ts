import { auth, challenge } from "@/server/auth";
import { ipAllowed } from "@/server/ai/limits";
export const GET = (req: Request) => auth.handler(req);
export async function POST(req: Request) {
  const path = new URL(req.url).pathname;
  if (/sign-in|sign-up/i.test(decodeURIComponent(path))) {
    if (!(await ipAllowed(req, "auth")))
      return Response.json(
        { message: "Too many attempts. Try again in a minute." },
        { status: 429 },
      );
    if (
      path.includes("sign-up") &&
      !(await challenge(req.headers.get("x-turnstile")))
    )
      return Response.json(
        { message: "Complete the human check and try again." },
        { status: 403 },
      );
  }
  return auth.handler(req);
}
