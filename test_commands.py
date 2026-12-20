import unittest
from unittest.mock import patch
from commands import plan, run


class Commands(unittest.TestCase):
    def test_polite(self):
        self.assertEqual(plan("Hey ADI, please OPEN Calculator."), ("app", "calculator"))

    def test_folders(self):
        self.assertEqual(plan("Open downloads"), ("folder", "Downloads"))
        self.assertEqual(plan("Open ../Downloads")[0], "unknown")

    def test_web_encoding(self):
        self.assertEqual(plan("Search for C++ & ML"), ("web", "https://www.google.com/search?q=C%2B%2B+%26+ML"))

    def test_site(self):
        self.assertEqual(plan("Open Git Hub"), ("web", "https://github.com/"))

    def test_unknown(self):
        for phrase in ("open powershell", "open calc & dir", "delete all", "search for", ""):
            self.assertEqual(plan(phrase)[0], "unknown")

    def test_clock(self):
        self.assertIn("Today", run(*plan("What day is it?")))
        self.assertIn("It is", run(*plan("What time is it?")))

    @patch.dict("os.environ", SystemRoot="Windows")
    @patch("commands.subprocess.Popen")
    def test_launch(self, launch):
        run(*plan("open notepad"))
        self.assertTrue(launch.call_args.args[0][0].endswith("notepad.exe"))

    @patch("commands.webbrowser.open", return_value=False)
    def test_browser_failure(self, browser):
        self.assertIn("Could not", run(*plan("open google")))
