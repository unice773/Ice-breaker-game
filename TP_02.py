import tkinter as tk
import random
import math
import time

# =====================================
# WINDOW
# =====================================

root = tk.Tk()
root.title("SNOW BREAKER")
root.geometry("900x700")
root.configure(bg="#16345c")
root.resizable(False, False)

title = tk.Label(
    root,
    text="❄ SNOW BREAKER ❄",
    font=("Arial", 35, "bold"),
    bg="#16345c",
    fg="white"
)
title.pack(pady=18)

canvas = tk.Canvas(
    root,
    width=700,
    height=420,
    bg="#dff5ff",
    highlightthickness=0
)
canvas.pack(pady=8)

instruction = tk.Label(
    root,
    text="CLICK TO BREAK THE SNOWBALL!",
    font=("Arial", 17, "bold"),
    bg="#16345c",
    fg="#bceeff"
)
instruction.pack(pady=10)

# =====================================
# GAME SETTINGS
# =====================================

CENTER_X = 350
CENTER_Y = 205

START_RADIUS = 125
POINT_COUNT = 64
MAX_HITS = 300
GAME_TIME = 60

score = 0
hits = 0
time_left = GAME_TIME

radii = []
cracks = []
snow_particles = []
texture_points = []

snow_style = "powder"
snow_active = True
game_over = False
timer_job = None
start_time = None

# =====================================
# SNOWBALL CREATION
# =====================================

def create_snowball_shape():

    global radii, snow_style, texture_points

    snow_style = "powder"

    radii = [
        random.uniform(0.96, 1.04)
        for _ in range(POINT_COUNT)
    ]

    texture_points = []

    for i in range(350):

        angle = random.uniform(0, math.pi * 2)
        distance = math.sqrt(random.random()) * 0.88

        texture_points.append((
            math.cos(angle) * distance,
            math.sin(angle) * distance,
            random.uniform(1, 3),
            random.choice([
                "#ffffff",
                "#f5faff",
                "#e8f3fa",
                "#dcecf5"
            ])
        ))


def get_snow_points():

    points = []

    size_factor = max(
        0.35,
        1 - hits * 0.004
    )

    for i, radius in enumerate(radii):

        angle = 2 * math.pi * i / POINT_COUNT

        size = START_RADIUS * size_factor * radius

        x = CENTER_X + math.cos(angle) * size
        y = CENTER_Y + math.sin(angle) * size

        points.append((x, y))

    return points


# =====================================
# POINT INSIDE SNOWBALL
# =====================================

def point_inside_polygon(x, y, polygon):

    inside = False
    j = len(polygon) - 1

    for i in range(len(polygon)):

        xi, yi = polygon[i]
        xj, yj = polygon[j]

        if (yi > y) != (yj > y):

            crossing = (
                (xj - xi) * (y - yi) /
                (yj - yi + 0.000001) + xi
            )

            if x < crossing:
                inside = not inside

        j = i

    return inside


# =====================================
# SNOWBALL APPEARANCE
# =====================================

