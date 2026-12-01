"""CSV repositories with header checking and atomic single-file replacement."""

import csv
import os
import tempfile

from exceptions import FileStorageError


class CsvRepository:
    def __init__(self, path, fieldnames):
        self.path = os.path.abspath(path)
        self.fieldnames = tuple(fieldnames)
        self.ensure_exists()

    def ensure_exists(self):
        try:
            os.makedirs(os.path.dirname(self.path), exist_ok=True)
            if not os.path.exists(self.path):
                with open(self.path, "w", encoding="utf-8", newline="") as stream:
                    csv.DictWriter(stream, fieldnames=self.fieldnames).writeheader()
        except OSError as exc:
            raise FileStorageError("Cannot initialize {}: {}".format(self.path, exc))

    def load(self):
        try:
            with open(self.path, "r", encoding="utf-8", newline="") as stream:
                reader = csv.DictReader(stream)
                if tuple(reader.fieldnames or ()) != self.fieldnames:
                    raise FileStorageError(
                        "Invalid CSV header in {}. Expected: {}".format(
                            self.path, ", ".join(self.fieldnames)
                        )
                    )
                rows = []
                for line_number, row in enumerate(reader, start=2):
                    if None in row or any(value is None for value in row.values()):
                        raise FileStorageError(
                            "Malformed CSV row at {}:{}.".format(self.path, line_number)
                        )
                    rows.append(row)
                return rows
        except FileStorageError:
            raise
        except (OSError, csv.Error, UnicodeError) as exc:
            raise FileStorageError("Cannot read {}: {}".format(self.path, exc))

    def save(self, rows):
        temporary_path = None
        try:
            directory = os.path.dirname(self.path)
            with tempfile.NamedTemporaryFile(
                "w", encoding="utf-8", newline="", dir=directory,
                delete=False, suffix=".tmp"
            ) as stream:
                temporary_path = stream.name
                writer = csv.DictWriter(stream, fieldnames=self.fieldnames)
                writer.writeheader()
                for row in rows:
                    writer.writerow({key: row.get(key, "") for key in self.fieldnames})
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary_path, self.path)
        except (OSError, csv.Error, UnicodeError) as exc:
            raise FileStorageError("Cannot save {}: {}".format(self.path, exc))
        finally:
            if temporary_path and os.path.exists(temporary_path):
                try:
                    os.remove(temporary_path)
                except OSError:
                    pass
