# Handles only GPIO & relay logic
import RPi.GPIO as GPIO

RELAY_PIN = 17        # BCM pin number
RELAY_ACTIVE_LOW = True  # Most relay modules are active LOW

class DoorRelay:
    def __init__(self):
        GPIO.setmode(GPIO.BCM)
        GPIO.setwarnings(False)
        GPIO.setup(RELAY_PIN, GPIO.OUT)

        # Default state: Door CLOSED
        self.close_door()

    def open_door(self):
        if RELAY_ACTIVE_LOW:
            GPIO.output(RELAY_PIN, GPIO.LOW)
        else:
            GPIO.output(RELAY_PIN, GPIO.HIGH)

    def close_door(self):
        if RELAY_ACTIVE_LOW:
            GPIO.output(RELAY_PIN, GPIO.HIGH)
        else:
            GPIO.output(RELAY_PIN, GPIO.LOW)

    def get_status(self):
        state = GPIO.input(RELAY_PIN)
        if RELAY_ACTIVE_LOW:
            return "OPEN" if state == GPIO.LOW else "CLOSED"
        return "OPEN" if state == GPIO.HIGH else "CLOSED"

    def cleanup(self):
        GPIO.cleanup()
