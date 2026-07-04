@echo off
REM -----------------------------
REM Stop CW Adventure Python Server
REM -----------------------------
REM Location: python\stop_server.bat ✅
REM -----------------------------

powershell -Command "Get-CimInstance Win32_Process -Filter \"Name LIKE 'python%%'\" | Where-Object { $_.CommandLine -like '*app.py*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }"
exit

