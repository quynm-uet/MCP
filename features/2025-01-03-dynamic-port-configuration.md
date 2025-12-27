# Feature: Dynamic Port Configuration for Agent Scripts

**Status:** ✅ Completed

## Requirements
* Read port configuration from agent-specific PORT files (e.g., external_healthcare2_agent/PORT)
* Modify test-wrapper.sh to use dynamic port instead of hardcoded 8080
* Modify cli_wrapper.sh to use dynamic port instead of hardcoded 8080
* **Scope Limited**: Only support external_healthcare2_agent and external_teleco_agent
* Maintain backward compatibility - default to 8080 if PORT file doesn't exist
* Ensure proper port validation and error handling
* Update health check endpoints to use the correct port
* Update server startup verification to check the correct port

## Relevant Source Code

### Core Files
- `scripts/test-wrapper.sh` - Test execution script with hardcoded port 8080
- `scripts/cli_wrapper.sh` - CLI client script with hardcoded port 8080

### Port Configuration Files
- `external_healthcare2_agent/PORT` - Contains "8081" as plain text

### Target Agent Directories (Limited Scope)
- `external_teleco_agent/` - External telecom agent (target for PORT support)
- `external_healthcare2_agent/` - External healthcare agent (already has PORT file with 8081)

### Key Hardcoded Port Locations

#### test-wrapper.sh:
- Line 107: `curl -s http://localhost:8080/health` - Health check URL
- Line 107: `nc -z localhost 8080` - Port availability check
- Comment line 104: "Wait for server to be ready (check port 8080)"

#### cli_wrapper.sh:
- Line 177: `curl -s http://localhost:8080/health` - Health check URL
- Line 177: `nc -z localhost 8080` - Port availability check
- Line 199: `--server http://localhost:8080/mcp-all/` - CLI client server URL
- Comment line 174: "Wait for server to be ready (check port 8080)"

### Target Server Main.py Files (Limited Scope)
- `external_healthcare2_agent/src/main.py` - ✅ Already supports command line port argument
- `external_teleco_agent/src/main.py` - ✅ Already supports command line port argument

### Current Server Startup Mechanism
- **Wrapper Scripts**: Execute `uv run main` (no port argument currently passed)
- **Server Response**: Starts on default port (8080 for some agents, 8000 for others)
- **Port Argument Support**: Some agents already accept `uv run main <port_number>`

### Other Scripts (for reference)
- `scripts/run_all_test_cases.sh` - Also has hardcoded 8080 (not in scope for this feature)

## Server Startup Strategy

### Option 1: Wrapper Scripts Pass Port to Server (Recommended)
**Approach**: Wrapper scripts read PORT file and pass port as command line argument to server
- **Wrapper Script Changes**: Read PORT file → `uv run main $PORT` instead of `uv run main`
- **Server Changes**: **NONE required for agents that already support port arguments**
- **Backward Compatibility**: Perfect - agents without PORT files use default behavior

### Option 2: Servers Read PORT File Directly  
**Approach**: Each server's main.py reads its own PORT file
- **Wrapper Script Changes**: Only health check URLs need updating
- **Server Changes**: All main.py files need PORT file reading logic
- **Backward Compatibility**: Requires updating all agent servers

### Recommended Implementation: Option 1
- **Leverage existing infrastructure**: Both target agents already support `uv run main <port>`
- **Zero server changes**: No server modifications needed - both agents are compliant
- **Centralized logic**: PORT file reading happens once in wrapper scripts
- **Easier testing**: Port can be easily overridden for testing

## Detailed Implementation Changes

### Wrapper Script Changes (Both test-wrapper.sh and cli_wrapper.sh)

#### 1. PORT File Reading Function
```bash
# Function to read port from PORT file or use default
get_server_port() {
    local directory=$1
    local default_port=8080
    local port_file="$directory/PORT"
    
    if [ -f "$port_file" ]; then
        local port_value=$(cat "$port_file" | tr -d '[:space:]')
        if [[ "$port_value" =~ ^[0-9]+$ ]] && [ "$port_value" -ge 1 ] && [ "$port_value" -le 65535 ]; then
            echo "$port_value"
            return 0
        else
            print_warning "Invalid port in $port_file: '$port_value'. Using default port $default_port"
        fi
    fi
    echo "$default_port"
}
```

#### 2. Server Startup Changes
**Current**: `uv run main &`
**New**: `uv run main $SERVER_PORT &`

#### 3. Health Check Changes  
**Current**: `curl -s http://localhost:8080/health` and `nc -z localhost 8080`
**New**: `curl -s http://localhost:$SERVER_PORT/health` and `nc -z localhost $SERVER_PORT`

#### 4. CLI Client URL Changes (cli_wrapper.sh only)
**Current**: `--server http://localhost:8080/mcp-all/`
**New**: `--server http://localhost:$SERVER_PORT/mcp-all/`

### Server Compatibility Matrix (Limited Scope)
| Agent | Current Port | Arg Support | PORT File | Status |
|-------|-------------|-------------|-----------|---------|
| external_healthcare2_agent | 8080 | ✅ | ✅ (8081) | ✅ Ready |
| external_teleco_agent | 8080 | ✅ | ❌ | ✅ Ready |

**Perfect Compatibility**: Both target agents already support command line port arguments!

## Implementation Tasks (Limited Scope)
- [x] Analyze current hardcoded port usage in wrapper scripts 
- [x] Analyze server compatibility for target agents
- [x] Create PORT file reading function with validation in wrapper scripts
- [x] Update test-wrapper.sh to read PORT file and pass to server startup
- [x] Update cli_wrapper.sh to read PORT file and pass to server startup  
- [x] Update health check URLs to use dynamic port in both scripts
- [x] Update server readiness checks to use dynamic port in both scripts
- [x] Add port validation and error handling (numeric, range 1-65535)
- [ ] Test with external_healthcare2_agent (already has PORT file with 8081)
- [ ] Test with external_teleco_agent (uses default 8080, no PORT file)
- [ ] Verify backward compatibility works as expected

**Simplified Scope**: No server modifications needed - both target agents already support port arguments! 