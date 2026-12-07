# System design and requirements traceability

## Approved project scope

Examination catalogue Topic 27: **Development of Travel Route Planning Software with Unique Destination Recommendations**. The catalogue minimum is to maintain destinations and preferences, recommend places using documented criteria, build an ordered route with distance/time estimates, and save an itinerary. The supplied project description expands this with destination metadata, cultural notes, search/filtering, an interactive map, and PDF/JSON/CSV itinerary exports.

## Target users and boundary

- Primary user: an individual traveler planning a small or medium-sized trip.
- Included: local account registration/login/logout, destination CRUD, search/category filtering, favorites, preference-based recommendations, route ordering, saved itineraries, map display and exports.
- Excluded from this classroom version: live traffic, turn-by-turn road routing, live opening-hours feeds, payment, booking, real-time community moderation, and server-based multi-device synchronization.
- The bundled Vietnam destinations are illustrative sample records and must be verified before real travel.

## Architecture

```mermaid
flowchart TD
    U[Traveler] --> GUI[Tkinter GUI]
    GUI --> AUTH[auth.py\nRegistration and login]
    GUI --> LOGIC[Application workflow\napp.py]
    LOGIC --> ROUTE[routing.py\nHaversine + nearest neighbour + 2-opt]
    LOGIC --> EXP[exporters.py\nPDF / CSV / JSON]
    AUTH --> DB[(SQLite travel_app.db)]
    LOGIC --> DB
    ROUTE --> LOGIC
    EXP --> FILES[exports folder]
    LOGIC --> MAP[Folium HTML map]
    MAP --> BROWSER[Default web browser]
```

## Main workflow

1. A new traveler registers; credentials are salted and hashed using PBKDF2-HMAC-SHA256.
2. The traveler signs in. The application loads their preferences, favorites and trips from SQLite.
3. The traveler browses destinations, searches by keyword/category and saves favorites.
4. The traveler adds at least two destinations to the route planner and chooses a transport mode.
5. The optimizer creates a stop order and calculates approximate straight-line leg distances and travel durations.
6. The traveler reviews the route and saves it. A trip row and ordered trip-stop rows are committed to SQLite.
7. The traveler can reopen the itinerary, export it, or generate an interactive map in a browser.
8. Logout returns to the sign-in screen.

## Database relationships

```mermaid
erDiagram
    USERS ||--|| PREFERENCES : has
    USERS ||--o{ FAVORITES : saves
    DESTINATIONS ||--o{ FAVORITES : bookmarked_as
    USERS ||--o{ TRIPS : creates
    TRIPS ||--|{ TRIP_STOPS : contains
    DESTINATIONS ||--o{ TRIP_STOPS : scheduled_at
    USERS {
      int id PK
      string username UK
      string email UK
      string password_hash
      string password_salt
    }
    PREFERENCES {
      int user_id PK,FK
      string interests
      real max_budget
      string preferred_transport
    }
    DESTINATIONS {
      int id PK
      string name
      string city
      string category
      real estimated_cost
      real latitude
      real longitude
    }
    FAVORITES {
      int user_id PK,FK
      int destination_id PK,FK
    }
    TRIPS {
      int id PK
      int user_id FK
      string title
      string travel_date
      real total_distance_km
      int total_minutes
    }
    TRIP_STOPS {
      int id PK
      int trip_id FK
      int destination_id FK
      int stop_order
      real leg_distance_km
      int leg_minutes
    }
```

## Recommendation rules

The application compares the destination category with the comma-separated interest preferences. A category match contributes two ranking points; a destination within the user's maximum cost contributes one. Affordable destinations are used as a secondary tie-breaker, followed by lower estimated cost. These are transparent rule-based recommendations, not machine learning.

## Route algorithm and complexity

The Haversine formula estimates great-circle distance from latitude/longitude. The route starts with the first selected destination, repeatedly appends the nearest remaining destination, and applies 2-opt segment reversals when they reduce the open-path length. Nearest-neighbour construction is O(n²); a 2-opt pass is O(n²), with repeated passes possible until no improvement is found. This heuristic is not guaranteed to find a globally optimal Traveling Salesperson route.

Travel-time assumptions: walking 4.5 km/h, cycling 15 km/h, driving 30 km/h. They are demonstration averages. The route line is straight between coordinates; it is not a road route.

## Requirements traceability

| Exam assessment area | Implemented evidence |
|---|---|
| 1. Documentation | README setup, launch and user instructions; this design note |
| 2. Analysis/design | Scope, workflow, architecture and ER diagram in this file |
| 3. Data design/storage | SQLite schema and sample data; data persists in `travel_app.db` |
| 4. Code quality/execution | Modules separated by responsibility; `requirements.txt`; setup instructions |
| 5. GUI/usability | Tkinter screens, tables, forms, dialogs, navigation and feedback |
| 6. Core functions | Destination CRUD, preferences, recommendations, favorites and trip CRUD |
| 7. Topic-specific feature | Multi-stop route ordering and estimated travel metrics |
| 8. Retrieval/output | Search, category filter, saved trip history, PDF/CSV/JSON and map |
| 9. Validation/testing | Required-field, numeric, coordinate, password and date validation; unit tests |
| 10. Demonstration/oral | Sample data and manual test checklist in README; explain algorithm and limitations |

## Known limitations

Ten sample destination coordinates have been refreshed from published map/heritage/travel references; Duong Lam Ancient Village and Quang Phu Cau Incense Village coordinates and the remaining descriptions are illustrative and should be checked. The Folium map uses the standard OpenStreetMap tile layer only, avoiding CARTO basemap API-key errors, and includes links to open each pin in Google Maps. An internet connection is required for map tiles. Distances are straight-line, travel time is a speed-based estimate, and map polylines do not follow roads. There is no external routing API, traffic service, booking integration or online account synchronization. The application is intended as a local coursework desktop application, not a production security service.
