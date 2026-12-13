# TRIORA – Offline Clinical Support & Personal Health Management

*HealthCare Guidance, Within Reach!*

Triora is a fully offline Android app built with Flutter. Everything — the database, assessments, reports, reminders and settings — lives on the phone. No internet, no cloud, no online login.

---

## Tech stack

| Layer | Technology | What it does |
|---|---|---|
| **UI, navigation, design** | **Flutter + Dart** (`lib/`) | Every screen, the 5-tab navigation, theme, animations, forms, PDF viewer, notifications display, file picker. No clinical rules or data logic. |
| **All application logic** | **Python 3** (`app/src/`) | Database (SQLite), PIN security, settings, all 15 adult assessments, symptom checker, WHO IMCI child engine, document text extraction, lab-value analysis, PDF report generation with QR codes, medicine schedules, reminder planning, translations (English / Hindi / Marathi). |
| **Python on the phone** | **serious_python** (Flet) | Embeds CPython inside the APK. Python starts with the app and runs fully offline. |
| **Flutter ⇄ Python link** | Local JSON API on `127.0.0.1` | Private to the phone, protected with a random token. Nothing leaves the device. |
| Python libraries | `pypdf` (PDF text), `qrcode` (QR matrix) | Pure Python. PDFs are written by Triora's own small PDF writer. |

There are **no Kotlin files**. Android starts Flutter's standard activity directly. The `android/` folder only holds the build settings (Gradle files, manifest, icons) that every Android app needs.

---

## 1. Build the APK in VS Code

### One-time setup
1. **Install Flutter** (stable channel): https://docs.flutter.dev/get-started/install/windows/mobile
   Extract it (for example to `C:\src\flutter`) and add `C:\src\flutter\bin` to your PATH.
2. **Install Android Studio**: https://developer.android.com/studio
   Open it once and let it install the Android SDK. Then go to *More Actions → SDK Manager → SDK Tools* and tick **Android SDK Command-line Tools** and **NDK (Side by side)**.
3. Open a new terminal and run:
   ```
   flutter doctor --android-licenses     (press y for every licence)
   flutter doctor
   ```
4. In **VS Code**, install the **Flutter** and **Python** extensions.
5. (Optional, to run the Python tests on your PC) install Python 3.12+ and run `pip install -r app/src/requirements.txt`.

### Build (one click)
1. Unzip `TRIORA_App.zip` and open the `triora` folder in VS Code.
2. Press **Ctrl+Shift+B** → **Build Triora APK**
   (or run `build_apk.bat` in the VS Code terminal; on macOS/Linux `./build_apk.sh`).
3. Your APK is here:
   ```
   build/app/outputs/flutter-apk/app-release.apk
   ```
4. Copy it to your phone and open it to install (allow "Install unknown apps").

The build script runs three steps:
```
flutter pub get
dart run serious_python:main package app/src -p Android -r -r -r app/src/requirements.txt
flutter build apk --release
```
(with `SERIOUS_PYTHON_SITE_PACKAGES` and `SERIOUS_PYTHON_APP` set to folders inside `build/`). The middle step bundles the Python code and Python itself into the app. **Run it again whenever you change any Python file.**

**Run on a phone while developing:** connect the phone with USB debugging on, run *Package Python engine only* from *Terminal → Run Task*, then press **F5**.

**Test the Python engine on your PC:** *Terminal → Run Task → Test Python engine* (or `python -m unittest discover -s app/tests -v`).

### No time to install Android Studio? Build it in the cloud
1. Upload this whole folder to a GitHub repository (keep the `.github` folder).
2. Open **Actions** → **Build Triora APK** → **Run workflow**. It tests the Python engine, packages it and builds the APK.
3. Download **triora-apk** from the run's *Artifacts*.

---

## 2. Troubleshooting

| Problem | Fix |
|---|---|
| `Android license status unknown` | Run `flutter doctor --android-licenses` and accept all. |
| App shows "Triora could not start its engine" | The Python step was skipped. Build with `build_apk.bat` (not only `flutter build apk`). |
| `serious_python` / NDK error | Install **NDK (Side by side)** in Android Studio's SDK Manager, then `flutter clean` and build again. |
| Java errors (`Unsupported class file major version`) | Use the JDK bundled with Android Studio: `flutter config --jdk-dir "C:\Program Files\Android\Android Studio\jbr"` |
| Gradle / Android Gradle Plugin version error | `flutter upgrade`, then `flutter clean` and build again. |
| Reminders don't appear | Allow notifications for Triora and turn off battery optimisation for the app. |
| First launch takes a few seconds | Normal: Python is being prepared on first start. Later launches are quick. |

---

## 3. App structure (five tabs, one home per feature)

| Tab | What lives there |
|---|---|
| **HOME** | Only three things: a welcome with your name ("Your Personal Health Companion."), the **Upload & Analyse Your Medical Reports** card (PDF / Word / text / photo → Python extracts findings, vitals and lab values → simplified review you can save), and **Recent Activity** (your latest assessments, documents and reports, with an empty state). No reminders, appointments, charts or dashboards. |
| **ASSESS** | Symptom search, one **Start assessment** button that opens the symptom selector directly, 15 common-concern assessments, save & resume, previous assessments, result screen with urgency. (No separate "Select symptoms" card and no "Clinical tools" section.) |
| **HEALTH** | Medicines & reminder schedule, allergies, doctor appointments, health readings (BP, sugar, weight, pulse, temperature, SpO2), emergency contacts, personal health summary PDF. |
| **RECORDS** | Documents (medical & lab reports with extracted values), assessment history, patient registry & profiles, follow-ups, generated reports and QR verification. Search, date filters, category filters and sorting. |
| **MY PROFILE** | Personal details & photo, medical history (6 sections), activity & statistics, appearance (light/dark, text size), language (English/हिंदी/मराठी), notifications, security (PIN, app lock, recovery code, logout), privacy & data (audit log, delete my account), about/disclaimer/privacy/terms. |

