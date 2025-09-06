#include <ESP8266WiFi.h>
#include <ESP8266WebServer.h>
#include <Wire.h>
#include "MAX30100_PulseOximeter.h"

const char* ssid = "Hung";     //  Đổi tên WiFi
const char* password = "244466666"; // Đổi mật khẩu

PulseOximeter pox;
ESP8266WebServer server(80);

#define REPORTING_PERIOD_MS 1000
uint32_t tsLastReport = 0;

float hr = 0, spo2 = 0;

void onBeatDetected() {
  Serial.println("Beat!");
}

void handleData() {
  String json = "{";
  json += "\"hr\":";
  json += String(hr, 1);
  json += ",\"spo2\":";
  json += String(spo2, 1);
  json += "}";
  server.send(200, "application/json", json);
}

void setup() {
  Serial.begin(115200);
  WiFi.begin(ssid, password);
  Serial.print("Connecting");
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("\nWiFi connected!");
  Serial.print("IP: ");
  Serial.println(WiFi.localIP().toString());

  server.on("/data", handleData);
  server.begin();

  Wire.begin(D2, D1);  // SDA = D2, SCL = D1
  Wire.setClock(100000);

  if (!pox.begin()) {
    Serial.println("FAILED to init MAX30100");
    for (;;);
  }
  Serial.println("MAX30100 init SUCCESS");
  pox.setIRLedCurrent(MAX30100_LED_CURR_24MA);
  pox.setOnBeatDetectedCallback(onBeatDetected);
}

void loop() {
  pox.update();
  server.handleClient();

  if (millis() - tsLastReport > REPORTING_PERIOD_MS) {
    hr = pox.getHeartRate();
    spo2 = pox.getSpO2();
    Serial.printf("HR=%.1f bpm, SpO2=%.1f %%\n", hr, spo2);
    tsLastReport = millis();
  }
}
