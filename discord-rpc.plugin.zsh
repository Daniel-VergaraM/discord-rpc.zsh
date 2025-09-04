# Start the discord-rpc python script in the background
if ! ps -W | grep -q '[d]iscord_rpc.py'; then
    python "$ZSH_CUSTOM/plugins/discord-rpc/discord_rpc.py" &
fi

_update_discord_rpc_cwd() {
    echo "${PWD/#$HOME/~}" >| "$HOME/.discord-rpc-cwd"
}

add-zsh-hook precmd _update_discord_rpc_cwd

_cleanup_discord_rpc() {
    rm -f "$HOME/.discord-rpc-cwd"
}
add-zsh-hook zshexit _cleanup_discord_rpc