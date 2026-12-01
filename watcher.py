import json
import os
from datetime import datetime

import requests

TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]

URL = "https://example.com"
PHRASE = "Example Domain"
STATE_FILE = "state.json"


def log(text):
    print(datetime.now().strftime("%Y-%m-%d %H:%M"), text)


def send_message(text):
    api = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    try:
        requests.post(api, data={"chat_id": CHAT_ID, "text": text}, timeout=10)
    except requests.RequestException as e:
        log(f"Could not send Telegram message: {e}")


def check_page():
    """Returns (found, error). Exactly one of them is None."""
    try:
        response = requests.get(URL, timeout=10)
    except requests.RequestException as e:
        return None, f"Network problem: {e}"
    if response.status_code != 200:
        return None, f"Site answered with status {response.status_code}"
    return PHRASE in response.text, None


def load_state():
    state = {"found": False, "failing": False, "last_heartbeat": ""}
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE) as f:
            state.update(json.load(f))
    return state


def save_state(state):
    with open(STATE_FILE, "w") as f:
        json.dump(state, f)


found, error = check_page()
state = load_state()

if error:
    log(f"Error: {error}")
    if not state["failing"]:
        send_message(f"Checker problem: {error}")
    state["failing"] = True
else:
    if state["failing"]:
        send_message("Checker is working again")
    if found and not state["found"]:
        send_message(f"Found '{PHRASE}' on {URL}")
        log("Alert sent")
    else:
        log("No change")
    state["found"] = found
    state["failing"] = False

today = datetime.now().strftime("%Y-%m-%d")
if state["last_heartbeat"] != today:
    status = f"problem: {error}" if error else "OK"
    send_message(f"Heartbeat: still running. Status: {status}")
    state["last_heartbeat"] = today

save_state(state)