/**
 * Serve the explainer site on your own machine.
 *
 *   npm run site
 *
 * Then open http://localhost:8080 in any browser.
 *
 * WHY A SERVER AND NOT JUST DOUBLE-CLICKING THE FILE
 * --------------------------------------------------
 * The page computes real SHA-256 in your browser using the Web Crypto API.
 * Browsers only hand that API to a "secure context". Chrome counts a
 * file:// page as secure, so double-clicking works there. Safari is
 * stricter, and the hash demo would quietly do nothing.
 *
 * localhost always counts as a secure context, in every browser. So this
 * little server is the version that works everywhere, and it needs no
 * packages -- it is Node's own http module and nothing else.
 */

import { createServer } from "node:http";
import { readFile } from "node:fs/promises";
import { join, extname, normalize } from "node:path";

const ROOT = join(import.meta.dirname, "..", "site");
const PORT = Number(process.env.PORT ?? 8080);

const TYPES: Record<string, string> = {
  ".html": "text/html; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".svg": "image/svg+xml",
  ".png": "image/png",
  ".jpg": "image/jpeg",
  ".webp": "image/webp",
  ".woff2": "font/woff2",
};

const server = createServer(async (req, res) => {
  // Strip the query string, then normalise so "../.." cannot climb out of
  // site/ and start serving your keys folder.
  const raw = decodeURIComponent((req.url ?? "/").split("?")[0]);
  const rel = normalize(raw).replace(/^(\.\.[/\\])+/, "");
  const path = join(ROOT, rel === "/" ? "index.html" : rel);

  if (!path.startsWith(ROOT)) {
    res.writeHead(403).end("Forbidden");
    return;
  }

  try {
    const body = await readFile(path);
    res.writeHead(200, {
      "content-type": TYPES[extname(path)] ?? "application/octet-stream",
      "cache-control": "no-store",
    });
    res.end(body);
  } catch {
    res.writeHead(404, { "content-type": "text/plain; charset=utf-8" });
    res.end("Not found: " + rel);
  }
});

server.listen(PORT, () => {
  console.log(`
  The Medici Ledger is running.

      http://localhost:${PORT}

  Open that in your browser. Press Control-C here to stop it.
`);
});
