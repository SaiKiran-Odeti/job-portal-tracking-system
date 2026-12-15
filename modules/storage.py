"""JSON file persistence. Knows nothing about business rules."""
import json
import os


class Storage:
    def __init__(self, folder="data"):
        self.folder = folder
        os.makedirs(folder, exist_ok=True)

    def _path(self, name):
        return os.path.join(self.folder, name)

    def load(self, name):
        """Return a list of dicts. Missing/empty file -> []. Corrupt file is kept as .corrupt."""
        path = self._path(name)
        try:
            with open(path, "r", encoding="utf-8") as f:
                content = f.read().strip()
            if not content:
                return []
            data = json.loads(content)
            if not isinstance(data, list):
                raise ValueError("Top-level JSON must be a list.")
            return data
        except FileNotFoundError:
            return []
        except (json.JSONDecodeError, ValueError):
            backup = path + ".corrupt"
            os.replace(path, backup)
            print(f"Warning: {name} was corrupted. Saved as {backup}; starting empty.")
            return []

    def save(self, name, records):
        """Write to a temp file first, then replace, so a crash can't half-write data."""
        path = self._path(name)
        temp = path + ".tmp"
        with open(temp, "w", encoding="utf-8") as f:
            json.dump(records, f, indent=2)
        os.replace(temp, path)
