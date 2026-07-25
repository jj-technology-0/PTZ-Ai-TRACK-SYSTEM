# pyrefly: ignore [missing-import]
import pygame
import time

class JoystickOverride:
    """
    Hybrid Override (Manual Joystick Hook) & Dynamic Hot-Plug:
    Inasikiliza Joystick au kidhibiti hata kikichomekwa baada ya programu kuamka na kusitisha AI chini ya milisekunde!
    """
    def __init__(self, resume_timeout=4.0):
        pygame.init()
        pygame.joystick.init()
        
        self.joystick = None
        self.check_joystick_connection()
        self.resume_timeout = resume_timeout
        self.last_input_time = 0
        self.manual_override_active = False
        self.last_check_time = 0
        
    def check_joystick_connection(self):
        try:
            if pygame.joystick.get_count() > 0 and not self.joystick:
                self.joystick = pygame.joystick.Joystick(0)
                self.joystick.init()
                print(f"[Joystick] Imegundua Joystick mkononi: {self.joystick.get_name()}")
        except Exception:
            pass
            
    def poll_events(self):
        """
        Kusoma input kutoka kwenye Joystick ya PC kutarudisha hali zote papo hapo.
        """
        pygame.event.pump()
        
        # Jaribu kugundua kitufe tena endapo ulikichomeka chelewa (Kila baade ya sekunde 2)
        if not self.joystick and (time.time() - self.last_check_time > 2.0):
            self.last_check_time = time.time()
            self.check_joystick_connection()
            
        if not self.joystick:
            return False, 0, 0, 0, None
            
        switch_to_camera_id = None
        try:
            if self.joystick.get_button(0): switch_to_camera_id = 1
            elif self.joystick.get_button(1): switch_to_camera_id = 2
            elif self.joystick.get_button(2): switch_to_camera_id = 3
        except Exception:
            pass
            
        pan_val = self.joystick.get_axis(0) if self.joystick.get_numaxes() > 0 else 0
        tilt_val = self.joystick.get_axis(1) if self.joystick.get_numaxes() > 1 else 0
        
        # Deadzone filter isio na kero
        if abs(pan_val) < 0.12: pan_val = 0
        if abs(tilt_val) < 0.12: tilt_val = 0
        
        is_moving = abs(pan_val) > 0 or abs(tilt_val) > 0
        current_time = time.time()
        
        if is_moving:
            self.last_input_time = current_time
            if not self.manual_override_active:
                print("[Joystick] MANUAL OVERRIDE ENGAGED! (Operator Yupo usoni, AI Isimame mitaala zake)")
            self.manual_override_active = True
        else:
            if self.manual_override_active and (current_time - self.last_input_time > self.resume_timeout):
                print("[Joystick] MANUAL OVERRIDE DISENGAGED. (Kurejea kwa AI kiulaini)")
                self.manual_override_active = False
                
        pan_manual = pan_val * 24
        tilt_manual = tilt_val * 20
        
        return self.manual_override_active, pan_manual, tilt_manual, 0, switch_to_camera_id
