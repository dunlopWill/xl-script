# Run a script

Edit `script.xlscript`, then press **Run** (or Ctrl+Enter) to see what changes. Try setting `qty` to 2.

Once xlscript has loaded, the editor colours your script, underlines mistakes, and suggests variables and functions as you type.

Press Tab to accept a suggestion, or point at a mistake or function to find out more.

<div class="xl-panel">
  <label id="xlscript-label" class="xl-title" for="xlscript-input">script.xlscript</label>
  <textarea id="xlscript-input" rows="9" spellcheck="false" autocapitalize="off" autocomplete="off">
# Work out an order total
price = 20
qty = 3
discount = IF(qty >= 3, 0.1, 0)
total = price * qty * (1 - discount)
&#10;ROUND(total, 2)
TRIM("  thanks   for your order  ")</textarea>
  <div class="xl-command">
    <code>$ xlscript script.xlscript</code>
    <button id="xlscript-run" class="md-button md-button--primary" type="button" disabled>Run</button>
  </div>
  <pre id="xlscript-output" role="log" tabindex="0" aria-label="Script output">Loading...</pre>
</div>

Each run starts fresh, just like running the command in a terminal.

<script src="javascripts/try-it.js"></script>
