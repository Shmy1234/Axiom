import OpenAI from "openai";
import { viewer, challenge } from "@/server/auth";
import { limit, take, ipAllowed } from "@/server/ai/limits";
import { episode } from "@/server/runs";
import { explain } from "@/server/runs/model";
export async function POST(req: Request) {
  const user = await viewer();
  if (!user || req.headers.get("content-type") !== "application/json")
    return new Response("Sign in to ask.", { status: 401 });
  const { id, index, question, token } = await req.json();
  if (
    typeof id !== "string" ||
    !Number.isInteger(index) ||
    typeof question !== "string" ||
    !question.trim() ||
    question.length > 500
  )
    return new Response("Choose a run and ask a shorter question.", {
      status: 400,
    });
  if (!(await ipAllowed(req, "ai")))
    return new Response("Take a minute, then ask again.", { status: 429 });
  if (user.id === "guest" && !(await challenge(token)))
    return new Response("Complete the human check, then ask again.", {
      status: 403,
    });
  const run = await episode(id);
  if (!run?.steps[index])
    return new Response("Choose a valid step.", { status: 400 });
  if (!(await take(user.id, limit(user.id))))
    return new Response(
      "Daily limit reached. Explore the replay or return tomorrow (UTC).",
      { status: 429 },
    );
  const evidence = explain(run, index);
  const fallback =
    "Live AI is unavailable. From the recorded step: " + evidence;
  if (!process.env.OPENAI_API_KEY) return new Response(fallback);
  const { posterior, adequate, spent, experiment, observation } =
    run.steps[index];
  return new Response(
    new ReadableStream({
      async start(controller) {
        const write = (s: string) =>
          controller.enqueue(new TextEncoder().encode(s));
        try {
          const stream = await new OpenAI().responses.create({
            model: process.env.OPENAI_MODEL || "gpt-6-luna",
            store: false,
            stream: true,
            max_output_tokens: 500,
            instructions:
              "Only explain this simulated Axiom episode at the supplied step. Distinguish a final claim from interim support. Use only recorded evidence, refuse unrelated requests. Answer in plain text under 90 words.",
            input: JSON.stringify({
              evidence,
              selector: run.selector,
              step: index + 1,
              posterior,
              adequate,
              spent,
              experiment,
              observation,
              question,
            }),
          });
          for await (const event of stream)
            if (event.type === "response.output_text.delta") write(event.delta);
        } catch {
          write(fallback);
        } finally {
          controller.close();
        }
      },
    }),
    {
      headers: {
        "Content-Type": "text/plain; charset=utf-8",
        "Cache-Control": "no-store",
      },
    },
  );
}
