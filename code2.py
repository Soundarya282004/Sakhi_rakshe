code 2

import os
import time
import serial
import pynmea2
import requests
from gtts import gTTS
import RPi.GPIO as GPIO
import speech_recognition as sr

ser = serial.Serial('/dev/serial0', baudrate=9600, timeout=1)
# GSM and GPS serial communication
GSM_PORT = "/dev/ttyS0"  # Replace with your GSM module's port
GPS_PORT = '/dev/serial0'  # Update with the correct port

# Replace with your GPS module's port
gsm = serial.Serial(GSM_PORT, baudrate=9600, timeout=1)
gps = serial.Serial(GPS_PORT, baudrate=9600, timeout=1)

# Phone numbers to call
PHONE_NUMBERS = ["+919591754928"]

def activate_siren():
    os.system("cvlc --play-and-exit /home/soundarya/project1/alarm.mp3 || echo 'Error: Alarm playback failed'")
    time.sleep(5)
    
# Function to convert text to speech and play it
def speak_text(text):
    tts = gTTS(text, lang="en")
    tts.save("location.mp3")
    os.system("mpg321 location.mp3")  # Use mpg321 or another player to play audio

def make_calls():
    # for number in PHONE_NUMBERS:
        send_at('AT')
        send_at('AT+CSCS="GSM"')  # Set text mode
        send_at(f'ATD{PHONE_NUMBERS};')
        print("Calling...")
        
def check_call_status():
    """Wait for call status"""
    print("Waiting for call status...")
    while True:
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

def send_at(command, wait=1):
    gsm.write((command + '\r').encode())
    time.sleep(wait)
    response = gsm.read(gsm.in_waiting).decode()
    print(f">>> {command}\n{response}")
    return response

def play_tts(message):
    print(f"Playing TTS: {message}")
    os.system(f'espeak "{message}" --stdout | aplay')

def hang_up():
    send_at('ATH')

def send_location():
    # The message you want to send
    message = "Hello, This is Soundarya,how are you?"
    
    # Set the GSM module to SMS mode
    gsm.write('AT+CMGF=1\r'.encode())  # Set SMS mode to text
    time.sleep(1)
    
    # Loop over each phone number in the list
    for number in PHONE_NUMBERS:
        # Set the recipient phone number
        gsm.write(f'AT+CMGS="{number}"\r'.encode())  
        time.sleep(1)
        
        # Send the message followed by Ctrl+Z (0x1A) to indicate end of message
        gsm.write((message + "\x1A").encode())
        time.sleep(3)  # Wait for the message to be sent

        print(f"Message sent to {number}")

def listen_for_help():
    recognizer = sr.Recognizer()
    mic = sr.Microphone()
    help_count = 0
    while True:
        try:
            with mic as source:
                recognizer.adjust_for_ambient_noise(source)
                print("Listening...")
                audio = recognizer.listen(source)
                text = recognizer.recognize_google(audio)
                if "help" in text.lower():
                    help_count += 1
                    print(f"Detected 'help' {help_count} times")
                if help_count >= 3:
                    print("Activating emergency protocol...")
                    # Step 2
                    activate_siren()
                    # Step 3
                    try:
                        make_calls()
                        # Step 4
                        status = check_call_status()

                        if status == "connected":
                        # Give a short delay before speaking
                            time.sleep(2)
                            play_tts("Hello! This is a test call from Raspberry Pi and GSM module. Have a great day!")
                            # Optional: Wait before hanging up
                            time.sleep(5)
                            hang_up()
                        else:
                            print("Call was not successful.")
                    except KeyboardInterrupt:
                         print("Interrupted. Hanging up...")
                         hang_up()
                    # Step 5
                    send_location()
                    help_count = 0
        except sr.UnknownValueError:
            pass
        except Exception as e:
            print(f"Error: {e}")

# Main function
if __name__ == "__main__":
    try:
        print("Starting emergency response system...")
        # Step 1
        listen_for_help()
    except KeyboardInterrupt:
        print("Exiting...")
        GPIO.cleanup()
    finally:
        GPIO.cleanup()
        gsm.close()
        gps.close()
