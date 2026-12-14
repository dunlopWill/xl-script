# Try it

Run xl-script in your browser, with nothing to install. The first load can take 15 seconds or more.

Not sure what to type? Follow the [tutorial](tutorial.md) and run its scripts here.

## Run a script

Edit `script.xlscript`, then press **Run** (or Ctrl+Enter) to see what changes. Try setting `qty` to 2.

Once xl-script has loaded, the editor colours your script, underlines mistakes, and suggests variables and functions as you type. Press Tab to accept a suggestion, or point at a mistake or function to find out more.

<div class="xl-panel">
  <label id="xl-script-label" class="xl-title" for="xl-script-input">script.xlscript</label>
  <textarea id="xl-script-input" rows="9" spellcheck="false" autocapitalize="off" autocomplete="off">
# Work out an order total
price = 20
qty = 3
discount = IF(qty >= 3, 0.1, 0)
total = price * qty * (1 - discount)
&#10;ROUND(total, 2)
TRIM("  thanks   for your order  ")</textarea>
  <div class="xl-command">
    <code>$ xl_script script.xlscript</code>
    <button id="xl-script-run" class="md-button md-button--primary" type="button" disabled>Run</button>
  </div>
  <pre id="xl-script-output" role="log" tabindex="0" aria-label="Script output">Loading...</pre>
</div>

Each run starts fresh, just like running the command in a terminal.

## Use the REPL

<div id="xl-repl" class="xl-panel">
  <pre id="xl-repl-output" role="log" tabindex="0" aria-label="Output">Loading...</pre>
  <div class="xl-prompt">
    <label for="xl-repl-input">&gt;</label>
    <input id="xl-repl-input" aria-label="Formula" autocomplete="off" autocapitalize="off" spellcheck="false" disabled>
  </div>
</div>

Type a formula and press Enter. The REPL suggests variables and functions as you type, just like the editor above. With no suggestion list open, the up and down arrow keys go through earlier lines. For example:

```text
price = 20
qty = 3
price * qty
ROUND(price / qty, 2)
TRIM("  hello   world  ")
```

Variables last until you reload the page.

<script src="javascripts/try-it.js"></script>
