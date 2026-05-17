/*
 * XIAO ESP32-S3 + 0.96" OLED Display Demo
 * Shows WiFi status and CSI signal visualization
 *
 * Connections (0.96" OLED - 128x64):
 * XIAO ESP32-S3 -> OLED Display
 * GND            -> GND
 * VCC (3.3V)     -> VCC
 * GPIO 5 (SDA)   -> SDA
 * GPIO 6 (SCL)   -> SCL
 */

#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

// 0.96" OLED Display settings (128x64)
#define SCREEN_WIDTH 128
#define SCREEN_HEIGHT 64
#define OLED_SDA 5      // GPIO5 - SDA (XIAO SDA pin)
#define OLED_SCL 6      // GPIO6 - SCL (XIAO SCL pin)
// Try 0x3C first, if not working try 0x3D
#define OLED_ADDR 0x3C

// WiFi settings - UPDATE THESE
const char* ssid = "VALTEX";
const char* password = "udaebechi1zieh6U";

#include <WiFi.h>

Adafruit_SSD1306 display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, -1);

int packetCount = 0;
unsigned long lastPacketTime = 0;

void setup() {
  Serial.begin(115200);
  delay(1000);

  Serial.println("Starting XIAO ESP32-S3 OLED Display...");

  // Initialize I2C for OLED
  Wire.begin(OLED_SDA, OLED_SCL);

  // Try to initialize display
  if(!display.begin(SSD1306_SWITCHCAPVCC, OLED_ADDR)) {
    Serial.println("SSD1306 not found at 0x3C, trying 0x3D...");
    if(!display.begin(SSD1306_SWITCHCAPVCC, 0x3D)) {
      Serial.println("OLED not found at any address!");
      // Try SH1106 alternative
      Serial.println("Trying SH1106...");
      if(!display.begin(0x3C)) {
        while(1) {
          Serial.println("Display initialization failed!");
          delay(1000);
        }
      }
    }
  }

  Serial.println("OLED initialized successfully!");

  // Clear and show boot message
  display.clearDisplay();
  display.setTextSize(1);
  display.setTextColor(SSD1306_WHITE);
  display.setCursor(0, 0);
  display.println("=== XIAO ESP32 ===");
  display.println("  CSI Display v1.0");
  display.display();
  delay(2000);

  // Connect to WiFi
  display.clearDisplay();
  display.setCursor(0, 0);
  display.println("Connecting to:");
  display.println(ssid);
  display.display();

  WiFi.begin(ssid, password);
  int attempts = 0;
  while (WiFi.status() != WL_CONNECTED && attempts < 30) {
    delay(500);
    display.print(".");
    display.display();
    Serial.print(".");
    attempts++;
  }

  if (WiFi.status() == WL_CONNECTED) {
    Serial.println("\nWiFi Connected!");
    display.clearDisplay();
    display.setCursor(0, 0);
    display.println("WIFI CONNECTED!");
    display.print("IP: ");
    display.println(WiFi.localIP().toString());
    display.display();
  } else {
    Serial.println("\nWiFi Failed!");
    display.clearDisplay();
    display.println("WIFI FAILED!");
    display.display();
  }

  delay(2000);
}

int signal模拟数据 = 50;
int direction = 1;

void loop() {
  // Simulate CSI signal data (for demo)
  // In real version, this would come from actual CSI packets
  signal模拟数据 += direction * random(3, 10);
  if (signal模拟数据 > 95) { signal模拟数据 = 95; direction = -1; }
  if (signal模拟数据 < 20) { signal模拟数据 = 20; direction = 1; }

  // Simulate packet counter
  packetCount++;

  // Draw display
  display.clearDisplay();

  // Header
  display.setTextSize(1);
  display.setCursor(0, 0);
  display.print("CSI:");
  display.print(packetCount);
  display.print(" SNR:");
  display.println(signal模拟数据);

  // Signal bar
  display.drawRect(0, 10, 128, 8, SSD1306_WHITE);
  display.fillRect(2, 12, (signal模拟数据 * 124) / 100, 4, SSD1306_WHITE);

  // Small waveform
  display.setCursor(0, 24);
  display.print("Wave:");

  // Draw mini waveform
  for (int x = 40; x < 128; x++) {
    int y = 30 + sin((x + millis()/100) * 0.15) * (signal模拟数据 / 8);
    display.drawPixel(x, y, SSD1306_WHITE);
  }

  // Status line
  display.setCursor(0, 40);
  display.print("RSSI:");
  display.print(WiFi.RSSI());
  display.print(" dBm");

  // IP and status
  display.setCursor(0, 50);
  display.print(WiFi.localIP().toString());

  // Connection status dot
  if (WiFi.status() == WL_CONNECTED) {
    display.setCursor(110, 50);
    display.print("*");  // Green dot
  } else {
    display.setCursor(110, 50);
    display.print("x");  // Red x
  }

  // Bottom info
  display.setCursor(0, 56);
  display.print("Ch:6 | 56subc");

  display.display();
  delay(100);
}