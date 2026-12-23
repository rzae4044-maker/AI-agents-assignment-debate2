@echo off
cd /d "%~dp0"
uv run tools\export_prompts.py || exit /b 1
git add PROMPTS.md
git commit -m "Update prompt log" -- PROMPTS.md
git pull --no-rebase --no-edit
git push
