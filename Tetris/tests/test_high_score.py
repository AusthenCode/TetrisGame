import os
import tempfile
import unittest
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from high_score import HighScore


class TestHighScore(unittest.TestCase):
    def setUp(self):
        # Each test gets its own temporary folder, so the real file is never touched.
        self.folder = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.folder.name, "high_score.txt")

    def tearDown(self):
        self.folder.cleanup()

    def test_no_file_means_best_is_zero(self):
        self.assertEqual(HighScore(self.path).best, 0)

    def test_higher_score_is_a_new_best(self):
        high_score = HighScore(self.path)
        self.assertTrue(high_score.submit(9))
        self.assertEqual(high_score.best, 9)

    def test_lower_or_equal_score_is_not_a_new_best(self):
        high_score = HighScore(self.path)
        high_score.submit(9)
        self.assertFalse(high_score.submit(4))
        self.assertFalse(high_score.submit(9))
        self.assertEqual(high_score.best, 9)

    def test_best_is_saved_after_closing_the_game(self):
        HighScore(self.path).submit(12)
        self.assertEqual(HighScore(self.path).best, 12)

    def test_broken_file_means_best_is_zero(self):
        with open(self.path, "w") as file:
            file.write("not a number")
        self.assertEqual(HighScore(self.path).best, 0)

    def test_cannot_save_does_not_crash(self):
        # A folder that does not exist cannot be written to.
        bad_path = os.path.join(self.folder.name, "missing_folder", "high_score.txt")
        high_score = HighScore(bad_path)
        self.assertTrue(high_score.submit(5))
        self.assertEqual(high_score.best, 5)


if __name__ == "__main__":
    unittest.main()