import os
from pathlib import Path

import requests
from dotenv import load_dotenv

# Load environment variables from the project root
PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")

BASE_URL = os.getenv("ITAMBOX_BASE_URL", "").rstrip("/")
API_TOKEN = os.getenv("ITAMBOX_API_TOKEN", "")


def get_all_assets():
    """Retrieve all asset records from ITAMbox using pagination."""

    if not BASE_URL or not API_TOKEN:
        raise ValueError("ITAMbox configuration is missing in .env")

    url = f"{BASE_URL}/api/assets/assets/"

    headers = {
        "Authorization": f"Token {API_TOKEN}",
        "Accept": "application/json",
    }

    all_assets = []

    while url:
        response = requests.get(
            url,
            headers=headers,
            timeout=30
        )

        response.raise_for_status()

        data = response.json()

        all_assets.extend(data.get("results", []))
        url = data.get("next")

    return all_assets


if __name__ == "__main__":
    try:
        assets = get_all_assets()

        print("ITAMbox API connection successful!")
        print(f"Total assets retrieved: {len(assets)}")

        for asset in assets[:5]:
            print(
                f"ID: {asset.get('id')} | "
                f"Name: {asset.get('name')} | "
                f"Status: {asset.get('status', {}).get('name', 'Unknown')}"
            )

    except requests.exceptions.RequestException as error:
        print(f"ITAMbox API request failed: {error}")

    except (ValueError, KeyError) as error:
        print(f"Configuration or data error: {error}")