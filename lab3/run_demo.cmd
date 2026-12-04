@echo off
chcp 65001 >nul
title Campus Trade - Live Demo
cd /d "%~dp0code"

echo ================================================================
echo   Campus Second-hand Trading System   (C++17 / MSVC)
echo ================================================================
echo.
echo [Step 1] Full scenario: registration - publish - audit - reserve - deal
echo.
build\Release\trade_cli.exe --demo

echo.
echo ================================================================
echo   [Step 2] Scripted session: each command echoed, then executed
echo ================================================================
echo.
build\Release\trade_cli.exe --script "%~dp0demo_commands.txt"

echo.
echo ================================================================
echo   [Step 3] Interactive mode. Type: list / stats / state / quit
echo ================================================================
echo.
build\Release\trade_cli.exe

echo.
pause