#!/usr/bin/env python3
# Lumen Garden — a tiny living digital terrarium
# Move the mouse to guide the swarm. Click to seed a star.
# Press [Space] for a wave, [C] for a new constellation,
# [S] to save the garden as a PPM, and [Esc] to leave.

import math
import random
import tkinter as tk
from tkinter import ttk


WIDTH = 1100
HEIGHT = 720
TAU = math.tau


class Vector:
    __slots__ = ("x", "y")

    def __init__(self, x=0.0, y=0.0):
        self.x = float(x)
        self.y = float(y)

    def copy(self):
        return Vector(self.x, self.y)

    def add(self, other):
        self.x += other.x
        self.y += other.y
        return self

    def sub(self, other):
        self.x -= other.x
        self.y -= other.y
        return self

    def scale(self, amount):
        self.x *= amount
        self.y *= amount
        return self

    def length(self):
        return math.hypot(self.x, self.y)

    def normalize(self):
        length = self.length()
        if length > 0:
            self.scale(1.0 / length)
        return self


class Palette:
    NIGHT = "#070914"
    INK = "#0d1024"
    AZURE = "#58b8ff"
    CYAN = "#62f3ff"
    LILAC = "#b89cff"
    ROSE = "#ff8fc7"
    AMBER = "#ffc778"
    GREEN = "#91efbb"

    @staticmethod
    def mix(a, b, amount):
        amount = max(0.0, min(1.0, amount))
        ar, ag, ab = tuple(int(a[i:i + 2], 16) for i in (1, 3, 5))
        br, bg, bb = tuple(int(b[i:i + 2], 16) for i in (1, 3, 5))
        rr = int(ar * (1 - amount) + br * amount)
        rg = int(ag * (1 - amount) + bg * amount)
        rb = int(ab * (1 - amount) + bb * amount)
        return "#{:02x}{:02x}{:02x}".format(rr, rg, rb)


class Star:
    __slots__ = ("x", "y", "vx", "vy", "size", "life", "phase", "hue")

    def __init__(self, x, y, vx=0.0, vy=0.0):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.size = random.uniform(1.0, 3.2)
        self.life = random.uniform(0.0, TAU)
        self.phase = random.uniform(0.0, TAU)
        self.hue = random.choice((Palette.AZURE, Palette.CYAN,
                                  Palette.LILAC, Palette.ROSE,
                                  Palette.AMBER, Palette.GREEN))

    def update(self, dt, mouse_x, mouse_y, motion, waves, wind):
        dx = mouse_x - self.x
        dy = mouse_y - self.y
        distance = math.hypot(dx, dy)

        if distance < 210:
            pull = (210 - distance) / 210
            pull *= 20 * motion
            if distance > 0:
                dx /= distance
                dy /= distance
                self.vx += dx * pull * dt
                self.vy += dy * pull * dt

        self.vx += math.sin(self.phase + self.life * 1.7) * 4.0 * dt
        self.vy += math.cos(self.phase + self.life * 1.3) * 4.0 * dt
        self.vx += wind * dt

        for wave in waves:
            distance = math.hypot(self.x - wave.x,
                                  self.y - wave.y)
            delta = abs(distance - wave.radius)
            if delta < 32:
                force = (32 - delta) / 32 * wave.power
                if distance > 0:
                    self.vx += (self.x - wave.x) / distance * force * dt
                    self.vy += (self.y - wave.y) / distance * force * dt

        speed_limit = 130.0
        speed = math.hypot(self.vx, self.vy)
        if speed > speed_limit:
            scale = speed_limit / speed
            self.vx *= scale
            self.vy *= scale

        self.vx *= 0.988
        self.vy *= 0.988
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.life += dt

        if self.x < -20:
            self.x = WIDTH + 20
        if self.x > WIDTH + 20:
            self.x = -20
        if self.y < -20:
            self.y = HEIGHT + 20
        if self.y > HEIGHT + 20:
            self.y = -20


