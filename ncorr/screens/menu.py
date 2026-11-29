import pygame

from .. import theme
from ..i18n import t
from ..ui.widgets import Button, draw_text
from .base import Screen, standard_header


class MenuScreen(Screen):
    def __init__(self, app):
        super().__init__(app)
        self.buttons = [
            Button(lambda: t("model"), lambda: app.open_experiment(lecture=True)),
            Button(lambda: t("theory"), lambda: app.show("theory")),
            Button(lambda: t("authors"), lambda: app.show("authors")),
            Button(lambda: t("exit"), app.quit),
            Button(lambda: t("advanced"), lambda: app.open_experiment(lecture=False)),
            Button(lambda: t("games"), lambda: app.show("games")),
        ]
        self.widgets = list(self.buttons)

    def layout(self, w, h):
        u = theme.unit(h)
        bw, bh = int(w * 0.26), int(h * 0.065)
        gap = int(h * 0.022)
        # Experiments on the left, reference and navigation on the right.
        for col, indices in enumerate(((0, 4, 5), (1, 2, 3))):
            x = w // 2 - bw - gap if col == 0 else w // 2 + gap
            for row, index in enumerate(indices):
                b = self.buttons[index]
                b.rect = pygame.Rect(x, int(h * 0.46) + row * (bh + gap), bw, bh)
                b.font_size = int(u * 1.5)

    def draw(self, surf):
        w, h = surf.get_size()
        standard_header(surf, w, h)
        super().draw(surf)
        draw_text(surf, t("fullscreen_hint"), (w // 2, h - int(h * 0.03)), theme.unit(h), theme.MUTED,
                  anchor="midbottom")
