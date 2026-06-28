#include <ESP8266WiFi.h>
#include <WiFiUdp.h>
#include <Adafruit_NeoPixel.h>

const char* ssid = "Jarvis-Hotspot";
const char* password = "12345678";

#define LED_PIN 3
#define NUM_LEDS 300

#define UDP_PORT 4210

Adafruit_NeoPixel strip(NUM_LEDS, LED_PIN, NEO_GRB + NEO_KHZ800);
WiFiUDP udp;

uint8_t packet[1000];

void showSolid(int r, int g, int b) {
  for (int i = 0; i < NUM_LEDS; i++) {
    strip.setPixelColor(i, strip.Color(r, g, b));
  }
  strip.show();
}

void setup() {
  Serial.begin(115200);

  strip.begin();
  strip.setBrightness(255);
  strip.show();

  WiFi.mode(WIFI_STA);
  WiFi.begin(ssid, password);

  Serial.print("Connecting");

  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }

  Serial.println();
  Serial.print("IP Address: ");
  Serial.println(WiFi.localIP());

  udp.begin(UDP_PORT);
  Serial.println("UDP pixel receiver ready");
}

void loop() {
  int packetSize = udp.parsePacket();

  if (!packetSize) return;

  int len = udp.read(packet, sizeof(packet));

  if (len <= 0) return;

  // Full pixel packet: P + RGBRGBRGB...
  if (packet[0] == 'P') {
    int pixelCount = (len - 1) / 3;
    if (pixelCount > NUM_LEDS) pixelCount = NUM_LEDS;

    for (int i = 0; i < pixelCount; i++) {
      int index = 1 + i * 3;

      uint8_t r = packet[index];
      uint8_t g = packet[index + 1];
      uint8_t b = packet[index + 2];

      strip.setPixelColor(i, strip.Color(r, g, b));
    }

    strip.show();
    return;
  }

  // Old music mode packet: r,g,b
  packet[len] = '\0';

  int r, g, b;

  if (sscanf((char*)packet, "%d,%d,%d", &r, &g, &b) == 3) {
    r = constrain(r, 0, 255);
    g = constrain(g, 0, 255);
    b = constrain(b, 0, 255);

    showSolid(r, g, b);
  }
}