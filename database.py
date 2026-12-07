"""SQLite persistence layer for Travel Discovery and Route Planning App."""
import sqlite3
from datetime import datetime
from paths import DB_PATH


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def initialize_database():
    with get_connection() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE COLLATE NOCASE,
            email TEXT NOT NULL UNIQUE COLLATE NOCASE,
            password_hash TEXT NOT NULL,
            password_salt TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS destinations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            city TEXT NOT NULL,
            region TEXT NOT NULL DEFAULT 'Vietnam',
            category TEXT NOT NULL,
            description TEXT NOT NULL,
            cultural_notes TEXT DEFAULT '',
            address TEXT DEFAULT '',
            estimated_cost REAL NOT NULL DEFAULT 0,
            visit_minutes INTEGER NOT NULL DEFAULT 60,
            latitude REAL NOT NULL,
            longitude REAL NOT NULL,
            opening_hours TEXT DEFAULT '08:00 - 17:00',
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS preferences (
            user_id INTEGER PRIMARY KEY,
            interests TEXT DEFAULT '',
            max_budget REAL NOT NULL DEFAULT 500000,
            preferred_transport TEXT NOT NULL DEFAULT 'Walking',
            FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS favorites (
            user_id INTEGER NOT NULL,
            destination_id INTEGER NOT NULL,
            created_at TEXT NOT NULL,
            PRIMARY KEY(user_id, destination_id),
            FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY(destination_id) REFERENCES destinations(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS trips (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            travel_date TEXT DEFAULT '',
            transport TEXT NOT NULL DEFAULT 'Walking',
            total_distance_km REAL NOT NULL DEFAULT 0,
            total_minutes INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS trip_stops (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            trip_id INTEGER NOT NULL,
            destination_id INTEGER NOT NULL,
            stop_order INTEGER NOT NULL,
            leg_distance_km REAL NOT NULL DEFAULT 0,
            leg_minutes INTEGER NOT NULL DEFAULT 0,
            FOREIGN KEY(trip_id) REFERENCES trips(id) ON DELETE CASCADE,
            FOREIGN KEY(destination_id) REFERENCES destinations(id)
        );
        CREATE INDEX IF NOT EXISTS idx_destinations_name ON destinations(name);
        CREATE INDEX IF NOT EXISTS idx_trips_user ON trips(user_id);
        """)
        if conn.execute("SELECT COUNT(*) FROM destinations").fetchone()[0] == 0:
            seed_destinations(conn)
        update_verified_coordinates(conn)


def seed_destinations(conn):
    now = datetime.now().isoformat(timespec="seconds")
    rows = [
        ("Bat Trang Pottery Village","Hanoi","Northern Vietnam","Local Crafts","A traditional ceramic village known for handmade pottery, kilns and artisan workshops.","Ask artisans before photographing work; try a short pottery-making activity.","Bat Trang, Gia Lam, Hanoi",50000,100,20.9774,105.9122,"08:00 - 17:00"),
        ("Duong Lam Ancient Village","Son Tay","Northern Vietnam","Heritage","A preserved laterite village with old houses, narrow lanes and traditional architecture.","Respect private homes and sample local che lam cake.","Son Tay, Hanoi",30000,120,21.1377,105.5048,"07:30 - 17:30"),
        ("Quang Phu Cau Incense Village","Ung Hoa","Northern Vietnam","Local Crafts","A village famous for colorful bundles of incense drying in courtyards.","Visit respectfully and ask permission before entering working areas.","Ung Hoa, Hanoi",50000,75,20.7330,105.7850,"08:00 - 16:30"),
        ("Thay Pagoda","Quoc Oai","Northern Vietnam","Spiritual Heritage","A historic Buddhist complex beside a limestone mountain and scenic lake.","Dress modestly and keep noise low in worship areas.","Sai Son, Quoc Oai, Hanoi",10000,90,21.0367,105.7030,"07:00 - 17:00"),
        ("Trang An Scenic Landscape Complex","Ninh Binh","Northern Vietnam","Nature","A karst landscape of waterways, caves and temples explored by boat.","Bring sun protection; boat tours take several hours.","Hoa Lu, Ninh Binh",250000,180,20.2506,105.9360,"07:00 - 17:00"),
        ("Phat Diem Cathedral","Kim Son","Northern Vietnam","Architecture","A distinctive stone and timber cathedral blending Vietnamese and European architectural influences.","Check service times and avoid disturbing worshippers.","Phat Diem, Kim Son, Ninh Binh",0,60,20.0878,106.0730,"06:00 - 17:00"),
        ("Thanh Ha Pottery Village","Hoi An","Central Vietnam","Local Crafts","A riverside pottery village with traditional kilns and hands-on craft experiences.","Support local workshops and ask before taking portraits.","Thanh Ha, Hoi An, Quang Nam",35000,90,15.8910,108.3070,"08:00 - 17:00"),
        ("Tra Que Vegetable Village","Hoi An","Central Vietnam","Food & Culture","A farming community where visitors can learn about herb cultivation and local food.","Wear comfortable shoes and follow the host's instructions.","Tra Que, Cam Ha, Hoi An",20000,90,15.9070,108.3370,"07:00 - 17:00"),
        ("Ghenh Da Dia","Tuy An","Central Vietnam","Nature","A striking coastal formation of basalt columns beside the sea.","Watch slippery rocks and changing sea conditions.","An Ninh Dong, Tuy An, Phu Yen",20000,75,13.3670,109.2860,"06:00 - 18:00"),
        ("Binh Thuy Ancient House","Can Tho","Southern Vietnam","Heritage","A well-preserved historic house combining French and southern Vietnamese influences.","Follow visitor guidance around family-owned spaces.","Binh Thuy, Can Tho",20000,60,10.0730,105.7460,"07:00 - 17:00"),
        ("Can Tho Floating Market","Can Tho","Southern Vietnam","Food & Culture","An early-morning river market where boats trade produce and breakfast.","Arrive early; agree on boat price before departure.","Cai Rang, Can Tho",100000,120,10.0000,105.7500,"05:00 - 10:00"),
        ("Ta Phin Red Dao Village","Sa Pa","Northern Vietnam","Community & Culture","A mountain community known for Red Dao culture, textiles and traditional herbal practices.","Use local guides and ask permission before photographing residents.","Ta Phin, Sa Pa, Lao Cai",50000,120,22.3670,103.8500,"08:00 - 17:00"),
    ]
    conn.executemany("""INSERT INTO destinations
        (name,city,region,category,description,cultural_notes,address,estimated_cost,visit_minutes,latitude,longitude,opening_hours,created_at)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""", [r + (now,) for r in rows])


def update_verified_coordinates(conn):
    """Refresh selected sample pins using published map/heritage coordinates.

    Coordinates are WGS84 latitude/longitude. Other sample pins remain approximate
    and should be checked against the exact venue entrance before real-world use.
    """
    verified = {
        # Bat Trang: GPS coordinates published by Travelfish
        "Bat Trang Pottery Village": (20.974944, 105.909592),
        # Thay Pagoda: destination coordinates published by Thay Ung Khiem
        "Thay Pagoda": (21.0228, 105.6455),
        # Trang An: Vietnam cultural heritage data catalogue (WGS84)
        "Trang An Scenic Landscape Complex": (20.2529, 105.9175),
        # Tra Que locality: Mapcarta place map, based on GeoNames/Wikidata/OSM
        "Tra Que Vegetable Village": (15.90223, 108.33884),
        # Thanh Ha pottery village: JuzaPhoto GPS location for the Hoi An village
        "Thanh Ha Pottery Village": (15.877247, 108.299500),
        # Phat Diem Cathedral: OpenStreetMap feature coordinates via Mapcarta
        "Phat Diem Cathedral": (20.09300, 106.07947),
        # Binh Thuy Ancient House: mapped attraction point via Mapcarta
        "Binh Thuy Ancient House": (10.06715, 105.74952),
        # Cai Rang floating market GPS published by Travelfish
        "Can Tho Floating Market": (10.002975, 105.743753),
        # Ganh Da Dia scenic site coordinates
        "Ghenh Da Dia": (13.33500, 109.29806),
        # Ta Phin commune published coordinates (commune/village-centre point)
        "Ta Phin Red Dao Village": (22.395082, 103.842930),
    }
    for name, (latitude, longitude) in verified.items():
        conn.execute("UPDATE destinations SET latitude=?, longitude=? WHERE name=?",
                     (latitude, longitude, name))
