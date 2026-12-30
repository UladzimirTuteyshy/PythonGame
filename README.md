# SpideyBall

A 2D platformer written in Python with pygame. You roll and jump through a night city, collect coins, dodge spikes and escape the villains. Inspired by Nokia's **Bounce** (Bounce Classic).

This is the first game I ever wrote and my first try at game development. I made it in 2021 as a university project, following YouTube tutorials and inspired by the film Spider-Man: No Way Home, which is why the characters resemble the ones from the movie. Recently I gave it a refresh: refactored the code, fixed bugs, redrew the graphics and designed new levels.

![Main menu](docs/screenshots/menu.png)

## Features

- 5 levels with growing difficulty; level 5 is unlocked with collected coins
- Villains with their own behaviour: three fly, two crawl over floors, walls and ledges
- Moving platforms, spikes, portals and checkpoints
- Coins stay collected until you lose all your lives; the best result is saved
- Backgrounds, tiles and interface are drawn in code
- A small surprise at the end

## Screenshots

### Menu and interface

| Main menu | How to play |
|---|---|
| ![Main menu](docs/screenshots/menu.png) | ![How to play](docs/screenshots/info.png) |
| **Pause** | **Game over** |
| ![Pause](docs/screenshots/pause.png) | ![Game over](docs/screenshots/game-over.png) |

### Levels

| Level 1 | Level 2 |
|---|---|
| ![Level 1](docs/screenshots/level1.png) | ![Level 2](docs/screenshots/level2.png) |
| **Level 3** | **Level 4** |
| ![Level 3](docs/screenshots/level3.png) | ![Level 4](docs/screenshots/level4.png) |
| **Level 5** | **Unlocking level 5** |
| ![Level 5](docs/screenshots/level5.png) | ![Unlocking level 5](docs/screenshots/unlock.png) |

<details>
<summary>The ending (spoiler)</summary>

| Demo complete | Not enough coins |
|---|---|
| ![Demo complete](docs/screenshots/demo.png) | ![Not enough coins](docs/screenshots/demo-not-enough.png) |
| **Full version?** | **Just kidding** |
| ![Full version?](docs/screenshots/demo-buy.png) | ![Just kidding](docs/screenshots/demo-joke.png) |

</details>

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

- Original idea: Nokia's Bounce Classic
- Learning materials for the first version: Coding With Russ, Clear Code and Tech With Tim on YouTube, coderslegacy.com

This is a non-commercial fan and study project. Spider-Man and related characters belong to Marvel; this project is not affiliated with or endorsed by Marvel or Nokia.
