#!/bin/bash

# Discord RPC Monitor Script
# This script runs as a background process and ensures discord_rpc.py is running
# It checks every 30 seconds and restarts the process if it's not running

SCRIPT_DIR="$(dirname "$(realpath "$0")")"
# Convert backslashes to forward slashes for compatibility
SCRIPT_DIR="${SCRIPT_DIR//\\/\//}"
DISCORD_RPC_SCRIPT="$SCRIPT_DIR/discord_rpc.py"
LOCK_FILE="$HOME/.discord-rpc-monitor.lock"
PID_FILE="$HOME/.discord-rpc.pid"
LOG_FILE="$HOME/.discord-rpc-monitor.log"

# Function to log messages with timestamp
log_message() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" >> "$LOG_FILE"
}

# Function to check if Discord RPC is running
is_discord_rpc_running() {
    if [[ -f "$PID_FILE" ]]; then
        local pid=$(cat "$PID_FILE")
        if ps -W | grep -q "^[[:space:]]*$pid"; then
            # Check if it's actually our discord_rpc.py process
            if ps -W | grep "^[[:space:]]*$pid" | grep -q python && ps -W | grep "^[[:space:]]*$pid" | grep -q discord_rpc.py; then
                return 0  # Process is running
            fi
        fi
        # PID file exists but process is not running, clean it up
        rm -f "$PID_FILE"
    fi
    return 1  # Process is not running
}

# Function to start Discord RPC
start_discord_rpc() {
    if [[ ! -f "$DISCORD_RPC_SCRIPT" ]]; then
        log_message "ERROR: Discord RPC script not found at $DISCORD_RPC_SCRIPT"
        return 1
    fi

    # Check if environment variable is set
    if [[ -z "$DISCORD_CLIENT_ID" ]]; then
        log_message "ERROR: DISCORD_CLIENT_ID environment variable not set"
        return 1
    fi

    log_message "Starting Discord RPC process..."
    
    # Start the process in background and capture PID
    python "$DISCORD_RPC_SCRIPT" > /dev/null 2>&1 &
    local pid=$!
    
    # Save PID to file
    echo "$pid" > "$PID_FILE"
    
    # Wait a moment and check if process started successfully
    sleep 2
    if ps -W | grep -q "^[[:space:]]*$pid"; then
        log_message "Discord RPC started successfully with PID: $pid"
        return 0
    else
        log_message "ERROR: Failed to start Discord RPC process"
        rm -f "$PID_FILE"
        return 1
    fi
}

# Function to stop Discord RPC
stop_discord_rpc() {
    if [[ -f "$PID_FILE" ]]; then
        local pid=$(cat "$PID_FILE")
        if ps -W | grep -q "^[[:space:]]*$pid"; then
            log_message "Stopping Discord RPC process (PID: $pid)..."
            kill "$pid" 2>/dev/null
            sleep 2
            # Force kill if still running
            if ps -W | grep -q "^[[:space:]]*$pid"; then
                kill -9 "$pid" 2>/dev/null
            fi
        fi
        rm -f "$PID_FILE"
    fi
    
    # Clean up any remaining discord_rpc.py processes
    pkill -f "discord_rpc.py" 2>/dev/null || true
    rm -f "$HOME/.discord-rpc-cwd"
}

# Function to handle script termination
cleanup() {
    log_message "Monitor script shutting down..."
    stop_discord_rpc
    rm -f "$LOCK_FILE"
    exit 0
}

# Set up signal handlers
trap cleanup SIGTERM SIGINT EXIT

# Check if another instance is already running
if [[ -f "$LOCK_FILE" ]]; then
    existing_pid=$(cat "$LOCK_FILE")
    if ps -W | grep -q "^[[:space:]]*$existing_pid"; then
        echo "Discord RPC monitor is already running (PID: $existing_pid)"
        exit 1
    else
        # Stale lock file, remove it
        rm -f "$LOCK_FILE"
    fi
fi

# Create lock file with our PID
echo $$ > "$LOCK_FILE"

# Initialize log
log_message "Discord RPC Monitor started (PID: $$)"

# Main monitoring loop
while true; do
    if ! is_discord_rpc_running; then
        log_message "Discord RPC is not running, attempting to start..."
        if start_discord_rpc; then
            log_message "Discord RPC restart successful"
        else
            log_message "Failed to restart Discord RPC, will retry in 30 seconds"
        fi
    fi
    
    # Wait 30 seconds before next check
    sleep 30
done