#!/usr/bin/env bash
# Builds the Triora APK on macOS/Linux: packages the Python engine, then the Flutter app.
set -e
cd "$(dirname "$0")"
export SERIOUS_PYTHON_SITE_PACKAGES="$(pwd)/build/site-packages"
export SERIOUS_PYTHON_APP="$(pwd)/build/python-app"
flutter pub get
dart run serious_python:main package app/src -p Android -r -r -r app/src/requirements.txt
flutter build apk --release
echo "Done! APK: build/app/outputs/flutter-apk/app-release.apk"
