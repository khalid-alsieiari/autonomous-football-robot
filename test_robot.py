from robot.detection import detect_ball, make_test_frame, HSVRange
from robot.steering import steer
from robot.obstacle import ObstacleAvoidance, DistanceReading
from robot.state_machine import RobotStateMachine, RobotState
from robot.motors import SimulatedMotors, speed_to_pwm
from ball_detection import detect_ball as legacy_detect, steer as legacy_steer
from main import run_simulation

def test_detects_ball_at_centre():
    ball = detect_ball(make_test_frame(ball_x=16, ball_y=12))
    assert ball is not None and abs(ball.x - 16) <= 1 and abs(ball.y - 12) <= 1

def test_no_ball_returns_none():
    assert detect_ball(make_test_frame(ball_pixel=(0, 0, 50))) is None

def test_noise_rejected():
    frame = make_test_frame(radius=0)
    assert detect_ball(frame, min_pixels=5) is None

def test_steering_directions():
    left = detect_ball(make_test_frame(ball_x=3))
    right = detect_ball(make_test_frame(ball_x=29))
    centre = detect_ball(make_test_frame(ball_x=16))
    assert steer(left).action == "left"
    assert steer(right).action == "right"
    assert steer(centre).action == "forward"
    assert steer(None).action == "search"

def test_close_ball_collects():
    ball = detect_ball(make_test_frame(ball_x=16, ball_y=20, radius=8))
    assert ball.is_close and steer(ball).action == "collect"

def test_obstacle_avoidance():
    avoid = ObstacleAvoidance()
    blocked = DistanceReading(left_cm=60, centre_cm=10, right_cm=20)
    assert avoid.is_blocked(blocked)
    assert avoid.escape_direction(blocked) == "left"
    assert avoid.speed_scale(DistanceReading(80, 90, 80)) == 1.0
    assert avoid.speed_scale(blocked) == 0.0

def test_state_machine_full_cycle():
    brain = RobotStateMachine(collect_frames=2, deliver_frames=3)
    ball = detect_ball(make_test_frame(ball_x=16, ball_y=12))
    brain.update(ball)
    assert brain.state == RobotState.APPROACH
    close = detect_ball(make_test_frame(ball_x=16, ball_y=20, radius=8))
    brain.update(close)
    assert brain.state == RobotState.COLLECT
    for _ in range(10):
        brain.update(close)
    assert brain.goals_scored == 1

def test_lost_ball_returns_to_search():
    brain = RobotStateMachine(lost_limit=2)
    brain.update(detect_ball(make_test_frame()))
    for _ in range(5):
        brain.update(None)
    assert brain.state == RobotState.SEARCH

def test_motors_and_pwm():
    motors = SimulatedMotors()
    motors.set_speeds(150, -150)
    assert motors.left == 100 and motors.right == -100
    motors.stop(); assert not motors.is_moving
    assert speed_to_pwm(100) == (1, 255)
    assert speed_to_pwm(-50) == (-1, 127)

def test_legacy_api_and_simulation():
    assert legacy_detect(make_test_frame(ball_x=10, ball_y=10)) is not None
    assert legacy_steer(None) == "search"
    assert run_simulation() == 1
