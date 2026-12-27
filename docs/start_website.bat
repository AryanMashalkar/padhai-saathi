@echo off
cd /d "%~dp0"
start "" http://localhost:8200
py -m http.server 8200 --bind 127.0.0.1
