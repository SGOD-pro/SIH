#!/usr/bin/env bash
# ==============================================================================
# start_dev.sh — Amulya Platform Unified Development Server Runner
# Starts both FastAPI Backend (port 8000) and Vite Frontend (port 5173)
# Streams logs in real time with distinct colored prefixes.
# ==============================================================================

set -eo pipefail

# ANSI Colors
CLR_RESET="\033[0m"
CLR_BOLD="\033[1m"
CLR_BACKEND="\033[1;36m"   # Bold Cyan
CLR_FRONTEND="\033[1;32m"  # Bold Green
CLR_SYSTEM="\033[1;33m"    # Bold Yellow
CLR_ERROR="\033[1;31m"     # Bold Red
CLR_DIM="\033[2m"

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="${PROJECT_ROOT}/backend"
FRONTEND_DIR="${PROJECT_ROOT}/frontend"

echo -e "${CLR_SYSTEM}================================================================${CLR_RESET}"
echo -e "${CLR_BOLD}  🌾 Amulya (Farm Market Intelligence Platform) — Dev Runner${CLR_RESET}"
echo -e "${CLR_SYSTEM}================================================================${CLR_RESET}"

# Cleanup handler for graceful shutdown on Ctrl+C / kill
cleanup() {
    echo -e "\n${CLR_SYSTEM}[SYSTEM] Shutting down Amulya servers...${CLR_RESET}"
    if [ -n "${BACKEND_PID:-}" ] && kill -0 "${BACKEND_PID}" 2>/dev/null; then
        echo -e "${CLR_DIM}[SYSTEM] Stopping Backend (PID: ${BACKEND_PID})...${CLR_RESET}"
        kill "${BACKEND_PID}" 2>/dev/null || true
    fi
    if [ -n "${FRONTEND_PID:-}" ] && kill -0 "${FRONTEND_PID}" 2>/dev/null; then
        echo -e "${CLR_DIM}[SYSTEM] Stopping Frontend (PID: ${FRONTEND_PID})...${CLR_RESET}"
        kill "${FRONTEND_PID}" 2>/dev/null || true
    fi
    # Release any lingering processes on our ports
    fuser -k 8000/tcp 2>/dev/null || true
    fuser -k 5173/tcp 2>/dev/null || true
    echo -e "${CLR_SYSTEM}[SYSTEM] All servers stopped cleanly. Goodbye!${CLR_RESET}"
    exit 0
}

trap cleanup SIGINT SIGTERM EXIT

# Kill any existing processes bound to 8000 or 5173
echo -e "${CLR_DIM}[SYSTEM] Checking port availability (8000, 5173)...${CLR_RESET}"
fuser -k 8000/tcp 2>/dev/null || true
fuser -k 5173/tcp 2>/dev/null || true

# 1. Start Backend (FastAPI + Uvicorn)
echo -e "${CLR_BACKEND}[BACKEND] Starting FastAPI on http://localhost:8000 ...${CLR_RESET}"
(
    cd "${BACKEND_DIR}"
    uv run uvicorn app.main:app --port 8000 --host 0.0.0.0 --reload 2>&1 | while IFS= read -r line; do
        echo -e "${CLR_BACKEND}[BACKEND]${CLR_RESET} ${line}"
    done
) &
BACKEND_PID=$!

# Brief pause to let backend initialize
sleep 1

# 2. Start Frontend (Vite + React)
echo -e "${CLR_FRONTEND}[FRONTEND] Starting Vite on http://localhost:5173 ...${CLR_RESET}"
(
    cd "${FRONTEND_DIR}"
    npx vite --port 5173 --host 0.0.0.0 2>&1 | while IFS= read -r line; do
        echo -e "${CLR_FRONTEND}[FRONTEND]${CLR_RESET} ${line}"
    done
) &
FRONTEND_PID=$!

echo -e "${CLR_SYSTEM}[SYSTEM] Both servers are running!${CLR_RESET}"
echo -e "${CLR_BOLD}  • Web App:     ${CLR_FRONTEND}http://localhost:5173${CLR_RESET}"
echo -e "${CLR_BOLD}  • API Docs:    ${CLR_BACKEND}http://localhost:8000/docs${CLR_RESET}"
echo -e "${CLR_BOLD}  • Health:      ${CLR_BACKEND}http://localhost:8000/api/v1/health${CLR_RESET}"
echo -e "${CLR_DIM}Press [Ctrl+C] anytime to stop all servers.${CLR_RESET}\n"

# Wait for both processes
wait "${BACKEND_PID}" "${FRONTEND_PID}"
