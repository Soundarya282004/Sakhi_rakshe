import time

def check_call_status(timeout=30):
    """Wait for call status with timeout"""
    print("Waiting for call status...")
    start_time = time.time()  # record the start time

    while True:
        # Check if timeout exceeded
        if time.time() - start_time > timeout:
            print("Timeout reached. No call status received.")
            return "timeout"

        # Check if there is data from GSM module
        if ser.in_waiting:
            response = ser.readline().decode().strip()
            print(f"<<< {response}")

            if "NO CARRIER" in response:
                print("Call ended or failed.")
                return "ended"

            if "BUSY" in response:
                print("Line is busy.")
                return "busy"

            if "VOICE CALL: BEGIN" in response or "CONNECT" in response:
                print("Call connected!")
                return "connected"

        # Optional: Add small delay to prevent CPU overuse
        time.sleep(0.1)



def activate_siren():
    os.system("cvlc --play-and-exit --stop-time=5 /home/soundarya/project1/alarm.mp3 || echo 'Error: Alarm playback failed'")
