# pyrefly: ignore [missing-import]
import pygame
import sys
import time

def main():
    pygame.init()
    pygame.joystick.init()
    
    count = pygame.joystick.get_count()
    if count == 0:
        print("[Joystick Test] HAKUNA Joystick/Control Panel yoyote iliyogunduliwa!")
        print("Tafadhali hakikisha umeichomeka kwenye USB ya PC yako.")
        sys.exit()
        
    print(f"[Joystick Test] Imepata joysticks {count} zilizounganishwa:")
    for i in range(count):
        js = pygame.joystick.Joystick(i)
        js.init()
        print(f"  [{i}]: {js.get_name()}")
        print(f"       Axes count: {js.get_numaxes()}")
        print(f"       Buttons count: {js.get_numbuttons()}")
        print(f"       Hats count: {js.get_numhats()}")
        
    # Tumia ya kwanza kama default
    js = pygame.joystick.Joystick(0)
    js.init()
    print(f"\n[Joystick Test] Anza kufanya majaribio na: {js.get_name()}")
    print("Sogeza joystick yako au bonyeza vitufe ili kuona matokeo. Bonyeza Ctrl+C kusitisha.")
    print("-" * 50)
    
    try:
        while True:
            pygame.event.pump()
            
            # Soma axes zote
            active_axes = []
            for i in range(js.get_numaxes()):
                val = js.get_axis(i)
                # Deadzone of 0.05
                if abs(val) > 0.05:
                    active_axes.append(f"Axis {i}: {val:+.2f}")
                    
            # Soma buttons zote
            active_buttons = []
            for i in range(js.get_numbuttons()):
                if js.get_button(i):
                    active_buttons.append(f"Button {i}")
                    
            # Soma hats zote
            active_hats = []
            for i in range(js.get_numhats()):
                val = js.get_hat(i)
                if val != (0, 0):
                    active_hats.append(f"Hat {i}: {val}")
                    
            if active_axes or active_buttons or active_hats:
                output = []
                if active_axes: output.append(", ".join(active_axes))
                if active_buttons: output.append(", ".join(active_buttons))
                if active_hats: output.append(", ".join(active_hats))
                print(f"[INPUT] " + " | ".join(output))
                
            time.sleep(0.1)
            
    except KeyboardInterrupt:
        print("\nMajaribio yamekamilika.")
        pygame.quit()

if __name__ == "__main__":
    main()
