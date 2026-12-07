# Testing record

## Automated tests

Run `python -m unittest discover -s tests -v` from the project folder.

The current source-code test run completed successfully: **6 tests passed**. These tests ran in the development environment, not in a Windows executable build.

| Test | Expected result | Result |
|---|---|---|
| Sample database initialization | At least 10 sample destinations exist | PASS |
| Packaged login asset path | Login background asset exists under the configured resource path | PASS |
| Haversine distance for same coordinate | Distance equals zero | PASS |
| Transport estimates | Walking estimate exceeds driving estimate for the same distance | PASS |
| Route optimizer | Keeps all selected destinations and creates n-1 legs | PASS |
| Coordinate refresh | Applies the published Trang An WGS84 coordinate | PASS |

## GUI smoke checks

The login background was checked at the initial 1280 × 830 window size and rendered to the frame dimensions. The Folium map HTML was generated and checked for OpenStreetMap tiles, absence of CARTO/API-key tile references, marker coordinate popups, and Google Maps pin links. Tile loading itself requires a live internet connection and must be confirmed in the user’s browser.

The Tkinter window and all six signed-in tabs were instantiated under a virtual display. A test account was registered and authenticated. The upgraded GUI was smoke-tested for one-character live search, category filtering (Nature), adding two selected destinations to the route, route optimization, opening and choosing a calendar date, saving an itinerary, and saving a favorite. The saved itinerary and favorite were confirmed in SQLite; the temporary test account and its records were deleted afterward.

## Manual acceptance checklist

- [ ] Register with valid details.
- [ ] Attempt registration with a duplicate username/email and confirm a clear error.
- [ ] Reject passwords shorter than 8 characters and mismatched confirmation.
- [ ] Sign in with correct and incorrect credentials.
- [ ] Log out and confirm the login screen returns.
- [ ] Search destinations by name/city; verify results update after a single character.
- [ ] Select each category and verify that only matching destinations remain.
- [ ] Filter by maximum cost and maximum visit duration; verify preference-priority sorting.
- [ ] Try negative budget and invalid visit duration; confirm validation messages.
- [ ] Add, edit and delete a destination.
- [ ] Add a favorite from Discover, view it in Saved places, add it to a route, and remove it.
- [ ] Attempt route optimization with fewer than two stops.
- [ ] Optimize a route with at least two destinations and inspect estimates.
- [ ] Select multiple destinations, add them to the route, optimize the route, and inspect each leg.
- [ ] Choose a travel date with the calendar widget.
- [ ] Save a trip, close/reopen the app, and confirm the trip remains.
- [ ] Change preferences and confirm they affect recommendations, preference-priority sorting, and default transport.
- [ ] Export a saved trip to PDF, CSV and JSON.
- [ ] Generate and open the interactive map.

## Windows executable packaging

The project now includes `WanderWise.spec`, `requirements-build.txt`, and `build_windows.bat` for producing a one-file, windowed Windows executable. The build must be performed on Windows; this development environment did not produce or execute a Windows `.exe`.

After building on Windows, verify `dist\\WanderWise.exe` using the checklist in `BUILD_WINDOWS.md`. Confirm that the executable starts, initializes its per-user database under `%LOCALAPPDATA%\\WanderWise`, loads the bundled login background, saves an itinerary, exports a file and opens the online map.

## Known test limitations

Automated tests verify the core database and route functions. A full manual Windows acceptance test, testing on a second computer, and testing the packaged executable must be completed in the student's environment before submission.
