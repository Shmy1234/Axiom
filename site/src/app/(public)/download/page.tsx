export default function Download() {
  return (
    <article className="wrap">
      <h1>Run Axiom yourself</h1>
      <p>
        This site replays a pre-computed library of simulated runs. To try other
        budgets, seeds or laws, run the Python engine locally. It needs Python
        3.11 or newer with NumPy and SciPy, and no GPU or account.
      </p>
      <h2>macOS and Linux</h2>
      <pre tabIndex={0}>
        <code>{`git clone https://github.com/Shmy1234/Axiom.git && cd Axiom
python3 -m venv .venv && . .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pip install --no-deps -e .
python -m axiom.demo`}</code>
      </pre>
      <h2>Windows PowerShell</h2>
      <pre tabIndex={0}>
        <code>{`git clone https://github.com/Shmy1234/Axiom.git; cd Axiom
py -3.11 -m venv .venv
.venv/Scripts/python -m pip install -r requirements-dev.txt
.venv/Scripts/python -m pip install --no-deps -e .
.venv/Scripts/python -m axiom.demo`}</code>
      </pre>
      <p>
        The demo writes a self-contained notebook to{" "}
        <code>artifacts/demo/dashboard.html</code>. The full benchmark runs with{" "}
        <code>python -m axiom.eval full --out artifacts/full</code>, or{" "}
        <code>
          .venv/Scripts/python -m axiom.eval full --out artifacts/full
        </code>{" "}
        in PowerShell.
      </p>
      <p>
        <a href="https://github.com/Shmy1234/Axiom/releases">
          Release packages and checksums
        </a>
      </p>
    </article>
  );
}
