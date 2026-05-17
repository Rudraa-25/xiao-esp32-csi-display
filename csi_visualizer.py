"""
CSI Data Visualizer - Real-time display of ESP32 CSI data
Listens on UDP port 5005 and visualizes the data
"""
import socket
import struct
import numpy as np
import tkinter as tk
from tkinter import scrolledtext
import threading
import time
from datetime import datetime

# UDP Settings
UDP_PORT = 5005
ESP32_IP = "192.168.31.15"

class CSIVisualizer:
    def __init__(self):
        self.running = True
        self.packet_count = 0
        self.last_amplitude = []
        self.last_phase = []

        # Create GUI
        self.root = tk.Tk()
        self.root.title("RuView CSI Data Visualizer")
        self.root.geometry("800x600")

        # Title
        title = tk.Label(self.root, text="WiFi CSI Real-Time Visualizer", font=("Arial", 16, "bold"))
        title.pack(pady=10)

        # Stats frame
        self.stats_frame = tk.Frame(self.root)
        self.stats_frame.pack(pady=5)

        self.packet_label = tk.Label(self.stats_frame, text="Packets: 0", font=("Arial", 12))
        self.packet_label.pack(side=tk.LEFT, padx=20)

        self.rssi_label = tk.Label(self.stats_frame, text="RSSI: --", font=("Arial", 12))
        self.rssi_label.pack(side=tk.LEFT, padx=20)

        self.time_label = tk.Label(self.stats_frame, text="Last: --", font=("Arial", 10))
        self.time_label.pack(side=tk.LEFT, padx=20)

        # Canvas for amplitude display
        self.canvas = tk.Canvas(self.root, width=700, height=200, bg="black")
        self.canvas.pack(pady=10)

        # Phase canvas
        self.phase_canvas = tk.Canvas(self.root, width=700, height=150, bg="black")
        self.phase_canvas.pack(pady=5)

        # Data log
        self.log = scrolledtext.ScrolledText(self.root, height=10, width=90)
        self.log.pack(pady=10)

        self.log.insert(tk.END, "=== RuView CSI Visualizer ===\n")
        self.log.insert(tk.END, f"Listening on UDP port {UDP_PORT}...\n")
        self.log.insert(tk.END, f"ESP32 IP: {ESP32_IP}\n")
        self.log.insert(tk.END, "=" * 40 + "\n")

    def parse_csi_data(self, data):
        """Parse CSI packet from ESP32"""
        if len(data) < 4:
            return None

        # Try to parse the ADR-018 binary format
        # Header: msg_type(1) + node_id(2) + seq(2) = 5 bytes
        try:
            if len(data) >= 5:
                msg_type = data[0]
                node_id = struct.unpack('<H', data[1:3])[0]
                seq = struct.unpack('<H', data[3:5])[0]

                if msg_type == 0x01 and len(data) > 100:
                    # CSI amplitude data
                    # After header: version(1) + rssi(2) + channel(1) + tx_rate(1) + ...
                    # CSI data starts around byte 20-30
                    csi_data = data[20:]
                    amplitude = []
                    for i in range(0, min(len(csi_data), 64), 2):
                        if i+1 < len(csi_data):
                            amp = abs(complex(csi_data[i], csi_data[i+1]))
                            amplitude.append(amp)

                    return {'type': 'amplitude', 'data': amplitude, 'node': node_id, 'seq': seq}

                elif msg_type == 0x02 and len(data) >= 32:
                    # CSI phase data
                    phase_data = data[8:40]
                    phases = []
                    for i in range(0, len(phase_data), 2):
                        if i+1 < len(phase_data):
                            ph = np.arctan2(phase_data[i+1], phase_data[i])
                            phases.append(ph)

                    return {'type': 'phase', 'data': phases, 'node': node_id, 'seq': seq}

        except Exception as e:
            pass

        return None

    def draw_amplitude(self, data):
        """Draw amplitude bars"""
        self.canvas.delete("all")

        if not data:
            return

        width = 700
        height = 200
        bar_width = width / len(data)

        # Draw background grid
        for i in range(5):
            y = height * i // 4
            self.canvas.create_line(0, y, width, y, fill="#333333")

        # Draw bars
        max_val = max(data) if max(data) > 0 else 1

        for i, val in enumerate(data):
            bar_height = (val / max_val) * (height - 20)
            x = i * bar_width

            # Color based on amplitude
            color = "#00FF00" if val > 50 else "#FFFF00" if val > 30 else "#FF0000"

            self.canvas.create_rectangle(
                x, height - bar_height,
                x + bar_width - 1, height,
                fill=color, outline=""
            )

    def draw_phase(self, data):
        """Draw phase line"""
        self.phase_canvas.delete("all")

        if not data:
            return

        width = 700
        height = 150

        # Draw background
        self.phase_canvas.create_line(0, height//2, width, height//2, fill="#333333")

        # Draw phase line
        points = []
        step = width / len(data)

        for i, val in enumerate(data):
            # Normalize phase to display
            y = height // 2 + (val / np.pi) * (height // 2 - 10)
            points.append((i * step, y))

        for i in range(len(points) - 1):
            self.phase_canvas.create_line(
                points[i][0], points[i][1],
                points[i+1][0], points[i+1][1],
                fill="#00FFFF", width=2
            )

    def update_display(self, csi_data):
        """Update all display elements"""
        self.packet_count += 1

        # Update stats
        self.packet_label.config(text=f"Packets: {self.packet_count}")

        if csi_data['type'] == 'amplitude':
            self.last_amplitude = csi_data['data']
            self.draw_amplitude(csi_data['data'])

            # Calculate pseudo-RSSI
            if csi_data['data']:
                avg = sum(csi_data['data']) / len(csi_data['data'])
                rssi = int(20 * np.log10(avg + 1))
                self.rssi_label.config(text=f"Signal: {rssi} dB")

        elif csi_data['type'] == 'phase':
            self.last_phase = csi_data['data']
            self.draw_phase(csi_data['data'])

        # Update time
        self.time_label.config(text=f"Last: {datetime.now().strftime('%H:%M:%S')}")

        # Log
        if self.packet_count % 10 == 0:
            self.log.see(tk.END)
            self.log.insert(tk.END, f"[{datetime.now().strftime('%H:%M:%S')}] ")
            self.log.insert(tk.END, f"Packet #{self.packet_count} | ")
            self.log.insert(tk.END, f"Type: {csi_data['type']} | ")
            if csi_data['data']:
                self.log.insert(tk.END, f"Length: {len(csi_data['data'])}\n")

    def listen(self):
        """Listen for UDP packets"""
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind(('0.0.0.0', UDP_PORT))
        sock.settimeout(0.5)

        print(f"Listening on UDP port {UDP_PORT}...")

        while self.running:
            try:
                data, addr = sock.recvfrom(4096)
                csi_data = self.parse_csi_data(data)

                if csi_data:
                    self.root.after(0, lambda d=csi_data: self.update_display(d))

            except socket.timeout:
                continue
            except Exception as e:
                print(f"Error: {e}")

    def run(self):
        """Start the visualizer"""
        # Start listening thread
        t = threading.Thread(target=self.listen, daemon=True)
        t.start()

        # Start GUI loop
        self.root.mainloop()

if __name__ == "__main__":
    viz = CSIVisualizer()
    viz.run()