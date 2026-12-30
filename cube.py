import math
import random
from itertools import product

COLORS = {
    (0, 1, 0): (255, 255, 255),
    (0, -1, 0): (255, 214, 0),
    (0, 0, 1): (0, 190, 80),
    (0, 0, -1): (25, 95, 220),
    (1, 0, 0): (220, 30, 45),
    (-1, 0, 0): (255, 125, 0),
}

FACES = {
    "R": (0, 1, -1), "L": (0, -1, 1),
    "U": (1, 1, -1), "D": (1, -1, 1),
    "F": (2, 1, -1), "B": (2, -1, 1),
}


def rotate(vector, axis, degrees):
    i, j = (axis + 1) % 3, (axis + 2) % 3
    angle = math.radians(degrees)
    cosine, sine = math.cos(angle), math.sin(angle)
    result = list(vector)
    result[i] = cosine * vector[i] - sine * vector[j]
    result[j] = sine * vector[i] + cosine * vector[j]
    return tuple(result)


def face_move(name, reverse=False):
    axis, layer, direction = FACES[name]
    if reverse:
        direction = -direction
    return axis, layer, direction


class Cubie:
    def __init__(self, position):
        self.position = position
        self.stickers = {
            normal: color for normal, color in COLORS.items()
            if any(n and n == p for n, p in zip(normal, position))
        }

    def turn(self, axis, direction):
        def quarter(vector):
            return tuple(round(value) for value in rotate(vector, axis, 90 * direction))

        self.position = quarter(self.position)
        self.stickers = {
            quarter(normal): color for normal, color in self.stickers.items()
        }


class RubiksCube:
    def __init__(self):
        self.reset()

    def reset(self):
        self.cubies = [Cubie(position) for position in product((-1, 0, 1), repeat=3)]

    def apply(self, move):
        axis, layer, direction = move
        for cubie in self.cubies:
            if cubie.position[axis] == layer:
                cubie.turn(axis, direction)

    def is_solved(self):
        faces = {}
        for cubie in self.cubies:
            for normal, color in cubie.stickers.items():
                if normal in faces and faces[normal] != color:
                    return False
                faces[normal] = color
        return True


def scramble_moves(length=25):
    moves = []
    last_face = None

    for _ in range(length):
        choices = [face for face in FACES if face != last_face]
        last_face = random.choice(choices)
        moves.append(face_move(last_face, random.choice((True, False))))

    return moves
