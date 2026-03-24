"""Credentials configuration for Domo API."""
import os
from pathlib import Path

import yaml


class DomoCredentialsError(Exception):
    pass


def load_credentials() -> dict:
    """Load Domo credentials from YAML file specified in DOMO_API_CREDENTIALS env var.

    Expected YAML format:
        base_url: https://your-instance.domo.com/api/
        developer_token: your-developer-token

    Returns:
        dict with base_url, developer_token keys

    Raises:
        DomoCredentialsError: if env var not set or file not found/invalid
    """
    cred_path = os.environ.get("DOMO_API_CREDENTIALS")

    if not cred_path:
        raise DomoCredentialsError(
            "DOMO_API_CREDENTIALS environment variable not set. "
            "Please set it to the path of your credentials YAML file."
        )

    path = Path(cred_path)

    if not path.exists():
        raise DomoCredentialsError(f"Credentials file not found: {cred_path}")

    if not path.is_file():
        raise DomoCredentialsError(f"Credentials path is not a file: {cred_path}")

    try:
        with open(path) as f:
            creds = yaml.safe_load(f)
    except yaml.YAMLError as e:
        raise DomoCredentialsError(f"Invalid YAML in credentials file: {e}")

    if not creds:
        raise DomoCredentialsError("Credentials file is empty")

    required = ["developer_token"]
    missing = [key for key in required if not creds.get(key)]

    if missing:
        raise DomoCredentialsError(f"Missing required fields: {', '.join(missing)}")

    if not creds.get("base_url"):
        raise DomoCredentialsError("Missing required field: base_url")

    return {
        "base_url": creds["base_url"],
        "developer_token": creds["developer_token"],
    }
