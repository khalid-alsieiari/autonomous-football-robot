"""Steering decisions from ball position."""
from dataclasses import dataclass

@dataclass(frozen=True)
class SteeringCommand:
    action: str          # search / left / right / forward / collect / stop
    left_speed: int      # -100..100
    right_speed: int

    def __str__(self):
        return f"{self.action} (L={self.left_speed}, R={self.right_speed})"

def steer(ball, dead_zone=0.12, base_speed=60):
    """Proportional steering: turn harder the further the ball is off-centre."""
    if ball is None:
        return SteeringCommand("search", -35, 35)      # rotate to scan
    if ball.is_close:
        return SteeringCommand("collect", 25, 25)       # slow approach to scoop
    error = ball.x_ratio - 0.5                          # -0.5 .. +0.5
    if abs(error) <= dead_zone:
        return SteeringCommand("forward", base_speed, base_speed)
    turn = int(abs(error) * 120)
    if error < 0:
        return SteeringCommand("left", max(0, base_speed - turn), base_speed)
    return SteeringCommand("right", base_speed, max(0, base_speed - turn))
