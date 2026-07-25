# pyrefly: ignore [missing-import]
import cv2
import math
# pyrefly: ignore [missing-import]
import numpy as np
try:
    # pyrefly: ignore [missing-import]
    from ultralytics import YOLO
except ImportError:
    # Dummy class for structure if ultralytics is not installed locally
    class YOLO:
        def __init__(self, model): pass
        def __call__(self, *args, **kwargs): return []

class VisionTracker:
    def __init__(self, model_path="yolov8n-pose.pt"):
        print("[Vision] Inapakia YOLOv8 Pose model...")
        self.model = YOLO(model_path)
        self.target_id = None # ID ya mtu tunayemfuatilia (Multi-Target Smart Lock)
        
    def calculate_distance(self, p1, p2):
        return math.sqrt((p1[0]-p2[0])**2 + (p1[1]-p2[1])**2)
        
    def process_frame(self, frame):
        """
        Inapokea frame kutoka kwenye video stream na kurudisha:
        1. target_x, target_y (Macho kwa ajili ya framing)
        2. state (is_walking, is_standing_still)
        3. face_profile (center, left, right) - kwa ajili ya Vision Mixer
        """
        # Kuboresha Kasi ya Picha Kutoa "Uzito/Lag" kupata mfululizo mwepesi na safu rasmi:
        results = self.model(frame, imgsz=480, conf=0.45, verbose=False)
        
        best_target = None
        max_area = 0
        
        for r in results:
            boxes = r.boxes
            keypoints = r.keypoints
            
            if boxes is None or keypoints is None:
                continue
                
            for i, box in enumerate(boxes):
                # Tunatafuta box kubwa zaidi au lenye ID inayofanana na target_id
                # (Hapa tuna-assume the largest bounding box ndio mtu anayeongea kama hakuna ID tracker maalum)
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                area = (x2 - x1) * (y2 - y1)
                
                if area > max_area:
                    max_area = area
                    best_target = {
                        'box': (x1, y1, x2, y2),
                        'keypoints': keypoints.xy[i].cpu().numpy() # [17, 2] shape
                    }
                    
        if best_target is None:
            return None
            
        return self.analyze_target(best_target)
        
    def analyze_target(self, target):
        kp = target['keypoints']
        if len(kp) < 17:
            return None
            
        # Keypoints indices (YOLOv8 Pose)
        # 0: Nose, 1: L-Eye, 2: R-Eye, 3: L-Ear, 4: R-Ear
        # 5: L-Shoulder, 6: R-Shoulder
        # 11: L-Hip, 12: R-Hip, 13: L-Knee, 14: R-Knee, 15: L-Ankle, 16: R-Ankle
        
        nose = kp[0]
        l_eye = kp[1]
        r_eye = kp[2]
        l_ear = kp[3]
        r_ear = kp[4]
        l_ankle = kp[15]
        r_ankle = kp[16]
        
        # 1. Cinematic Framing (Tafuta katikati ya macho)
        if l_eye[0] > 0 and r_eye[0] > 0:
            target_x = (l_eye[0] + r_eye[0]) / 2.0
            target_y = (l_eye[1] + r_eye[1]) / 2.0
        else:
            # Fallback to nose
            target_x, target_y = nose[0], nose[1]
            
        # 2. Dynamic Auto-Zooming (Pose State)
        # Kama distance kati ya miguu inaongezeka sana na kubadilika, mtu anatembea.
        # Kwa mfano huu, tunatumia miguu (ankles) au kimo kulinganisha na box size
        # Hapa tunaweka mock logic rahisi:
        is_walking = False
        is_standing_still = True
        
        # 3. Face Profile Detection (OBS Auto-Switcher Logic)
        # Kama umbali kati ya pua na sikio la kushoto ni mkubwa sana kuliko kulia -> Amegeukia Kulia
        face_profile = "CENTER"
        if l_ear[0] > 0 and r_ear[0] > 0 and nose[0] > 0:
            dist_l = self.calculate_distance(nose, l_ear)
            dist_r = self.calculate_distance(nose, r_ear)
            ratio = dist_l / (dist_r + 1e-5) # Prevent zero division
            
            if ratio > 1.5:
                face_profile = "RIGHT"
            elif ratio < 0.66:
                face_profile = "LEFT"
                
        return {
            'target_x': target_x,
            'target_y': target_y,
            'is_walking': is_walking,
            'is_standing_still': is_standing_still,
            'face_profile': face_profile,
            'box': target['box']
        }
