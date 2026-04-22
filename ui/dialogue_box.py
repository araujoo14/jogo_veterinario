import pygame
from settings import SCREEN_WIDTH, SCREEN_HEIGHT, UI_BG, UI_BG_2, UI_BORDER, UI_TEXT, UI_SUBTEXT, UI_ACCENT, TYPE_SPEED


class DialogueBox:
    def __init__(self):
        self.rect = pygame.Rect(18, SCREEN_HEIGHT - 112, SCREEN_WIDTH - 36, 94)

        self.font = pygame.font.SysFont("georgia", 16, bold=False)
        self.small_font = pygame.font.SysFont("arial", 11, bold=True)
        self.title_font = pygame.font.SysFont("georgia", 13, bold=True)

        self.pages = []
        self.page_index = 0
        self.visible_chars = 0
        self.timer = 0
        self.finished_page = False
        self.speaker = ""

        self.choices = []
        self.selected = 0
        self.show_choices = False

    def set_dialogue(self, pages, speaker="Narrador"):
        self.pages = pages[:]
        self.page_index = 0
        self.visible_chars = 0
        self.timer = 0
        self.finished_page = False
        self.speaker = speaker
        self.choices = []
        self.selected = 0
        self.show_choices = False

    def set_choices(self, choices):
        self.choices = choices[:]
        self.selected = 0
        self.show_choices = True

    def update(self, dt):
        if not self.pages:
            return

        if not self.finished_page:
            self.timer += dt
            self.visible_chars = min(
                len(self.pages[self.page_index]),
                int(self.timer * TYPE_SPEED)
            )
            if self.visible_chars >= len(self.pages[self.page_index]):
                self.finished_page = True

    def current_text(self):
        if not self.pages:
            return ""
        return self.pages[self.page_index][:self.visible_chars]

    def next_page(self):
        if not self.pages:
            return False

        if not self.finished_page:
            self.visible_chars = len(self.pages[self.page_index])
            self.finished_page = True
            return True

        if self.page_index < len(self.pages) - 1:
            self.page_index += 1
            self.visible_chars = 0
            self.timer = 0
            self.finished_page = False
            return True

        return False

    def wrap_text(self, text, width):
        words = text.split()
        lines = []
        current = ""

        for word in words:
            test = f"{current} {word}".strip()
            if self.font.size(test)[0] <= width:
                current = test
            else:
                lines.append(current)
                current = word

        if current:
            lines.append(current)

        return lines

    def draw(self, surface):
        shadow = pygame.Surface((self.rect.width, self.rect.height), pygame.SRCALPHA)
        shadow.fill((0, 0, 0, 70))
        surface.blit(shadow, (self.rect.x + 4, self.rect.y + 4))

        pygame.draw.rect(surface, UI_BG, self.rect, border_radius=10)
        pygame.draw.rect(surface, UI_BG_2, (self.rect.x + 3, self.rect.y + 3, self.rect.width - 6, self.rect.height - 6), border_radius=10)
        pygame.draw.rect(surface, UI_BORDER, self.rect, 3, border_radius=10)

        name_box = pygame.Rect(self.rect.x + 12, self.rect.y - 12, 130, 22)
        pygame.draw.rect(surface, UI_BG, name_box, border_radius=6)
        pygame.draw.rect(surface, UI_BORDER, name_box, 2, border_radius=6)

        title = self.title_font.render(self.speaker, True, UI_ACCENT)
        surface.blit(title, (name_box.x + 10, name_box.y + 4))

        lines = self.wrap_text(self.current_text(), self.rect.width - 28)
        y = self.rect.y + 20
        for line in lines[:3]:
            txt = self.font.render(line, True, UI_TEXT)
            surface.blit(txt, (self.rect.x + 14, y))
            y += 22

        if self.finished_page and not self.show_choices:
            hint = self.small_font.render("ENTER", True, UI_SUBTEXT)
            surface.blit(hint, (self.rect.right - 60, self.rect.bottom - 18))

        if self.show_choices:
            cy = self.rect.y + 42
            for i, choice in enumerate(self.choices):
                prefix = "▶ " if i == self.selected else "   "
                color = UI_ACCENT if i == self.selected else UI_TEXT
                txt = self.font.render(prefix + choice, True, color)
                surface.blit(txt, (self.rect.x + 14, cy))
                cy += 20