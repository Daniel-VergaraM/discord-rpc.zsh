# Start the discord-rpc python script in the background
if ! ps -W | grep -q '[d]iscord_rpc.py'; then
    # Redirect output to suppress background process messages
    python "$ZSH_CUSTOM/plugins/discord-rpc/discord_rpc.py" >/dev/null 2>&1 &
    disown  # Detach from shell job control
fi

_update_discord_rpc_cwd() {
    echo "${PWD/#$HOME/~}" >| "$HOME/.discord-rpc-cwd"
}

add-zsh-hook precmd _update_discord_rpc_cwd

_cleanup_discord_rpc() {
    # Kill any running discord_rpc.py processes
    pkill -f "discord_rpc.py" 2>/dev/null || true
    # Remove the CWD file
    rm -f "$HOME/.discord-rpc-cwd"
}
add-zsh-hook zshexit _cleanup_discord_rpc