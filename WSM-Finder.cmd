@echo off
setlocal
pushd "%~dp0" || exit /b 1
echo WSM - Finder    Local viewer: http://127.0.0.1:18081/
echo Keep this window open. The isolated session ends in 30 minutes.
wsl.exe -d Ubuntu-24.04 -- python3 -B gpu-ops/g3/v26/start_desktop.py --scanout legacy %*
set "rc=%errorlevel%"
popd
exit /b %rc%
