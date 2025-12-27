#!/bin/bash

echo "=== Demonstration of Agent Test Scripts Logging Feature ==="
echo ""

echo "1. Running script WITHOUT --log flag (no log file created):"
echo "   Command: ./scripts/agents/prod/consulting_prod.sh"
echo "   Result: Output only to terminal, no log file"
echo ""

echo "2. Running script WITH --log flag (creates timestamped log file):"
echo "   Command: ./scripts/agents/prod/consulting_prod.sh --log"
echo "   Result: Output to both terminal AND log file"
echo "   Log file name example: consulting_prod_2025-12-22_14-30-45.log"
echo ""

