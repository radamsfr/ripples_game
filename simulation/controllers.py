import numpy as np


class PDController:
    def __init__(self, kp=9.0, kd=6.0):
        self.kp = kp
        self.kd = kd

    def compute_acceleration(self, position, velocity, target_position):
        e = target_position - position

        a = self.kp * e - self.kd * velocity

        return a