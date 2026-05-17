"""
CSI Data Logger - Console version to test data reception
"""
import socket
import struct
import numpy as np

UDP_PORT = 5005

def parse_csi(data):
    """Parse CSI packet"""
    if len(data) < 10:
        return None

    try:
        msg_type = data[0]
        if msg_type == 0x01 and len(data) > 50:
            # CSI Amplitude
            csi = data[20:90]
            amplitudes = []
            for i in range(0, len(csi), 2):
                if i+1 < len(csi):
                    amp = abs(complex(csi[i], csi[i+1]))
                    amplitudes.append(int(amp))
            return {'type': 'CSI Amplitude', 'data': amplitudes}

        elif msg_type == 0x02 and len(data) > 30:
            # CSI Phase
            phase = data[8:36]
            phases = []
            for i in range(0, len(phase), 2):
                if i+1 < len(phase):
                    ph = np.arctan2(phase[i+1], phase[i])
                    phases.append(round(ph, 3))
            return {'type': 'CSI Phase', 'data': phases}

    except:
        pass

    return None

print(f"=== CSI Data Logger ===")
print(f"Listening on UDP port {UDP_PORT}...")
print("Press Ctrl+C to stop\n")

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind(('0.0.0.0', UDP_PORT))

packet_num = 0

try:
    while True:
        data, addr = sock.recvfrom(4096)
        result = parse_csi(data)

        if result:
            packet_num += 1
            if packet_num % 5 == 0:  # Print every 5th packet
                print(f"\n--- Packet #{packet_num} from {addr[0]} ---")
                print(f"Type: {result['type']}")
                print(f"Length: {len(result['data'])} values")

                if result['type'] == 'CSI Amplitude':
                    # Show first 10 values
                    print(f"First 10 amplitudes: {result['data'][:10]}")
                    # Show as bars
                    bars = "".join(["█" if v > 50 else "▓" if v > 30 else "▒" if v > 20 else "░" for v in result['data'][:32]])
                    print(f"Visual: {bars}")
                    print(f"Max: {max(result['data'])}, Avg: {sum(result['data'])/len(result['data']):.1f}")

                else:
                    print(f"First 10 phases: {result['data'][:10]}")

except KeyboardInterrupt:
    print("\nStopped.")
except Exception as e:
    print(f"Error: {e}")