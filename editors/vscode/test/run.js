// Runs suite.js inside a real VS Code, with its own empty profile. Needs `code` and `xl_script` on the PATH.
const { spawn } = require("node:child_process");
const { existsSync, mkdtempSync, readFileSync, rmSync } = require("node:fs");
const { tmpdir } = require("node:os");
const { join } = require("node:path");
const { setTimeout: sleep } = require("node:timers/promises");

async function main() {
  const profile = mkdtempSync(join(tmpdir(), "xlscript-"));
  const result = join(profile, "result.txt");
  spawn(
    "code",
    [
      `--extensionDevelopmentPath=${join(__dirname, "..")}`,
      `--extensionTestsPath=${join(__dirname, "suite.js")}`,
      `--user-data-dir=${join(profile, "data")}`,
      `--extensions-dir=${join(profile, "extensions")}`,
      "--disable-workspace-trust",
      "--skip-welcome",
      "--disable-gpu",
      ...(process.platform === "linux" ? ["--ozone-platform=headless"] : []),
    ],
    { stdio: "ignore", shell: process.platform === "win32", env: { ...process.env, XLSCRIPT_TEST_RESULT: result } },
  );

  // `code` exits before the tests finish, so its exit code says nothing. Wait for the tests to write their result.
  for (let tries = 0; tries < 120 && !existsSync(result); tries++) await sleep(1000);
  await sleep(3000); // Let VS Code close before deleting its profile.
  const text = existsSync(result) ? readFileSync(result, "utf8") : "The tests didn't finish within 2 minutes.";
  rmSync(profile, { recursive: true, force: true, maxRetries: 5, retryDelay: 1000 });
  console.log(text);
  process.exit(text === "passed" ? 0 : 1);
}

main();
