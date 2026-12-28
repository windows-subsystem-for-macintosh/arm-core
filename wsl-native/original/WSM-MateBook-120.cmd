@echo off
setlocal
pushd "%~dp0" || exit /b 1
echo WSM MateBook - 120 Hz guest target / local D3D12 receiver
echo Run Open-MateBook.cmd from the G10 package on the MateBook. Ctrl+C here stops the guest.
wsl.exe -d Ubuntu-24.04 -- python3 -B gpu-ops/g9/native_start.py --hz 120 %*
set "rc=%errorlevel%"
popd
exit /b %rc%
