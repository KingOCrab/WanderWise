import unittest
from database import initialize_database, get_connection
from routing import haversine, estimate_minutes, optimize_route
from paths import ASSET_DIR, DB_PATH

class CoreTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        initialize_database()

    def test_packaged_login_asset_source_exists(self):
        self.assertTrue((ASSET_DIR / "vietnam_travel_background.png").is_file())
        self.assertEqual(DB_PATH.name, "travel_app.db")

    def test_sample_destinations_seeded(self):
        with get_connection() as conn:
            count = conn.execute("SELECT COUNT(*) FROM destinations").fetchone()[0]
        self.assertGreaterEqual(count, 10)

    def test_published_sample_coordinates_are_refreshed(self):
        with get_connection() as conn:
            row = conn.execute("SELECT latitude, longitude FROM destinations WHERE name=?",
                               ("Trang An Scenic Landscape Complex",)).fetchone()
        self.assertAlmostEqual(row["latitude"], 20.2529, places=4)
        self.assertAlmostEqual(row["longitude"], 105.9175, places=4)

    def test_haversine_same_point_is_zero(self):
        point = {"latitude": 21.0, "longitude": 105.0}
        self.assertAlmostEqual(haversine(point, point), 0.0, places=6)

    def test_estimate_transport_time(self):
        self.assertGreater(estimate_minutes(5, "Walking"), estimate_minutes(5, "Driving"))

    def test_optimizer_keeps_all_destinations(self):
        with get_connection() as conn:
            rows = conn.execute("SELECT * FROM destinations ORDER BY id LIMIT 4").fetchall()
        result = optimize_route(rows, "Walking")
        self.assertEqual({x["id"] for x in result["stops"]}, {x["id"] for x in rows})
        self.assertEqual(len(result["legs"]), 3)
        self.assertGreater(result["distance_km"], 0)

if __name__ == "__main__":
    unittest.main()
