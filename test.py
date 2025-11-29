# Optimized Snake game with fast buffered screen updates using chunked drawing

from machine import Pin, SPI
from utime import sleep, time_ns
from random import randint
from framebuf import FrameBuffer, RGB565
from modules.ili9341 import Display, color565
from modules.xglcd_font import XglcdFont

# Setup display
spi = SPI(0, baudrate=40000000, sck=Pin(18), mosi=Pin(19), miso=Pin(16))
display = Display(spi, dc=Pin(20), cs=Pin(17), rst=Pin(21), width=320, height=240, rotation=90)

# Input pins
left = Pin(3, Pin.IN, Pin.PULL_UP)
up = Pin(4, Pin.IN, Pin.PULL_UP)
right = Pin(6, Pin.IN, Pin.PULL_UP)
down = Pin(5, Pin.IN, Pin.PULL_UP)
a = Pin(7, Pin.IN, Pin.PULL_UP)
b = Pin(8, Pin.IN, Pin.PULL_UP)

# Constants
espresso_dolce = XglcdFont('fonts/EspressoDolce18x24.c', 18, 24)
WIDTH, HEIGHT = 320, 240
TILE = 20
ROWS = 180 // TILE
COLS = 300 // TILE
BUSH_SIZE = 10
CHUNK_HEIGHT = 40

# Buffer
buf = bytearray(WIDTH * CHUNK_HEIGHT * 2)
fbuf = FrameBuffer(buf, WIDTH, CHUNK_HEIGHT, RGB565)

# BGR colors
def to_bgr(c): return ((c & 0xFF) << 8) | (c >> 8)
GROUND = to_bgr(color565(30, 140, 30))
BUSH = to_bgr(color565(0, 40, 0))
SNAKE_BODY = to_bgr(color565(0, 0, 255))
SNAKE_HEAD = to_bgr(color565(0, 0, 100))
JOINT = to_bgr(color565(255, 0, 255))
FOOD = to_bgr(color565(255, 0, 0))

# Game state
snake = [(7, 5)]
dir = (0, -1)
temp_dir = dir
food = (randint(0, COLS - 1), randint(0, ROWS - 1))
score = 0
gamerun = True

def draw_play_area(y_off):
    if y_off < 40:
        fbuf.fill_rect(0, 0, WIDTH, min(40 - y_off, CHUNK_HEIGHT), GROUND)
    if y_off + CHUNK_HEIGHT > 40 and y_off < 220:
        start = max(0, 40 - y_off)
        h = min(CHUNK_HEIGHT - start, 180)
        fbuf.fill_rect(BUSH_SIZE, start + BUSH_SIZE, WIDTH - 2 * BUSH_SIZE, h - 2 * BUSH_SIZE, GROUND)
    if y_off + CHUNK_HEIGHT > 220:
        start = max(0, 220 - y_off)
        h = min(HEIGHT - 220, CHUNK_HEIGHT - start)
        fbuf.fill_rect(0, start, WIDTH, h, BUSH)

    # Bush borders
    if y_off + CHUNK_HEIGHT > 40 and y_off < 220:
        bh = min(200 - max(40, y_off), CHUNK_HEIGHT)
        if bh > 0:
            fy = max(0, 40 - y_off)
            fbuf.fill_rect(0, fy, BUSH_SIZE, bh, BUSH)
            fbuf.fill_rect(WIDTH - BUSH_SIZE, fy, BUSH_SIZE, bh, BUSH)
    if y_off + CHUNK_HEIGHT > 40 and y_off < 40 + BUSH_SIZE:
        bh = min(BUSH_SIZE - max(0, y_off - 40), CHUNK_HEIGHT)
        fbuf.fill_rect(0, 0, WIDTH, bh, BUSH)

def draw_snake_buffer(y_off):
    for i in range(len(snake) - 1):
        sx, sy = snake[i]
        px = sx * TILE + BUSH_SIZE + 2
        py = sy * TILE + BUSH_SIZE + 42
        if y_off <= py < y_off + CHUNK_HEIGHT:
            fbuf.fill_rect(px, py - y_off, TILE - 4, TILE - 4, SNAKE_BODY)
        joint = (snake[i+1][0] - sx, snake[i+1][1] - sy)
        if joint == (0, -1):
            jx, jy = px, py - 4
        elif joint == (1, 0):
            jx, jy = px + TILE - 2, py
        elif joint == (0, 1):
            jx, jy = px, py + TILE - 2
        elif joint == (-1, 0):
            jx, jy = px - 4, py
        if y_off <= jy < y_off + CHUNK_HEIGHT:
            fbuf.fill_rect(jx, jy - y_off, 4 if joint[0] else TILE - 4, 4 if joint[1] else TILE - 4, JOINT)

    # Head
    hx, hy = snake[-1]
    hx = hx * TILE + BUSH_SIZE + 2
    hy = hy * TILE + BUSH_SIZE + 42
    if y_off <= hy < y_off + CHUNK_HEIGHT:
        fbuf.fill_rect(hx, hy - y_off, TILE - 4, TILE - 4, SNAKE_HEAD)

def draw_food_buffer(y_off):
    fx, fy = food
    px = fx * TILE + BUSH_SIZE + 4
    py = fy * TILE + BUSH_SIZE + 44
    if y_off <= py < y_off + CHUNK_HEIGHT:
        fbuf.fill_rect(px, py - y_off, TILE - 8, TILE - 8, FOOD)

def update_dir():
    global temp_dir
    if not up.value() and dir != (0, 1): temp_dir = (0, -1)
    elif not down.value() and dir != (0, -1): temp_dir = (0, 1)
    elif not left.value() and dir != (1, 0): temp_dir = (-1, 0)
    elif not right.value() and dir != (-1, 0): temp_dir = (1, 0)

def new_food():
    free = [(x, y) for x in range(COLS) for y in range(ROWS) if (x, y) not in snake]
    return free[randint(0, len(free)-1)] if free else None

def is_collision(pos):
    return (pos[0] not in range(COLS) or pos[1] not in range(ROWS) or pos in snake[1:])

# Main loop
last_move_time = time_ns()
while gamerun:
    update_dir()
    if last_move_time + 500_000_000 <= time_ns():
        last_move_time = time_ns()
        head = snake[-1]
        dir = temp_dir
        new_head = (head[0] + dir[0], head[1] + dir[1])
        if is_collision(new_head):
            gamerun = False
            display.draw_text(100, 120, 'GAME OVER', espresso_dolce, 0xa000, color565(30, 140, 30))
            break

        prev_tail = snake[0]
        snake.append(new_head)
        if new_head == food:
            food = new_food()
            score += 10
        else:
            snake.pop(0)

        # Refresh screen by chunks
        for y_off in range(0, HEIGHT, CHUNK_HEIGHT):
            fbuf.fill(GROUND)
            draw_play_area(y_off)
            draw_snake_buffer(y_off)
            draw_food_buffer(y_off)
            display.draw_sprite(buf, 0, y_off, WIDTH, CHUNK_HEIGHT)

        display.draw_text(12, 10, str(score), espresso_dolce, 0x0000, color565(30, 140, 30))

    sleep(1/60)

while a.value():
    pass

exec(open("ui.py").read())
