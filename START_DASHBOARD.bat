@echo off
title Operation Night Shift dashboard
cd /d "%~dp0"
where py >nul 2>nul && goto use_py
where python >nul 2>nul && goto use_python
echo.
echo   Python is not installed yet. Please do Step 1 of the guide first.
echo.
pause
exit /b
:use_py
py launcher.py
if errorlevel 1 pause
exit /b
:use_python
python launcher.py
if errorlevel 1 pause
exit /b
