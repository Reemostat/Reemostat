"""Check exact counts, failure preservation, and streak boundary behavior."""
import sys
import unittest
from datetime import date, timedelta
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from fetch_contributions import parse_calendar, statistics, build_payload


class CalendarTests(unittest.TestCase):
    def test_tooltip_counts_are_exact(self):
        html = '''<td id="a" data-date="2026-09-01" data-level="4"></td>
        <tool-tip for="a">1,234 contributions on September 1st.</tool-tip>
        <td id="b" data-date="2026-09-02" data-level="0"></td>
        <tool-tip for="b">No contributions on September 2nd.</tool-tip>'''
        self.assertEqual([d['count'] for d in parse_calendar(html)], [1234, 0])

    def test_legacy_count(self):
        self.assertEqual(parse_calendar('<rect data-date="2026-09-01" data-level="2" data-count="9"/>')[0]['count'], 9)

    def test_unknown_count_is_not_assumed_zero(self):
        with self.assertRaises(ValueError):
            parse_calendar('<td data-date="2026-09-01" data-level="0"></td>')

    def test_partial_calendar_rejected(self):
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            build_payload('<td data-date="2026-09-03" data-level="0" data-count="0"></td>', 'Example', date(2026, 9, 3))

    def test_full_year_and_future_cells(self):
        end = date(2026, 9, 3)
        start = end - timedelta(days=364)
        html = ''.join(f'<td data-date="{start+timedelta(days=i)}" data-level="1" data-count="2"></td>' for i in range(368))
        data = build_payload(html, 'Example', end)
        self.assertEqual(data['stats']['total'], 730)
        self.assertEqual(len(data['days']), 365)

    def test_today_zero_keeps_yesterday_streak(self):
        days = [{'date': f'2026-09-0{i}', 'count': count} for i, count in enumerate([2, 1, 0], 1)]
        self.assertEqual(statistics(days, '2026-09-03')['current_streak'], 2)
        self.assertEqual(statistics(days, '2026-09-03')['longest_streak'], 2)
        self.assertEqual(statistics(days, '2026-09-04')['current_streak'], 0)

    def test_date_gap_breaks_streak(self):
        days = [{'date': '2026-09-01', 'count': 1}, {'date': '2026-09-03', 'count': 1}]
        self.assertEqual(statistics(days, '2026-09-03')['longest_streak'], 1)


if __name__ == '__main__':
    unittest.main()
