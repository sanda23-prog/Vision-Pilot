"""Offline text-to-speech on a background thread so the video never freezes."""
import queue
import threading
import time


class Voice:
    def __init__(self, enabled=True):
        self.enabled = enabled
        self.queue = queue.Queue()
        self.last = {}
        threading.Thread(target=self._run, daemon=True).start()

    def _run(self):
        try:
            try:
                import comtypes  # Windows speech needs COM set up per thread
                comtypes.CoInitialize()
            except Exception:
                pass
            import pyttsx3
            engine = pyttsx3.init()
            engine.setProperty("rate", 175)
        except Exception as e:
            print(f"[VOICE] Speech unavailable ({e}). Messages will print only.")
            return
        while True:
            text = self.queue.get()
            try:
                engine.say(text)
                engine.runAndWait()
            except Exception as e:
                print(f"[VOICE] error: {e}")

    def say(self, text, key=None, cooldown=10):
        """Speak unless the same key was spoken recently. Returns True if spoken."""
        key = key or text
        now = time.time()
        if now - self.last.get(key, 0) < cooldown:
            return False
        self.last[key] = now
        print(f"[VOICE] {text}")
        if self.enabled and self.queue.qsize() < 3:
            self.queue.put(text)
        return True
