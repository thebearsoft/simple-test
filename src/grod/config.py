"""Credentials configuration for Domo API."""
import os
from pathlib import Path

import yaml


class DomoCredentialsError(Exception):
    pass


def load_credentials() -> dict:
    """Load Domo credentials from YAML file specified in DOMO_API_CREDENTIALS env var.
    
    Expected YAML format:
        client_id: your-client-id
        client_secret: your-client-secret
        api_host: api.domo.com  # optional, defaults to api.domo.com
    
    Returns:
        dict with client_id, client_secret, api_host keys
    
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

    required = ["client_id", "client_secret"]
    missing = [key for key in required if not creds.get(key)]

    if missing:
        raise DomoCredentialsError(f"Missing required fields: {', '.join(missing)}")

    return {
        "client_id": creds["client_id"],
        "client_secret": creds["client_secret"],
        "api_host": creds.get("api_host", "api.domo.com"),
    }
