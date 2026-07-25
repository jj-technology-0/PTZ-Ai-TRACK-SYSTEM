# pyrefly: ignore [missing-import]
import re

import obsws_python as obs


class OBSSwitcher:
    """
    Kudhibiti OBS Studio (Vision Mixer).
    Inabadilisha Scenes kulingana na wapi mhusika amegeukia.
    """

    def __init__(self, host="localhost", port=4455, password="secret_password"):
        self.host = host
        self.port = port
        self.password = password
        self.client = None
        self.current_scene = None
        self.available_scenes = []

    def connect(self):
        try:
            self.client = obs.ReqClient(host=self.host, port=self.port, password=self.password, timeout=3)
            print("[OBS] Imeunganishwa kwenye OBS WebSocket")
            self.refresh_scene_list()
        except Exception as e:
            print(f"[OBS] Imeshindwa kuunganishwa na OBS: {e}")

    def refresh_scene_list(self):
        if not self.client:
            return []

        try:
            resp = self.client.get_scene_list()
            self.available_scenes = [
                s["sceneName"] if isinstance(s, dict) else getattr(s, "scene_name", str(s))
                for s in resp.scenes
            ]
            print(f"[OBS] ORODHA YA SCENES ZILIZOPO KWENYE OBS YAKO KWA SASA: {self.available_scenes}")
            return self.available_scenes
        except Exception as e:
            print(f"[OBS] Imeshindwa kuomba orodha ya Scenes: {e}")
            return self.available_scenes

    def _normalize_scene_name(self, value):
        if not value:
            return ""

        value = value.lower().replace("&", " and ")
        value = re.sub(r"[^a-z0-9]+", " ", value).strip()
        tokens = [token for token in value.split() if token]
        normalized_tokens = []
        for token in tokens:
            if token in {"cam", "camera"}:
                normalized_tokens.append("camera")
            elif token in {"scene", "scenes"}:
                continue
            else:
                normalized_tokens.append(token)
        return " ".join(normalized_tokens)

    def _resolve_scene_name(self, scene_name):
        if not scene_name:
            return None

        if self.available_scenes and scene_name in self.available_scenes:
            return scene_name

        if not self.available_scenes:
            self.refresh_scene_list()

        if not self.available_scenes:
            return None

        target_normalized = self._normalize_scene_name(scene_name)
        best_match = None
        best_score = -1

        for candidate in self.available_scenes:
            candidate_normalized = self._normalize_scene_name(candidate)
            if not candidate_normalized:
                continue

            if candidate_normalized == target_normalized:
                return candidate

            target_tokens = set(target_normalized.split())
            candidate_tokens = set(candidate_normalized.split())
            overlap = len(target_tokens & candidate_tokens)
            if target_tokens and candidate_tokens:
                if target_tokens.issubset(candidate_tokens) or candidate_tokens.issubset(target_tokens):
                    overlap += 1
            if target_normalized.startswith(candidate_normalized) or candidate_normalized.startswith(target_normalized):
                overlap += 1

            if overlap > best_score:
                best_score = overlap
                best_match = candidate

        if best_score >= 2:
            return best_match

        return None

    def switch_scene(self, scene_name):
        if not self.client:
            return

        resolved_scene_name = self._resolve_scene_name(scene_name)
        if not resolved_scene_name:
            print(f"[OBS] ILANI: Hakuna Scene iliyo na jina la '{scene_name}' kwenye OBS Studio yako! Angalau tumia: {self.available_scenes}")
            return

        if self.current_scene == resolved_scene_name:
            return

        try:
            self.client.set_current_program_scene(resolved_scene_name)
            self.current_scene = resolved_scene_name
            print(f"[OBS] Cut -> {resolved_scene_name}")
        except Exception as e:
            print(f"[OBS] Error switching scene: {e}")

    def auto_switch_based_on_profile(self, profile_direction):
        """
        AI Vision Mixer Logic:
        Kama mtu amegeukia Kushoto -> "Num2" (Camera 2 / 192.168.1.12).
        Kama amegeukia Kulia -> "Num3" (Camera 3 / 192.168.1.13).
        Kama yupo Kati -> "Num1" (Camera 1 / 192.168.1.11).
        """
        if profile_direction == "LEFT":
            self.switch_scene("Num2")
        elif profile_direction == "RIGHT":
            self.switch_scene("Num3")
        else:
            self.switch_scene("Num1")
