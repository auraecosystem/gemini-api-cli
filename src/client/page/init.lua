vim.b.page_alternate_bufnr = {$initial_buf_nr}

-- Keep pager-local state isolated from other windows and buffers.
if vim.wo.scrolloff > 999 or vim.wo.scrolloff < 0 then
    vim.b.page_scrolloff_backup = 0
else
    vim.b.page_scrolloff_backup = vim.wo.scrolloff
end

vim.bo.scrollback = 100000
vim.wo.scrolloff = 999
vim.wo.signcolumn = 'no'
vim.wo.number = false

{$filetype}
{$edit}

vim.api.nvim_create_autocmd('BufEnter', {
    buffer = 0,
    callback = function()
        vim.wo.scrolloff = 999
    end,
})
vim.api.nvim_create_autocmd('BufLeave', {
    buffer = 0,
    callback = function()
        vim.wo.scrolloff = vim.b.page_scrolloff_backup or 0
    end,
})

{$notify_closed}
{$pre}
vim.cmd 'silent doautocmd User PageOpen | redraw'
{$lua_provided_by_user}
{$cmd_provided_by_user}
{$after}

--{$initial_buf_nr}
-- Parent :term buffer number, or -1 when not spawned from :term.
--{$filetype}
-- Set only on output buffers; file buffers are detected automatically.
vim.bo.filetype = 'value of -t argument or "pager"'
--{$edit}
-- Appended when -w is not provided.
vim.bo.modifiable = false

_G.page_echo_notification = function(message)
    vim.defer_fn(function()
        local msg = "-- [PAGE] " .. message .. " --"
        vim.api.nvim_echo({ { msg, 'Comment' } }, false, {})
        vim.cmd 'au CursorMoved <buffer> ++once echo'
    end, 64)
end

_G.page_bound = function(top, message, move)
    local row, col, search
    if top then
        row, col, search = 1, 1, { '\\S', 'c' }
    else
        row, col, search = 9999999999, 9999999999, { '\\S', 'bc' }
    end
    vim.api.nvim_call_function('cursor', { row, col })
    vim.api.nvim_call_function('search', search)
    if move then move() end
    _G.page_echo_notification(message)
end

_G.page_scroll = function(top, message)
    vim.wo.scrolloff = 0
    local move
    if top then
        local key = vim.api.nvim_replace_termcodes('z<CR>M', true, false, true)
        move = function() vim.api.nvim_feedkeys(key, 'nx', true) end
    else
        move = function() vim.api.nvim_feedkeys('z-M', 'nx', false) end
    end
    _G.page_bound(top, message, move)
    vim.wo.scrolloff = 999
end

_G.page_close = function()
    local buf = vim.api.nvim_get_current_buf()
    local alternate = vim.b.page_alternate_bufnr
    if type(alternate) == 'number'
        and alternate > 0
        and alternate ~= buf
        and vim.api.nvim_buf_is_valid(alternate)
        and vim.api.nvim_buf_is_loaded(alternate)
    then
        vim.api.nvim_set_current_buf(alternate)
    end
    -- Closing a pager must never quit Neovim or discard unrelated buffers.
    if vim.api.nvim_buf_is_valid(buf) then
        vim.api.nvim_buf_delete(buf, { force = true })
    end
end

local function page_map(key, expr)
    vim.api.nvim_buf_set_keymap(0, '', key, expr, { nowait = true, silent = true })
end

page_map('I', '<CMD>lua _G.page_scroll(true, "in the beginning of scroll")<CR>')
page_map('A', '<CMD>lua _G.page_scroll(false, "at the end of scroll")<CR>')
page_map('i', '<CMD>lua _G.page_bound(true, "in the beginning")<CR>')
page_map('a', '<CMD>lua _G.page_bound(false, "at the end")<CR>')
page_map('q', '<CMD>lua _G.page_close()<CR>')
page_map('u', '<C-u>')
page_map('d', '<C-d>')
page_map('x', 'G')

--{$pre}
-- Query mode: fetch more lines from the owning process over RPC.
vim.b.page_query_size = {$query_lines_count}
local def_args = '{channel}, "page_fetch_lines", "{page_id}", '
local def = 'command! -nargs=? Page call rpcnotify(' .. def_args .. '<args>)'
vim.cmd(def)
vim.api.nvim_create_autocmd('BufEnter', {
    buffer = 0,
    command = def,
})
page_map('r', '<CMD>call rpcnotify(' .. def_args .. 'b:page_query_size * v:count1)<CR>')
page_map('R', '<CMD>call rpcnotify(' .. def_args .. '99999)<CR>')

--{$pre}
-- Working-directory override supplied by -P.
vim.b.page_lcd_backup = getcwd()
vim.cmd 'lcd {pwd}'
vim.api.nvim_create_autocmd('BufEnter', {
    buffer = 0,
    command = 'lcd {pwd}',
})
vim.api.nvim_create_autocmd('BufLeave', {
    buffer = 0,
    command = 'execute "lcd " . fnameescape(b:page_lcd_backup)',
})

--{$lua_provided_by_user}
-- Appended when --e is provided.
'value of --e flag'
--{$cmd_provided_by_user}
-- Appended when -e is provided.
vim.cmd [====[{$command}]====]
--{$after}
-- Appended only on file buffers.
vim.api.nvim_exec_autocmds('User', {
    pattern = 'PageOpenFile',
})
