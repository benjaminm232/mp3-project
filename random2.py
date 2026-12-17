#!/usr/bin/env python3
"""
THE RANDOM TIDE — a tiny, dependency-free terminal aquarium.

Run:  python random2.py
Quit: press Ctrl+C
"""

import math
import os
import random
import shutil
import sys
import time
from dataclasses import dataclass, field
from typing import List, Tuple


RESET = "\033[0m"
CLEAR = "\033[H\033[2J"


@dataclass
class Creature:
    x: float
    y: float
    vx: float
    vy: float
    hue: float
    symbol: str
    age: float = 0.0
    phase: float = field(default_factory=lambda: random.random() * 6.28)


@dataclass
class Bubble:
    x: float
    y: float
    speed: float


def clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def color(hue: float, bright: bool = True) -> str:
    hue = hue % 360.0
    if hue < 60:
        r, g, b = 255, hue * 4.25, 0
    elif hue < 120:
        r, g, b = 255 - (hue - 60) * 4.25, 255, 0
    elif hue < 180:
        r, g, b = 0, 255, (hue - 120) * 4.25
    elif hue < 240:
        r, g, b = 0, 255 - (hue - 180) * 4.25, 255
    elif hue < 300:
        r, g, b = (hue - 240) * 4.25, 0, 255
    else:
        r, g, b = 255, 0, 255 - (hue - 300) * 4.25
    if not bright:
        r, g, b = r * 0.55, g * 0.55, b * 0.55
    return f"\033[38;2;{int(r)};{int(g)};{int(b)}m"


def ansi_hsl(hue: float, light: float = 0.55) -> str:
    """A compact HSL-ish RGB converter for the water glow."""
    h = (hue % 360.0) / 60.0
    c = (1 - abs(2 * light - 1))
    x = c * (1 - abs(h % 2 - 1))
    m = light - c / 2
    if h < 1:
        r, g, b = c, x, 0
    elif h < 2:
        r, g, b = x, c, 0
    elif h < 3:
        r, g, b = 0, c, x
    elif h < 4:
        r, g, b = 0, x, c
    elif h < 5:
        r, g, b = x, 0, c
    else:
        r, g, b = c, 0, x
    return f"\033[38;2;{int((r+m)*255)};{int((g+m)*255)};{int((b+m)*255)}m"


