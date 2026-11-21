"""Turns hand landmarks into mouse / keyboard actions.

Gestures:
  Index finger up            -> move cursor
  Quick pinch (thumb+index)  -> click
  Hold pinch                 -> drag
  Index + middle up          -> scroll (move hand up/down)
  Index + middle + ring up   -> volume (hand high = up, low = down)
  Open palm held 1s          -> pause / resume control
  Fist                       -> idle
"""
import math
import time

import numpy as np
import pyautogui

import config

pyautogui.FAILSAFE = False
pyautogui.PAUSE = 0  # no built-in delay, otherwise the FPS tanks

TIPS = [8, 12, 16, 20]   # index, middle, ring, pinky tips
PIPS = [6, 10, 14, 18]   # the joints below them


class GestureController:
    def __init__(self):
        self.screen_w, self.screen_h = pyautogui.size()
        self.prev_x = self.prev_y = None
        self.paused = False
        self.palm_start = None
        self.palm_fired = False
        self.pinch_start = None
        self.dragging = False
        self.last_scroll_y = None
        self.last_volume = 0.0

    # ---------- helpers ----------
    @staticmethod
    def _fingers_up(L):
        return [L[t].y < L[p].y for t, p in zip(TIPS, PIPS)]

    def _move(self, tip, w, h):
        m = config.CAMERA_MARGIN
        x = np.interp(tip.x * w, (m, w - m), (0, self.screen_w - 1))
        y = np.interp(tip.y * h, (m, h - m), (0, self.screen_h - 1))
        if self.prev_x is None:
            self.prev_x, self.prev_y = x, y
        s = max(1, config.SMOOTHING)
        self.prev_x += (x - self.prev_x) / s
        self.prev_y += (y - self.prev_y) / s
        pyautogui.moveTo(self.prev_x, self.prev_y)

    def _release(self):
        if self.dragging:
            pyautogui.mouseUp()
            self.dragging = False
        self.pinch_start = None

    def idle(self):
        """Call when no hand is visible or control is disabled."""
        self._release()
        self.palm_start = None
        self.last_scroll_y = None
        return "PAUSED" if self.paused else "No hand"

    # ---------- main ----------
    def update(self, landmarks, w, h):
        L = landmarks.landmark
        now = time.time()
        index, middle, ring, pinky = self._fingers_up(L)
        hand_size = math.hypot(L[0].x - L[9].x, L[0].y - L[9].y) or 1e-6
        pinch = math.hypot(L[4].x - L[8].x, L[4].y - L[8].y) / hand_size

        # Open palm -> pause / resume
        if index and middle and ring and pinky and pinch > 0.5:
            self._release()
            if self.palm_start is None:
                self.palm_start, self.palm_fired = now, False
            elif (not self.palm_fired
                  and now - self.palm_start >= config.PALM_HOLD_SECONDS):
                self.paused = not self.paused
                self.palm_fired = True
            return "PAUSED" if self.paused else "Open palm (hold to pause)"
        self.palm_start = None

        if self.paused:
            return "PAUSED - hold open palm to resume"

        # Volume
        if index and middle and ring and not pinky:
            self._release()
            self.last_scroll_y = None
            if now - self.last_volume > config.VOLUME_STEP_SECONDS:
                if L[8].y < 0.4:
                    pyautogui.press("volumeup")
                    self.last_volume = now
                    return "Volume UP"
                if L[8].y > 0.6:
                    pyautogui.press("volumedown")
                    self.last_volume = now
                    return "Volume DOWN"
            return "Volume mode"

        # Scroll
        if index and middle and not ring:
            self._release()
            y = L[8].y
            if self.last_scroll_y is not None:
                dy = self.last_scroll_y - y
                if abs(dy) > config.SCROLL_DEADZONE:
                    pyautogui.scroll(int(dy * config.SCROLL_SPEED))
            self.last_scroll_y = y
            return "Scroll"
        self.last_scroll_y = None

        # Pinch -> click / drag (cursor frozen during a quick click)
        if pinch < config.PINCH_RATIO and not middle:
            if self.pinch_start is None:
                self.pinch_start = now
            if (not self.dragging
                    and now - self.pinch_start >= config.DRAG_HOLD_SECONDS):
                pyautogui.mouseDown()
                self.dragging = True
            if self.dragging:
                self._move(L[8], w, h)
                return "Dragging"
            return "Pinch..."

        # Pinch just released
        if self.pinch_start is not None:
            was_dragging = self.dragging
            self._release()
            if not was_dragging:
                pyautogui.click()
                return "Click"
            return "Dropped"

        # Move cursor
        if index and not middle:
            self._move(L[8], w, h)
            return "Move cursor"

        return "Idle"
