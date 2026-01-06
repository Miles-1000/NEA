import keyring
import json

# Service for keyring module
SERVICE = "trading_bot"

keyring.set_password(SERVICE, "password", "")
keyring.set_password(SERVICE, "api_key", "")

preferences = {
    "trade_size": 0.04,
    "username": "",
    "account_type": ""
}

with open("preferences.json", "w") as f:
    json.dump(preferences, f, indent=4)