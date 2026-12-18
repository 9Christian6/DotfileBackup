local colorizer = require("colorizer")

-- The installed colorizer routes :highlight through the deprecated vim.tbl_flatten.
require("colorizer/nvim").ex.highlight = function(...)
  vim.api.nvim_cmd({ cmd = "highlight", args = { ... } }, {})
end

local group = vim.api.nvim_create_augroup("ColorizerSetup", { clear = true })
vim.api.nvim_create_autocmd("FileType", {
  group = group,
  callback = function(event)
    if event.match ~= "vim" then
      colorizer.attach_to_buffer(event.buf)
    end
  end,
})
