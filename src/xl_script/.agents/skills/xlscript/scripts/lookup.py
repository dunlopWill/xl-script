#!/usr/bin/env python3
"""Look up xl-script functions by asking its language server, `xl_script --lsp`.

Needs `xl_script` on the PATH, installed with the `lsp` extra.
"""

import argparse
import json
import shutil
import subprocess
import sys
from typing import IO, cast

URI = "file:///lookup.xlscript"


class Server:
    """A connection to the language server."""

    def __init__(self):
        command = shutil.which("xl_script")
        if not command:
            sys.exit("`xl_script` isn't on the PATH. Install it with: uv tool install 'xlscriptpy[lsp]'")
        self.process = subprocess.Popen(
            [command, "--lsp"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE
        )
        # These are only None if they aren't piped.
        self.stdin = cast(IO[bytes], self.process.stdin)
        self.stdout = cast(IO[bytes], self.process.stdout)
        self.stderr = cast(IO[bytes], self.process.stderr)
        self.last_id = 0

    def send(self, method, params, **extra):
        body = json.dumps({"jsonrpc": "2.0", "method": method, "params": params, **extra}).encode()
        try:
            self.stdin.write(b"Content-Length: %d\r\n\r\n%s" % (len(body), body))
            self.stdin.flush()
        except BrokenPipeError:
            self.fail()

    def request(self, method, params):
        self.last_id += 1
        self.send(method, params, id=self.last_id)
        while True:
            message = self.read()
            # Skip notifications, such as diagnostics.
            if message.get("id") == self.last_id:
                if "error" in message:
                    sys.exit(f"Language server error: {message['error']['message']}")
                return message["result"]

    def read(self):
        length = 0
        while line := self.stdout.readline().strip():
            name, _, value = line.partition(b":")
            if name.lower() == b"content-length":
                length = int(value)
        if not length:
            self.fail()
        return json.loads(self.stdout.read(length))

    def fail(self):
        sys.exit(self.stderr.read().decode().strip() or "The language server stopped")

    def open(self, text):
        document = {"uri": URI, "languageId": "xlscript", "version": 1, "text": text}
        self.send("textDocument/didOpen", {"textDocument": document})


def main():
    parser = argparse.ArgumentParser(description="Look up xl-script functions.")
    parser.add_argument("words", nargs="+", help="Function names, or words to find in names and descriptions.")
    words = [word.lower() for word in parser.parse_args().words]

    server = Server()
    try:
        server.request("initialize", {"processId": None, "rootUri": None, "capabilities": {}})
        server.send("initialized", {})
        # Completing an empty script lists every function that is available.
        server.open("")
        start = {"textDocument": {"uri": URI}, "position": {"line": 0, "character": 0}}
        functions = {item["label"]: item for item in server.request("textDocument/completion", start)}

        exact = [word.upper() for word in words if word.upper() in functions]
        rest = [word for word in words if word.upper() not in functions]
        # One function per line, so that hovering over each line describes it, with an example.
        server.send("textDocument/didClose", {"textDocument": {"uri": URI}})
        server.open("\n".join(f"{name}()" for name in exact))
        for line in range(len(exact)):
            position = {"line": line, "character": 0}
            found = server.request("textDocument/hover", {"textDocument": {"uri": URI}, "position": position})
            print(found["contents"]["value"].replace("```xlscript\n", "").replace("\n```", "").replace("\n\n", "\n"))
            print()
    finally:
        server.process.kill()

    missing = False
    for word in rest:
        matches = [item for item in functions.values() if word in f"{item['label']} {item['documentation']}".lower()]
        print(f"Functions matching `{word}`:" if matches else f"No function matches `{word}`")
        for item in matches:
            print(f"  {item['detail']}  {item['documentation']}")
        missing = missing or not matches
    sys.exit(missing)


if __name__ == "__main__":
    main()
