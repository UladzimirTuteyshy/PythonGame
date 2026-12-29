import pygame

import assets
from assets import screen
from constants import *


def print_text(message, font, x, y, color=WHITE):
    screen.blit(font.render(message, True, color), (x, y))


def print_center(message, font, y, color=WHITE):
    text = font.render(message, True, color)
    screen.blit(text, text.get_rect(center=(SCREEN_WIDTH // 2, y)))


def draw_panel():
    panel = pygame.Surface((820, 560), pygame.SRCALPHA)
    pygame.draw.rect(panel, (8, 10, 30, 225), panel.get_rect(), border_radius=24)
    pygame.draw.rect(panel, (170, 185, 255, 120), panel.get_rect(), width=2, border_radius=24)
    screen.blit(panel, (115, 35))


def draw_card(x, y, level):
    """Карточка закрытого уровня."""
    card = pygame.Rect(x, y, 120, 100)
    pygame.draw.rect(screen, (44, 52, 104), card, border_radius=16)
    screen.blit(assets.lock_img, assets.lock_img.get_rect(center=(card.centerx, y + 38)))
    text = assets.font_small.render(f"LEVEL {level}", True, WHITE)
    screen.blit(text, text.get_rect(center=(card.centerx, y + 80)))


class Button:
    def __init__(self, x, y, width, message):
        self.rect = pygame.Rect(x, y, width, 70)
        self.message = message

    def draw(self, events):
        """Рисует кнопку и возвращает True, если по ней щёлкнули."""
        hovered = self.rect.collidepoint(pygame.mouse.get_pos())
        color = (235, 45, 60) if hovered else (44, 52, 104)
        box = self.rect.move(0, -3 if hovered else 0)
        pygame.draw.rect(screen, (10, 8, 30), self.rect.move(0, 6), border_radius=22)
        pygame.draw.rect(screen, color, box, border_radius=22)
        pygame.draw.rect(screen, (170, 185, 255), box, width=2, border_radius=22)
        text = assets.font.render(self.message, True, WHITE)
        screen.blit(text, text.get_rect(center=box.center))
        return any(e.type == pygame.MOUSEBUTTONUP and e.button == 1
                   and self.rect.collidepoint(e.pos) for e in events)
