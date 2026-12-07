# Building WanderWise for Windows

## Output

The build creates a standalone, one-file Windows application:

```text
dist\WanderWise.exe
```

It is a windowed application. Users double-click the executable; they do not need Python or a `.bat` launcher.

## Requirements

- Windows 10 or Windows 11 (64-bit recommended).
- Python 3.10 or newer from <https://www.python.org/downloads/>.
- Python Launcher (`py`) and Tcl/Tk selected during installation.
- Internet access during the first build to download Python packages.

PyInstaller is a platform-specific packager. Run the build on Windows to create a Windows `.exe`; a Linux or macOS build will not produce a Windows executable.

## Build

1. Extract the complete source project to a writable folder.
2. Double-click `build_windows.bat`.
3. Let the script create `.venv`, install `requirements-build.txt`, and invoke PyInstaller with `WanderWise.spec`.
4. Look for `BUILD SUCCESSFUL`.
5. Open `dist\WanderWise.exe`.

The spec builds a single executable in windowed mode, includes `assets/`, and collects package resources used by Folium, Branca, xyzservices, ReportLab and Pillow.

## Data storage

When frozen by PyInstaller, WanderWise stores persistent data under:

```text
%LOCALAPPDATA%\WanderWise\
```

The database is `travel_app.db`, exports are in `exports\`, and diagnostic logs are in `logs\`. This avoids trying to write beside the executable, which may be in a protected folder. Each Windows user gets a separate local database.

When running from source, the database and exports remain in the project directory.

## Test the executable

Before submitting or sharing the executable:

1. Double-click `dist\WanderWise.exe`.
2. Register a new test account and sign in.
3. Search for a destination and save it to Saved Places.
4. Add at least two destinations to a route and calculate it.
5. Check the date picker and individual distance estimates.
6. Save the itinerary, close the app, reopen it and confirm it is still present.
7. Export the itinerary to PDF, CSV and JSON.
8. Open the interactive map while connected to the internet.
9. Confirm the login background and application icon display correctly.

The development database in the project root is not automatically bundled into the executable. The executable initializes a fresh database with the sample destinations for each Windows user. To reuse an existing database, close WanderWise and copy `travel_app.db` to `%LOCALAPPDATA%\WanderWise\travel_app.db` before the first launch, or replace the generated database while the application is closed.

## Troubleshooting

- **`py` is not recognized:** reinstall Python and select the Python Launcher option, or use a Windows terminal where the launcher is on PATH.
- **Missing Tcl/Tk:** modify the Python installation and add Tcl/Tk support.
- **PyInstaller error:** open PowerShell in the project folder, activate `.venv`, and run `python -m PyInstaller --noconfirm --clean WanderWise.spec` to see the full error.
- **Application startup error:** inspect `%LOCALAPPDATA%\WanderWise\logs\wanderwise.log`.
- **Map tiles do not load:** the HTML map needs internet access to OpenStreetMap tile servers; map calculations themselves are local.

## Notes for distribution

The executable is not digitally code-signed, so Windows SmartScreen may show an unknown-publisher warning. Only distribute builds made from the source you intend to submit. Do not advise users to disable Windows Defender or other security protections.
