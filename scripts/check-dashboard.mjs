import { createServer } from "node:http";
import { readFile } from "node:fs/promises";

const root = new URL("../", import.meta.url);
const routes = new Map([
  ["/", "tests/dashboard-checks.html"],
  ["/template", "src/axiom/dashboard/template.html"],
]);
const server = createServer(async (request, response) => {
  const path = routes.get(request.url);
  if (!path) {
    response.writeHead(404).end();
    return;
  }
  try {
    const content = await readFile(new URL(path, root));
    response.writeHead(200, { "Content-Type": "text/html; charset=utf-8" }).end(content);
  } catch {
    response.writeHead(500).end("Could not read the dashboard checks.");
  }
});
server.listen(0, "127.0.0.1", () => {
  console.log(`Open http://127.0.0.1:${server.address().port}/ to run browser checks. Ctrl+C stops the server.`);
});
