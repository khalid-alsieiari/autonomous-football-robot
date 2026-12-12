"""Simulated control loop demo: python main.py

Simulates the ball moving toward the robot and prints each control tick,
showing SEARCH -> APPROACH -> COLLECT -> DELIVER -> goal.
"""
from robot.detection import detect_ball, make_test_frame
from robot.state_machine import RobotStateMachine
from robot.obstacle import ObstacleAvoidance, DistanceReading
from robot.motors import SimulatedMotors

def run_simulation(ticks=60):
    brain = RobotStateMachine()
    motors = SimulatedMotors()
    avoidance = ObstacleAvoidance()
    for tick in range(ticks):
        # Ball starts off-centre and small, ends centred and close.
        progress = min(1.0, tick / 25)
        ball_x = int(6 + progress * 10)
        radius = int(2 + progress * 6)
        frame = make_test_frame(ball_x=ball_x, ball_y=int(8 + progress * 12), radius=radius)
        ball = detect_ball(frame)
        reading = DistanceReading(left_cm=80, centre_cm=90, right_cm=75)
        command = avoidance.apply(brain.update(ball), reading)
        motors.apply(command)
        print(f"tick {tick:2d} state={brain.state.name:9s} ball={ball} -> {command}")
        if brain.goals_scored:
            print(f"GOAL! goals_scored={brain.goals_scored}")
            break
    motors.stop()
    return brain.goals_scored

if __name__ == "__main__":
    run_simulation()
