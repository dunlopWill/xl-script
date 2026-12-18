# Neovim

!!! info

    This needs Neovim 0.11 or later.

Save this as `~/.config/nvim/plugin/xlscript.lua`:

```lua title="~/.config/nvim/plugin/xlscript.lua"
vim.filetype.add({ extension = { xlscript = "xlscript" } })

vim.api.nvim_create_autocmd("FileType", {
  pattern = "xlscript",
  callback = function()
    vim.bo.commentstring = "# %s"
  end,
})

vim.lsp.config("xlscript", {
  cmd = { "xlscript", "--lsp" },
  filetypes = { "xlscript" },
})
vim.lsp.enable("xlscript")
```

Then open a `.xlscript` file. Press `K` on a function to see what it does.

!!! failure "Nothing happens?"

    Run `:checkhealth vim.lsp`.
