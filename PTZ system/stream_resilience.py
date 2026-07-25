import os
import sys
import time
import threading
# pyrefly: ignore [missing-import]
import cv2
import numpy as np

# Hakikisha output ya console haina shida ya encoding kwenye Windows console
sys.stdout.reconfigure(encoding='utf-8', errors='ignore')
sys.stderr.reconfigure(encoding='utf-8', errors='ignore')

try:
    # pyrefly: ignore [missing-import]
    import av
    HAS_PYAV = True
    av.logging.set_level(av.logging.FATAL)
except ImportError:
    HAS_PYAV = False

# Mazingo ya OpenCV & FFMPEG kuzuia bafa kuganda (stacking) na kuwapa kura mpya
os.environ["OPENCV_FFMPEG_CAPTURE_OPTIONS"] = "rtsp_transport;tcp|fflags;nobuffer|flags;low_delay|reorder_queue_size;0|max_delay;50000"
os.environ["OPENCV_LOG_LEVEL"] = "FATAL"
os.environ["FFMPEG_LOG_LEVEL"] = "quiet"

class ResilientRTSPStream:
    """
    MAUCHAWI YA ALMASI (Anti-Stacking & Ultra-Light CPU Saver):
    - Kupoza na kudhibiti bafa isijitunze na kujaa (No Stacking).
    - Hupa fursa processor na RAM ipumzike vizuri pasipokulema (Low-CPU Engine).
    """
    def __init__(self, url, name="Camera"):
        self.url = url
        self.name = name
        self.latest_frame = None
        self.ret = False
        self.running = False
        self.lock = threading.Lock()
        self.thread = None
        self.connected = False
        self.cap = None
        
    def start(self):
        print(f"[Mauchawi] Inandaa kamba nyepesi isiolemewa na mzigo (Low-Resource Engine) kwa {self.name}...")
        self.running = True
        
        if HAS_PYAV:
            print(f"[Mauchawi] [Engine: PyAV Light] Inawasha {self.name} kupitia Pure TCP Anti-Stacking...")
            self.thread = threading.Thread(target=self._pyav_reader_loop, daemon=True)
        else:
            print(f"[Mauchawi] [Engine: OpenCV Grab] Inawasha {self.name} chini ya Fast Grab Vault...")
            self.cap = cv2.VideoCapture(self.url, cv2.CAP_FFMPEG)
            if self.cap.isOpened():
                self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            self.thread = threading.Thread(target=self._opencv_reader_loop, daemon=True)
            
        self.thread.start()
        
        # Subiri mpaka picha ifikiwe kimstari
        start_w = time.time()
        while self.latest_frame is None and time.time() - start_w < 3.5:
            time.sleep(0.02)
            
        if self.latest_frame is not None:
            self.connected = True
            print(f"[Mauchawi] [HONGERA!] {self.name} IMENASWA SAFI! KASI KAMILI BILA KUZIDIWA UWEZO.")
            return True
        else:
            print(f"[Mauchawi] [TAARIFA] {self.name} inawekezwa mtandaoni chini kwa chini...")
            self.connected = True 
            return True
            
    def _pyav_reader_loop(self):
        """Pure Libav Python Engine with frame spacing to eliminate CPU overload & stacking."""
        options = {
            'rtsp_transport': 'tcp',
            'buffer_size': '102400',
            'reorder_queue_size': '0',
            'flags': 'low_delay'
        }
        while self.running:
            try:
                container = av.open(self.url, options=options, timeout=5.0)
                for frame in container.decode(video=0):
                    if not self.running:
                        break
                    img = frame.to_ndarray(format='bgr24')
                    with self.lock:
                        self.ret = True
                        self.latest_frame = img
                    # Toa nafasi nzito 15ms kwa CPU kuzuia kuzidiwa uwezo (CPU throttling filter)
                    time.sleep(0.015)
                container.close()
            except Exception:
                if self.running:
                    time.sleep(0.2)
                    
    def _opencv_reader_loop(self):
        """Asynchronous reader with Fast Grab to instantly purge stale buffers (Zero Stacking)."""
        while self.running:
            if not self.cap or not self.cap.isOpened():
                try:
                    self.cap = cv2.VideoCapture(self.url, cv2.CAP_FFMPEG)
                    if self.cap.isOpened():
                        self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
                except Exception:
                    pass
                time.sleep(0.5)
                continue
                
            # Grab husaidia kufuta mapaketi ya zamani kwenye socket ili video isi stack kabisa!
            ret = self.cap.grab()
            if not ret:
                time.sleep(0.02)
                continue
                
            ret, frame = self.cap.retrieve()
            if not ret or frame is None:
                continue
                
            with self.lock:
                self.ret = ret
                self.latest_frame = frame
                
            # Pozi la milisekunde 15 kupumzisha kompyuta na kupoza matumizi ya rasilimali
            time.sleep(0.015)
                
    def read(self):
        with self.lock:
            if self.latest_frame is not None:
                return self.ret, self.latest_frame
            return False, None
            
    def isOpened(self):
        return self.connected and self.running
        
    def release(self):
        self.running = False
        if self.thread and self.thread.is_alive():
            self.thread.join(timeout=0.4)
        if self.cap:
            self.cap.release()
        self.connected = False
        self.latest_frame = None
