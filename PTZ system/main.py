# pyrefly: ignore [missing-import]
import cv2
import time
import os
import threading
# pyrefly: ignore [missing-import]
import numpy as np
from ptz_controller import PTZController
from vision_tracker import VisionTracker
from obs_switcher import OBSSwitcher
from joystick_override import JoystickOverride
from stream_resilience import ResilientRTSPStream

os.environ["OPENCV_LOG_LEVEL"] = "FATAL"
os.environ["FFMPEG_LOG_LEVEL"] = "quiet"

CAMERAS = {
    1: {"ip": "192.168.1.11", "rtsp": "rtsp://192.168.1.11:554/live/av0", "label": "Center Master"},
    2: {"ip": "192.168.1.12", "rtsp": "rtsp://192.168.1.12:554/live/av0", "label": "Left Angle"},
    3: {"ip": "192.168.1.13", "rtsp": "rtsp://192.168.1.13:554/live/av0", "label": "Right Angle"}
}

class SystemOrchestrator:
    def __init__(self):
        self.ptz_controllers = {}
        for cam_id, cam_info in CAMERAS.items():
            self.ptz_controllers[cam_id] = PTZController(ip_address=cam_info["ip"])
            
        self.active_camera_id = 2
        self.vision = VisionTracker()
        self.obs = OBSSwitcher(host="192.168.1.101", port=4455, password="RvgrJHBSPbBAid8g")
        self.joystick = JoystickOverride(resume_timeout=4.0)
        self.stream = None
        
        # Async AI Worker Setup
        self.running = False
        self.ai_thread = None
        self.ai_lock = threading.Lock()
        self.ai_suspended = True  # Default: Mauchawi ya Kupunguza Uzito (Standby Mode)
        self.manual_override = False
        self.tracking_status_text = "STANDBY (CPU SAVED) - PRESS [A] TO TRACK"
        
    def switch_camera(self, new_camera_id):
        if new_camera_id not in CAMERAS or new_camera_id == self.active_camera_id:
            return
            
        print(f"[Remote Engine] Switching Active Camera -> Cam {new_camera_id} ({CAMERAS[new_camera_id]['label']})...")
        self.ptz_controllers[self.active_camera_id].stop()
        self.active_camera_id = new_camera_id
        
        # Chinichini kagua stream ya video: kata ya awali ikiwepo
        if self.stream is not None:
            self.stream.release()
            self.stream = None
            
        # Washa RTSP stream tu endapo opereta amebofya 'A' (AI Auto-Tracking active) ili kuondoa uzito
        if not self.ai_suspended:
            self.stream = ResilientRTSPStream(CAMERAS[self.active_camera_id]["rtsp"], name=f"Cam {new_camera_id}")
            self.stream.start()
        else:
            print(f"[Mauchawi Engine] ⚡ PC yako iko vyema na nyepesi pasipo lag! AI iko Standby.")
        
        # Sukuma picha moja kwa moja ikachanuwe huko huko kwenye kompyuta yenye OBS Studio!!
        scene_map = {1: "Num1", 2: "Num2", 3: "Num3"}
        self.obs.switch_scene(scene_map.get(new_camera_id, "Num1"))

    def _ai_worker_loop(self):
        """
        AI hufanyika nyuma bila video kuonyeshwa wala kumpakia mzigo kompyuta hii (Zero Render Tax).
        Preview kamili inatembeziwa kwenye OBS Studio (PC nyingine)!
        """
        was_tracking = False
        step_counter = 0
        
        while self.running:
            if self.ai_suspended or self.manual_override or not self.stream:
                time.sleep(0.08)  # Pumziko lepezi (Zero CPU Tax) kukiuka kompyuta kuwa nzito
                if was_tracking:
                    self.ptz_controllers[self.active_camera_id].stop()
                    was_tracking = False
                self.tracking_status_text = "AI SLEEPING (Zero Load / Manual Ready)" if self.ai_suspended else "MANUAL JOYSTICK OVERRIDE"
                continue
                
            ret, raw_frame = self.stream.read()
            if not ret or raw_frame is None:
                time.sleep(0.02)
                continue
                
            step_counter += 1
            # Resize ndogo kwa hisabati ya YOLO (640x360) pasipa kuizalishia graphic display yoyote hapa!
            ai_tile = cv2.resize(raw_frame, (640, 360), interpolation=cv2.INTER_NEAREST)
            target_data = self.vision.process_frame(ai_tile)
            
            active_ptz = self.ptz_controllers[self.active_camera_id]
            if target_data:
                was_tracking = True
                active_ptz.track_target(target_data['target_x'], target_data['target_y'], 640, 360)
                active_ptz.handle_dynamic_zoom(target_data['is_walking'], target_data['is_standing_still'])
                self.tracking_status_text = "TRACKING TARGET ACTIVE"
                
                if step_counter % 3 == 0:
                    self.obs.auto_switch_based_on_profile(target_data['face_profile'])
            else:
                if was_tracking:
                    active_ptz.stop()
                    was_tracking = False
                self.tracking_status_text = "SEARCHING / WAITING TARGET"
                    
            # Pumzi nyepesi (~15 FPS pace) inagusa ucheshi na kukiwezesha kioo kupozika salama PC yenu
            time.sleep(0.04)

    def start(self):
        for controller in self.ptz_controllers.values():
            controller.connect()
        self.obs.connect()
        
        print("[Remote Engine] Inatandaza mtiririko mwepesi kabisa (Ultra-Lightweight Standby Mode)...")
        # HATUIMWAKISHI Video Stream mwanzo! AI ipo Standby hadi kitufe cha [A] kibofywe kuondoa kabisa uzito
            
        scene_map = {1: "Num1", 2: "Num2", 3: "Num3"}
        self.obs.switch_scene(scene_map.get(self.active_camera_id, "Num1"))
            
        print("[System] 🪄 MAUCHAWI ENGINE IMENYANYUKA NYEPESI SANAA! Tazama LIVE zote moja kwa moja kwenye OBS PC ya 2!")
        print("[System] 💡 Kidokezo: Bofya [A] kwenye console ukihitaji AI iamke ku-track mtu aliyekwenye kamera inayotanga!")
        
        self.running = True
        self.ai_thread = threading.Thread(target=self._ai_worker_loop, daemon=True)
        self.ai_thread.start()
        
        # Tengeneza dirisha dogo JEPESI la maandishi tu bila "video heavy weight" ili kumilikishika kwa Hotkeys kiubani
        console_w, console_h = 560, 260
        dashboard_bg = np.zeros((console_h, console_w, 3), dtype=np.uint8)
        
        while self.running:
            override_active, m_pan, m_tilt, m_zoom, switch_cam_id = self.joystick.poll_events()
            self.manual_override = override_active
            
            if switch_cam_id is not None:
                self.switch_camera(switch_cam_id)
                
            active_ptz = self.ptz_controllers[self.active_camera_id]
            
            key = cv2.waitKey(20) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('m'):
                self.ai_suspended = True
                if self.stream is not None:
                    self.stream.release()
                    self.stream = None
                print("[Control Panel] 🛑 AI Imezimwa na mtiririko wa video (RTSP) umekatwa kuongeza spidi (Zero CPU Load)!")
                active_ptz.stop()
            elif key == ord('a'):
                if self.ai_suspended or self.stream is None:
                    self.ai_suspended = False
                    print(f"[Control Panel] 🤖 AI AUTO-TRACKING Inakimbia! Inajiunganisha kwenye CAM {self.active_camera_id}...")
                    if self.stream is None:
                        self.stream = ResilientRTSPStream(CAMERAS[self.active_camera_id]["rtsp"], name=f"Cam {self.active_camera_id}")
                        self.stream.start()
                else:
                    print("[Control Panel] 🤖 AI TRACER Imeshawaka tayari!")
            elif key == ord('1'): self.switch_camera(1)
            elif key == ord('2'): self.switch_camera(2)
            elif key == ord('3'): self.switch_camera(3)
                
            if override_active:
                active_ptz.send_visca_command(m_pan, m_tilt)
                
            # Render Kichefu cha Maandishi matupu na jipumbazishe (HAKUNA VIDEO NZITO KIONGEZA LAG WALA MTONGARIZO)
            board = dashboard_bg.copy()
            board[:] = (15, 20, 25) # Cool sleek slate grey
            
            cv2.rectangle(board, (2, 2), (console_w - 3, console_h - 3), (120, 120, 120), 2)
            cv2.putText(board, "PTZ AI & OBS MASTER CONTROLLER", (25, 38), cv2.FONT_HERSHEY_DUPLEX, 0.7, (0, 215, 255), 2)
            cv2.line(board, (20, 52), (console_w - 20, 52), (70, 70, 70), 2)
            
            active_label = CAMERAS[self.active_camera_id]['label']
            obs_scene = scene_map.get(self.active_camera_id, "Num1")
            
            mode_color = (0, 140, 255) if self.ai_suspended else ((0, 0, 255) if override_active else (0, 255, 0))
            
            cv2.putText(board, f"ACTIVE ON-AIR  : CAM {self.active_camera_id} ({active_label})", (25, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.58, (255, 255, 255), 2)
            cv2.putText(board, f"OBS LIVE SCENE : {obs_scene} -> (Check PC 2)", (25, 125), cv2.FONT_HERSHEY_SIMPLEX, 0.58, (255, 255, 255), 2)
            cv2.putText(board, f"AI AUTO MODE   : {self.tracking_status_text}", (25, 160), cv2.FONT_HERSHEY_SIMPLEX, 0.54, mode_color, 2)
            
            cv2.line(board, (20, 185), (console_w - 20, 185), (50, 50, 50), 1)
            cv2.putText(board, "[1] [2] [3] : Select Cam   |  [M] : Manual Panel Mode", (22, 215), cv2.FONT_HERSHEY_SIMPLEX, 0.46, (190, 190, 190), 1)
            cv2.putText(board, "[A] : Engage AI Tracker  |  [Q] : Quit Production", (22, 242), cv2.FONT_HERSHEY_SIMPLEX, 0.46, (190, 190, 190), 1)
            
            cv2.imshow("PTZ Operations Console (Zero Video Load)", board)
            
        self.running = False
        if self.ai_thread:
            self.ai_thread.join(timeout=0.4)
        if self.stream:
            self.stream.release()
        cv2.destroyAllWindows()
        for controller in self.ptz_controllers.values():
            controller.stop()
        print("[System] Mfumo umelipukuliwa salama hapa.")

if __name__ == "__main__":
    orchestrator = SystemOrchestrator()
    orchestrator.start()
