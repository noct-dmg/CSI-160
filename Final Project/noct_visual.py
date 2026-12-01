"""Visual-only Mystic Woods animator. Never owns the gameplay rectangle."""
import math
import pygame


class NoctVisual:
    ROWS = {"idle": {"down": 0, "right": 1, "up": 2},
            "walk": {"down": 3, "right": 4, "up": 5}}

    def __init__(self, path, scale=2, idle_fps=6, walk_fps=12):
        if not isinstance(scale, int) or scale < 1:
            raise ValueError("scale must be a positive integer")
        if not all(math.isfinite(v) and v > 0 for v in (idle_fps, walk_fps)):
            raise ValueError("animation rates must be positive and finite")
        sheet = pygame.image.load(str(path)).convert_alpha()
        if sheet.get_size() != (288, 288):
            raise ValueError("Use the 288x288 idle/walk sheet from prepare_noct.py")
        self.frames = {}
        for state, directions in self.ROWS.items():
            for direction, row in directions.items():
                frames = [sheet.subsurface((col * 48, row * 48, 48, 48)).copy()
                          for col in range(6)]
                self.frames[state, direction] = [pygame.transform.scale(
                    frame, (48 * scale, 48 * scale)) for frame in frames]
            self.frames[state, "left"] = [pygame.transform.flip(frame, True, False)
                                          for frame in self.frames[state, "right"]]
        self.scale = scale
        self.rates = {"idle": idle_fps, "walk": walk_fps}
        self.state, self.facing, self.elapsed = "idle", "down", 0.0

    def update(self, dt, displacement, direction=None):
        """Use movement intent for facing and actual displacement for walking."""
        if not math.isfinite(dt) or dt < 0:
            raise ValueError("dt must be finite and nonnegative")
        dx, dy = displacement
        moving = abs(dx) > 1e-7 or abs(dy) > 1e-7
        facing = self.facing
        if moving:
            # Position subtraction introduces tiny differences on diagonals.
            # Read the controller's stable input direction instead. A tolerant
            # tie also protects callers supplying only displacement.
            if direction is not None:
                dx, dy = direction
            if abs(dy) >= abs(dx) or math.isclose(abs(dy), abs(dx), rel_tol=1e-7, abs_tol=1e-7):
                facing = "down" if dy > 0 else "up"
            else:
                facing = "right" if dx > 0 else "left"
        state = "walk" if moving else "idle"
        # Turning must not repeatedly restart the walk cycle.
        if state != self.state:
            self.elapsed = 0.0
        self.state, self.facing = state, facing
        self.elapsed = (self.elapsed + dt) % (6 / self.rates[state])

    @property
    def frame_index(self):
        return int(self.elapsed * self.rates[self.state] + 1e-9) % 6

    def draw(self, target, gameplay_rect):
        frame = self.frames[self.state, self.facing][self.frame_index]
        # Fixed sheet-space ground anchor avoids per-frame crop wobble.
        # Mirroring x=24 on the 48px canvas places it at x=23.
        anchor_x = 23 if self.facing == "left" else 24
        x, y = gameplay_rect.midbottom
        target.blit(frame, (x - anchor_x * self.scale, y - 42 * self.scale))
