#include <ESP8266WiFi.h>
#include <WiFiUdp.h>
#include <Adafruit_NeoPixel.h>

const char* ssid = "Jarvis-Hotspot";
const char* password = "12345678";

#define LED_PIN 3      // RX. Change to 1 for TX if needed
#define NUM_LEDS 300

Adafruit_NeoPixel strip(NUM_LEDS, LED_PIN, NEO_RGB + NEO_KHZ800);

WiFiUDP udp;
const int UDP_PORT = 4210;

void setZones(int bass, int mid, int treble) {
  strip.clear();

  for (int i = 0; i < NUM_LEDS; i++) {
    strip.setPixelColor(i, strip.Color(bass, mid, treble));
  }

  strip.show();
}

void setup() {
  Serial.begin(115200);

  strip.begin();
  strip.setBrightness(80);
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
  Serial.println("UDP ready");
}

void loop() {
  int packetSize = udp.parsePacket();

  if (packetSize) {
    char packet[50];
    int len = udp.read(packet, 50);
    packet[len] = '\0';

    int bass, mid, treble;
    if (packet[0] == 'A') {
  int tlr,tlg,tlb,trr,trg,trb,brr,brg,brb,blr,blg,blb;

  if (sscanf(packet, "A,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d",
      &tlr,&tlg,&tlb,
      &trr,&trg,&trb,
      &brr,&brg,&brb,
      &blr,&blg,&blb) == 12) {

    int q = NUM_LEDS / 4;

    for (int i = 0; i < q; i++)
      strip.setPixelColor(i, strip.Color(tlr,tlg,tlb));

    for (int i = q; i < q*2; i++)
      strip.setPixelColor(i, strip.Color(trr,trg,trb));

    for (int i = q*2; i < q*3; i++)
      strip.setPixelColor(i, strip.Color(brr,brg,brb));

    for (int i = q*3; i < NUM_LEDS; i++)
      strip.setPixelColor(i, strip.Color(blr,blg,blb));

    strip.show();
  }

  return;
}

    if (sscanf(packet, "%d,%d,%d", &bass, &mid, &treble) == 3) {
      bass = constrain(bass, 0, 255);
      mid = constrain(mid, 0, 255);
      treble = constrain(treble, 0, 255);

      setZones(bass, mid, treble);
    }
  }
}