"""Autonomous Football Robot - computer vision capstone.
Camera-based ball detection using HSV colour thresholds (ESP32-S3 / Arduino prototype).
"""
def detect_ball(frame_hsv, lower=(35, 80, 80), upper=(85, 255, 255)):
    """Return (x, y) centre of the largest green-ball region, or None.
    frame_hsv: 2D list of (h, s, v) pixels (OpenCV-style values)."""
    points = [(x, y) for y, row in enumerate(frame_hsv) for x, (h, s, v) in enumerate(row)
              if lower[0] <= h <= upper[0] and s >= lower[1] and v >= lower[2]]
    if not points:
        return None
    return (sum(p[0] for p in points) // len(points), sum(p[1] for p in points) // len(points))

def steer(ball_x, frame_width=320):
    """Decide movement from ball position."""
    if ball_x is None: return "search"
    if ball_x < frame_width * 0.4: return "left"
    if ball_x > frame_width * 0.6: return "right"
    return "forward"
