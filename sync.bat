@echo off
echo Starting Amazon Sync...

:: 1. Move to the directory
cd /d "C:\Users\joann\Desktop\Amazon(UNIQ)\Amazon Sync(NO AI)"

:: 2. Run Python (Unbuffered) and Split Output to Screen + File
:: "python -u" forces text to appear immediately instead of waiting
python -u sync.py 2>&1 | powershell -Command "$input | Tee-Object -FilePath 'daily_log.txt' -Append"

:: 3. Shutdown Sequence
echo.
echo ----------------------------------------------------
echo Sync Finished.
echo Computer will SHUT DOWN in 60 seconds.
echo To CANCEL shutdown: Close this window or type 'shutdown /a' in a new terminal.
echo ----------------------------------------------------
timeout /t 60

shutdown /s /f /t 0