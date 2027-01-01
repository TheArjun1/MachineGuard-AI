#include <Arduino.h>
#include <Wire.h>
#include <Adafruit_INA219.h>

Adafruit_INA219 ina;
uint32_t nextMs = 0;

void setup() {
  Serial.begin(115200);
  Wire.begin(D2, D1);  // SDA, SCL
  while (!ina.begin()) {
    Serial.println("{\"error\":\"INA219 not found\"}");
    delay(1000);
  }
  nextMs = millis();
}

void loop() {
  if ((int32_t)(millis() - nextMs) < 0) return;
  nextMs += 10;  // 100 Hz target
  float v = ina.getBusVoltage_V(), i = ina.getCurrent_mA(), p = ina.getPower_mW();
  Serial.printf("{\"ms\":%lu,\"v\":%.3f,\"i_ma\":%.2f,\"p_mw\":%.2f}\n",
                (unsigned long)millis(), v, i, p);
}
