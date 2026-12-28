from pathlib import Path
import pygame

SIZE = 35
OUT = Path("ready_art")
OUT.mkdir(exist_ok=True)


def clean(path):
    source = pygame.image.load(str(path))
    image = pygame.Surface(source.get_size(), pygame.SRCALPHA)
    image.blit(source, (0, 0))
    for x in range(image.get_width()):
        for y in range(image.get_height()):
            r, g, b, _ = image.get_at((x, y))
            if r > 170 and b > 170 and g < 110:
                image.set_at((x, y), (0, 0, 0, 0))
    image = image.subsurface(image.get_bounding_rect(min_alpha=40)).copy()
    side = max(image.get_size())
    square = pygame.Surface((side, side), pygame.SRCALPHA)
    square.blit(image, image.get_rect(center=(side // 2, side // 2)))
    return square


def save(image, name):
    pygame.image.save(pygame.transform.smoothscale(image, (SIZE, SIZE)), str(OUT / name))


for path in Path("raw_art").glob("*.png"):
    sprite = clean(path)
    if path.stem != "hero":
        save(sprite, path.name)
        continue
    for i in range(11):
        turned = pygame.transform.rotate(sprite, i * 360 / 11)
        frame = sprite.get_rect(center=turned.get_rect().center)
        save(turned.subsurface(frame), f"ball{i + 1}.png")