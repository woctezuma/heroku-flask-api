import os

from app import app


def debug_enabled() -> bool:
    return os.getenv("FLASK_DEBUG", "").strip().lower() in {"1", "true", "yes", "on"}


if __name__ == "__main__":
    app.run(debug=debug_enabled())
