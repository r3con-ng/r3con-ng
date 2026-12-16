import datetime as dt
import importlib.util
import pathlib
import unittest
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("profile_generator", ROOT / "scripts/generate_profile.py")
GEN = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(GEN)


def fixture():
    start = dt.date.today() - dt.timedelta(days=370)
    weeks = []
    for week in range(53):
        days = []
        for weekday in range(7):
            date = start + dt.timedelta(days=week * 7 + weekday)
            count = ((week * 3 + weekday * 5) % 12) if (week + weekday) % 4 else 0
            days.append({"date": date.isoformat(), "weekday": weekday, "contributionCount": count})
        weeks.append({"contributionDays": days})
    return {
        "weeks": weeks, "total": 1234, "commits": 987, "prs": 23,
        "issues": 12, "stars": 45, "forks": 8, "repos": 10,
        "streak": 17, "active": 230,
        "languages": [("Python", {"size": 1000, "color": "#3572A5"}),
                      ("JavaScript", {"size": 800, "color": "#f1e05a"})],
        "updated": "fixture data"
    }


class ProfileVisualTests(unittest.TestCase):
    def test_city_svg_is_valid_and_contains_metrics(self):
        svg = GEN.city(fixture())
        root = ET.fromstring(svg)
        self.assertTrue(root.tag.endswith("svg"))
        self.assertIn("contribution-city", svg)
        self.assertIn("1,234", svg)
        self.assertIn("Python", svg)

    def test_fish_svg_is_valid_and_has_motion_route(self):
        svg = GEN.fish(fixture())
        root = ET.fromstring(svg)
        self.assertTrue(root.tag.endswith("svg"))
        self.assertIn('id="fish-route"', svg)
        self.assertIn("animateMotion", svg)
        self.assertIn("food dots", svg)

    def test_stats_svg_is_valid_and_has_expected_panels(self):
        svg = GEN.stats(fixture())
        root = ET.fromstring(svg)
        self.assertTrue(root.tag.endswith("svg"))
        for label in ("CONTRIBUTIONS", "COMMITS", "PULL REQUESTS", "ISSUES", "STARS", "PUBLIC REPOS"):
            self.assertIn(label, svg)


    def test_activity_has_only_aggregate_data(self):
        data = fixture()
        counts = [day["contributionCount"] for week in data["weeks"] for day in week["contributionDays"]]
        data["total"] = sum(counts)
        feed = GEN.activity(data)
        self.assertEqual(feed["counts"], counts)
        self.assertEqual(set(feed), {"counts", "start", "commits", "prs", "issues", "repos", "stars", "forks"})
        data["weeks"][0]["contributionDays"].pop(2)
        with self.assertRaises(ValueError):
            GEN.activity(data)

    def test_calendar_with_no_empty_days_or_one(self):
        data = fixture()
        for week in data["weeks"]:
            for day in week["contributionDays"]:
                day["contributionCount"] = 1
        self.assertNotIn("animateMotion", GEN.fish(data))
        data["weeks"][0]["contributionDays"][0]["contributionCount"] = 0
        ET.fromstring(GEN.fish(data))
        self.assertIn("animateMotion", GEN.fish(data))

if __name__ == "__main__":
    unittest.main()
