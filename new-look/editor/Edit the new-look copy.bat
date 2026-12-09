@echo off
title New-look course editor
cd /d "%~dp0"
python3.13 edit_copy.py
if errorlevel 1 pause
