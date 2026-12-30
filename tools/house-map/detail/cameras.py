import numpy as np

CAMERAS = {
    "left": np.array([[-0.009231213, -0.02711068, -0.002098093, 1.0], [-0.004277252, 0.001063862, -0.0294069, 0.8396627], [-1.25124e-05, 1.169057e-06, -2.679286e-06, 0.0008155279]]),
    "right": np.array([[0.01647703, 0.0281057, -0.0006816886, 0.09488969], [0.006638195, -0.001029939, -0.03281353, 1.0], [1.474816e-05, -3.881227e-06, -2.402887e-06, 0.001012023]]),
    "front": np.array([[0.03071032, -0.006862668, -0.002009394, 0.6064569], [0.0004089028, -0.002740718, -0.03229127, 1.0], [5.834212e-07, -1.274124e-05, -3.556519e-06, 0.001080543]]),
    "rear": np.array([[-0.03544757, 0.01091597, -0.001524056, 0.3980903], [0.0009518777, 0.006996504, -0.03771435, 1.0], [1.39874e-06, 1.622659e-05, -2.438845e-06, 0.0007628248]]),
    "top": np.array([[-0.02462287, 0.0135027, -0.001524905, 0.264374], [-0.01330679, -0.02260955, -0.009086093, 1.0], [-8.708403e-07, 1.876344e-06, -8.375685e-06, 0.0008376252]]),
}


def seen(name, where):
    row = np.c_[where, np.ones(len(where))] @ CAMERAS[name].T
    return row[:, 0] / row[:, 2], row[:, 1] / row[:, 2]


def ground(name, spots, height):
    matrix = CAMERAS[name]
    result = []
    for u, v in spots:
        rows = np.array([matrix[0] - u * matrix[2], matrix[1] - v * matrix[2]])
        result.append(np.linalg.solve(rows[:, :2], -(rows[:, 2] * height + rows[:, 3])))
    return np.array(result)


def facing(name, where, normal):
    matrix = CAMERAS[name]
    toward = np.linalg.solve(matrix[:, :3], -matrix[:, 3]) - where
    return (toward * normal).sum(1) / np.linalg.norm(toward, axis=1)
