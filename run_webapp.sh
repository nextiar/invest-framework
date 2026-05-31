#!/bin/bash
# Start the invest-framework web portal
cd "$(dirname "$0")"
export PATH="$HOME/.local/bin:$PATH"
uv run streamlit run webapp/Home.py \
    --server.port 8501 \
    --server.headless true \
    --server.enableXsrfProtection false \
    --browser.gatherUsageStats false
