Air Quality Monitoring System - Implementation and Integration Guide

Overview

This guide provides step-by-step instructions for setting up, deploying, and using the Smart Air Quality Monitoring System. The system consists of three main components: an Arduino sensor node, a Raspberry Pi edge gateway, and the ThingSpeak cloud platform.

System Architecture

Plain Text


┌─────────────────────────────────────────────────────────────┐
│                    CLOUD LAYER                              │
│              ThingSpeak Analytics Platform                  │
│         (Data Storage, Visualization, Analysis)             │
└──────────────────────────┬──────────────────────────────────┘
                           │
                    HTTP/HTTPS API
                           │
┌──────────────────────────┴──────────────────────────────────┐
│                  EDGE LAYER                                 │
│         Raspberry Pi 4 (Gateway & Local Display)            │
│  - Receives data from Arduino via Serial                    │
│  - Displays data on Grove LCD                               │
│  - Forwards data to ThingSpeak                              │
└──────────────────────────┬──────────────────────────────────┘
                           │
                    Serial Communication
                           │
┌──────────────────────────┴──────────────────────────────────┐
│                SENSOR LAYER                                 │
│            Arduino Uno (Sensor Node)                        │
│  - MQ-9 Gas Sensor (Air Quality)                            │
│  - DHT11 (Temperature & Humidity)                           │
│  - Buzzer (Local Alert)                                     │
└─────────────────────────────────────────────────────────────┘


Hardware Setup

Components Required

1.
Arduino Uno - Microcontroller for sensor data acquisition

2.
Raspberry Pi 4 - Edge gateway for local processing

3.
MQ-9 Gas Sensor - Detects flammable gases and carbon monoxide

4.
DHT11 Sensor - Temperature and humidity sensor

5.
Grove 16x2 LCD Display - I2C connected local display

6.
Piezo Buzzer - Audio alert for threshold exceedance

7.
Jumper Wires - For circuit connections

8.
Breadboard - For prototyping

9.
USB Cable - For Arduino programming and power

10.
Power Supply - 5V for Raspberry Pi

Wiring Instructions

Arduino Connections

Arduino Pin
Component
Connection
A0
MQ-9 Sensor
Analog Output
Pin 2
DHT11
Data Pin
Pin 3
Buzzer
Positive Terminal
GND
All Components
Ground
5V
All Components
Power




Raspberry Pi Connections

GPIO Pin
Component
Connection
GPIO 2 (SDA)
LCD
SDA (I2C Data)
GPIO 3 (SCL)
LCD
SCL (I2C Clock)
GND
LCD
Ground
5V
LCD
Power




Serial Connection (Arduino to Raspberry Pi)

Arduino
Raspberry Pi
TX (Pin 1)
RX (GPIO 15)
RX (Pin 0)
TX (GPIO 14)
GND
GND




Software Setup

Arduino Setup

1.
Install Arduino IDE

•
Download from https://www.arduino.cc/en/software

•
Install on your computer



2.
Install Required Libraries

•
Open Arduino IDE

•
Go to Sketch → Include Library → Manage Libraries

•
Search for and install:

•
DHT sensor library by Adafruit

•
Adafruit Unified Sensor





3.
Upload the Firmware

•
Connect Arduino to computer via USB

•
Open air_quality_arduino.ino

•
Select Board: Arduino Uno

•
Select Port: COM3 (or appropriate port )

•
Click Upload



4.
Verify Operation

•
Open Serial Monitor (Tools → Serial Monitor)

•
Set baud rate to 9600

•
You should see sensor readings every 2 seconds



Raspberry Pi Setup

1.
Install Operating System

•
Download Raspberry Pi OS from https://www.raspberrypi.com/software/

•
Flash to microSD card using Raspberry Pi Imager

•
Insert microSD into Raspberry Pi



2.
Initial Configuration

Bash


sudo raspi-config
# Enable I2C: Interfacing Options → I2C → Yes
# Enable Serial: Interfacing Options → Serial → Yes (for hardware UART )




3.
Install Python Dependencies

Bash


sudo apt-get update
sudo apt-get install python3-pip
pip3 install smbus2 requests pyserial




4.
Install LCD Library

Bash


