#!/usr/bin/env python3
"""
Smart Air Quality Monitoring System - Raspberry Pi Gateway
This script receives air quality data from the Arduino, displays it on an LCD,
and sends it to the ThingSpeak cloud platform for remote monitoring and analysis.
"""

import serial
import time
import requests
import json
from datetime import datetime
from smbus2 import SMBus
from lcd.lcd_16x2_i2c import lcd_16x2_i2c

# Configuration
ARDUINO_PORT = '/dev/ttyUSB0'  # Serial port for Arduino connection
ARDUINO_BAUD = 9600            # Baud rate for Arduino communication
THINGSPEAK_API_KEY = '9f8a7c6d5e4b3a2f1d0c9b8a7e6f5d4c'  # Replace with your ThingSpeak API key
THINGSPEAK_URL = 'https://api.thingspeak.com/update'
LCD_ADDRESS = 0x27             # I2C address for Grove LCD
UPDATE_INTERVAL = 5            # Seconds between data updates

# Initialize LCD display
try:
    bus = SMBus(1)
    lcd = lcd_16x2_i2c(bus, LCD_ADDRESS)
    lcd.backlight(1)
    print("LCD initialized successfully")
except Exception as e:
    print(f"Warning: Could not initialize LCD: {e}")
    lcd = None

# Initialize serial connection with Arduino
try:
    arduino = serial.Serial(ARDUINO_PORT, ARDUINO_BAUD, timeout=1)
    time.sleep(2)  # Wait for Arduino to initialize
    print("Connected to Arduino successfully")
except Exception as e:
    print(f"Error: Could not connect to Arduino: {e}")
    exit(1)

# Data storage
current_data = {
    'temperature': 0,
    'humidity': 0,
    'air_quality': 0,
    'buzzer_active': False,
    'timestamp': datetime.now()
}

def parse_arduino_data(data_string):
    """
    Parse data received from Arduino
    Expected format: TEMP:XX.XX,HUM:XX.XX,AQ:XXXX,BUZZ:X
    """
    try:
        parts = data_string.strip().split(',')
        parsed_data = {}
        
        for part in parts:
            if ':' in part:
                key, value = part.split(':')
                if key == 'TEMP':
                    parsed_data['temperature'] = float(value)
                elif key == 'HUM':
                    parsed_data['humidity'] = float(value)
                elif key == 'AQ':
                    parsed_data['air_quality'] = int(value)
                elif key == 'BUZZ':
                    parsed_data['buzzer_active'] = bool(int(value))
        
        return parsed_data
    except Exception as e:
        print(f"Error parsing data: {e}")
        return None

def update_lcd_display(data):
    """
    Update the Grove LCD display with current sensor readings
    """
    if lcd is None:
        return
    
    try:
        # Clear the display
        lcd.clear()
        
        # Display air quality on first line
        air_quality_status = "POOR" if data['buzzer_active'] else "GOOD"
        line1 = f"AQ:{data['air_quality']} {air_quality_status}"
        
        # Display temperature and humidity on second line
        line2 = f"T:{data['temperature']:.1f}C H:{data['humidity']:.0f}%"
        
        # Write to LCD
        lcd.write_string(line1)
        lcd.write_string(line2, line=2)
        
        print(f"LCD Updated: {line1} | {line2}")
    except Exception as e:
        print(f"Error updating LCD: {e}")

def send_to_thingspeak(data):
    """
    Send sensor data to ThingSpeak cloud platform
    """
    try:
        payload = {
            'api_key': THINGSPEAK_API_KEY,
            'field1': data['air_quality'],      # Air Quality Level
            'field2': data['temperature'],      # Temperature
            'field3': data['humidity'],         # Humidity
            'field4': 1 if data['buzzer_active'] else 0  # Buzzer Status
        }
        
        response = requests.get(THINGSPEAK_URL, params=payload, timeout=5)
        
        if response.status_code == 200:
            print(f"Data sent to ThingSpeak successfully. Entry ID: {response.text}")
            return True
        else:
            print(f"Error sending to ThingSpeak: HTTP {response.status_code}")
            return False
    except Exception as e:
        print(f"Error communicating with ThingSpeak: {e}")
        return False

def log_data_to_file(data):
    """
    Log sensor data to a local file for historical analysis
    """
    try:
        with open('/home/pi/air_quality_log.csv', 'a') as f:
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            log_entry = f"{timestamp},{data['air_quality']},{data['temperature']},{data['humidity']},{data['buzzer_active']}\n"
            f.write(log_entry)
    except Exception as e:
        print(f"Error logging data: {e}")

def main():
    """
    Main loop: continuously read from Arduino, update display, and send to cloud
    """
    print("Air Quality Monitoring System started")
    print("Waiting for data from Arduino...")
    
    last_thingspeak_update = time.time()
    
    try:
        while True:
            # Read data from Arduino
            if arduino.in_waiting > 0:
                try:
                    data_string = arduino.readline().decode('utf-8')
                    print(f"Received from Arduino: {data_string.strip()}")
                    
                    # Parse the data
                    parsed_data = parse_arduino_data(data_string)
                    
                    if parsed_data:
                        # Update current data
                        current_data.update(parsed_data)
                        current_data['timestamp'] = datetime.now()
                        
                        # Update LCD display immediately
                        update_lcd_display(current_data)
                        
                        # Log data locally
                        log_data_to_file(current_data)
                        
                        # Send to ThingSpeak at regular intervals
                        if time.time() - last_thingspeak_update >= UPDATE_INTERVAL:
                            if send_to_thingspeak(current_data):
                                last_thingspeak_update = time.time()
                
                except Exception as e:
                    print(f"Error processing Arduino data: {e}")
            
            time.sleep(0.1)  # Small delay to prevent CPU spinning
    
    except KeyboardInterrupt:
        print("\nShutting down...")
    finally:
        arduino.close()
        if lcd:
            lcd.backlight(0)
        print("Connection closed")

if __name__ == "__main__":
    main()
