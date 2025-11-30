import time
import os
import datetime

# --- Communication Files ---
REQUEST_FILE = "time_request.txt"
RESPONSE_FILE = "time_response.txt"

def send_request(command):
    """Writes the command to the request file."""
    print(f"\nCLIENT: Sending request: '{command}'")
    
    # Clear the response file first
    if os.path.exists(RESPONSE_FILE):
        os.remove(RESPONSE_FILE)
        
    with open(REQUEST_FILE, "w") as f:
        f.write(command)

def receive_response():
    """Polls the response file for a reply."""
    # The microservice will take a moment to process and write the response
    for _ in range(10): # Check for up to 5 seconds
        if os.path.exists(RESPONSE_FILE):
            try:
                with open(RESPONSE_FILE, "r") as f:
                    response = f.read().strip()
                    if response:
                        print(f"CLIENT: Response received: {response}")
                        return response
            except:
                pass # File might be briefly locked
        time.sleep(0.5)
        
    print("CLIENT: Error - Timeout waiting for microservice response.")
    return None

def test_get_utc():
    """Tests User Story 1: Get Current Time."""
    send_request("GET_UTC")
    receive_response()

def test_convert_timezone(utc_time_str, target_tz):
    """Tests User Story 2: Convert Time Zone."""
    command = f"CONVERT: {utc_time_str}|{target_tz}"
    send_request(command)
    receive_response()

if __name__ == "__main__":
    
    print("--- Time Microservice Test Start ---")
    
    # 1. Test User Story 1: Get current time (UTC)
    test_get_utc()

    # 2. Test User Story 2: Convert a known time (e.g., 2025-12-25 10:00:00+00:00 is Christmas morning UTC)
    # We will convert it to Los Angeles time (PST is -8)
    # Expected result: 2025-12-25 02:00:00-08:00
    test_convert_timezone(
        utc_time_str="2025-12-25T10:00:00+00:00", 
        target_tz="America/Los_Angeles"
    )

    # 3. Test edge case: Invalid command
    send_request("BAD_COMMAND")
    receive_response()

    # 4. Cleanup
    if os.path.exists(REQUEST_FILE):
        os.remove(REQUEST_FILE)
    print("--- Test Complete ---")