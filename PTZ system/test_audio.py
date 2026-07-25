# pyrefly: ignore [missing-import]
import sounddevice as sd
# pyrefly: ignore [missing-import]
import numpy as np
import sys
import time

def main():
    print("--- Orodha ya Vifaa vya Sauti (Audio Devices) ---")
    try:
        devices = sd.query_devices()
    except Exception as e:
        print(f"Error querying audio devices: {e}")
        print("Tafadhali hakikisha sounddevice imesakinishwa vizuri na PortAudio inafanya kazi.")
        sys.exit(1)
        
    print(devices)
    
    # Tafuta kifaa kilicho na jina la "Blackmagic" au "ATEM" au tumia default input
    default_input_idx = sd.default.device[0]
    target_idx = None
    
    print("\nTafuta kifaa cha ATEM / Blackmagic...")
    for idx, dev in enumerate(devices):
        if dev['max_input_channels'] > 0:
            name = dev['name'].lower()
            if 'blackmagic' in name or 'atem' in name or 'decklink' in name:
                target_idx = idx
                print(f"[IMEGUNDULIKA] Kifaa kilicholengwa: [{idx}] {dev['name']}")
                break
                
    if target_idx is None:
        target_idx = default_input_idx
        print(f"[INFO] Hakuna kifaa chenye jina 'Blackmagic' au 'ATEM' kilichogunduliwa moja kwa moja.")
        if target_idx >= 0:
            print(f"Tutatumia kifaa cha msingi cha pembejeo (Default Input Device): [{target_idx}] {devices[target_idx]['name']}")
        else:
            print("[Error] Hakuna kifaa chochote cha pembejeo (input device) kinachofanya kazi kwenye PC hii!")
            sys.exit(1)
        
    print(f"\nKuanzisha usomaji wa sauti kwenye kifaa: [{target_idx}] {devices[target_idx]['name']}")
    print("Ongea kwenye mic au weka sauti kwenye mixer ili kuona viwango (levels) vya sauti. Bonyeza Ctrl+C kusitisha.")
    print("-" * 60)
    
    # Callback inayopiga kila baada ya muda mfupi kupokea audio samples
    def callback(indata, frames, time_info, status):
        if status:
            print(f"Status Error: {status}", file=sys.stderr)
        # Calculate RMS (Root Mean Square) for volume level
        rms = np.sqrt(np.mean(np.square(indata)))
        # Convert to dBFS (relative to full scale)
        db = 20 * np.log10(rms + 1e-6)
        
        # ASCII representation (e.g. up to 40 characters)
        # dB ranges typically from -60dB (silence) to 0dB (clipping)
        # Normalize to 0-40 range for printing
        bars = int(max(0, (db + 60) * (40 / 60)))
        print(f"RMS: {rms:.4f} | dBFS: {db:6.1f} dB | " + "#" * bars)

    try:
        with sd.InputStream(device=target_idx, channels=1, callback=callback, dtype='float32'):
            while True:
                time.sleep(0.5)
    except KeyboardInterrupt:
        print("\nMajaribio ya sauti yamekamilika.")
    except Exception as e:
        print(f"\nError wakati wa kusoma sauti: {e}")

if __name__ == "__main__":
    main()