pip3 install grove-16x2-lcd




5.
Configure ThingSpeak

•
Create account at https://thingspeak.com

•
Create new channel with 4 fields:

•
Field 1: Air Quality Level

•
Field 2: Temperature

•
Field 3: Humidity

•
Field 4: Buzzer Status



•
Copy your API Key and update in the Python script



6.
Upload and Run the Gateway Script

Bash


# Copy the script to Raspberry Pi
scp air_quality_raspberry_pi.py pi@raspberrypi.local:/home/pi/

# SSH into Raspberry Pi
ssh pi@raspberrypi.local

# Run the script
python3 /home/pi/air_quality_raspberry_pi.py




Code Explanation

Arduino Code (air_quality_arduino.ino )

Key Functions:

•
setup(): Initializes serial communication, DHT sensor, and pin modes

•
loop(): Main loop that reads sensors, checks thresholds, and sends data

•
Sensor Reading: Reads MQ-9 (air quality), DHT11 (temp/humidity)

•
Threshold Logic: If air quality > 400, activates buzzer

•
Data Transmission: Sends formatted data to Raspberry Pi every 2 seconds

Data Format Sent to Raspberry Pi:

Plain Text


TEMP:23.50,HUM:45.30,AQ:350,BUZZ:0


Raspberry Pi Code (air_quality_raspberry_pi.py)

Key Functions:

•
parse_arduino_data(): Parses incoming serial data from Arduino

•
update_lcd_display(): Updates Grove LCD with current readings

•
send_to_thingspeak(): Sends data to ThingSpeak cloud platform

•
log_data_to_file(): Saves data locally for historical analysis

•
main(): Main loop that orchestrates all operations

Data Flow:

1.
Arduino sends data via serial

2.
Raspberry Pi receives and parses data

3.
LCD display updates immediately

4.
Data sent to ThingSpeak every 5 seconds

5.
Data logged to local CSV file

Testing and Validation

Test 1: Sensor Verification

•
Expose MQ-9 to flammable gas (e.g., lighter)

•
Verify reading increases on serial monitor

•
Confirm DHT11 shows reasonable temperature/humidity

Test 2: Threshold Logic

•
Expose MQ-9 to gas until reading exceeds 400

•
Verify buzzer activates

•
Remove gas source and confirm buzzer deactivates

Test 3: M2M Communication

•
Start Raspberry Pi script

•
Verify data appears on LCD display

•
Check console output for successful parsing

Test 4: Cloud Communication

•
Check ThingSpeak dashboard

•
Verify data appears within 5 seconds of reading

•
Confirm all 4 fields populate correctly

Test 5: End-to-End System

•
Perform all above tests simultaneously

•
Verify entire data pipeline works without errors

Troubleshooting

Issue
Solution
Arduino not uploading
Check USB cable, verify COM port, install CH340 driver if needed
DHT11 not reading
Verify pin connection, ensure 4.7kΩ pull-up resistor on data line
LCD not displaying
Check I2C address (0x27 or 0x3F), verify SDA/SCL connections
No data on ThingSpeak
Verify API key, check internet connection, confirm HTTP requests in code
Buzzer not activating
Check buzzer polarity, verify GPIO pin 3 connection, test with digitalWrite




Performance Metrics

•
Data Update Frequency: 2 seconds (Arduino), 5 seconds (ThingSpeak)

•
Network Latency: ~1-2 seconds to ThingSpeak

•
LCD Response Time: <100ms

•
Buzzer Activation Time: <50ms (edge-based, no network latency)

Future Enhancements

1.
Add machine learning model for predictive alerts

2.
Implement mobile app for remote monitoring

3.
Add multiple sensor nodes with mesh networking

4.
Integrate with smart home platforms (Google Home, Alexa)

5.
Add automatic ventilation control

6.
Implement data-driven insights and recommendations

References

•
Arduino Documentation: https://docs.arduino.cc/

•
Raspberry Pi Documentation: https://www.raspberrypi.com/documentation/

•
ThingSpeak API Documentation: https://www.mathworks.com/help/thingspeak/

•
MQ-9 Sensor Datasheet: Available from sensor manufacturer

•
DHT11 Sensor Datasheet: Available from sensor manufacturer

