from trading_ig import IGService
import keyring
import json

# Service for keyring module
SERVICE = "trading_bot"

class config(object):
    # Open preferences
    with open("preferences.json", "r") as f:
        preferences = json.load(f)
    
    # Attempt to create ig service/session
    try:
        ig_service = IGService(preferences["username"],
                           keyring.get_password(SERVICE, "password"),
                           keyring.get_password(SERVICE, "api_key"),
                           preferences["account_type"])
        
        ig_service.create_session()
    except Exception as e:
        print("Error with creating session", e)

    # Define initial trade size
    TRADE_SIZE = preferences["trade_size"]


def updateIGService(user, _pass, key, type):
    try:
        # Attempt tp create new ig service/session
        config.ig_service = IGService(user, _pass, key, type)
        config.ig_service.create_session()

    except Exception as e:
        # Handle error
        return e
    
    else:
        # Update details to ensure persistance
        keyring.set_password(SERVICE, "password", _pass)
        keyring.set_password(SERVICE, "api_key", key)

        updatePreference("username", user)
        updatePreference("account_type", type)


def updateTradeSize(new_size):
    # Update local trade size and ensure persistance
    config.TRADE_SIZE = new_size
    updatePreference("trade_size", new_size)

def updatePreference(key, value):   # Utilitity function to update json with desired values
    with open("preferences.json", "r") as f:
            preferences = json.load(f)

    preferences[key] = value

    with open("preferences.json", "w") as f:
        json.dump(preferences, f, indent=4)

