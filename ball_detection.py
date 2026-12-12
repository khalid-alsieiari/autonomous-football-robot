"""Backward-compatible entry point (original capstone module)."""
from robot.detection import detect_ball as _detect, HSVRange, make_test_frame
from robot.steering import steer as _steer

def detect_ball(frame_hsv, lower=(35, 80, 80), upper=(85, 255, 255)):
    """Return (x, y) centre of the ball region, or None."""
    result = _detect(frame_hsv, HSVRange(lower[0], upper[0], lower[1], lower[2]), min_pixels=1)
    return (result.x, result.y) if result else None

def steer(ball_x, frame_width=320):
    """Decide movement from ball x position."""
    if ball_x is None:
        return "search"
    if ball_x < frame_width * 0.4:
        return "left"
    if ball_x > frame_width * 0.6:
        return "right"
    return "forward"

__all__ = ["detect_ball", "steer", "make_test_frame"]