### Accounts & authentication (multi-user)
* First launch: choose language → name → create a 4–6 digit PIN → a one-time **recovery code** is shown (the offline way to reset a forgotten PIN).
* Several people can share one phone: on the login screen choose your account or tap **New account**. Each account has its own PIN and recovery code.
* **Every record carries a `user_id`.** The Python storage layer (`app/src/triora/storage.py`) adds `WHERE user_id = <signed-in user>` to every query, insert, update and delete, so one account can never read another's records, documents, reports, medicines or reminders – even after logout/login.
* Data from an older single-user version is moved automatically into the first account.
* You stay signed in until you log out. Optional "Ask for PIN every time" with auto-lock in *My Profile → Security*. Logging out cancels that account's reminders.
* PINs are stored only as salted, iterated (PBKDF2) hashes. 5 wrong attempts → 30-second lock-out.

### Clinical engines
* **Adult modules (15):** fever, headache, cold & cough, sore throat, diarrhoea, vomiting, stomach pain, constipation, acidity, skin/rash, back pain, joint pain, dizziness, fatigue, dehydration. Each has its own warning-sign check (always asked first), condition-specific questions, duration, severity, associated symptoms and risk factors. An emergency answer stops the questionnaire and shows emergency instructions immediately.
* **Symptom checker:** 47 symptoms in 6 categories; red-flag symptoms raise urgency; links to the focused module.
* **Results:** urgency (Emergency / Urgent / Routine / Home care, with text + icon, not colour alone), possible explanations (clearly marked "not a diagnosis"), reasons, next steps, warning signs, self-care and things to avoid.
* **Paediatric (WHO IMCI, 2–59 months)** – opened from a reviewed document via *Use in child assessment*: general danger signs, cough/pneumonia (age-based fast-breathing thresholds, SpO2), diarrhoea & dehydration plans A/B/C, dysentery, fever/malaria with RDT, measles, MUAC/oedema malnutrition, weight-for-age screening, weight-based doses, confirmatory tests, follow-up scheduling, data-completeness confidence score.
* **Documents:** offline text extraction from PDF and Word (.docx), positive/negative symptom detection with negation handling, vital-sign extraction, lab values shown exactly as printed with flags only against the lab's own range. Everything must be reviewed before it is used.

### Code map
```
lib/                         FLUTTER / DART – user interface only
  main.dart                  app entry, theme, language, text size
  core/backend.dart          starts the Python engine and calls it
  core/models.dart           view models filled from Python's JSON
  core/app_state.dart        UI state (settings cached from Python)
  core/theme.dart, i18n.dart colours (Sea Breeze + Sunset Vibes), text lookup
  widgets/common.dart        design-system components
  screens/                   auth, shell (bottom nav), home, assess/, health/, records/, profile/

app/src/                     PYTHON – all application logic
  main.py                    local server started inside the app
  triora/api.py              every action the UI can request
  triora/storage.py          SQLite database, settings, private files
  triora/auth.py             PIN (PBKDF2 hashes), lock-out, recovery codes
  triora/adult.py, adult_modules.py, symptoms.py, explanations.py, model.py
                             adult rule engine and its 15 modules
  triora/imci.py             WHO IMCI child engine
  triora/documents.py, lab.py, lab_content.py
                             PDF/Word text extraction, symptom & lab analysis
  triora/reports.py, pdfwriter.py
                             PDF reports with QR verification
  triora/meds.py, reminders.py, records.py
                             schedules, reminder planning, saving records
  triora/i18n.py             English / Hindi / Marathi interface text
app/tests/                   Python unit tests
android/                     Android build settings only (no Kotlin code)
```

---

## 4. Important notes
* Triora gives health guidance only; it does not diagnose. Adult guidance is based on WHO and widely used clinical guidance and **must be reviewed by qualified clinicians before real clinical use**. Paediatric rules follow the WHO IMCI chart booklet; weight-for-age uses approximate WHO reference points for screening only.
* PDF reports are written in English (the built-in PDF fonts cannot render Devanagari), so names typed in Hindi/Marathi appear as `?` in the PDF only. The app itself is fully translated.
* Report upload reads text PDFs, Word and text files in Python. The text is repaired (symbol-font PDFs) and quality-checked; if a PDF is scanned or its text cannot be decoded, and for photos, the pages are read on the phone with Google ML Kit text recognition (Latin model bundled, offline) and Python puts the words back into table rows before analysis.
* After upload, the report is **explained in simple words** (app/src/triora/simplify.py): what the report is about, the details printed on it, every test result with Normal / A little high / Low and what it means, body readings, medicines written on it and how to take them, the doctor's or lab's notes with medical words explained, and what to do next. The only action on that screen is **Save this report**.
* Password-protected PDFs (that need a password to open) cannot be read; upload an unlocked copy.
* Android cloud backup is disabled for privacy. Uninstalling the app deletes its data.
* The app declares Android's INTERNET permission only because the Flutter UI talks to the Python engine through the phone's own loopback address (127.0.0.1). A network security rule allows plain connections only to 127.0.0.1, Triora makes no other connections, and it works in airplane mode.
* The release build is signed with the debug key so it installs directly. Create your own signing key before publishing on the Play Store.
