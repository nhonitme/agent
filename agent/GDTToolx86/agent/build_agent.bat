@echo off
:: This workspace targets Windows 7 SP1 x86. Always use the pinned 32-bit build.
call "%~dp0build_agent_win7_11_x86.bat"
exit /b %errorlevel%
