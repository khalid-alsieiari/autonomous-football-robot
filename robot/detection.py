"""HSV ball detection.

The capstone robot uses an ESP32-S3 camera. Frames are converted to HSV
because colour thresholds in HSV are far more stable under changing light
than RGB thresholds. This module is hardware-independent: it works on a
2D grid of (h, s, v) pixels so the logic can be unit-tested on a laptop
before being ported to the microcontroller.
"""
from dataclasses import dataclass

@dataclass(frozen=True)
class HSVRange:
    """Inclusive HSV bounds for the ball colour (OpenCV-style ranges)."""
    h_min: int = 35
    h_max: int = 85
    s_min: int = 80
    v_min: int = 80

    def contains(self, pixel):
        h, s, v = pixel
        return self.h_min <= h <= self.h_max and s >= self.s_min and v >= self.v_min

@dataclass(frozen=True)
class BallPosition:
    x: int
    y: int
    pixel_count: int
    frame_width: int
    frame_height: int

    @property
    def x_ratio(self):
        """Horizontal position 0.0 (left) .. 1.0 (right)."""
        return self.x / max(1, self.frame_width - 1)

    @property
    def y_ratio(self):
        return self.y / max(1, self.frame_height - 1)

    @property
    def apparent_size(self):
        """Fraction of frame covered by the ball; grows as robot approaches."""
        return self.pixel_count / max(1, self.frame_width * self.frame_height)

    @property
    def is_close(self):
        return self.apparent_size > 0.08 or self.y_ratio > 0.8

def detect_ball(frame_hsv, hsv_range=None, min_pixels=5):
    """Return BallPosition of the ball-coloured region, or None.

    frame_hsv: iterable of rows, each row an iterable of (h, s, v) tuples.
    min_pixels rejects noise/speckle smaller than a real ball.
    """
    hsv_range = hsv_range or HSVRange()
    rows = [list(row) for row in frame_hsv]
    if not rows or not rows[0]:
        return None
    points = [(x, y) for y, row in enumerate(rows) for x, pixel in enumerate(row)
              if hsv_range.contains(pixel)]
    if len(points) < min_pixels:
        return None
    cx = sum(p[0] for p in points) // len(points)
    cy = sum(p[1] for p in points) // len(points)
    return BallPosition(cx, cy, len(points), len(rows[0]), len(rows))

def make_test_frame(width=32, height=24, ball_x=16, ball_y=12, radius=3,
                    ball_pixel=(60, 200, 200), background=(0, 0, 50)):
    """Synthetic frame helper for tests and demos."""
    frame = []
    for y in range(height):
        row = []
        for x in range(width):
            inside = (x - ball_x) ** 2 + (y - ball_y) ** 2 <= radius ** 2
            row.append(ball_pixel if inside else background)
        frame.append(row)
    return frame
