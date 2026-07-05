import requests
import hashlib
import time
from bs4 import BeautifulSoup

# --- CONFIGURATION ---
PISTAR_URL = "http://192.168.7.239"  # Replace with your Pi-Star IP
CHECK_INTERVAL = 60                 # Seconds between checks
PUSHOVER_USER_KEY = "uqddw47uwbwo4bpn4zx3dki61n6yz8"
PUSHOVER_API_TOKEN = "a666wfpog7qmk3jj6rugph8t2hjh66"

def send_notification(message):
    """Sends a push notification to all devices via Pushover."""
    payload = {
        "token": PUSHOVER_API_TOKEN,
        "user": PUSHOVER_USER_KEY,
        "message": message,
        "title": "Pi-Star Alert",
        "priority": 1  # High priority bypasses quiet hours
    }
    try:
        requests.post("https://api.pushover.net/1/messages.json", data=payload)
        print("Notification sent!")
    except Exception as e:
        print(f"Failed to send notification: {e}")

def get_dashboard_hash():
    """Fetches the page and returns a unique hash of the content."""
    try:
        response = requests.get(PISTAR_URL, timeout=10)
        response.raise_for_status()
        
        # We use BeautifulSoup to target the main content area 
        # (prevents false alarms from changing clock/uptime strings)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Pi-Star dashboards usually have a 'last heard' table or status area
        # Target the 'main' container to ignore sidebar time-stamps if possible
        content = soup.find('div', {'id': 'content'}) or soup.find('body')
        
        return hashlib.md5(content.encode('utf-8')).hexdigest()
    except Exception as e:
        print(f"Error connecting to Pi-Star: {e}")
        return None

def monitor():
    print(f"Starting Pi-Star monitor for {PISTAR_URL}...")
    # Get initial state
    last_hash = get_dashboard_hash()
    
    if last_hash:
        print("Initial dashboard state captured. Monitoring for changes...")
    
    while True:
        time.sleep(CHECK_INTERVAL)
        current_hash = get_dashboard_hash()
        
        if current_hash and last_hash and current_hash != last_hash:
            print("Change detected!")
            send_notification(f"Pi-Star Dashboard at {PISTAR_URL} has changed.")
            last_hash = current_hash
        elif current_hash:
            last_hash = current_hash

if __name__ == "__main__":
    monitor()
