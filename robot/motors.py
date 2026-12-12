"""Motor control abstraction.

SimulatedMotors lets the whole control loop run and be tested on a laptop.
On the ESP32-S3, the same interface maps to PWM outputs driving the motor
driver (e.g. TB6612 / L298N): speed -100..100 -> duty cycle + direction pins.
"""

class MotorController:
    """Interface every motor backend implements."""
    def set_speeds(self, left, right):
        raise NotImplementedError
    def stop(self):
        self.set_speeds(0, 0)
    def apply(self, command):
        self.set_speeds(command.left_speed, command.right_speed)

class SimulatedMotors(MotorController):
    def __init__(self):
        self.left = 0
        self.right = 0
        self.history = []

    def set_speeds(self, left, right):
        self.left = max(-100, min(100, int(left)))
        self.right = max(-100, min(100, int(right)))
        self.history.append((self.left, self.right))

    @property
    def is_moving(self):
        return self.left != 0 or self.right != 0

def speed_to_pwm(speed, max_duty=255):
    """Convert -100..100 speed to (direction, duty) for a motor driver."""
    speed = max(-100, min(100, speed))
    direction = 1 if speed >= 0 else -1
    return direction, int(abs(speed) / 100 * max_duty)
