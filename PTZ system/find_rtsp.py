import os
# pyrefly: ignore [missing-import]
import cv2
import time
import sys

# Hakikisha output encoding haina tatizo
sys.stdout.reconfigure(encoding='utf-8', errors='ignore')

# Set TCP and timeout to 1.5 seconds (1500000 microseconds) so testing is fast
os.environ["OPENCV_FFMPEG_CAPTURE_OPTIONS"] = "rtsp_transport;tcp|stimeout;1500000"

def test_rtsp_url(url):
    print(f"[Jaribio] Inachunguza: {url} ... ", end="", flush=True)
    try:
        cap = cv2.VideoCapture(url, cv2.CAP_FFMPEG)
        if not cap.isOpened():
            print("[X] IMESHINDWA (Haifunguki)")
            return False
            
        ret, frame = cap.read()
        cap.release()
        if ret and frame is not None:
            print("[V] IMEFANYA KAZI KIKAMILIFU!")
            return True
        else:
            print("[!] Imejibu lakini haishindwi kusoma Video frame.")
            return False
    except Exception as e:
        print(f"[X] ERROR: {e}")
        return False

def main():
    ip = "192.168.1.11"
    print("=========================================================")
    print(f"  UCHUNGUZI WA KUTAFUTA RTSP LINK SAHIHI KWA KAMERA {ip} ")
    print("=========================================================")
    print("Kawaida kila chapa (Brand) ya PTZ ina mtindo maalum wa RTSP link.")
    print("Tunayajibu majaribio mbali mbali hivi sasa...\n")
    
    candidates = [
        # 1. Maarufu bila Password (PTZOptics, FoMaKo, Tenveo, Sony, nk.)
        f"rtsp://{ip}:554/1",
        f"rtsp://{ip}:554/live/av0",
        f"rtsp://{ip}/stream1",
        f"rtsp://{ip}:554/live/ch0",
        f"rtsp://{ip}:554/0",
        f"rtsp://{ip}/live",
        
        # 2. Default username & password (admin:admin)
        f"rtsp://admin:admin@{ip}:554/live",
        f"rtsp://admin:admin@{ip}:554/1",
        f"rtsp://admin:admin@{ip}:554/live/av0",
        f"rtsp://admin:admin@{ip}/stream1",
        
        # 3. Default nenosiri zingine (admin:123456, admin:password, admin:12345)
        f"rtsp://admin:123456@{ip}:554/live",
        f"rtsp://admin:123456@{ip}:554/1",
        f"rtsp://admin:123456@{ip}:554/live/av0",
        f"rtsp://admin:password@{ip}:554/live",
        f"rtsp://admin:password@{ip}:554/1",
        f"rtsp://admin:12345@{ip}:554/1",
        f"rtsp://admin:12345@{ip}:554/live",
        
        # 4. Hikvision / Dahua styles
        f"rtsp://{ip}:554/h264/ch1/main/av_stream",
        f"rtsp://admin:admin@{ip}:554/h264/ch1/main/av_stream",
        f"rtsp://admin:123456@{ip}:554/h264/ch1/main/av_stream",
        f"rtsp://{ip}:554/cam/realmonitor?channel=1&subtype=0",
        f"rtsp://admin:admin@{ip}:554/cam/realmonitor?channel=1&subtype=0"
    ]
    
    found_url = None
    for url in candidates:
        if test_rtsp_url(url):
            found_url = url
            break
            
    print("\n=========================================================")
    if found_url:
        print(f"[ONGERA!] LINK YA KAMERA IMEPATIKANA:")
        print(f"->   {found_url}   <-")
        print("\nTutatumia muundo huu kurekebisha faili la main.py!")
    else:
        print("[ASALILE!] Hatujianasa kati ya list 23 zilizozoeleka.")
        print("[USHAURI] Fungua Browser chaguaji yako (Chrome/Edge), andika 'http://192.168.1.11'")
        print("ingia na cheki jina la Chapa au mkao wa RTSP kwenye mtandao (Stream Settings).")
    print("=========================================================")

if __name__ == "__main__":
    main()
