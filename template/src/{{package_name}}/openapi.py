"""Prints the API description that the web client is generated from: `make client`."""

import json

from .main import create_app
from .settings import Settings

if __name__ == "__main__":
    settings = Settings.model_validate({"database_url": "unused", "secret_key": "unused" * 6})
    print(json.dumps(create_app(settings).openapi(), indent=2))
