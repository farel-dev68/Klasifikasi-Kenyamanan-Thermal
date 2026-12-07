#include <DHT.h>
#include <WiFi.h>
#include <esp_bt.h>

#define DHTPIN 4          // pin DATA DHT11 di GPIO 4
#define DHTTYPE DHT11

DHT dht(DHTPIN, DHTTYPE);

void setup() {
  Serial.begin(115200); // kecepatan serial, harus sama dengan di Python

  // 1. Mematikan Wi-Fi sepenuhnya
  WiFi.disconnect(true);  // Memutus koneksi dan menghapus konfigurasi dari RAM
  WiFi.mode(WIFI_OFF);    // Mematikan radio Wi-Fi

  // 2. Mematikan Bluetooth (Classic & BLE)
  btStop();               // Menghentikan controller Bluetooth
  esp_bt_controller_disable();
  esp_bt_controller_deinit();   

  setCpuFrequencyMhz(80);
  
  dht.begin();
}

void loop() {
  float h = dht.readHumidity();
  float t = dht.readTemperature();   // dalam Celsius

  if (isnan(h) || isnan(t)) {
    Serial.println("ERR");           // sensor gagal dibaca
  } else {
    Serial.print(t, 1);              // contoh keluaran: 28.0,65.0
    Serial.print(",");
    Serial.println(h, 1);
  }

  delay(1000);                       // baca tiap 1 detik
}