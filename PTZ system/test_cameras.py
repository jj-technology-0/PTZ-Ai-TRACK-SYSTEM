import socket
import struct
import time

def send_visca_ip_command(ip, port, payload, sequence):
    # Header: 0x0100 (Command), length of payload, sequence number
    header = struct.pack('>HHI', 0x0100, len(payload), sequence)
    packet = header + payload
    
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(2.0)
    try:
        sock.sendto(packet, (ip, port))
        print(f"[VISCA] Sent command to {ip}:{port} (Sequence: {sequence})")
        return True
    except Exception as e:
        print(f"[Error] Failed to send to {ip}: {e}")
        return False
    finally:
        sock.close()

def main():
    cameras = [
        ("Camera 1", "192.168.1.11"),
        ("Camera 2", "192.168.1.12"),
        ("Camera 3", "192.168.1.13")
    ]
    
    print("=== PTZ Camera Network Test (Non-Interactive) ===")
    print("Kamera zote tatu zitajaribiwa moja baada ya nyingine.")
    print("Tafadhali angalia kamera zako zikitembea!")
    print("-" * 50)
    
    for name, ip in cameras:
        print(f"\n>>> Anza Kujaribu {name} ({ip})...")
        port = 52381
        sequence = 1
        
        # 1. Pan Left
        pan_left = bytes([0x81, 0x01, 0x06, 0x01, 0x08, 0x08, 0x01, 0x03, 0xFF])
        print(f"  - Inasogeza {name} kwenda KUSHOTO...")
        send_visca_ip_command(ip, port, pan_left, sequence)
        sequence += 1
        time.sleep(1.0)
        
        # 2. Stop
        stop = bytes([0x81, 0x01, 0x06, 0x01, 0x00, 0x00, 0x03, 0x03, 0xFF])
        print(f"  - Inasimamisha {name}...")
        send_visca_ip_command(ip, port, stop, sequence)
        sequence += 1
        time.sleep(1.0)
        
        # 3. Pan Right
        pan_right = bytes([0x81, 0x01, 0x06, 0x01, 0x08, 0x08, 0x02, 0x03, 0xFF])
        print(f"  - Inasogeza {name} kwenda KULIA...")
        send_visca_ip_command(ip, port, pan_right, sequence)
        sequence += 1
        time.sleep(1.0)
        
        # 4. Stop
        print(f"  - Inasimamisha {name}...")
        send_visca_ip_command(ip, port, stop, sequence)
        
        print(f"Malizika kwa {name}. Kusubiri sekunde 2 kabla ya kamera inayofuata...")
        time.sleep(2.0)
        
    print("\nMajaribio ya kamera zote yamekamilika!")

if __name__ == "__main__":
    main()
