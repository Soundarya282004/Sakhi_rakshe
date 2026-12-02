import os
import time
import serial
import pynmea2
import requests
from gtts import gTTS
import RPi.GPIO as GPIO
import speech_recognition as sr


# GSM and GPS serial communication
GSM_PORT = "/dev/ttyS0"  # Replace with your GSM module's port
GPS_PORT = '/dev/serial0'  # Update with the correct port

  # Replace with your GPS module's port
gsm = serial.Serial(GSM_PORT, baudrate=9600, timeout=1)
gps = serial.Serial(GPS_PORT, baudrate=9600, timeout=1)


# Phone numbers to call
PHONE_NUMBERS = ["+918496814190"]

def activate_siren():
    os.system("cvlc --play-and-exit /home/soundarya/project1/alarm.mp3 || echo 'Error: Alarm playback failed'")
    time.sleep(5)
    
# Function to convert text to speech and play it
def speak_text(text):
    tts = gTTS(text, lang="en")
    tts.save("location.mp3")
    os.system("mpg321 location.mp3")  # Use mpg321 or another player to play audio

def make_calls():
    for number in PHONE_NUMBERS:
        gsm.write(f"ATD{number};\r".encode())
        time.sleep(20)  # Call duration
        
        # Wait for call pickup
        while True:
            response = gsm.readline().decode().strip()
            print(f"GSM Response: {response}")
            if "OK" in response:  # Check if the call is picked up
                print("Call picked up! Fetching location...")
                
                # Get GPS location and address
               # lat, lon = get_gps_location()
                #address = get_address(lat, lon)
                #print(f"Current Location: {address}")
                
                # Speak out the address
                speak_text(f"eHello, my current location is")
                
               # speak_text(f"hello hii")

                time.sleep(15)  # Wait to allow message to be heard
                break
        
        # End the call
        gsm.write("ATH\r".encode())  # End call
        time.sleep(2)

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
                    activate_siren()
                    make_calls()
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
        listen_for_help()
    except KeyboardInterrupt:
        print("Exiting...")
        GPIO.cleanup()
