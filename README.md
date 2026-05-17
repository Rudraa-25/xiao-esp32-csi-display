# XIAO ESP32-S3 + 0.96" OLED CSI Display

WiFi CSI (Channel State Information) visualization using XIAO ESP32-S3 and 0.96" OLED display.

## Hardware

- **Board**: Seeed XIAO ESP32-S3
- **Display**: 0.96" OLED (SSD1306, 128x64 I2C)
- **Cable**: Connect via GPIO 5 (SDA) and GPIO 6 (SCL)

## Connections

| XIAO ESP32-S3 | OLED Display |
|---------------|--------------|
| GND           | GND          |
| 3.3V          | VCC          |
| GPIO 5        | SDA          |
| GPIO 6        | SCL          |

## Arduino IDE Setup

1. Install ESP32 board support in Arduino IDE
2. Install libraries:
   - Adafruit SSD1306
   - Adafruit GFX Library
3. Open `xiao-oled.ino`
4. Select board: **XIAO ESP32S3**
5. Upload to your board

## Python Visualization (Optional)

For full GUI visualization on your PC:

```bash
# Install dependencies
pip install numpy

# Run the CSI data logger
python csi_simple.py

# Or run the GUI visualizer
python csi_visualizer.py
```

**Note**: PC must be on same network as ESP32 and firewall must allow UDP port 5005.

## What It Shows

- Signal strength visualization
- Animated waveform display
- WiFi RSSI and IP address
- Packet counter

## Requirements

- Arduino IDE with ESP32 support
- WiFi network (2.4GHz)
- The ESP32 must have CSI firmware flashed (see RuView project)

## Credits

Part of the RuView project - WiFi-based human sensing using CSI data.