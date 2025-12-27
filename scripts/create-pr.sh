#!/bin/bash
# Script to create a GitHub Pull Request
# Usage: ./scripts/create-pr.sh [base_branch] [title] [body]
#
# Prerequisites:
#   - GitHub CLI (gh) installed: brew install gh
#   - Authenticated with GitHub: gh auth login
#   - Current branch has changes committed and pushed

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Check if gh CLI is installed
if ! command -v gh &> /dev/null; then
    echo -e "${RED}Error: GitHub CLI (gh) is not installed.${NC}"
    echo "Install it with: brew install gh"
    echo "Then authenticate: gh auth login"
    exit 1
fi

# Check if authenticated
if ! gh auth status &> /dev/null; then
    echo -e "${RED}Error: Not authenticated with GitHub.${NC}"
    echo "Run: gh auth login"
    exit 1
fi

# Get current branch
CURRENT_BRANCH=$(git branch --show-current)

if [ -z "$CURRENT_BRANCH" ]; then
    echo -e "${RED}Error: Not in a git repository or no branch checked out.${NC}"
    exit 1
fi

# Default base branch (usually main or master)
BASE_BRANCH="${1:-main}"

# Check if current branch is the same as base
if [ "$CURRENT_BRANCH" == "$BASE_BRANCH" ]; then
    echo -e "${RED}Error: You're on the base branch ($BASE_BRANCH).${NC}"
    echo "Create a feature branch first: git checkout -b feature/your-feature"
    exit 1
fi

# Check for unpushed commits
UNPUSHED=$(git log origin/$CURRENT_BRANCH..$CURRENT_BRANCH 2>/dev/null | wc -l)
if [ "$UNPUSHED" -gt 0 ]; then
    echo -e "${YELLOW}Pushing commits to origin/$CURRENT_BRANCH...${NC}"
    git push -u origin "$CURRENT_BRANCH"
fi

# Check if branch exists on remote
if ! git ls-remote --exit-code --heads origin "$CURRENT_BRANCH" &> /dev/null; then
    echo -e "${YELLOW}Branch doesn't exist on remote. Pushing...${NC}"
    git push -u origin "$CURRENT_BRANCH"
fi

# Get title and body
if [ -n "$2" ]; then
    PR_TITLE="$2"
else
    # Use last commit message as default title
    PR_TITLE=$(git log -1 --pretty=%s)
    echo -e "${BLUE}Using last commit message as PR title: ${NC}$PR_TITLE"
    read -p "Enter PR title (or press Enter to use above): " CUSTOM_TITLE
    if [ -n "$CUSTOM_TITLE" ]; then
        PR_TITLE="$CUSTOM_TITLE"
    fi
fi

if [ -n "$3" ]; then
    PR_BODY="$3"
else
    echo -e "${BLUE}Enter PR description (press Ctrl+D when done, or Enter to skip):${NC}"
    PR_BODY=$(cat 2>/dev/null || echo "")
fi

echo ""
echo -e "${GREEN}Creating Pull Request:${NC}"
echo -e "  From: ${YELLOW}$CURRENT_BRANCH${NC}"
echo -e "  To:   ${YELLOW}$BASE_BRANCH${NC}"
echo -e "  Title: $PR_TITLE"
echo ""

# Create the PR
if [ -n "$PR_BODY" ]; then
    gh pr create --base "$BASE_BRANCH" --head "$CURRENT_BRANCH" --title "$PR_TITLE" --body "$PR_BODY"
else
    gh pr create --base "$BASE_BRANCH" --head "$CURRENT_BRANCH" --title "$PR_TITLE" --body ""
fi

echo ""
echo -e "${GREEN}✓ Pull Request created successfully!${NC}"
echo ""
echo -e "View your PR: ${BLUE}$(gh pr view --web 2>/dev/null || echo "Run 'gh pr view --web' to open in browser")${NC}"

