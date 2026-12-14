// Builds the files the "Try it" page needs, into docs/:
// - wheels/: this package, so the page runs the same version as the docs describe.
// - javascripts/try-it.js: the page's code, with CodeMirror included.
import { execFileSync } from "node:child_process";
import { existsSync, readdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { build } from "esbuild";

const root = fileURLToPath(new URL("..", import.meta.url));
const wheels = join(root, "docs/wheels");
const outfile = join(root, "docs/javascripts/try-it.js");

rmSync(wheels, { recursive: true, force: true });
execFileSync("uv", ["build", "--wheel", "--quiet", "--out-dir", wheels], { cwd: root, stdio: "inherit" });
const wheel = readdirSync(wheels).find((name) => name.endsWith(".whl"));

const { metafile } = await build({
  absWorkingDir: join(root, "web"),
  entryPoints: ["src/try-it.js"],
  outfile,
  bundle: true,
  minify: true,
  metafile: true,
  format: "iife",
  target: "es2022",
  loader: { ".py": "text" },
  define: { WHEEL: JSON.stringify(wheel) },
  banner: { js: "/* Includes CodeMirror and other MIT-licensed packages. See try-it.licenses.txt. */" },
});

// The licences have to be included with any copy of the packages.
const packages = new Set(
  Object.keys(metafile.inputs).flatMap((path) => path.match(/^node_modules\/((?:@[^/]+\/)?[^/]+)/)?.[1] ?? []),
);
const licenses = [...packages].sort().map((name) => {
  const path = join(root, "web/node_modules", name, "LICENSE");
  if (!existsSync(path)) throw new Error(`${name} has no LICENSE file`);
  return `${name}\n\n${readFileSync(path, "utf8")}`;
});
writeFileSync(join(root, "docs/javascripts/try-it.licenses.txt"), licenses.join("\n---\n\n"));
