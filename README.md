# WanderWise

## Travel Discovery and Route Planning Application with Unique Destination Recommendations

WanderWise is a Python desktop application for discovering sample destinations in Vietnam, saving places, recording travel preferences, planning multi-stop trips, estimating distances between stops, and exporting itineraries.

The application is built with **Python and Tkinter**. It stores accounts, preferences, destinations, saved places and itineraries in a local **SQLite** database. A Windows standalone executable can be built with **PyInstaller**.

---

## 1. Main features

### Account management

- Register an account with a username, email address and password.
- Log in and log out.
- Passwords are stored as salted PBKDF2-HMAC-SHA256 hashes rather than plain text.

### Overview

- Shows a summary of the user's saved places and planned trips.
- Highlights destination recommendations based on the user's saved interests and budget.

### Discover destinations

- Search destinations by name, city and relevant descriptive fields.
- Search results update while typing, including when only one character has been entered.
- Filter destinations by category, maximum estimated cost and visit duration.
- Prioritise destinations that match saved preferences.
- Select one or more destinations and add them to the Route Planner.

### Route Planner

- Add multiple destinations to a planned trip.
- Choose a travel date using the calendar control.
- Select Walking, Cycling or Driving as the transport mode.
- Optimise the stop order with a nearest-neighbour heuristic followed by a 2-opt improvement pass.
- View every consecutive route leg, estimated distance, estimated transport time, total distance and planned visit time.
- Generate an interactive HTML map showing destination markers, route connections and distance labels.
- Save the completed route as an itinerary.

### My itineraries

- View previously saved trips and their stops.
- Export an itinerary to PDF, CSV or JSON.
- Delete a saved itinerary.

### Saved places

- Save destinations from Discover Destinations.
- View saved destinations later.
- Remove saved places or add them to the Route Planner.

### Preferences

- Save travel interests, maximum budget and preferred transport.
- Use preferences to influence the Overview recommendations and discovery prioritisation.
- Apply the preferred transport as the default in the Route Planner.

---

## 2. Technology

| Component | Technology | Purpose |
| --- | --- | --- |
| Programming language | Python 3.10+ | Application logic |
| Desktop GUI | Tkinter / ttk | Windows desktop interface |
| Database | SQLite (`sqlite3`) | Local persistent data |
| Interactive map | Folium + OpenStreetMap | HTML map, markers and route lines |
| Route calculations | Haversine formula | Approximate distance between coordinates |
| Route optimisation | Nearest neighbour + 2-opt | Heuristic stop ordering |
| PDF export | ReportLab | Printable itinerary |
| Image handling | Pillow | Login background image |
| Windows packaging | PyInstaller | Standalone `.exe` build |

Tkinter and SQLite are included with standard Windows Python installations. The remaining Python dependencies are listed in `requirements.txt`.

---

## 3. Project structure

```text
WanderWise_Upgraded/
├── app.py                       # Main Tkinter application and screens
├── auth.py                      # Registration, login and password hashing
├── database.py                  # SQLite schema, seed data and database access
├── paths.py                     # Resource and writable data paths
├── routing.py                   # Distance calculations and route optimisation
├── exporters.py                 # PDF, CSV and JSON itinerary export
├── schema.sql                   # Reference relational database schema
├── travel_app.db                # Development database used when running from source
├── assets/
│   ├── vietnam_travel_background.png
│   └── wanderwise.ico            # Application icon
├── tests/
│   └── test_core.py              # Automated core tests
├── docs/
│   └── DESIGN.md                 # System design and database documentation
├── exports/                      # Source-mode exports and generated map files
├── requirements.txt              # Runtime Python dependencies
├── requirements-build.txt        # Runtime dependencies plus PyInstaller
├── setup_windows.bat             # Optional source environment setup
├── run_windows.bat               # Optional source-code launcher
├── build_windows.bat             # Builds the standalone Windows executable
├── WanderWise.spec               # PyInstaller one-file build configuration
├── TESTING.md                    # Test record and manual acceptance checklist
├── BUILD_WINDOWS.md              # Detailed Windows build instructions
└── README.md
```

