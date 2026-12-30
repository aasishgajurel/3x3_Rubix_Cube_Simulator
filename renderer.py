import math

import pygame

from cube import COLORS, rotate

PLASTIC = (25, 27, 31)
CAMERA = 12


class Renderer:
    def __init__(self, center, size):
        self.center = center
        self.size = size
        self.hits = []
        self.reset_view()

    def reset_view(self):
        self.yaw = -35
        self.pitch = 28

    def orbit(self, dx, dy):
        self.yaw += dx
        self.pitch = max(-89, min(89, self.pitch + dy))

    def view(self, point):
        point = rotate(point, 1, self.yaw)
        return rotate(point, 0, self.pitch)

    def project(self, point):
        x, y, z = self.view(point)
        scale = self.size * CAMERA / (CAMERA - z)
        return self.center[0] + x * scale, self.center[1] - y * scale

    def draw(self, screen, cube, turn=None):
        self.hits = []
        eye = rotate(rotate((0, 0, CAMERA), 0, -self.pitch), 1, -self.yaw)
        axis = turn[0] if turn else 0

        layers = sorted((-1, 0, 1), key=lambda layer: -abs(eye[axis] - layer))
        for layer in layers:
            angle = turn[2] if turn and layer == turn[1] else 0
            local_eye = rotate(eye, axis, -angle)
            cubies = [cubie for cubie in cube.cubies if cubie.position[axis] == layer]
            cubies.sort(key=lambda cubie: -math.dist(cubie.position, local_eye))

            for cubie in cubies:
                self.draw_cubie(screen, cubie, axis, angle, local_eye)

    def draw_cubie(self, screen, cubie, axis, angle, eye):
        for normal in COLORS:
            center = [p + n / 2 for p, n in zip(cubie.position, normal)]
            facing = sum(n * (e - c) for n, e, c in zip(normal, eye, center))
            if facing <= 0:
                continue

            self.quad(screen, center, normal, 0.5, PLASTIC, axis, angle)
            if normal in cubie.stickers:
                points = self.quad(
                    screen, center, normal, 0.425,
                    cubie.stickers[normal], axis, angle
                )
                pygame.draw.polygon(screen, PLASTIC, points, 2)
                self.hits.append((points, cubie.position, normal))

    def quad(self, screen, center, normal, half, color, axis, angle):
        face_axis = next(index for index in range(3) if normal[index])
        u, v = (face_axis + 1) % 3, (face_axis + 2) % 3
        points = []

        for du, dv in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            corner = list(center)
            corner[u] += du * half
            corner[v] += dv * half
            points.append(self.project(rotate(corner, axis, angle)))

        pygame.draw.polygon(screen, color, points)
        return points

    def sticker_at(self, mouse):
        for points, position, normal in reversed(self.hits):
            sides = [
                (b[0] - a[0]) * (mouse[1] - a[1])
                - (b[1] - a[1]) * (mouse[0] - a[0])
                for a, b in zip(points, points[1:] + points[:1])
            ]
            if all(side >= 0 for side in sides) or all(side <= 0 for side in sides):
                return position, normal
        return None

    def drag_to_move(self, sticker, drag):
        position, normal = sticker
        point = [p + n / 2 for p, n in zip(position, normal)]
        start = self.project(point)
        best_move = None
        best_score = 0

        for axis in (value for value in range(3) if not normal[value]):
            i, j = (axis + 1) % 3, (axis + 2) % 3
            end = list(point)
            end[i] -= 0.1 * point[j]
            end[j] += 0.1 * point[i]
            end = self.project(end)
            dx, dy = end[0] - start[0], end[1] - start[1]
            score = (dx * drag[0] + dy * drag[1]) / (math.hypot(dx, dy) or 1)

            if abs(score) > best_score:
                best_score = abs(score)
                best_move = (axis, position[axis], 1 if score > 0 else -1)

        return best_move
