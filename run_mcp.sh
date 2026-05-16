#!/bin/bash
cd /root/claude_project/todo-app
source venv/bin/activate
exec python -u mcp_server.py
