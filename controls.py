import pygame

from cube import FACES, face_move

FACE_KEYS = {getattr(pygame, f"K_{name.lower()}"): name for name in FACES}
ORBIT_KEYS = {
    pygame.K_LEFT: (-10, 0), pygame.K_RIGHT: (10, 0),
    pygame.K_UP: (0, -10), pygame.K_DOWN: (0, 10),
}


class Controls:
    def __init__(self, app):
        self.app = app
        self.drag_start = None
        self.sticker = None
        self.orbiting = False

    def handle(self, event):
        app = self.app
        renderer = app.renderer

        if event.type == pygame.QUIT:
            app.running = False
        elif event.type == pygame.KEYDOWN:
            self.key(event)
        elif event.type == pygame.MOUSEWHEEL:
            renderer.orbit(getattr(event, "precise_x", event.x) * 6,
                           -getattr(event, "precise_y", event.y) * 6)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for button in app.buttons:
                if button.rect.collidepoint(event.pos):
                    button.action()
                    return

            self.drag_start = event.pos
            self.sticker = renderer.sticker_at(event.pos)
            self.orbiting = self.sticker is None
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.drag_start = None
            self.sticker = None
            self.orbiting = False
        elif event.type == pygame.MOUSEMOTION and self.drag_start:
            if self.orbiting:
                renderer.orbit(event.rel[0] * 0.5, event.rel[1] * 0.5)
                return

            drag = (event.pos[0] - self.drag_start[0],
                    event.pos[1] - self.drag_start[1])
            if self.sticker and drag[0] ** 2 + drag[1] ** 2 > 18 ** 2:
                move = renderer.drag_to_move(self.sticker, drag)
                if move:
                    app.add_move(move)
                self.sticker = None

    def key(self, event):
        if event.key in FACE_KEYS:
            reverse = bool(event.mod & pygame.KMOD_SHIFT)
            self.app.add_move(face_move(FACE_KEYS[event.key], reverse))
        elif event.key in ORBIT_KEYS:
            self.app.renderer.orbit(*ORBIT_KEYS[event.key])
        elif event.key == pygame.K_SPACE:
            self.app.scramble()
        elif event.key == pygame.K_BACKSPACE:
            self.app.reset()
        elif event.key == pygame.K_HOME:
            self.app.renderer.reset_view()
        elif event.key == pygame.K_ESCAPE:
            self.app.running = False
