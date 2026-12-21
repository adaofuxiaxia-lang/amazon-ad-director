import json
import unittest
from pathlib import Path
from director import render


class TestBrief(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(Path(__file__).with_name("example.json").read_text(encoding="utf8"))
        self.first, _, self.shot = self.data["items"]

    def test_order_skip_and_copy(self):
        self.first["copy"] = "50% Cotton\nA & B"
        result = render(self.data)
        self.assertTrue(result.startswith("A+ 01\n"))
        self.assertNotIn("02", result)
        self.assertIn(self.first["copy"], result)
        self.assertEqual(result.count(self.data["style"]), 2)

    def test_clock(self):
        self.data["items"].append(dict(self.shot, id="S2", seconds=0.1))
        self.data["total_seconds"] = 2.6
        self.assertIn("[2.5–2.6s]", render(self.data))

    def test_invalid_inputs(self):
        for patch in ({"kind": "main"}, {"size": "0x40"}, {"id": "S1"},
                      {"reference": ""}, {"lock": None}, {"kind": "unknown"}):
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                render(dict(self.data, items=[{**self.first, **patch}, self.shot]))

    def test_bad_duration(self):
        for n in (0, -1, 2.4, None):
            with self.subTest(seconds=n), self.assertRaises(ValueError):
                render(dict(self.data, total_seconds=n))

    def test_only_edit(self):
        text = render({"style": "柔光", "items": [dict(self.first, kind="edit")]})
        self.assertIn("只修改", text)
        self.assertNotIn("运镜", text)
