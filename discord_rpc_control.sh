#!/bin/bash

# Discord RPC Control Script
# Usage: discord_rpc_control.sh {start|stop|status|restart|logs}

SCRIPT_DIR="$(dirname "$(realpath "$0")")"
# Convert backslashes to forward slashes for compatibility
SCRIPT_DIR="${SCRIPT_DIR//\\/\//}"
MONITOR_SCRIPT="$SCRIPT_DIR/discord_rpc_monitor.sh"
LOCK_FILE="$HOME/.discord-rpc-monitor.lock"
PID_FILE="$HOME/.discord-rpc.pid"
LOG_FILE="$HOME/.discord-rpc-monitor.log"

show_usage() {
    echo "Usage: $0 {start|stop|status|restart|logs|tail}"
    echo ""
    echo "Commands:"
    echo "  start    - Start the Discord RPC monitor"
    echo "  stop     - Stop the Discord RPC monitor and process"
    echo "  status   - Show current status"
    echo "  restart  - Restart the Discord RPC monitor"
    echo "  logs     - Show monitor logs"
    echo "  tail     - Follow monitor logs in real-time"
}

is_monitor_running() {
    if [[ -f "$LOCK_FILE" ]]; then
        local pid=$(cat "$LOCK_FILE")
        if ps -W | grep -q "^[[:space:]]*$pid"; then
            return 0
        fi
    fi
    return 1
}

is_discord_rpc_running() {
    if [[ -f "$PID_FILE" ]]; then
        local pid=$(cat "$PID_FILE")
        if ps -W | grep -q "^[[:space:]]*$pid"; then
            return 0
        fi
    fi
    return 1
}

start_monitor() {
    if is_monitor_running; then
        echo "Discord RPC monitor is already running"
        return 1
    fi
    
    echo "Starting Discord RPC monitor..."
    bash "$MONITOR_SCRIPT" > /dev/null 2>&1 &
    disown
    
    sleep 2
    if is_monitor_running; then
        echo "Discord RPC monitor started successfully"
        return 0
    else
        echo "Failed to start Discord RPC monitor"
        return 1
    fi
}

stop_monitor() {
    if [[ -f "$LOCK_FILE" ]]; then
        local monitor_pid=$(cat "$LOCK_FILE")
        if ps -W | grep -q "^[[:space:]]*$monitor_pid"; then
            echo "Stopping Discord RPC monitor..."
            kill "$monitor_pid" 2>/dev/null
            sleep 2
            if ps -W | grep -q "^[[:space:]]*$monitor_pid"; then
                kill -9 "$monitor_pid" 2>/dev/null
            fi
        fi
    fi
    
    # Clean up any remaining processes
    pkill -f "discord_rpc_monitor.sh" 2>/dev/null || true
    pkill -f "discord_rpc.py" 2>/dev/null || true
    
    # Clean up files
    rm -f "$LOCK_FILE" "$PID_FILE" "$HOME/.discord-rpc-cwd"
    
    echo "Discord RPC monitor stopped"
}

show_status() {
    echo "Discord RPC Status:"
    echo "==================="
    
    if is_monitor_running; then
        local monitor_pid=$(cat "$LOCK_FILE")
        echo "Monitor: RUNNING (PID: $monitor_pid)"
    else
        echo "Monitor: STOPPED"
    fi
    
    if is_discord_rpc_running; then
        local rpc_pid=$(cat "$PID_FILE")
        echo "Discord RPC: RUNNING (PID: $rpc_pid)"
    else
        echo "Discord RPC: STOPPED"
    fi
    
    echo ""
    echo "Environment:"
    if [[ -n "$DISCORD_CLIENT_ID" ]]; then
        echo "DISCORD_CLIENT_ID: SET (${DISCORD_CLIENT_ID:0:8}...)"
    else
        echo "DISCORD_CLIENT_ID: NOT SET"
    fi
    
    echo ""
    echo "Files:"
    echo "Lock file: $([[ -f "$LOCK_FILE" ]] && echo "EXISTS" || echo "MISSING")"
    echo "PID file: $([[ -f "$PID_FILE" ]] && echo "EXISTS" || echo "MISSING")"
    echo "Log file: $([[ -f "$LOG_FILE" ]] && echo "EXISTS ($(wc -l < "$LOG_FILE" 2>/dev/null || echo 0) lines)" || echo "MISSING")"
}

show_logs() {
    if [[ -f "$LOG_FILE" ]]; then
        cat "$LOG_FILE"
    else
        echo "No log file found at $LOG_FILE"
    fi
}

tail_logs() {
    if [[ -f "$LOG_FILE" ]]; then
        tail -f "$LOG_FILE"
    else
        echo "No log file found at $LOG_FILE"
        echo "Starting tail anyway, waiting for log file to be created..."
        tail -f "$LOG_FILE" 2>/dev/null || true
    fi
}

case "${1:-}" in
    start)
        start_monitor
        ;;
    stop)
        stop_monitor
        ;;
    status)
        show_status
        ;;
    restart)
        stop_monitor
        sleep 1
        start_monitor
        ;;
    logs)
        show_logs
        ;;
    tail)
        tail_logs
        ;;
    *)
        show_usage
        exit 1
        ;;
esac