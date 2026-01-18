#include "DHT.h"
#include <SoftwareSerial.h>

// Define pins
#define DHTPIN 2
#define DHTTYPE DHT11
#define MQ9_PIN A0
#define BUZZER_PIN 3

// Create DHT sensor object
DHT dht(DHTPIN, DHTTYPE);

// Software Serial for communication with Raspberry Pi
// RX on pin 0, TX on pin 1
SoftwareSerial rpiSerial(0, 1);

// Threshold for air quality alert
const int AIR_QUALITY_THRESHOLD = 400;

// Variables for data storage
float temperature = 0;
float humidity = 0;
int airQuality = 0;
bool buzzerActive = false;

void setup() {
  // Initialize serial communication with computer (for debugging)
  Serial.begin(9600);
  
  // Initialize software serial for Raspberry Pi communication
  rpiSerial.begin(9600);
  
  // Initialize DHT sensor
  dht.begin();
  
  // Set pin modes
  pinMode(BUZZER_PIN, OUTPUT);
  pinMode(MQ9_PIN, INPUT);
  
  // Turn off buzzer initially
  digitalWrite(BUZZER_PIN, LOW);
  
  delay(2000);
  Serial.println("Arduino Air Quality Monitor initialized");
}

void loop() {
  // Read DHT11 sensor
  humidity = dht.readHumidity();
  temperature = dht.readTemperature();
  
  // Read MQ-9 air quality sensor
  airQuality = analogRead(MQ9_PIN);
  
  // Check if DHT readings are valid
  if (isnan(humidity) || isnan(temperature)) {
    Serial.println("Failed to read from DHT sensor!");
    return;
  }
  
  // Print sensor values to serial monitor for debugging
  Serial.println("--------------");
  Serial.print("Temperature: ");
  Serial.print(temperature);
  Serial.println(" °C");
  
  Serial.print("Humidity: ");
  Serial.print(humidity);
  Serial.println(" %");
  
  Serial.print("Air Quality Level: ");
  Serial.println(airQuality);
  
  // Check air quality threshold and control buzzer
  if (airQuality > AIR_QUALITY_THRESHOLD) {
    digitalWrite(BUZZER_PIN, HIGH);
    buzzerActive = true;
    Serial.println("ALERT: Air Quality POOR - Buzzer ACTIVATED");
  } else {
    digitalWrite(BUZZER_PIN, LOW);
    buzzerActive = false;
    Serial.println("Air Quality: GOOD - Buzzer OFF");
  }
  
  // Send data to Raspberry Pi via software serial
  // Format: TEMP:XX.XX,HUM:XX.XX,AQ:XXXX,BUZZ:X
  rpiSerial.print("TEMP:");
  rpiSerial.print(temperature);
  rpiSerial.print(",HUM:");
  rpiSerial.print(humidity);
  rpiSerial.print(",AQ:");
  rpiSerial.print(airQuality);
  rpiSerial.print(",BUZZ:");
  rpiSerial.println(buzzerActive ? 1 : 0);
  
  // Wait before next reading
  delay(2000);
}
