# SpideyBall

A 2D platformer written in Python with pygame. You roll and jump through a night city, collect coins, dodge spikes and escape the villains. Inspired by Nokia's **Bounce** (Bounce Classic).

I made the first version as a university coursework, following YouTube tutorials. Later I came back to it: fixed bugs, split the code into modules, redrew the graphics and designed new levels.

![Main menu](docs/screenshots/menu.png)

## Features

- 5 levels with growing difficulty; level 5 is unlocked with collected coins
- Villains with their own behaviour: three fly, two crawl over floors, walls and ledges
- Moving platforms, spikes, portals and checkpoints
- Coins stay collected until you lose all your lives; the best result is saved
- Backgrounds, tiles and interface are drawn in code
- A small surprise at the end

## Screenshots

| Level 1 | Level 2 |
|---|---|
| ![Level 1](docs/screenshots/level1.png) | ![Level 2](docs/screenshots/level2.png) |
| **Level 4** | **Unlock screen** |
| ![Level 4](docs/screenshots/level4.png) | ![Unlock](docs/screenshots/unlock.png) |

## How to run

You need Python 3 and pygame (tested with Python 3.11 and pygame 2.6).

```bash
git clone https://github.com/UladzimirTuteyshy/PythonGame.git
cd PythonGame
pip install -r requirements.txt
python code/main.py
```

## Controls

| Action | Keys |
|---|---|
| Move | Arrows or A / D |
| Jump | Up, W or Space |
| Pause | Esc |
| Music volume | - and + |
| Mute music | M |

To use your own music, put `.ogg` or `.mp3` files into `music/custom/`.

## Project structure

```
code/
  main.py       entry point and main loop
  game.py       rules: levels, lives, coins, music
  screens.py    menu, pause, game and end screens
  world.py      builds a level from a text file
  entities.py   villains, platforms, collision masks
  player.py     movement and collisions of the hero
  art.py        graphics drawn in code
  assets.py     loads images, fonts and sounds
  ui.py         buttons, text, panels
  storage.py    saved record
  constants.py  settings
Levels/         level maps as text
enemy_img/      villain sprites
hero/           hero sprites
music/          sounds and theme
tools/          sprite preparation script
```

A level is a 30×18 text grid: `#` wall, `P` start, `N` portal, `C` checkpoint, `$` coin, `&` spikes, `_` and `|` moving platforms, `G` `E` `S` flying villains, `O` `L` crawling villains.

## Credits

- Original idea: Nokia's Bounce
- Learning materials for the first version: Coding With Russ, Clear Code and Tech With Tim on YouTube, coderslegacy.com

This is a non-commercial fan and study project. Spider-Man and related characters belong to Marvel; this project is not affiliated with or endorsed by Marvel or Nokia.
