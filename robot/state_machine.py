"""Robot behaviour state machine.

SEARCH -> APPROACH -> COLLECT -> DELIVER -> SEARCH ...
Any state can fall back to SEARCH if the ball is lost for too long.
"""
from enum import Enum, auto
from .steering import steer

class RobotState(Enum):
    SEARCH = auto()
    APPROACH = auto()
    COLLECT = auto()
    DELIVER = auto()
    AVOID = auto()

class RobotStateMachine:
    def __init__(self, lost_limit=10, collect_frames=5, deliver_frames=40):
        self.state = RobotState.SEARCH
        self.lost_frames = 0
        self.state_frames = 0
        self.lost_limit = lost_limit
        self.collect_frames = collect_frames
        self.deliver_frames = deliver_frames
        self.goals_scored = 0

    def _enter(self, state):
        self.state = state
        self.state_frames = 0

    def update(self, ball, obstacle_blocked=False):
        """Advance one control tick. Returns a SteeringCommand."""
        from .steering import SteeringCommand
        self.state_frames += 1
        if obstacle_blocked and self.state != RobotState.DELIVER:
            return SteeringCommand("avoid", -40, 40)

        if self.state == RobotState.SEARCH:
            if ball is not None:
                self.lost_frames = 0
                self._enter(RobotState.APPROACH)
            return steer(ball)

        if self.state == RobotState.APPROACH:
            if ball is None:
                self.lost_frames += 1
                if self.lost_frames > self.lost_limit:
                    self._enter(RobotState.SEARCH)
                return steer(None)
            self.lost_frames = 0
            if ball.is_close:
                self._enter(RobotState.COLLECT)
            return steer(ball)

        if self.state == RobotState.COLLECT:
            if self.state_frames >= self.collect_frames:
                self._enter(RobotState.DELIVER)
            return SteeringCommand("collect", 25, 25)

        if self.state == RobotState.DELIVER:
            if self.state_frames >= self.deliver_frames:
                self.goals_scored += 1
                self._enter(RobotState.SEARCH)
                return SteeringCommand("stop", 0, 0)
            return SteeringCommand("deliver", 55, 55)

        return SteeringCommand("stop", 0, 0)
