import { limit } from "@/server/ai/limits";
export default function AI() {
  return (
    <article className="wrap">
      <h1>About Ask AI</h1>
      <p>
        Choose a simulated episode and step. The copilot sees your question,
        experiment, observations, selector, fit check, posterior weights, cost
        and the hidden law. It can make mistakes. Follow the citation to verify
        the evidence.
      </p>
      <p>
        Each account gets {limit("user")} questions per UTC day. Guests share{" "}
        {limit("guest")}. Without a key, recorded explanations use the same
        allowance. Replays stay available.
      </p>
    </article>
  );
}
