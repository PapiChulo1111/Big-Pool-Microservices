import datetime
import time
import os

# --- Communication Files ---
REQUEST_FILE = "notification_request.txt"
RESPONSE_FILE = "notification_response.txt"
NOTIFICATION_LOG = "notification_history.log"

def log_notification(title, body, level="INFO"):
    """
    Logs the notification to the console and the persistent log file.
    This fulfills both "Success Message" and "Log Errors" user stories.
    """
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_message = f"[{timestamp}] [{level}] {title}: {body}"
    
    # Print to console (for immediate feedback)
    print(log_message)
    
    # Write to persistent log file
    with open(NOTIFICATION_LOG, "a") as f:
        f.write(log_message + "\n")
    
    return "Notification logged successfully."

def process_request(content):
    """
    Parses the request to extract the title, body, and level (INFO or ERROR).
    Expected format: <LEVEL>|<TITLE>|<BODY>
    """
    # Clean up the string and split by the pipe. Use maxsplit=2 to ensure the body is the last part.
    parts = content.split('|', 2)
    
    if len(parts) < 3 or not parts[2].strip():
        # Fulfills the "Log errors" user story for invalid or empty body input
        result = log_notification(
            "Service Error",
            f"Invalid request format received. Requires LEVEL|TITLE|BODY. Received: {content}",
            level="ERROR"
        )
    else:
        level = parts[0].strip().upper()
        title = parts[1].strip()
        body = parts[2].strip()
        
        # Fulfills the "Success message" user story
        result = log_notification(title, body, level)
    
    # Write the result to the response file
    with open(RESPONSE_FILE, "w") as f:
        f.write(f"STATUS: {result}")
    
    # CRITICAL: Clear the request file after processing 
    with open(REQUEST_FILE, "w") as f:
        f.write("") 

def monitor_requests():
    """
    Main loop to watch for requests in the file pipe.
    """
    # Clear communication files on startup
    if os.path.exists(RESPONSE_FILE):
        os.remove(RESPONSE_FILE)
    
    print(f"Notification Service starting up. Monitoring {REQUEST_FILE}...")
    
    # Simple polling loop to check for requests
    last_content = None
    while True:
        if os.path.exists(REQUEST_FILE):
            try:
                with open(REQUEST_FILE, "r") as f:
                    content = f.read().strip()
                
                # Only process if content is new or file was empty
                if content and content != last_content:
                    process_request(content)
                    last_content = content 
                    
            except Exception as e:
                print(f"File reading error: {e}")
                
        time.sleep(0.5) # Check every half-second

if __name__ == "__main__":
    monitor_requests()