def draw_snowball():

    canvas.delete("body")

    points = get_snow_points()

    flat_points = [
        coordinate
        for point in points
        for coordinate in point
    ]

    radius = START_RADIUS * max(
        0.35,
        1 - hits * 0.004
    )

    # Snowball shadow

    canvas.create_oval(
        CENTER_X - radius * 0.85,
        CENTER_Y + radius * 0.75,
        CENTER_X + radius * 0.85,
        CENTER_Y + radius * 1.05,
        fill="#b7d3e3",
        outline="",
        tags="body"
    )

    # Main snowball

    canvas.create_polygon(
        flat_points,
        fill="#f9fcff",
        outline="#dceaf3",
        width=3,
        smooth=True,
        tags="body"
    )

    # Snow texture

    for nx, ny, size, color in texture_points:

        x = CENTER_X + nx * radius * 1.65
        y = CENTER_Y + ny * radius * 1.65

        if point_inside_polygon(x, y, points):

            canvas.create_oval(
                x - size,
                y - size,
                x + size,
                y + size,
                fill=color,
                outline="",
                tags="body"
            )

    # Soft highlight

    canvas.create_oval(
        CENTER_X - radius * 0.65,
        CENTER_Y - radius * 0.68,
        CENTER_X - radius * 0.12,
        CENTER_Y - radius * 0.25,
        fill="#ffffff",
        outline="",
        tags="body"
    )

    # Natural surface details

    for i in range(12):

        x = CENTER_X + random.uniform(-radius * 0.65, radius * 0.65)
        y = CENTER_Y + random.uniform(-radius * 0.65, radius * 0.65)

        if point_inside_polygon(x, y, points):

            canvas.create_oval(
                x, y,
                x + 2, y + 2,
                fill="#dcebf4",
                outline="",
                tags="body"
            )

    draw_all_cracks()


# =====================================
# CRACK DRAWING
# =====================================

def draw_all_cracks():

    canvas.delete("crack")

    points = get_snow_points()

    for path in cracks:

        if len(path) >= 4:

            visible_path = []

            for i in range(0, len(path) - 2, 2):

                x1, y1 = path[i], path[i + 1]
                x2, y2 = path[i + 2], path[i + 3]

                mx = (x1 + x2) / 2
                my = (y1 + y2) / 2

                if (
                    point_inside_polygon(x1, y1, points)
                    and point_inside_polygon(x2, y2, points)
                    and point_inside_polygon(mx, my, points)
                ):

                    if not visible_path:
                        visible_path.extend([x1, y1])

                    visible_path.extend([x2, y2])

            if len(visible_path) >= 4:

                # Soft pale edge and a thin inner fracture line.
                canvas.create_line(
                    *visible_path,
                    fill="#e4f1f7",
                    width=2,
                    capstyle=tk.ROUND,
                    joinstyle=tk.ROUND,
                    tags="crack"
                )

                canvas.create_line(
                    *visible_path,
                    fill="#b7d0de",
                    width=1,
                    capstyle=tk.ROUND,
                    joinstyle=tk.ROUND,
                    tags="crack"
                )


def create_crack(x, y):

    points = get_snow_points()

    if not point_inside_polygon(x, y, points):
        return

    # Fewer branches and gentler direction changes create finer fractures.
    for branch in range(random.randint(1, 2)):

        direction = random.uniform(0, math.pi * 2)

        length = random.randint(22, 36)
        steps = random.randint(7, 10)

        current_x = x
        current_y = y

        path = [current_x, current_y]

        for i in range(steps):

            direction += random.uniform(-0.22, 0.22)

            step_length = (length / steps) * random.uniform(0.85, 1.15)

            next_x = current_x + math.cos(direction) * step_length
            next_y = current_y + math.sin(direction) * step_length

            if not point_inside_polygon(next_x, next_y, points):
                break

            current_x = next_x
            current_y = next_y

            path.extend([current_x, current_y])

            if i == steps // 2 and random.random() < 0.35:

                branch_angle = (
                    direction
                    + random.choice([-1, 1]) * random.uniform(0.55, 0.9)
                )

                branch_length = random.randint(9, 15)
                branch_x = current_x + math.cos(branch_angle) * branch_length
                branch_y = current_y + math.sin(branch_angle) * branch_length

                if point_inside_polygon(branch_x, branch_y, points):
                    cracks.append([
                        current_x, current_y,
                        branch_x, branch_y
                    ])

        if len(path) >= 4:
            cracks.append(path)


# =====================================
# DAMAGE SNOWBALL
# =====================================

