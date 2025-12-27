# Scripts Directory

This directory contains utility scripts for the project.

## Key Scripts

### Git Watchdog

- `git_watchdog.sh` - Monitors git repository for changes and automatically restarts the server
- `start_watchdog_background.sh` - Starts the git watchdog in background mode

The watchdog automatically:
- Checks for remote changes every 10 seconds
- Pulls updates when detected
- Restarts the application automatically

See [../docs/git_watchdog.md](../docs/git_watchdog.md) for detailed documentation.

### Server Management

- `start_server_background.sh` - Starts the external_retail_server_v3 in background mode
- `run-server.sh` - Runs the external_retail_server_v3 with hot reload

### Container Setup

- `post_setup_container.sh` - Runs after devcontainer creation
- `post_attach_container.sh` - Runs when attaching to a devcontainer

## Common Functions

All bash scripts in this directory **MUST** use the standard preamble and functions from `common.sh`.

### Logging and Output Functions

**Always use these functions from `common.sh` for consistent output:**

```bash
print_info "Information message"      # Blue info message
print_success "Success message"       # Green success message
print_warning "Warning message"       # Yellow warning message
print_error "Error message"           # Red error message
print_tools "Tools message"           # Cyan tools message
print_debug "Debug message"           # Magenta debug message
print_header "Header text"            # White header text
print_separator                       # Prints a separator line
```

**❌ DO NOT create custom logging functions** (like `log_message`, `log_info`, etc.)  
**✅ USE the functions provided by `common.sh`**

### Utility Functions

```bash
check_command "git"                   # Check if command exists
check_file "path/to/file" "File"     # Check if file exists
check_directory "path/to/dir" "Dir"  # Check if directory exists
toml_get "file.toml" "key.path"      # Extract value from TOML
eval_env ".env"                       # Load environment variables
```

### Recommended template for bash scripts:

```bash
#!/bin/bash

# STANDARD PREAMBLE: BEGIN (do not edit)

set -euo pipefail

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" >/dev/null 2>&1 && pwd )"
source "${SCRIPT_DIR}/common.sh"

# STANDARD PREAMBLE: END (do not edit)

usage () {
    echo 'Usage: $0 -a|--arg1 <ARGUMENT1> <POSITIONAL_ARG1>'
}

POSITIONAL_ARGS=()

while [[ $# -gt 0 ]]; do
  case $1 in
    -a|--arg1)
      ARGUMENT1="$2"
      shift
      ;;
    -*|--*)
      echo "Unknown option $1"
      usage
      exit 1
      ;;
    *)
      POSITIONAL_ARGS+=("$1") # save positional arg
      ;;
  esac
  shift
done

ARGS_COUNT="${#POSITIONAL_ARGS[@]}"
check_variable "ARGUMENT1" "-a is required. Usage: $(usage)"

if [[ "$ARGS_COUNT" -ne 1 ]]; then
    echo "Invalid number of arguments: $ARGS_COUNT"
    usage
    exit 1
fi

set -- "${POSITIONAL_ARGS[@]}"

POSITIONAL_ARG1="$1"
```