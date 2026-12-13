export default function Privacy() {
  return (
    <article className="wrap">
      <h1>Privacy</h1>
      <p>
        Axiom stores your account details, session, saved run references,
        folders and daily usage. Rate limits use a hash of your network address
        on Vercel. The demo is shared. Please keep private information out of
        questions.
      </p>
      <p>
        When live explanations are enabled, OpenAI receives the question and
        selected simulation evidence. Optional human checks use Cloudflare
        Turnstile. There is no analytics tracking.
      </p>
    </article>
  );
}
