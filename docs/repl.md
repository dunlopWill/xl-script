# REPL

!!! info
    It might take around 15 seconds for the REPL to load.

<div id="xl-repl" class="xl-panel">
  <pre id="xl-repl-output" role="log" tabindex="0" aria-label="Output">Loading...</pre>
  <div class="xl-prompt">
    <label for="xl-repl-input">&gt;</label>
    <input id="xl-repl-input" aria-label="Formula" autocomplete="off" autocapitalize="off" spellcheck="false" disabled>
  </div>
</div>

Type a formula and press Enter. The REPL suggests variables and functions as you type, just like the editor above.

With no suggestion list open, the up and down arrow keys go through earlier lines.

!!! example
    ```text
    price = 20
    qty = 3
    price * qty
    ROUND(price / qty, 2)
    TRIM("  hello   world  ")
    ```

Variables last until you reload the page.

<script src="javascripts/try-it.js"></script>
