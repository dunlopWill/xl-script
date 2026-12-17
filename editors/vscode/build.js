// Bundles the extension into dist/, with the licences of the packages it includes.
const { existsSync, readFileSync, writeFileSync } = require("node:fs");
const { join } = require("node:path");
const { build } = require("esbuild");

async function main() {
  const { metafile } = await build({
    absWorkingDir: __dirname,
    entryPoints: ["src/extension.js"],
    outfile: "dist/extension.js",
    bundle: true,
    minify: true,
    metafile: true,
    platform: "node",
    format: "cjs",
    target: "node20",
    external: ["vscode"],
  });

  // The licences have to be included with any copy of the packages.
  const packages = new Set(
    Object.keys(metafile.inputs).flatMap(
      (path) => path.match(/.*node_modules\/(?:@[^/]+\/)?[^/]+/)?.[0] ?? [],
    ),
  );
  const licenses = [...packages].sort().map((path) => {
    const file = ["LICENSE", "License.txt", "LICENSE.md", "LICENSE.txt"]
      .map((name) => join(__dirname, path, name))
      .find(existsSync);
    if (!file) throw new Error(`${path} has no licence file`);
    return `${path.replace(/.*node_modules\//, "")}\n\n${readFileSync(file, "utf8")}`;
  });
  writeFileSync(join(__dirname, "dist/licenses.txt"), licenses.join("\n---\n\n"));
}

main();
