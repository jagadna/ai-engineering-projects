import hashlib
from pathlib import Path


def calculate_file_hash(file_path: str) -> str:

    sha256 = hashlib.sha256()

    path = Path(file_path)

    with path.open("rb") as file:

        while True:

            block = file.read(8192)

            if not block:
                break

            sha256.update(block)

    return sha256.hexdigest()