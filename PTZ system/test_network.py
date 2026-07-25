import socket
import subprocess
import platform

def check_ping(ip):
    """Kupiga ping kuonyesha kama kebo ya Ethernet na Switch zinafikisha mawasiliano."""
    param = '-n' if platform.system().lower()=='windows' else '-c'
    command = ['ping', param, '1', '-w', '1000', ip]
    try:
        response = subprocess.run(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return response.returncode == 0
    except Exception:
        return False

def check_port(ip, port, desc):
    """Kuangalia kama Port maalum iko wazi kwa mawasiliano ya Programu / Kamera."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(1.5)
    try:
        result = sock.connect_ex((ip, port))
        sock.close()
        return result == 0
    except Exception:
        return False

def main():
    print("=========================================================")
    print("   UKAGUZI WA MAWASILIANO YA MTANDAO (ETHERNET SWITCH)   ")
    print("=========================================================")
    print("Inajaribu kuwatafuta kifaa kikiwa kwenye network...\n")
    
    # 1. OBS Studio PC Check
    obs_ip = "192.168.1.101"
    print(f"[1] PC YA MATANGAZO (OBS Studio) -> {obs_ip}")
    ping_ok = check_ping(obs_ip)
    if ping_ok:
        print("    [+] Ping: INAJIBU VIZURI (Mawasiliano ya Ethernet/Switch yamefaulu)")
        # Check OBS WebSocket Port
        ws_ok = check_port(obs_ip, 4455, "OBS WebSocket")
        if ws_ok:
            print("    [+] Port 4455 (OBS WebSocket): IKO WAZI & Tayari kubadilisha Scene")
        else:
            print("    [-] Port 4455 (OBS WebSocket): IMEFUNGWA au OBS Studio haijaruhusu WebSocket")
    else:
        print("    [-] Ping: HAKUNA JIBU! Angalia kebo ya Ethernet au Firewall ya PC ya pili.")
        
    print("\n---------------------------------------------------------")
    
    # 2. Cameras Check
    cameras = [
        ("Camera 1 (Master)", "192.168.1.11"),
        ("Camera 2 (Left Angle)", "192.168.1.12"),
        ("Camera 3 (Right Angle)", "192.168.1.13")
    ]
    
    for name, ip in cameras:
        print(f"\n[2] KAMERA: {name} -> {ip}")
        ping_cam = check_ping(ip)
        if ping_cam:
            print("    [+] Ping: INAJIBU VIZURI (Kamera iko hewani kupitia Switch)")
            
            # Kucheki RTSP Port (554)
            rtsp_ok = check_port(ip, 554, "RTSP Video Stream")
            if rtsp_ok:
                print("    [+] Port 554 (RTSP Video Stream): IKO WAZI na iko tayari kutuma Video")
            else:
                print("    [-] Port 554 (RTSP): IMEFUNGWA. (Inaweza kuongezeka kwa changamoto ya stream)")
                
            # Kucheki HTTP Port (80)
            http_ok = check_port(ip, 80, "HTTP Web Config")
            if http_ok:
                print("    [+] Port 80 (HTTP Config): IKO WAZI (Jambo linalotehemu kamera ikawaka sawa)")
        else:
            print("    [-] Ping: HAKUNA JIBU! Kamera haionekani kwenye mtandao (Cheki Moto/Kebo za Switch).")
            
    print("\n=========================================================")
    print("                      UKAGUZI UMEKAMILIKA                 ")
    print("=========================================================")

if __name__ == "__main__":
    main()
