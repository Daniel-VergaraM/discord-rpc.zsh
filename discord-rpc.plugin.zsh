# Start the discord-rpc monitor script if not already running
DISCORD_RPC_DIR="$ZSH_CUSTOM/plugins/discord-rpc"
MONITOR_LOCK="$HOME/.discord-rpc-monitor.lock"

# Check if monitor is already running
if [[ ! -f "$MONITOR_LOCK" ]] || ! ps -W | grep -q "$(cat "$MONITOR_LOCK" 2>/dev/null)"; then
    # Start the monitor script in the background
    "$DISCORD_RPC_DIR/discord_rpc_monitor.sh" >/dev/null 2>&1 &
    disown  # Detach from shell job control
fi

_update_discord_rpc_cwd() {
    echo "${PWD/#$HOME/~}" >| "$HOME/.discord-rpc-cwd"
}

add-zsh-hook precmd _update_discord_rpc_cwd

# Convenience function to control Discord RPC
discord_rpc() {
    "$DISCORD_RPC_DIR/discord_rpc_control.sh" "$@"
}

_cleanup_discord_rpc() {
    # Stop the monitor and discord_rpc.py processes
    if [[ -f "$MONITOR_LOCK" ]]; then
        local monitor_pid="$(cat "$MONITOR_LOCK" 2>/dev/null)"
        if [[ -n "$monitor_pid" ]] && ps -W | grep -q "^[[:space:]]*$monitor_pid"; then
            kill "$monitor_pid" 2>/dev/null || true
        fi
    fi
    
    # Kill any remaining discord_rpc.py processes
    pkill -f "discord_rpc.py" 2>/dev/null || true
    
    # Clean up files
    rm -f "$HOME/.discord-rpc-cwd"
    rm -f "$MONITOR_LOCK"
    rm -f "$HOME/.discord-rpc.pid"
}
add-zsh-hook zshexit _cleanup_discord_rpc