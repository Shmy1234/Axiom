"use client";
import { createAuthClient } from "better-auth/react";
import { useState } from "react";
import Link from "next/link";
import Challenge from "./Challenge";
import Demo from "./Demo";
import Theme from "./Theme";
import Brand from "../brand/Brand";
import Sky from "../scenery/Sky";
const client = createAuthClient();
export default function Auth({
  signup,
  providers,
  siteKey,
  copy,
}: {
  signup: boolean;
  providers: string[];
  siteKey: string;
  copy: string;
}) {
  const [error, set] = useState("");
  const [busy, wait] = useState(false);
  const dest = copy
    ? "/app/runs/" + encodeURIComponent(copy) + "?copy=1"
    : "/app";
  const name = signup ? "Create account" : "Sign in";
  return (
    <main className="auth">
      <div>
        <div className="row">
          <Brand />
          <Theme />
        </div>
        <h1>{name}</h1>
        <Demo />
        {providers.map((provider) => (
          <button
            key={provider}
            onClick={() =>
              client.signIn.social({ provider, callbackURL: dest })
            }
          >
            Continue with {provider === "google" ? "Google" : "GitHub"}
          </button>
        ))}
        <form
          className="fields"
          onSubmit={async (e) => {
            e.preventDefault();
            const data = new FormData(e.currentTarget);
            const fields = {
              email: String(data.get("email")),
              password: String(data.get("password")),
            };
            wait(true);
            try {
              const response = signup
                ? await client.signUp.email(
                    { ...fields, name: String(data.get("name")) },
                    {
                      headers: {
                        "x-turnstile": String(
                          data.get("cf-turnstile-response") || "",
                        ),
                      },
                    },
                  )
                : await client.signIn.email(fields);
              if (response.error)
                set(
                  response.error.message || "Check your details and try again.",
                );
              else window.location.assign(dest);
            } catch {
              set("Connection failed. Try again.");
            } finally {
              wait(false);
            }
          }}
        >
          {signup && (
            <label>
              Name
              <input required name="name" autoComplete="name" />
            </label>
          )}
          <label>
            Email
            <input required name="email" type="email" autoComplete="email" />
          </label>
          <label>
            Password
            <input
              required
              minLength={8}
              type="password"
              name="password"
              autoComplete={signup ? "new-password" : "current-password"}
            />
          </label>
          {signup && <Challenge siteKey={siteKey} />}
          <button disabled={busy}>{name}</button>
          {error && <p role="alert">{error}</p>}
        </form>
        <Link
          href={
            (signup ? "/sign-in" : "/sign-up") +
            (copy ? "?copy=" + encodeURIComponent(copy) : "")
          }
        >
          {signup ? "Sign in" : "Create account"}
        </Link>
      </div>
      <aside>
        <Sky still />
      </aside>
    </main>
  );
}
