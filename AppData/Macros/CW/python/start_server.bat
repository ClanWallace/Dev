@echo off
REM -----------------------------
REM Start CW Python Server via GSAK Settings
REM -----------------------------

REM Check if already running
tasklist | findstr /i "pythonw.exe" | findstr /i "app.py" >nul
if %errorlevel%==0 exit

REM Environment Setup
SET BASE=%~dp0
CD /D "%BASE%app\server"

SET PYTHON=..\..\runtime\pythonw.exe
SET APP=app.py
SET HELP_URL=https://docs.google.com/document/d/1yNXq5eCoFG_0XE_EHvkgcLDc9ZWpokPLaguzHJGCS5M/edit?tab=t.0#heading=h.5znbpn8xn17n

REM --- SYSTEM SETTINGS LAYER ---
REM Default fallback
SET PORT=34975

REM If the user changes the server Port number, it will be found in this file
IF EXIST "%BASE%..\..\CWuser\current_port.txt" (
    set /p PORT=<"%BASE%..\..\CWuser\current_port.txt"
)
REM -----------------------------

REM TEST LAUNCH: Uncomment next line to Force port 9999 to simulate a conflict with %PORT% (Reset after testing)
REM start "" "%PYTHON%" "%APP%" 9999

REM Comment next line if 'TEST LAUNCH' uncommented  (Reset after testing)
start "" "%PYTHON%" "%APP%" %PORT%

REM Give Python time to spin up
timeout /t 2 /nobreak >nul

REM --- STRICT LITERAL PING TEST ---
netstat -ano | findstr /i /c:":%PORT% " >nul
SET TEST_RESULT=%errorlevel%

REM If netstat returned 0, something is listening. Exit cleanly!
if %TEST_RESULT%==0 exit

REM --- SAFEST WINDOWS NATIVE DIALOG HACK ---
REM This creates a temporary 1-line script to show a safe dialog box
(
echo msgbox "Error: The CW Adventure Python Server failed to start." ^& vbCrLf ^& vbCrLf ^& "Windows is blocking Port %PORT%." ^& vbCrLf ^& vbCrLf ^& "Click OK to open the settings guide.", 16, "CW Workflow Error"
) > "%TEMP%\cw_alert.vbs"
cscript //nologo "%TEMP%\cw_alert.vbs"
del "%TEMP%\cw_alert.vbs"

REM --- FORCED BROWSER ROUTING ---
REM Explicitly calling explorer.exe ensures Windows routes the URL safely to their default browser
explorer "%HELP_URL%"
exit
