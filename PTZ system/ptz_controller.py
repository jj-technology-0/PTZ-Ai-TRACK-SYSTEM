import time
import socket
import struct

class PIDController:
    """
    PID Controller for calculating smooth Pan and Tilt speeds.
    """
    def __init__(self, p=0.1, i=0.01, d=0.05):
        self.kp = p
        self.ki = i
        self.kd = d
        self.prev_error = 0
        self.integral = 0
        
    def calculate(self, error, dt):
        if dt <= 0: return 0
        
        self.integral += error * dt
        derivative = (error - self.prev_error) / dt
        
        output = (self.kp * error) + (self.ki * self.integral) + (self.kd * derivative)
        self.prev_error = error
        
        return output
        
    def reset(self):
        self.prev_error = 0
        self.integral = 0

class PTZController:
    """
    Kudhibiti Kamera ya PTZ kutumia PID kwa Smooth Easing.
    Inatumia VISCA over IP kupitia UDP kwenye port 52381.
    """
    def __init__(self, ip_address, port=52381):
        self.ip_address = ip_address
        self.port = port
        # Set PID controllers kwa Pan na Tilt. 
        # Values hizi (Tuning) zinaweza kubadilika kulingana na kamera.
        self.pid_x = PIDController(p=0.05, i=0.001, d=0.01)
        self.pid_y = PIDController(p=0.05, i=0.001, d=0.01)
        self.last_time = time.time()
        
        # Zoom Tracking
        self.stationary_start_time = None
        self.current_zoom_level = 1.0 # Base zoom
        
        # VISCA IP Specifics
        self.socket = None
        self.sequence_number = 1
        
    def connect(self):
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self.socket.setblocking(False)
            print(f"[PTZ] Socket imeanzishwa kwa ajili ya {self.ip_address}:{self.port}")
        except Exception as e:
            print(f"[PTZ] Imeshindwa kuunda socket ya VISCA: {e}")
            
    def send_payload(self, payload):
        """
        Kufungasha VISCA payload ndani ya VISCA over IP UDP packet na kuituma.
        """
        if not self.socket:
            print("[PTZ Warning] Socket haijaunganishwa bado!")
            return
            
        # Header (8 bytes):
        # - Payload Type: 0x0100 (Command)
        # - Payload Length: len(payload) (2 bytes)
        # - Sequence Number: self.sequence_number (4 bytes)
        header = struct.pack('>HHI', 0x0100, len(payload), self.sequence_number)
        packet = header + payload
        
        try:
            self.socket.sendto(packet, (self.ip_address, self.port))
            self.sequence_number += 1
        except Exception as e:
            print(f"[PTZ Error] Imeshindwa kutuma UDP packet: {e}")
        
    def send_visca_command(self, pan_speed, tilt_speed):
        """
        Kutuma speed kwenda kwenye kamera. Speed mara nyingi ni kati ya -24 hadi 24 kwa Pan, na -20 hadi 20 kwa tilt.
        """
        pan_val = int(abs(pan_speed))
        tilt_val = int(abs(tilt_speed))
        
        # Deadzone filter na direction mapping
        # 01 = Left/Up, 02 = Right/Down, 03 = Stop
        v = max(1, min(pan_val, 24)) if pan_val >= 2 else 0
        w = max(1, min(tilt_val, 20)) if tilt_val >= 2 else 0
        
        ym = 2 if pan_speed > 0 else (1 if pan_speed < 0 else 3)
        if v == 0:
            ym = 3
            
        tm = 2 if tilt_speed > 0 else (1 if tilt_speed < 0 else 3)
        if w == 0:
            tm = 3
            
        # VISCA Command for Pan/Tilt drive
        # 81 01 06 01 VV WW YM TM FF
        payload = bytes([0x81, 0x01, 0x06, 0x01, v, w, ym, tm, 0xFF])
        self.send_payload(payload)
        
    def send_zoom_command(self, action):
        """
        Kutuma commands za Zoom In au Zoom Out (Tele/Wide)
        """
        if action == "ZOOM_IN":
            # Zoom Tele (Variable speed 4 out of 7 as default)
            # 81 01 04 07 2p FF -> 81 01 04 07 24 FF
            payload = bytes([0x81, 0x01, 0x04, 0x07, 0x24, 0xFF])
            self.send_payload(payload)
            print("[PTZ] Zooming IN (Cinematic Close-up)")
        elif action == "ZOOM_OUT":
            # Zoom Wide (Variable speed 4 out of 7 as default)
            # 81 01 04 07 3p FF -> 81 01 04 07 34 FF
            payload = bytes([0x81, 0x01, 0x04, 0x07, 0x34, 0xFF])
            self.send_payload(payload)
            print("[PTZ] Zooming OUT (Walking/Wide Shot)")
        elif action == "STOP":
            # Zoom Stop
            # 81 01 04 07 00 FF
            payload = bytes([0x81, 0x01, 0x04, 0x07, 0x00, 0xFF])
            self.send_payload(payload)
            
    def track_target(self, target_x, target_y, frame_w, frame_h):
        """
        Cinematic Framing (Rule of Thirds).
        Tunataka macho (target_y) yawe kwenye 'Upper Third' ya fremu.
        Tunataka mtu (target_x) awe katikati ya fremu kimlalo.
        """
        current_time = time.time()
        dt = current_time - self.last_time
        self.last_time = current_time
        
        desired_x = frame_w / 2.0
        desired_y = frame_h / 3.0 # Upper Third rule
        
        error_x = target_x - desired_x
        error_y = target_y - desired_y
        
        # Calculate speeds using PID
        pan_speed = self.pid_x.calculate(error_x, dt)
        tilt_speed = self.pid_y.calculate(error_y, dt)
        
        self.send_visca_command(pan_speed, tilt_speed)
        
    def handle_dynamic_zoom(self, is_walking, is_standing_still):
        """
        Dynamic Auto-Zooming (Context-Aware Zoom)
        """
        current_time = time.time()
        
        if is_walking:
            # Kama anatembea haraka, fanya Zoom out ili usimkose
            self.stationary_start_time = None
            self.send_zoom_command("ZOOM_OUT")
        elif is_standing_still:
            # Kama amesimama, anza kuhesabu muda
            if self.stationary_start_time is None:
                self.stationary_start_time = current_time
            
            # Akikaa kwa sekunde 5, Zoom In (Cinematic Close-up)
            elapsed = current_time - self.stationary_start_time
            if elapsed >= 5.0:
                self.send_zoom_command("ZOOM_IN")
        else:
            # Default state (Amesimama lakini muda haujafika bado, au anatembea taratibu sana)
            self.send_zoom_command("STOP")
            
    def stop(self):
        self.send_visca_command(0, 0)
        self.send_zoom_command("STOP")
        self.pid_x.reset()
        self.pid_y.reset()
