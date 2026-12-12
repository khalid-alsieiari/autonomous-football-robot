"""Obstacle avoidance from distance sensors (ultrasonic / ToF)."""
from dataclasses import dataclass

@dataclass(frozen=True)
class DistanceReading:
    left_cm: float
    centre_cm: float
    right_cm: float

class ObstacleAvoidance:
    def __init__(self, stop_distance_cm=18, slow_distance_cm=35):
        self.stop_distance = stop_distance_cm
        self.slow_distance = slow_distance_cm

    def is_blocked(self, reading):
        return reading.centre_cm <= self.stop_distance

    def escape_direction(self, reading):
        """Turn toward whichever side has more space."""
        return "left" if reading.left_cm >= reading.right_cm else "right"

    def speed_scale(self, reading):
        """1.0 = full speed, 0.0 = stop, linear in between."""
        if reading.centre_cm <= self.stop_distance:
            return 0.0
        if reading.centre_cm >= self.slow_distance:
            return 1.0
        span = self.slow_distance - self.stop_distance
        return round((reading.centre_cm - self.stop_distance) / span, 2)

    def apply(self, command, reading):
        """Modify a steering command if an obstacle is in the way."""
        from .steering import SteeringCommand
        if self.is_blocked(reading):
            direction = self.escape_direction(reading)
            if direction == "left":
                return SteeringCommand("avoid_left", -40, 40)
            return SteeringCommand("avoid_right", 40, -40)
        scale = self.speed_scale(reading)
        if scale < 1.0:
            return SteeringCommand(command.action,
                                   int(command.left_speed * scale),
                                   int(command.right_speed * scale))
        return command
