"""HighScore: remembers the best score in a small text file.

It only reads and writes the file. It does not draw anything (single
responsibility). The file path is passed in, so the game can use the real
file and the tests can use a temporary one (dependency injection).
"""


class HighScore:
    def __init__(self, path):
        self._path = path
        self._best = self._load()

    @property
    def best(self):
        return self._best

    def submit(self, score):
        # Returns True if this score is a new best (and saves it).
        if score <= self._best:
            return False
        self._best = score
        self._save()
        return True

    def _load(self):
        # A missing or broken file just means "no best score yet".
        try:
            with open(self._path) as file:
                return max(0, int(file.read().strip()))
        except (OSError, ValueError):
            return 0

    def _save(self):
        # If the file cannot be written, the game keeps going.
        try:
            with open(self._path, "w") as file:
                file.write(str(self._best))
        except OSError:
            pass