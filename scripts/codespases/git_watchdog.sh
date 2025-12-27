#!/bin/bash

# Git Watchdog - monitors repository for changes and restarts server automatically

# STANDARD PREAMBLE: BEGIN (do not edit)

set -euo pipefail

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" >/dev/null 2>&1 && pwd )"
source "${SCRIPT_DIR}/../common.sh"

# STANDARD PREAMBLE: END (do not edit)

# Configuration
CHECK_INTERVAL=10  # seconds between checks
LOG_FILE="/tmp/git_watchdog.log"
PID_FILE="/tmp/git_watchdog.pid"
RESTART_SCRIPT="${SCRIPT_DIR}/../start_server_background.sh"
DEFAULT_PORT=8080

# Function to log with timestamp (wraps common.sh functions)
log_to_file() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $*" >> "$LOG_FILE"
}

# Function to check if watchdog is already running
is_watchdog_running() {
    if [ -f "$PID_FILE" ]; then
        local pid=$(cat "$PID_FILE")
        if ps -p "$pid" > /dev/null 2>&1; then
            return 0
        else
            # Stale PID file, remove it
            print_warning "Found stale PID file, cleaning up..."
            rm -f "$PID_FILE"
        fi
    fi
    return 1
}

# Function to stop watchdog
stop_watchdog() {
    if [ -f "$PID_FILE" ]; then
        local pid=$(cat "$PID_FILE")
        if ps -p "$pid" > /dev/null 2>&1; then
            print_info "Stopping watchdog (PID: $pid)..."
            log_to_file "INFO: Stopping watchdog (PID: $pid)"
            kill "$pid" 2>/dev/null || true
            sleep 1
        fi
        rm -f "$PID_FILE"
    fi
}

# Function to get current git commit hash
get_current_commit() {
    git rev-parse HEAD 2>/dev/null || echo "unknown"
}

# Function to get remote commit hash
get_remote_commit() {
    local branch="${1:-main}"
    git rev-parse "origin/$branch" 2>/dev/null || echo "unknown"
}

# Function to get current branch name
get_current_branch() {
    git branch --show-current 2>/dev/null || echo "main"
}

# Function to check for changes and update
check_and_update() {
    local branch=$(get_current_branch)
    local local_commit=$(get_current_commit)
    
    log_to_file "INFO: Checking for changes in origin/$branch (local: ${local_commit:0:7})"
    
    # Fetch remote changes quietly
    if ! git fetch origin "$branch" --quiet 2>/dev/null; then
        log_to_file "WARN: Failed to fetch from origin/$branch"
        return 1
    fi
    
    local remote_commit=$(get_remote_commit "$branch")
    
    # Check if there are changes
    if [ "$local_commit" != "$remote_commit" ] && [ "$remote_commit" != "unknown" ]; then
        print_info "Changes detected in origin/$branch"
        log_to_file "INFO: Changes detected in origin/$branch"
        log_to_file "INFO: Local:  $local_commit"
        log_to_file "INFO: Remote: $remote_commit"
        
        # Pull changes
        print_info "Pulling changes..."
        log_to_file "INFO: Pulling changes..."
        if git pull origin "$branch" --quiet 2>&1 | tee -a "$LOG_FILE"; then
            print_success "Successfully pulled changes"
            log_to_file "SUCCESS: Successfully pulled changes"
            
            # Restart server
            print_info "Restarting server..."
            log_to_file "INFO: Restarting server..."
            local port="${PORT:-$DEFAULT_PORT}"
            
            if bash "$RESTART_SCRIPT" "$port" >> "$LOG_FILE" 2>&1; then
                print_success "Server restarted successfully"
                log_to_file "SUCCESS: Server restarted successfully"
            else
                print_error "Failed to restart server"
                log_to_file "ERROR: Failed to restart server"
            fi
        else
            print_error "Failed to pull changes"
            log_to_file "ERROR: Failed to pull changes"
        fi
    else
        log_to_file "INFO: No changes detected (remote: ${remote_commit:0:7})"
    fi
}

# Function to start watchdog monitoring
start_watchdog() {
    local port="${1:-$DEFAULT_PORT}"
    
    print_header "🐕 Starting Git Watchdog"
    print_separator
    
    # Check if already running
    if is_watchdog_running; then
        print_warning "Watchdog is already running (PID: $(cat $PID_FILE))"
        return 0
    fi
    
    # Save PID immediately to prevent race conditions
    echo $$ > "$PID_FILE"
    
    # Ensure we're in the repo directory
    cd "$REPO_DIR" || {
        print_error "Failed to change to repository directory: $REPO_DIR"
        rm -f "$PID_FILE"
        exit 1
    }
    
    local branch=$(get_current_branch)
    local initial_commit=$(get_current_commit)
    
    print_info "Repository: $REPO_DIR"
    print_info "Branch: $branch"
    print_info "Current commit: $initial_commit"
    print_info "Check interval: ${CHECK_INTERVAL}s"
    print_info "Log file: $LOG_FILE"
    print_separator
    
    # Initialize log file
    > "$LOG_FILE"
    log_to_file "INFO: Git Watchdog started"
    log_to_file "INFO: Repository: $REPO_DIR"
    log_to_file "INFO: Branch: $branch"
    log_to_file "INFO: Initial commit: $initial_commit"
    log_to_file "INFO: Check interval: ${CHECK_INTERVAL}s"
    
    print_success "Watchdog started successfully!"
    print_info "To view logs: tail -f $LOG_FILE"
    print_info "To stop: kill \$(cat $PID_FILE) or run: $0 stop"
    print_separator
    
    # Main monitoring loop
    while true; do
        check_and_update || true
        sleep "$CHECK_INTERVAL"
    done
}

# Function to show watchdog status
show_status() {
    print_header "🐕 Git Watchdog Status"
    print_separator
    
    if is_watchdog_running; then
        local pid=$(cat "$PID_FILE")
        print_success "Watchdog is running (PID: $pid)"
        
        if [ -f "$LOG_FILE" ]; then
            print_info ""
            print_info "Last 10 log entries:"
            tail -n 10 "$LOG_FILE" | while IFS= read -r line; do
                echo "  $line"
            done
        fi
    else
        print_error "Watchdog is not running"
    fi
    
    print_separator
}

# Main script logic
main() {
    local command="${1:-start}"
    local port="${2:-$DEFAULT_PORT}"
    
    case "$command" in
        start)
            start_watchdog "$port"
            ;;
        stop)
            stop_watchdog
            ;;
        restart)
            stop_watchdog
            sleep 1
            start_watchdog "$port"
            ;;
        status)
            show_status
            ;;
        *)
            print_error "Unknown command: $command"
            echo "Usage: $0 {start|stop|restart|status} [port]"
            exit 1
            ;;
    esac
}

# Handle script interruption
cleanup() {
    print_info "Watchdog shutting down..."
    log_to_file "INFO: Watchdog shutting down..."
    rm -f "$PID_FILE"
    exit 0
}

trap cleanup SIGINT SIGTERM

# Run main function
main "$@"