def damage_snowball(x, y):

    dx = x - CENTER_X
    dy = y - CENTER_Y

    angle = math.atan2(dy, dx)

    index = int(
        (angle % (2 * math.pi)) /
        (2 * math.pi) * POINT_COUNT
    )

    for offset in range(-5, 6):

        position = (index + offset) % POINT_COUNT

        strength = math.exp(
            -(offset ** 2) / 7
        )

        radii[position] -= 0.075 * strength

    for i in range(POINT_COUNT):

        radii[i] += random.uniform(-0.004, 0.004)

        radii[i] = max(
            0.55,
            min(1.08, radii[i])
        )

    create_crack(x, y)

    draw_snowball()


# =====================================
# FLYING SNOW PARTICLES
# =====================================

def make_snow_pieces(x, y, amount=4):

    for i in range(amount):

        size = random.randint(3, 10)

        color = random.choice([
            "#ffffff",
            "#e5f3fa",
            "#d2e8f4"
        ])

        if random.random() < 0.5:

            piece = canvas.create_oval(
                x - size,
                y - size,
                x + size,
                y + size,
                fill=color,
                outline="#d1e6f1",
                tags="particle"
            )

        else:

            piece = canvas.create_polygon(
                x, y,
                x + size, y - size,
                x + size * 1.5, y + size,
                x - size / 2, y + size * 1.5,
                fill=color,
                outline="#d1e6f1",
                tags="particle"
            )

        vx = random.uniform(-7, 7)
        vy = random.uniform(-8, -2)

        snow_particles.append([
            piece, vx, vy
        ])


def fall_snow():

    for data in snow_particles[:]:

        piece, vx, vy = data

        canvas.move(piece, vx, vy)

        data[1] *= 0.99
        data[2] += 0.45

        box = canvas.bbox(piece)

        if box is None or box[1] > 420:

            canvas.delete(piece)
            snow_particles.remove(data)

    root.after(30, fall_snow)


# =====================================
# SHAKE ANIMATION
# =====================================

def shake_snow(step=0):

    movements = [-1, 1, 0]

    if step >= len(movements):
        return

    if game_over or not snow_active:
        return

    previous = movements[step - 1] if step > 0 else 0
    change = movements[step] - previous

    canvas.move("body", change, 0)
    canvas.move("crack", change, 0)

    root.after(
        45,
        lambda: shake_snow(step + 1)
    )


# =====================================
# GAME RESULT
# =====================================

def show_result(result, elapsed):

    canvas.delete("all")

    if result == "win":

        remaining = max(0, GAME_TIME - elapsed)

        canvas.create_text(
            350, 85,
            text="YOU WIN!",
            font=("Arial", 40, "bold"),
            fill="#16865b"
        )

        canvas.create_text(
            350, 155,
            text="SNOWBALL BROKEN!",
            font=("Arial", 23, "bold"),
            fill="#287da5"
        )

        canvas.create_text(
            350, 225,
            text=f"TIME TAKEN: {elapsed:.1f} SECONDS",
            font=("Arial", 21, "bold"),
            fill="#287da5"
        )

        canvas.create_text(
            350, 275,
            text=f"TIME REMAINING: {remaining:.1f} SECONDS",
            font=("Arial", 18, "bold"),
            fill="#62bde5"
        )

        canvas.create_text(
            350, 330,
            text=f"FINAL SCORE: {score}  |  HITS: {hits}/{MAX_HITS}",
            font=("Arial", 17, "bold"),
            fill="#287da5"
        )

        instruction.config(text="CONGRATULATIONS! YOU BROKE THE SNOWBALL!")

    else:

        canvas.create_text(
            350, 85,
            text="YOU LOSE!",
            font=("Arial", 40, "bold"),
            fill="#c94b59"
        )

        canvas.create_text(
            350, 165,
            text="TIME'S UP!",
            font=("Arial", 27, "bold"),
            fill="#287da5"
        )

        canvas.create_text(
            350, 235,
            text=f"FINAL SCORE: {score}",
            font=("Arial", 23, "bold"),
            fill="#287da5"
        )

        canvas.create_text(
            350, 285,
            text=f"PROGRESS: {hits}/{MAX_HITS} HITS",
            font=("Arial", 19, "bold"),
            fill="#287da5"
        )

        canvas.create_text(
            350, 335,
            text="TARGET NOT REACHED!",
            font=("Arial", 18, "bold"),
            fill="#c94b59"
        )

        instruction.config(text="TIME'S UP! TRY AGAIN!")


