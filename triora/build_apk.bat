@echo off
REM Builds the Triora APK on Windows: packages the Python engine, then the Flutter app.
cd /d "%~dp0"
set SERIOUS_PYTHON_SITE_PACKAGES=%CD%\build\site-packages
set SERIOUS_PYTHON_APP=%CD%\build\python-app

echo [1/3] Getting Flutter packages...
call flutter pub get || goto :error

echo [2/3] Packaging the Python engine (app/src) for Android...
call dart run serious_python:main package app/src -p Android -r -r -r app/src/requirements.txt || goto :error

echo [3/3] Building the APK...
call flutter build apk --release || goto :error

echo.
echo Done! Your APK is at: build\app\outputs\flutter-apk\app-release.apk
goto :eof

:error
echo.
echo Build failed. See the message above (and README.md - Troubleshooting).
exit /b 1
