
import json
from pathlib import Path


# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Database directory
DB_DIR = BASE_DIR / "db"


def initialize_storage():
    """Create the db folder and required JSON files."""

    DB_DIR.mkdir(parents=True, exist_ok=True)

    default_files = [
        "users.json",
        "teams.json",
        "boards.json",
        "tasks.json"
    ]

    for filename in default_files:
        file_path = DB_DIR / filename

        if not file_path.exists():
            file_path.write_text("[]", encoding="utf-8")


def load_data(filename):
    """Read records from a JSON file."""

    initialize_storage()

    file_path = DB_DIR / filename

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, list):
            raise ValueError(f"{filename} must contain a JSON list")

        return data

    except json.JSONDecodeError as error:
        raise ValueError(f"Invalid JSON in {filename}") from error


def save_data(filename, data):
    """Save records into a JSON file safely."""

    initialize_storage()

    file_path = DB_DIR / filename
    temp_path = file_path.with_suffix(".tmp")

    with open(temp_path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)

    temp_path.replace(file_path)


def parse_request(request):
    """Convert incoming JSON string into Python dictionary."""

    try:
        data = json.loads(request)
    except (json.JSONDecodeError, TypeError) as error:
        raise ValueError("Invalid JSON request") from error

    if not isinstance(data, dict):
        raise ValueError("Request must be a JSON object")

    return data


def to_json(data):
    """Convert Python data into JSON string."""

    return json.dumps(data, indent=4)
