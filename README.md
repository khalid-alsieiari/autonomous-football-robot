# Autonomous Football Robot

Computer vision capstone by Khalid Faraj Alsieiari (Higher Colleges of Technology, Abu Dhabi): a camera-based robot (ESP32-S3, Arduino) that detects a ball using HSV colour thresholds, avoids obstacles, collects the ball and delivers it to the goal.

## Architecture
```
robot/detection.py      HSV ball detection (hardware-independent, testable)
robot/steering.py       proportional steering from ball position
robot/obstacle.py       ultrasonic/ToF obstacle avoidance + speed scaling
robot/state_machine.py  SEARCH -> APPROACH -> COLLECT -> DELIVER behaviour
robot/motors.py         motor abstraction (simulated here, PWM on ESP32-S3)
ball_detection.py       original capstone API
main.py                 simulated control-loop demo
test_robot.py           unit tests
```

## Why HSV?
Colour thresholds in HSV stay stable under changing light, unlike RGB. The ball is segmented by hue/saturation/value bounds, noise below a minimum pixel count is rejected, and the centroid + apparent size drive steering and the collect decision.

## Run
```bash
python main.py        # simulated match: search, approach, collect, deliver, goal
python -m pytest
```

## Tech
Python, computer vision (HSV segmentation), ESP32-S3, Arduino
