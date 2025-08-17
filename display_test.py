#!/usr/bin/env python3
import RPi.GPIO as GPIO
import time
import sys

# Pin definitions (from the C code)
RST_PIN = 17
DC_PIN = 25
CS_PIN = 8
BUSY_PIN = 24

def test_display_pins():
    try:
        GPIO.setmode(GPIO.BCM)
        GPIO.setwarnings(False)
        
        # Set up output pins
        GPIO.setup(RST_PIN, GPIO.OUT)
        GPIO.setup(DC_PIN, GPIO.OUT) 
        GPIO.setup(CS_PIN, GPIO.OUT)
        
        # Set up input pin
        GPIO.setup(BUSY_PIN, GPIO.IN)
        
        print('Pin setup complete')
        print(f'Initial BUSY pin state: {GPIO.input(BUSY_PIN)}')
        
        # Reset sequence
        print('Performing reset...')
        GPIO.output(RST_PIN, GPIO.LOW)
        time.sleep(0.2)
        GPIO.output(RST_PIN, GPIO.HIGH)
        time.sleep(0.2)
        
        print(f'BUSY pin after reset: {GPIO.input(BUSY_PIN)}')
        
        # Test for 5 seconds
        print('Monitoring BUSY pin for 5 seconds...')
        for i in range(50):
            busy_state = GPIO.input(BUSY_PIN)
            print(f'BUSY pin state {i}: {busy_state}')
            if i > 0 and i % 10 == 0:
                print('Still monitoring...')
            time.sleep(0.1)
            
    except Exception as e:
        print(f'Error: {e}')
        import traceback
        traceback.print_exc()
    finally:
        GPIO.cleanup()
        print('GPIO cleanup completed')

if __name__ == '__main__':
    test_display_pins()