class Wave:
    __slots__ = ("x", "y", "radius", "power", "max_radius", "hue")

    def __init__(self, x, y, hue):
        self.x = x
        self.y = y
        self.radius = 0.0
        self.power = 180.0
        self.max_radius = random.uniform(360, 520)
        self.hue = hue

    def update(self, dt):
        self.radius += 260 * dt
        self.power *= 0.985


class Seed:
    __slots__ = ("x", "y", "age", "phase", "branches", "hue")

    def __init__(self, x, y, hue):
        self.x = x
        self.y = y
        self.age = 0.0
        self.phase = random.uniform(0.0, TAU)
        self.branches = random.randint(4, 9)
        self.hue = hue

    def update(self, dt):
        self.age += dt


class Garden:
    def __init__(self, root):
        self.root = root
        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT,
                                bg=Palette.NIGHT,
                                highlightthickness=0,
                                cursor="crosshair")
        self.canvas.pack(fill="both", expand=True)

        self.running = True
        self.paused = False
        self.mouse_x = WIDTH * 0.5
        self.mouse_y = HEIGHT * 0.5
        self.previous_mouse_x = self.mouse_x
        self.previous_mouse_y = self.mouse_y
        self.mouse_inside = True
        self.motion = 0.0
        self.time = 0.0
        self.wind = 0.0
        self.seed = random.randint(1, 999999)
        random.seed(self.seed)

        self.stars = []
        self.waves = []
        self.seeds = []
        self.constellations = []
        self.trails = []

        self.glow_tags = []
        self.star_count = 240

        self.create_background()
        self.create_stars()
        self.create_constellation()
        self.bind_events()
        self.create_status()

        self.last_time = 0.001
        self.root.after(16, self.animate)

    def create_background(self):
        for y in range(HEIGHT):
            amount = y / HEIGHT
            color = Palette.mix("#050611", "#11152c", amount * 0.55)
            self.canvas.create_line(0, y, WIDTH, y,
                                    fill=color,
                                    width=1)

        for x in range(0, WIDTH, 34):
            for y in range(0, HEIGHT, 34):
                chance = (x * 17 + y * 31) % 37
                if chance < 3:
                    color = Palette.mix(Palette.NIGHT,
                                        Palette.AZURE,
                                        0.12)
                    self.canvas.create_rectangle(x, y, x + 1, y + 1,
                                                 fill=color,
                                                 outline="")

    def create_stars(self):
        for _ in range(self.star_count):
            x = random.uniform(0, WIDTH)
            y = random.uniform(0, HEIGHT)
            angle = random.uniform(0, TAU)
            speed = random.uniform(2, 12)
            star = Star(x, y,
                        math.cos(angle) * speed,
                        math.sin(angle) * speed)
            self.stars.append(star)

    def create_constellation(self):
        self.constellations = []
        colors = (Palette.CYAN, Palette.LILAC,
                  Palette.ROSE, Palette.AMBER)

        for center in range(random.randint(3, 6)):
            cx = random.uniform(100, WIDTH - 100)
            cy = random.uniform(100, HEIGHT - 100)
            count = random.randint(5, 10)
            points = []

            for index in range(count):
                angle = TAU * index / count
                angle += random.uniform(-0.28, 0.28)
                radius = random.uniform(24, 95)
                px = cx + math.cos(angle) * radius
                py = cy + math.sin(angle) * radius * 0.62
                points.append((px, py))

            center_point = (cx, cy)
            points.append(center_point)
            color = colors[center % len(colors)]
            self.constellations.append((points, color))

    def bind_events(self):
        self.canvas.bind("<Motion>", self.on_motion)
        self.canvas.bind("<Leave>", self.on_leave)
        self.canvas.bind("<Enter>", self.on_enter)
        self.canvas.bind("<Button-1>", self.on_click)
        self.root.bind("<space>", self.on_space)
        self.root.bind("<Key-c>", self.on_constellation)
        self.root.bind("<Key-C>", self.on_constellation)
        self.root.bind("<Key-s>", self.on_save)
        self.root.bind("<Key-S>", self.on_save)
        self.root.bind("<Key-p>", self.on_pause)
        self.root.bind("<Key-P>", self.on_pause)
        self.root.bind("<Escape>", self.on_escape)
        self.root.protocol("WM_DELETE_WINDOW", self.on_escape)

    def create_status(self):
        self.status_text = self.canvas.create_text(
            22, HEIGHT - 22,
            anchor="sw",
            fill="#9da9cc",
            font=("TkFixedFont", 10),
            text="Move the light  ·  click to seed  ·  SPACE pulse  ·  C constellation  ·  P pause  ·  S save")

        self.seed_text = self.canvas.create_text(
            WIDTH - 22, HEIGHT - 22,
            anchor="se",
            fill="#707896",
            font=("TkFixedFont", 10),
            text="garden seed: {:06d}".format(self.seed))

    def on_motion(self, event):
        self.previous_mouse_x = self.mouse_x
        self.previous_mouse_y = self.mouse_y
        self.mouse_x = event.x
        self.mouse_y = event.y
        dx = self.mouse_x - self.previous_mouse_x
        dy = self.mouse_y - self.previous_mouse_y
        self.motion = min(1.0,
                          math.hypot(dx, dy) / 18.0)

    def on_leave(self, event):
        self.mouse_inside = False

    def on_enter(self, event):
        self.mouse_inside = True

    def on_click(self, event):
        hue = random.choice((Palette.CYAN, Palette.LILAC,
                             Palette.ROSE, Palette.AMBER,
                             Palette.GREEN))
        self.seeds.append(Seed(event.x, event.y, hue))
        self.waves.append(Wave(event.x, event.y, hue))

        for _ in range(18):
            angle = random.uniform(0, TAU)
            speed = random.uniform(12, 55)
            self.stars.append(Star(event.x, event.y,
                                   math.cos(angle) * speed,
                                   math.sin(angle) * speed))

    def on_space(self, event):
        hue = random.choice((Palette.CYAN, Palette.LILAC,
                             Palette.ROSE, Palette.AMBER))
        self.waves.append(Wave(self.mouse_x, self.mouse_y, hue))

    def on_constellation(self, event):
        self.create_constellation()

    def on_pause(self, event):
        self.paused = not self.paused

    def on_escape(self, event=None):
        self.running = False
        self.root.destroy()

    def on_save(self, event):
        self.save_ppm("lumen-garden.ppm")

    def save_ppm(self, filename):
        postscript = self.canvas.postscript(colormode="color")
        try:
            from PIL import EpsImagePlugin
            import io
            image = EpsImagePlugin.GhostscriptImage
        except Exception:
            pass

        pixels = bytearray()
        for y in range(HEIGHT):
            amount = y / HEIGHT
            r = int(5 * (1 - amount) + 17 * amount)
            g = int(6 * (1 - amount) + 21 * amount)
            b = int(17 * (1 - amount) + 44 * amount)

            for x in range(WIDTH):
                for star in self.stars:
                    dx = x - star.x
                    dy = y - star.y
                    if dx * dx + dy * dy < 9:
                        r, g, b = 180, 220, 255
                        break
                pixels.extend((r, g, b))

        with open(filename, "wb") as output:
            output.write("P6\n{} {}\n255\n".format(WIDTH, HEIGHT).encode("ascii"))
            output.write(pixels)

    def animate(self):
        if not self.running:
            return

        now = self.root.tk.call("clock", "milliseconds")
        dt = max(0.001, min(0.033, (now - self.last_time) / 1000.0))
        self.last_time = now

        if not self.paused:
            self.update(dt)
            self.draw()

        self.root.after(16, self.animate)

    def update(self, dt):
        self.time += dt
        self.motion *= 0.94
        self.wind = math.sin(self.time * 0.31) * 5.0

        if not self.mouse_inside:
            self.mouse_x = WIDTH * (0.5 + 0.32 * math.sin(self.time * 0.23))
            self.mouse_y = HEIGHT * (0.5 + 0.24 * math.cos(self.time * 0.31))

        for star in self.stars:
            star.update(dt, self.mouse_x, self.mouse_y,
                        1.0 + self.motion * 2.0,
                        self.waves, self.wind)

        for wave in self.waves:
            wave.update(dt)
        self.waves = [wave for wave in self.waves
                      if wave.radius < wave.max_radius]

        for seed in self.seeds:
            seed.update(dt)
        self.seeds = [seed for seed in self.seeds
                      if seed.age < 12.0]

        if len(self.stars) > 520:
            self.stars = self.stars[-520:]

    def draw(self):
        for item in self.glow_tags:
            self.canvas.delete(item)
        self.glow_tags.clear()

        self.draw_nebula()
        self.draw_constellations()
        self.draw_waves()
        self.draw_seeds()
        self.draw_stars()
        self.draw_cursor()

    def draw_nebula(self):
        t = self.time
        for band in range(5):
            points = []
            y_base = HEIGHT * (0.18 + band * 0.16)

            for x in range(-20, WIDTH + 21, 40):
                y = y_base
                y += math.sin(x * 0.006 + t * (0.10 + band * 0.02) + band) * 34
                y += math.sin(x * 0.013 - t * 0.07 + band * 1.7) * 12
                points.append((x, y))

            hue = (Palette.AZURE, Palette.LILAC,
                   Palette.ROSE, Palette.CYAN,
                   Palette.GREEN)[band % 5]
            color = Palette.mix(Palette.NIGHT, hue, 0.13)

            for index in range(len(points) - 1):
                x1, y1 = points[index]
                x2, y2 = points[index + 1]
                item = self.canvas.create_line(x1, y1, x2, y2,
                                               fill=color,
                                               width=18,
                                               smooth=True)
                self.glow_tags.append(item)

    def draw_constellations(self):
        for points, color in self.constellations:
            if len(points) < 2:
                continue

            for index in range(len(points) - 1):
                x1, y1 = points[index]
                x2, y2 = points[index + 1]
                shimmer = 0.35 + 0.25 * math.sin(
                    self.time * 1.1 + index * 0.73)
                line_color = Palette.mix(Palette.NIGHT,
                                         color,
                                         shimmer)
                item = self.canvas.create_line(x1, y1, x2, y2,
                                               fill=line_color,
                                               width=1,
                                               dash=(2, 5))
                self.glow_tags.append(item)

            for index, (x, y) in enumerate(points):
                pulse = 2.0 + 1.8 * math.sin(
                    self.time * 2.0 + index)
                item = self.canvas.create_oval(x - pulse,
                                               y - pulse,
                                               x + pulse,
                                               y + pulse,
                                               fill=color,
                                               outline="")
                self.glow_tags.append(item)

    def draw_waves(self):
        for wave in self.waves:
            alpha = 1.0 - wave.radius / wave.max_radius
            if alpha <= 0:
                continue

            color = Palette.mix(Palette.NIGHT,
                                wave.hue,
                                alpha * 0.8)
            radius = wave.radius
            item = self.canvas.create_oval(wave.x - radius,
                                           wave.y - radius,
                                           wave.x + radius,
                                           wave.y + radius,
                                           outline=color,
                                           width=max(1, int(alpha * 3)))
            self.glow_tags.append(item)

    def draw_seeds(self):
        for seed in self.seeds:
            growth = min(1.0, seed.age / 2.2)
            angle_step = TAU / seed.branches

            for branch in range(seed.branches):
                angle = branch * angle_step + seed.phase
                angle += math.sin(seed.age * 0.5 + branch) * 0.12
                length = 12 + 55 * growth

                bend = math.sin(seed.age + branch) * 12
                ex = seed.x + math.cos(angle) * length
                ey = seed.y + math.sin(angle) * length
                cx = seed.x + math.cos(angle + 0.25) * length * 0.55
                cy = seed.y + math.sin(angle + 0.25) * length * 0.55
                cx += -math.sin(angle) * bend
                cy += math.cos(angle) * bend

                item = self.canvas.create_line(seed.x, seed.y,
                                               cx, cy, ex, ey,
                                               smooth=True,
                                               fill=seed.hue,
                                               width=1)
                self.glow_tags.append(item)

                if seed.age > 1.0:
                    radius = 1.5 + 2.5 * growth
                    item = self.canvas.create_oval(ex - radius,
                                                   ey - radius,
                                                   ex + radius,
                                                   ey + radius,
                                                   fill=seed.hue,
                                                   outline="")
                    self.glow_tags.append(item)

    def draw_stars(self):
        for star in self.stars:
            twinkle = 0.45 + 0.55 * (0.5 + 0.5 * math.sin(
                star.phase + star.life * 2.1))
            radius = star.size * (0.65 + twinkle * 0.55)

            core = self.canvas.create_oval(star.x - radius,
                                           star.y - radius,
                                           star.x + radius,
                                           star.y + radius,
                                           fill=star.hue,
                                           outline="")
            self.glow_tags.append(core)

            if twinkle > 0.72:
                halo = Palette.mix(Palette.NIGHT,
                                   star.hue,
                                   0.35)
                item = self.canvas.create_oval(star.x - radius * 3,
                                               star.y - radius * 3,
                                               star.x + radius * 3,
                                               star.y + radius * 3,
                                               outline=halo,
                                               width=1)
                self.glow_tags.append(item)

    def draw_cursor(self):
        if not self.mouse_inside:
            return

        x = self.mouse_x
        y = self.mouse_y
        pulse = 10 + 5 * math.sin(self.time * 3.0)
        ring = self.canvas.create_oval(x - pulse,
                                       y - pulse,
                                       x + pulse,
                                       y + pulse,
                                       outline=Palette.CYAN,
                                       width=1)
        cross1 = self.canvas.create_line(x - 4, y,
                                         x + 4, y,
                                         fill=Palette.CYAN,
                                         width=1)
        cross2 = self.canvas.create_line(x, y - 4,
                                         x, y + 4,
                                         fill=Palette.CYAN,
                                         width=1)
        self.glow_tags.extend((ring, cross1, cross2))


