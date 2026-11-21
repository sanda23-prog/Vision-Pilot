"""On-screen HUD drawn over the webcam feed."""
import cv2

FONT = cv2.FONT_HERSHEY_SIMPLEX


def _panel(frame, x, y, w, h, alpha=0.55):
    sub = frame[y:y + h, x:x + w]
    if sub.size == 0:
        return
    dark = sub.copy()
    dark[:] = (20, 20, 20)
    frame[y:y + h, x:x + w] = cv2.addWeighted(dark, alpha, sub, 1 - alpha, 0)


def draw_hud(frame, fps, on, voice_on, gesture, posture, faces, has_owner):
    lines = [
        (f"VisionPilot   {fps:4.1f} FPS", (0, 255, 255)),
        (f"[G] Gesture: {gesture if on['gestures'] else 'off'}", None),
        (f"[P] Posture: {posture if on['posture'] else 'off'}", None),
        (f"[F] Faces:   {faces if on['faces'] else 'off'}", None),
        (f"[O] Objects: {'on' if on['objects'] else 'off'}   "
         f"[M] Motion: {'on' if on['motion'] else 'off'}", None),
        (f"[V] Voice: {'on' if voice_on else 'off'}   [C] Recalibrate   [Q] Quit", None),
    ]
    if not has_owner:
        lines.append(("Press R to register your face as owner", (0, 200, 255)))

    h = 26 * len(lines) + 12
    _panel(frame, 8, 8, 470, h)
    for i, (text, color) in enumerate(lines):
        cv2.putText(frame, text, (18, 32 + i * 26), FONT, 0.55,
                    color or (235, 235, 235), 1, cv2.LINE_AA)


def draw_alerts(frame, alerts):
    if not alerts:
        return
    h, w = frame.shape[:2]
    seen = []
    for a in alerts:
        if a not in seen:
            seen.append(a)
    box_h = 34 * len(seen) + 10
    _panel(frame, 0, h - box_h, w, box_h, alpha=0.6)
    for i, text in enumerate(seen):
        cv2.putText(frame, text, (18, h - box_h + 32 + i * 34), FONT, 0.8,
                    (60, 60, 255), 2, cv2.LINE_AA)
