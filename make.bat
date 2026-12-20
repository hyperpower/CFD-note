@echo off
if /i "%1"=="html" (
    python "%~dp0make.py" web
) else (
    python "%~dp0make.py" %*
)
exit /b %errorlevel%