class Splash:
    def __init__(self, root):
        self.root = root
        self.root.title("Lumen Garden")
        self.root.configure(bg=Palette.NIGHT)
        self.root.geometry("720x260")
        self.root.resizable(False, False)

        frame = ttk.Frame(root, padding=30)
        frame.pack(fill="both", expand=True)

        title = tk.Label(frame,
                         text="LUMEN GARDEN",
                         bg=Palette.NIGHT,
                         fg=Palette.CYAN,
                         font=("Helvetica", 28, "bold"))
        title.pack(pady=(20, 8))

        subtitle = tk.Label(frame,
                            text="An interactive constellation terrarium",
                            bg=Palette.NIGHT,
                            fg="#abb5d1",
                            font=("Helvetica", 12))
        subtitle.pack()

        button = ttk.Button(frame,
                            text="Enter the garden",
                            command=self.enter)
        button.pack(pady=28)

    def enter(self):
        for child in self.root.winfo_children():
            child.destroy()
        self.root.geometry("{}x{}".format(WIDTH, HEIGHT))
        self.root.resizable(False, False)
        Garden(self.root)


def main():
    root = tk.Tk()
    try:
        style = ttk.Style(root)
        style.theme_use("clam")
    except Exception:
        pass
    Splash(root)
    root.mainloop()


if __name__ == "__main__":
    main()