class RandomTide:
    def __init__(self) -> None:
        self.width = 80
        self.height = 24
        self.time = 0.0
        self.weather = 0
        self.comets: List[Tuple[float, float, float, str]] = []
        self.creatures: List[Creature] = []
        self.bubbles: List[Bubble] = []
        self.pearl_seed = random.randrange(1_000_000)

    def resize(self) -> None:
        size = shutil.get_terminal_size((80, 24))
        self.width = max(40, size.columns)
        self.height = max(18, size.lines)

    def seed_life(self) -> None:
        fish_symbols = "><><~=~><"
        for _ in range(max(8, self.width // 7)):
            symbol = random.choice(fish_symbols)
            self.creatures.append(Creature(
                random.random() * self.width,
                random.random() * (self.height - 5) + 2,
                random.choice((-1, 1)) * random.uniform(0.10, 0.36),
                random.uniform(-0.08, 0.08),
                random.random() * 360,
                symbol,
            ))

    def add_bubble(self) -> None:
        if len(self.bubbles) < self.width // 4:
            self.bubbles.append(Bubble(
                random.random() * self.width,
                self.height - 3,
                random.uniform(0.18, 0.50),
            ))

    def add_comet(self) -> None:
        if len(self.comets) < 5:
            self.comets.append((
                random.uniform(-10, self.width),
                random.uniform(1, self.height - 8),
                random.uniform(0.3, 0.9),
                random.choice("✦✧*·"),
            ))

    def current(self, x: float, y: float) -> float:
        drift = math.sin(y * 0.31 + self.time * 0.7)
        tide = math.sin(x * 0.12 - self.time * 0.24)
        return drift * 0.11 + tide * 0.06

    def update(self) -> None:
        self.time += 0.08
        self.weather = int((math.sin(self.time * 0.04) + 1) * 2)

        for creature in self.creatures:
            creature.age += 0.08
            creature.phase += 0.11
            creature.vx += math.sin(creature.phase) * 0.002
            creature.vx = clamp(creature.vx, -0.42, 0.42)
            creature.vy += self.current(creature.x, creature.y) * 0.018
            creature.vy = clamp(creature.vy, -0.18, 0.18)
            creature.x += creature.vx
            creature.y += creature.vy
            creature.hue = (creature.hue + 0.35) % 360

            if creature.x < -2:
                creature.x = self.width + 1
                creature.y = random.uniform(2, self.height - 5)
            if creature.x > self.width + 2:
                creature.x = -1
                creature.y = random.uniform(2, self.height - 5)
            if creature.y < 2:
                creature.y = 2
                creature.vy = abs(creature.vy)
            if creature.y > self.height - 5:
                creature.y = self.height - 5
                creature.vy = -abs(creature.vy)

        for bubble in self.bubbles:
            bubble.y -= bubble.speed
            bubble.x += math.sin(bubble.y * 0.25 + bubble.speed) * 0.08
            if bubble.y < 1:
                bubble.y = self.height - 3
                bubble.x = random.random() * self.width

        for comet_index in range(len(self.comets)):
            x, y, speed, symbol = self.comets[comet_index]
            x += speed
            y -= speed * 0.12
            self.comets[comet_index] = (x, y, speed, symbol)
        self.comets = [c for c in self.comets if c[0] < self.width + 12 and c[1] > 0]

        if random.random() < 0.16:
            self.add_bubble()
        if random.random() < 0.025:
            self.add_comet()

    def water_char(self, x: int, y: int) -> str:
        wave = math.sin(x * 0.25 + self.time) + math.sin(y * 0.38 - self.time * 0.7)
        if y < 2:
            return "~" if wave > 0.2 else "_"
        if y > self.height - 4:
            stones = (x * 7 + y * 3 + int(self.time)) % 13
            if stones in (0, 1, 5):
                return "·"
            return " "
        if wave > 1.25:
            return "˚"
        if wave < -1.20:
            return "·"
        return " "

    def build_grid(self) -> List[List[str]]:
        grid = [[" " for _ in range(self.width)] for _ in range(self.height)]
        for y in range(self.height):
            for x in range(self.width):
                grid[y][x] = self.water_char(x, y)

        for bubble in self.bubbles:
            bx, by = int(round(bubble.x)), int(round(bubble.y))
            if 0 <= bx < self.width and 0 <= by < self.height:
                grid[by][bx] = "o" if bubble.speed > 0.34 else "·"

        for creature in self.creatures:
            cx, cy = int(round(creature.x)), int(round(creature.y))
            if 0 <= cx < self.width and 0 <= cy < self.height:
                grid[cy][cx] = creature.symbol

        for x, y, _, symbol in self.comets:
            cx, cy = int(round(x)), int(round(y))
            if 0 <= cx < self.width and 0 <= cy < self.height:
                grid[cy][cx] = symbol
        return grid

    def render(self) -> str:
        grid = self.build_grid()
        lines: List[str] = [CLEAR]
        title = " THE RANDOM TIDE "
        clock = f" lunar phase {self.weather}/4 "
        top = title + " " * max(1, self.width - len(title) - len(clock)) + clock
        lines.append(color(190) + top[:self.width] + RESET)

        for y in range(1, self.height):
            pieces: List[str] = []
            for x in range(self.width):
                char = grid[y][x]
                if char in "><~=":
                    pieces.append(color(25 + ((x * 17 + y * 3) % 100)) + char + RESET)
                elif char in "o°":
                    pieces.append("\033[96m" + char + RESET)
                elif char in "✦✧*·˚":
                    hue = 180 + (x * 9 + y * 5) % 180
                    pieces.append(ansi_hsl(hue, 0.72) + char + RESET)
                elif char == "_":
                    pieces.append("\033[94m" + char + RESET)
                else:
                    depth = clamp(y / max(1, self.height - 1), 0, 1)
                    hue = 205 - int(depth * 55)
                    pieces.append(ansi_hsl(hue, 0.44) + char + RESET)
            lines.append("".join(pieces).rstrip())

        status = f"creatures {len(self.creatures):03d}  pearls {len(self.bubbles):03d}  t+{int(self.time):04d}"
        lines.append(color(145) + status[:self.width].center(self.width) + RESET)
        return "\n".join(lines)


def main() -> None:
    random.seed()
    tide = RandomTide()
    tide.resize()
    tide.seed_life()

    try:
        sys.stdout.write("\033[?25l" + CLEAR)
        sys.stdout.flush()
        while True:
            tide.resize()
            tide.update()
            sys.stdout.write(tide.render())
            sys.stdout.flush()
            time.sleep(0.08)
    except KeyboardInterrupt:
        pass
    finally:
        sys.stdout.write(CLEAR + "\033[0m\033[?25h")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
