@echo off
cd /d "%~dp0"
python -m pipeline.run
start "" "site\index.html"
