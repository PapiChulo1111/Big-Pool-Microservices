import time
import os

# --- Communication Files ---
REQUEST_FILE = "notification_request.txt"
RESPONSE_FILE = "notification_response.txt"

def send_request(level, title, body):
    """Writes the command to the request file."""
    # The microservice expects the format: <LEVEL>|<TITLE>|<BODY>
    command = f"{level}|{title}|{body}"
    print(f"\nCLIENT: Sending request: '{command}'")
    
    # Clear the response file first so we know we get a fresh response
    if os.path.exists(RESPONSE_FILE):
        os.remove(RESPONSE_FILE)
        
    # Write the request to the file pipe
    with open(REQUEST_FILE, "w") as f:
        f.write(command)

def receive_response():
    """Polls the response file for a reply."""
    # Check for up to 5 seconds for the microservice to process the request
    for _ in range(10): 
        if os.path.exists(RESPONSE_FILE):
            try:
                with open(RESPONSE_FILE, "r") as f:
                    response = f.read().strip()
                    if response:
                        print(f"CLIENT: Response received: {response}")
                        # Ensure the request file is cleared for the next test
                        if os.path.exists(REQUEST_FILE):
                             with open(REQUEST_FILE, "w") as rf:
                                 rf.write("")
                        return response
            except:
                pass # File might be briefly locked
        time.sleep(0.5)
        
    print("CLIENT: Error - Timeout waiting for microservice response.")
    return None

def test_notification(level, title, body):
    """Sends a notification request and checks the response."""
    send_request(level, title, body)
    receive_response()

if __name__ == "__main__":
    
    print("--- Notification Microservice Test Start ---")
    
    # 1. Test User Story 1: Success Message (INFO level) - Gamification Alert
    test_notification(
        "INFO",
        "Joke Saved - Consistency Goal!",
        "Awesome! Your new premise is logged. Keep writing like Samay Raina!"
    )

    # 2. Test User Story 2: Log Errors (ERROR level)
    test_notification(
        "ERROR",
        "Database Failure",
        "Could not save joke: 'College Debt' due to network issue."
    )

    # 3. Test edge case: Bad format (Service should log a Service Error)
    print("\nCLIENT: Testing bad format (Missing Body - should cause ERROR in service log)...")
    # FIX: Provides three arguments, with the BODY being empty, forcing the service logic to catch the malformed request.
    test_notification("BAD", "FORMAT", "")
    
    # 4. Cleanup
    if os.path.exists(REQUEST_FILE):
        os.remove(REQUEST_FILE)
    print("--- Test Complete ---")