#!/bin/bash

# Start Git Watchdog in background

# STANDARD PREAMBLE: BEGIN (do not edit)

set -euo pipefail

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" >/dev/null 2>&1 && pwd )"
source "${SCRIPT_DIR}/../common.sh"

# STANDARD PREAMBLE: END (do not edit)

# Configuration
WATCHDOG_SCRIPT="${SCRIPT_DIR}/git_watchdog.sh"
LOG_FILE="/tmp/git_watchdog.log"
PID_FILE="/tmp/git_watchdog.pid"

# Function to check if watchdog is already running
is_watchdog_running() {
    if [ -f "$PID_FILE" ]; then
        local pid=$(cat "$PID_FILE")
        if ps -p "$pid" > /dev/null 2>&1; then
            return 0
        else
            # Stale PID file, remove it
            rm -f "$PID_FILE"
        fi
    fi
    return 1
}

main() {
    local port="${1:-8080}"
    
    print_header "🐕 Starting Git Watchdog (Background)"
    print_separator
    
    # Check if already running (handles stale PID files automatically)
    if is_watchdog_running; then
        local pid=$(cat "$PID_FILE")
        print_success "✅ Watchdog is already running (PID: $pid)"
        print_info "To restart: $WATCHDOG_SCRIPT restart"
        print_separator
        return 0
    fi
    
    # Ensure watchdog script is executable
    chmod +x "$WATCHDOG_SCRIPT"
    
    # Start watchdog in background
    print_info "Starting watchdog process..."
    nohup bash "$WATCHDOG_SCRIPT" start "$port" > /dev/null 2>&1 &
    
    # Give it a moment to start
    sleep 2
    
    # Check if it started successfully
    if is_watchdog_running; then
        local pid=$(cat "$PID_FILE")
        print_success "✅ Watchdog started successfully!"
        print_info "📝 PID: $pid"
        print_info "📊 Logs: $LOG_FILE"
        print_info "🔍 To view logs: tail -f $LOG_FILE"
        print_info "🛑 To stop: kill $pid or run: $WATCHDOG_SCRIPT stop"
    else
        print_error "Failed to start watchdog"
        return 1
    fi
    
    print_separator
}

main "$@"

