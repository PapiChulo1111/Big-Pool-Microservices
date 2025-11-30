import datetime
import time
import pytz
import os

# --- Communication Files ---
REQUEST_FILE = "time_request.txt"
RESPONSE_FILE = "time_response.txt"
LOG_FILE = "time_service.log"

def log_activity(message):
    """Log activity to the console and a file."""
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_message = f"[{timestamp}] {message}"
    print(log_message)
    with open(LOG_FILE, "a") as f:
        f.write(log_message + "\n")

def get_current_utc():
    """Returns the current time in ISO 8601 UTC format."""
    now_utc = datetime.datetime.now(pytz.utc)
    # Functional Requirement: Return in ISO 8601 UTC format
    return now_utc.isoformat()

def convert_timezone(utc_time_str, target_tz_name):
    """Converts a UTC time string to the target timezone."""
    try:
        # 1. Parse the UTC time string
        utc_time = datetime.datetime.fromisoformat(utc_time_str)
        # 2. Get the target timezone object
        target_tz = pytz.timezone(target_tz_name)
        # 3. Apply the timezone
        local_time = utc_time.astimezone(target_tz)
        # 4. Return the converted time
        return local_time.isoformat()
    except pytz.exceptions.UnknownTimeZoneError:
        return f"Error: Unknown timezone '{target_tz_name}'."
    except ValueError:
        return f"Error: Invalid time format '{utc_time_str}'."
    except Exception as e:
        return f"Error: {str(e)}"

def process_request(content):
    """
    Checks the request content to decide whether to get UTC time or convert timezone.
    """
    log_activity(f"Request received: {content}")
    
    # 1. Handle 'Get Current Time' request (User Story 1)
    if content.lower() == "get_utc":
        result = get_current_utc()
        
    # 2. Handle 'Convert Time Zone' request (User Story 2)
    # Expected format: "CONVERT: <UTC_Time_String>|<Target_Timezone>"
    elif content.upper().startswith("CONVERT:"):
        try:
            # --- FIX IS HERE ---
            # Extract the part of the string *after* "CONVERT:"
            data_part = content.split(":", 1)[-1].strip() 
            
            # Split the cleaned string by the pipe '|'
            parts = data_part.split('|')
            utc_time_str = parts[0].strip()
            target_tz_name = parts[1].strip()
            # --- FIX ENDS HERE ---

            result = convert_timezone(utc_time_str, target_tz_name)
        except IndexError:
            result = "Error: Conversion request format is incomplete. Use CONVERT: <UTC_TIME>|<TIMEZONE>"
        except Exception as e:
            result = f"Error processing CONVERT request: {e}"
            
    # 3. Handle unknown request
    else:
        result = "Error: Invalid command. Use 'GET_UTC' or 'CONVERT:...'."

    # Write the result to the response file
    with open(RESPONSE_FILE, "w") as f:
        f.write(result)
    
    log_activity(f"Response sent: {result}")

def monitor_requests():
    """
    Main loop to watch for requests in the file pipe.
    """
    # Clear response file on startup
    if os.path.exists(RESPONSE_FILE):
        os.remove(RESPONSE_FILE)
        
    log_activity("Time Service starting up. Monitoring requests...")
    
    # Simple polling loop to check for requests (better than watchdog for simplicity)
    last_content = None
    while True:
        if os.path.exists(REQUEST_FILE):
            try:
                with open(REQUEST_FILE, "r") as f:
                    content = f.read().strip()
                
                # Check if the file is new or has new content
                if content and content != last_content:
                    process_request(content)
                    last_content = content # Track the last processed request
                    
                    # CRITICAL: Delete or clear the request file after processing 
                    # to prevent continuous reprocessing.
                    with open(REQUEST_FILE, "w") as f:
                        f.write("") 
                    
            except Exception as e:
                log_activity(f"File reading error: {e}")
                
        time.sleep(0.5) # Check every half-second

if __name__ == "__main__":
    monitor_requests()