---

## 4. Run the application from Python (development)

This option is useful when the lecturer needs to inspect or execute the source code.

### Requirements

- Windows 10 or Windows 11.
- Python 3.10 or newer installed from [python.org](https://www.python.org/downloads/).
- During Python installation, include **Tcl/Tk and IDLE** and the Python Launcher if the installer offers those options.
- Visual Studio Code is recommended but not required.

### Setup

1. Extract the complete project folder to a normal writable location, such as `Documents`.
2. Open that folder in Visual Studio Code.
3. Open **Terminal → New Terminal**.
4. Create and activate a virtual environment:

   ```powershell
   py -3 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks activation, use Command Prompt and run:

   ```cmd
   .venv\Scripts\activate.bat
   ```

5. Install runtime dependencies:

   ```powershell
   python -m pip install --upgrade pip
   python -m pip install -r requirements.txt
   ```

6. Run the application:

   ```powershell
   python app.py
   ```

Alternatively, double-click `setup_windows.bat` once and then use `run_windows.bat` to run the source version. These batch files are development helpers; they are **not** required by users of the standalone executable.

---

## 5. Build the Windows `.exe` (course packaging requirement)

The project includes a PyInstaller configuration and a Windows build script. The final application is a **one-file, windowed Windows executable**. End users launch `WanderWise.exe` directly; they do not need Python, VS Code, a virtual environment, or DB Browser for SQLite.

### Build on Windows
>
> PyInstaller must be run on Windows to produce a Windows `.exe`. Building on Linux or macOS does not create a Windows executable.

1. Use a Windows 10/11 computer and extract the complete project folder.
2. Install Python 3.10 or newer, including the Python Launcher and Tcl/Tk.
3. Double-click **`build_windows.bat`**.
4. The script creates `.venv` if necessary, installs `requirements-build.txt`, and runs PyInstaller using `WanderWise.spec`.
5. When the script reports `BUILD SUCCESSFUL`, the executable is:

   ```text
   dist\WanderWise.exe
   ```

6. Double-click `dist\WanderWise.exe` to test it.

The executable is built in windowed mode, so it does not open a command-prompt window. It also includes the login background, application icon, Folium map resources and ReportLab resources.

### Share the executable

- The one-file build produces a single `WanderWise.exe`.
- You can give the `.exe` and a copy of this README to a friend.
- Each Windows user gets their own local database the first time they run the application.
- The user does not need to install Python, VS Code, PyInstaller, or DB Browser.

Windows may display a SmartScreen or unknown-publisher warning because this student project is not digitally code-signed. Only run an executable built from source you trust. Do not disable Windows security protections globally.

For more detail and troubleshooting, see [BUILD_WINDOWS.md](BUILD_WINDOWS.md).

---

## 6. Database and user data

WanderWise uses SQLite. No database server, account setup or manual DB Browser operation is required.

The database is created automatically on first launch and seeded with the sample destinations when the destination table is empty.

### Tables

| Table | Purpose |
| --- | --- |
| `users` | User accounts and password hashes |
| `destinations` | Destination descriptions, category, costs, coordinates and visit duration |
| `preferences` | User interests, budget and preferred transport |
| `favorites` | Saved destinations for each user |
| `trips` | Saved itinerary headers and summary information |
| `trip_stops` | Ordered destinations and their estimated route legs |

### Where data is stored

- **Running from source:** `travel_app.db` and the `exports` folder are in the project directory.
- **Running the packaged `.exe`:** the database, exports and log files are stored under:

  ```text
  %LOCALAPPDATA%\WanderWise\
  ```

  For example, this usually resolves to:

  ```text
  C:\Users\<YourWindowsUser>\AppData\Local\WanderWise\
  ```

This separate writable location allows the executable to run even when it is stored in a read-only or protected folder. Each Windows user has a separate local database.

### Back up or move an existing database

1. Close WanderWise.
2. Copy the source project's `travel_app.db` file.
3. To use that database with the packaged executable, place it at `%LOCALAPPDATA%\WanderWise\travel_app.db`.
4. Start WanderWise.

Back up the database before replacing it. It contains the user's accounts, preferences, saved places and trips.

### Is DB Browser required?

No. DB Browser for SQLite is optional and is only useful when a developer or lecturer wants to inspect tables or run SQL queries manually. The application creates and updates its own database.

---

## 7. First-use guide

1. Start WanderWise.
2. Choose the option to create a new account.
3. Enter a username, valid email and password that meets the on-screen requirements.
4. Log in.
5. Open **Discover Destinations**, search or filter the sample destinations, select one or more results and add them to the route.
6. Open **Route Planner**, set the trip title, choose the travel date and select a transport mode.
7. Optimise the route and review the ordered stops, individual journey legs and total estimates.
8. Save the itinerary.
9. Open **My Itineraries** to view, export or delete the saved trip.
10. Save destinations to **Saved Places** for later.
11. Open **Preferences** to update interests, budget and preferred transport.
12. Log out when finished.

---

## 8. Distance calculation and map limitations

- Coordinates use latitude and longitude in decimal degrees.
- The Haversine formula calculates approximate straight-line distance between two stops.
- The displayed route distance is the sum of the consecutive legs in the proposed route.
- The route optimiser uses a nearest-neighbour starting order and a 2-opt improvement pass. This is a heuristic and does not guarantee the globally shortest possible route.
- Time estimates use assumed average speeds: Walking 4.5 km/h, Cycling 15 km/h and Driving 30 km/h.
- Estimated times do not account for traffic, road networks, terrain, ferries, transfers, breaks or waiting time.
- The interactive HTML map uses OpenStreetMap tiles and does not require a CARTO API key. An internet connection is required to load the map background.
- The map connects destination coordinates with straight lines. It is not turn-by-turn navigation and does not calculate real road distances.
- Sample destination coordinates should be checked in Google Maps before real travel. Some represent the centre of a village or attraction rather than its exact entrance.

The calculations are intended for educational trip-planning demonstrations, not as live navigation or guaranteed travel advice.

---

## 9. Tests

Run the automated core tests from the project folder:

```powershell
python -m unittest discover -s tests -v
```

The tests cover:

- Sample destination database initialization.
- A refreshed sample coordinate.
- Haversine distance for identical coordinates.
- Comparing transport time estimates.
- Route optimisation preserving all selected stops and creating the correct number of legs.

See [TESTING.md](TESTING.md) for the test record and the manual GUI acceptance checklist. After building the executable, test the `.exe` on Windows as described in `BUILD_WINDOWS.md`.

---

## 10. Troubleshooting

### The source version says a Python module is missing

Activate the virtual environment and run:

```powershell
python -m pip install -r requirements.txt
```

### The build script cannot find Python

Install Python 3.10 or newer from [python.org](https://www.python.org/downloads/) and ensure the Python Launcher (`py`) is installed. Close and reopen the terminal after installation.

### The executable opens and then closes or reports a startup problem

Check the log file:

```text
%LOCALAPPDATA%\WanderWise\logs\wanderwise.log
```

If necessary, rebuild by running `build_windows.bat` again and inspect the build output for errors.

### The interactive map has no background tiles

Check the internet connection and whether the network allows access to OpenStreetMap tile servers. The rest of the application and the route-distance calculations work locally.

### I cannot find saved trips after moving to another computer

The database is local to each Windows user and computer. Copy the database file from `%LOCALAPPDATA%\WanderWise\travel_app.db` and restore it on the other computer to transfer the account and saved data.

---

## 11. Security and project scope

- Passwords are salted and hashed using PBKDF2-HMAC-SHA256.
- User data is stored locally in SQLite.
- The application does not implement online account synchronisation, shared multi-user storage, online bookings or payments.
- The application is an educational desktop project, not a production navigation or travel-booking platform.
- The map uses publicly available OpenStreetMap tiles and displays required map attribution.

---

## 12. Acknowledgement

WanderWise was developed as a Python desktop application project. It applies the course topics of Python programming, functions, data structures, Tkinter graphical user interfaces, event callbacks, input validation, relational database persistence, testing and software packaging.