def finish_game(result):

    global game_over, snow_active, timer_job

    if game_over:
        return

    game_over = True
    snow_active = False

    if timer_job is not None:
        root.after_cancel(timer_job)
        timer_job = None

    elapsed = min(GAME_TIME, time.monotonic() - start_time)

    canvas.unbind("<Button-1>")

    if result == "win":
        # Keep the satisfying snow-shatter effect before showing the result.
        canvas.delete("body")
        canvas.delete("crack")

        make_snow_pieces(
            CENTER_X,
            CENTER_Y,
            amount=55
        )

        instruction.config(text="SNOWBALL BROKEN!")

        root.after(1200, lambda: show_result("win", elapsed))

    else:
        show_result("lose", elapsed)


# =====================================
# BREAK SNOWBALL
# =====================================

def break_snowball():

    finish_game("win")


# =====================================
# HIT SNOWBALL
# =====================================

def hit_snowball(event):

    global score, hits

    if game_over or not snow_active:
        return

    points = get_snow_points()

    if not point_inside_polygon(
        event.x, event.y, points
    ):
        return

    score += 1
    hits += 1

    shake_snow()

    damage_snowball(
        event.x,
        event.y
    )

    make_snow_pieces(
        event.x,
        event.y,
        amount=random.randint(3, 5)
    )

    if hits >= MAX_HITS:
        break_snowball()
        return

    elapsed = time.monotonic() - start_time
    time_left_now = max(0, GAME_TIME - elapsed)

    instruction.config(
        text=(
            f"TIME: {time_left_now:.1f} | "
            f"SCORE: {score} | HITS: {hits}/{MAX_HITS}"
        )
    )


# =====================================
# COUNTDOWN
# =====================================

def countdown():

    global timer_job, time_left

    timer_job = None

    if game_over:
        return

    elapsed = time.monotonic() - start_time
    time_left = max(0, GAME_TIME - elapsed)

    if elapsed >= GAME_TIME:
        finish_game("lose")
        return

    instruction.config(
        text=(
            f"TIME: {time_left:.1f} | "
            f"SCORE: {score} | HITS: {hits}/{MAX_HITS}"
        )
    )

    timer_job = root.after(100, countdown)


# =====================================
# RESTART GAME
# =====================================

def restart_game():

    global score, hits, time_left, start_time
    global game_over, snow_active
    global snow_particles, cracks, timer_job

    if timer_job is not None:

        root.after_cancel(timer_job)
        timer_job = None

    score = 0
    hits = 0
    time_left = GAME_TIME
    start_time = time.monotonic()

    snow_particles = []
    cracks = []

    game_over = False
    snow_active = True

    canvas.delete("all")

    create_snowball_shape()
    draw_snowball()

    canvas.bind(
        "<Button-1>",
        hit_snowball
    )

    instruction.config(
        text=f"TIME: {GAME_TIME:.1f} | SCORE: 0 | HITS: 0/{MAX_HITS}"
    )

    countdown()


# =====================================
# PLAY AGAIN BUTTON
# =====================================

restart_button = tk.Button(
    root,
    text="PLAY AGAIN",
    font=("Arial", 14, "bold"),
    bg="#bceeff",
    fg="#16345c",
    activebackground="#91dcf5",
    command=restart_game,
    relief="flat",
    padx=20,
    pady=8
)

restart_button.pack(pady=10)


# =====================================
# START GAME
# =====================================

start_time = time.monotonic()

create_snowball_shape()

draw_snowball()

canvas.bind(
    "<Button-1>",
    hit_snowball
)

fall_snow()

countdown()

root.mainloop()
