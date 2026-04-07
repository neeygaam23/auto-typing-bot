@echo off
setlocal

cd /d "%~dp0"

if not exist ".venv\Scripts\activate.bat" (
  echo [ERROR] Virtual environment not found at .venv\Scripts\activate.bat
  pause
  exit /b 1
)

call ".venv\Scripts\activate.bat"

if not defined CHROME_DEBUG_PORT set "CHROME_DEBUG_PORT=9222"
if not defined CHROME_SOURCE_USER_DATA set "CHROME_SOURCE_USER_DATA=%LOCALAPPDATA%\Google\Chrome\User Data"
if not defined CHROME_USER_DATA set "CHROME_USER_DATA=%TEMP%\chrome-bot-user-data"
if not defined CHROME_PROFILE_DIR set "CHROME_PROFILE_DIR=Profile 1"
if not defined CHROME_KILL_EXISTING set "CHROME_KILL_EXISTING=1"

if /I "%CHROME_KILL_EXISTING%"=="1" (
  echo Closing running Chrome instances so profile arguments are applied...
  taskkill /F /IM chrome.exe >nul 2>&1
)

if not exist "%CHROME_SOURCE_USER_DATA%\%CHROME_PROFILE_DIR%" (
  echo [WARNING] Profile folder "%CHROME_PROFILE_DIR%" was not found in:
  echo           %CHROME_SOURCE_USER_DATA%
  echo Available profile folders:
  if exist "%CHROME_SOURCE_USER_DATA%\Default" echo   Default
  for /d %%D in ("%CHROME_SOURCE_USER_DATA%\Profile *") do echo   %%~nxD
  echo.
  echo Falling back to "Default".
  set "CHROME_PROFILE_DIR=Default"
)

if not exist "%CHROME_USER_DATA%" mkdir "%CHROME_USER_DATA%"

if exist "%CHROME_SOURCE_USER_DATA%\Local State" (
  copy /Y "%CHROME_SOURCE_USER_DATA%\Local State" "%CHROME_USER_DATA%\Local State" >nul
)

if not exist "%CHROME_USER_DATA%\%CHROME_PROFILE_DIR%" (
  echo Copying profile "%CHROME_PROFILE_DIR%" to automation user data...
  xcopy "%CHROME_SOURCE_USER_DATA%\%CHROME_PROFILE_DIR%" "%CHROME_USER_DATA%\%CHROME_PROFILE_DIR%" /E /I /Q /Y >nul
)

if exist "%ProgramFiles%\Google\Chrome\Application\chrome.exe" (
  start "" "%ProgramFiles%\Google\Chrome\Application\chrome.exe" --remote-debugging-port=%CHROME_DEBUG_PORT% --user-data-dir="%CHROME_USER_DATA%" --profile-directory="%CHROME_PROFILE_DIR%" --new-window "https://monkeytype.com"
) else if exist "%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe" (
  start "" "%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe" --remote-debugging-port=%CHROME_DEBUG_PORT% --user-data-dir="%CHROME_USER_DATA%" --profile-directory="%CHROME_PROFILE_DIR%" --new-window "https://monkeytype.com"
) else (
  start "" chrome.exe --remote-debugging-port=%CHROME_DEBUG_PORT% --user-data-dir="%CHROME_USER_DATA%" --profile-directory="%CHROME_PROFILE_DIR%" --new-window "https://monkeytype.com"
)

set "CHROME_DEBUGGER_ADDRESS=127.0.0.1:%CHROME_DEBUG_PORT%"
timeout /t 3 /nobreak >nul

echo Starting bot with profile "%CHROME_PROFILE_DIR%"...
echo If this opens the wrong profile, set CHROME_PROFILE_DIR to the profile directory name (for example: "Default", "Profile 1").
echo Using automation user data folder: %CHROME_USER_DATA%
echo.

python monkeytype_bot.py

endlocal
