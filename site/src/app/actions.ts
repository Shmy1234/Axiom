"use server";
import { cookies, headers } from "next/headers";
import { redirect } from "next/navigation";
import { auth, guestToken, viewer } from "@/server/auth";
import { examples } from "@/server/runs/model";

export async function demo(form: FormData) {
  const id = String(form.get("run"));
  if (!(await viewer()))
    (await cookies()).set("demo", guestToken(), {
      httpOnly: true,
      sameSite: "lax",
      secure: !!process.env.VERCEL,
      path: "/",
      maxAge: 86400,
    });
  redirect(examples.includes(id) ? "/app/run-replay/" + id : "/app");
}
export async function logout() {
  await auth.api.signOut({ headers: await headers() });
  (await cookies()).delete("demo");
  redirect("/");
}
