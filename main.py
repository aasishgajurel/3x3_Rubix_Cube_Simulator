from collections import deque, namedtuple

import pygame

from controls import Controls
from cube import RubiksCube, scramble_moves
from renderer import Renderer

WIDTH, HEIGHT = 1000, 760
BACKGROUND = (248, 249, 252)
WHITE = (255, 255, 255)
TEXT = (32, 37, 45)
MUTED = (105, 115, 128)
BORDER = (220, 225, 232)
HOVER = (239, 243, 248)
GREEN = (35, 145, 90)

Button = namedtuple("Button", "label rect action")


class App:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Rubik's Cube Simulator")
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()

        self.title_font = pygame.font.SysFont("segoeui,arial", 42, bold=True)
        self.move_font = pygame.font.SysFont("segoeui,arial", 30, bold=True)
        self.font = pygame.font.SysFont("segoeui,arial", 19)
        self.small_font = pygame.font.SysFont("segoeui,arial", 16)

        self.cube = RubiksCube()
        self.renderer = Renderer((WIDTH // 2, 345), 105)
        self.controls = Controls(self)
        self.buttons = [
            Button("Scramble", pygame.Rect(270, 600, 140, 46), self.scramble),
            Button("Reset", pygame.Rect(430, 600, 140, 46), self.reset),
            Button("Reset view", pygame.Rect(590, 600, 140, 46),
                   self.renderer.reset_view),
        ]

        self.running = True
        self.reset()

    def reset(self):
        self.cube.reset()
        self.queue = deque()
        self.current = None
        self.progress = 0
        self.moves = 0

    def add_move(self, move):
        if not self.scrambling():
            self.queue.append((move, False))

    def scramble(self):
        if self.scrambling():
            return
        self.reset()
        self.queue.extend((move, True) for move in scramble_moves())

    def scrambling(self):
        items = list(self.queue)
        if self.current:
            items.append(self.current)
        return any(is_scramble for _, is_scramble in items)

    def update(self, dt):
        if not self.current and self.queue:
            self.current = self.queue.popleft()
            self.progress = 0

        if self.current:
            move, is_scramble = self.current
            speed = 0.07 if is_scramble else 0.2
            self.progress += dt / speed

            if self.progress >= 1:
                self.cube.apply(move)
                if not is_scramble:
                    self.moves += 1
                self.current = None

    def text(self, value, font, color, **position):
        image = font.render(value, True, color)
        self.screen.blit(image, image.get_rect(**position))

    def draw_button(self, button):
        hover = button.rect.collidepoint(pygame.mouse.get_pos())
        fill = HOVER if hover else WHITE
        pygame.draw.rect(self.screen, fill, button.rect, border_radius=10)
        pygame.draw.rect(self.screen, BORDER, button.rect, 1, border_radius=10)
        self.text(button.label, self.font, TEXT, center=button.rect.center)

    def draw_status(self):
        if self.scrambling():
            status = "Scrambling..."
            color = MUTED
        elif self.cube.is_solved():
            status = "Solved"
            color = GREEN
        else:
            status = "In progress"
            color = MUTED

        self.text(status, self.font, color, topleft=(35, 78))

    def draw(self):
        self.screen.fill(BACKGROUND)

        turn = None
        if self.current:
            axis, layer, direction = self.current[0]
            progress = self.progress * self.progress * (3 - 2 * self.progress)
            turn = axis, layer, 90 * direction * progress

        self.renderer.draw(self.screen, self.cube, turn)

        self.text("Rubik's Cube", self.title_font, TEXT, topleft=(32, 25))
        self.text(f"Moves: {self.moves}", self.move_font, TEXT,
                  topright=(WIDTH - 32, 31))
        self.draw_status()

        for button in self.buttons:
            self.draw_button(button)

        pygame.draw.line(self.screen, BORDER, (190, 670), (810, 670), 1)
        self.text(
            "R  L  U  D  F  B   Rotate face     |     Shift + key   Reverse",
            self.small_font, MUTED, center=(WIDTH // 2, 695)
        )
        self.text(
            "Space   Scramble     Backspace   Reset     Arrow keys   Rotate view",
            self.small_font, MUTED, center=(WIDTH // 2, 721)
        )
        self.text(
            "Drag a sticker to turn a face  •  Drag the background to rotate the cube",
            self.small_font, MUTED, center=(WIDTH // 2, 744)
        )

        pygame.display.flip()

    def run(self):
        while self.running:
            dt = min(self.clock.tick(60) / 1000, 0.05)
            for event in pygame.event.get():
                self.controls.handle(event)
            self.update(dt)
            self.draw()

        pygame.quit()


if __name__ == "__main__":
    App().run()
