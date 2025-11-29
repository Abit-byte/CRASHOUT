from machine import Pin, SPI
from utime import sleep
from random import randint
from framebuf import FrameBuffer, RGB565
from modules.ili9341 import Display, color565
from modules.xglcd_font import XglcdFont

from modules.hardware import display
a = Pin(7, Pin.IN, Pin.PULL_UP)
b = Pin(8, Pin.IN, Pin.PULL_UP)

espresso_dolce = XglcdFont('fonts/EspressoDolce18x24.c', 18, 24)
fontcolor = 0x0000
bgcolor = color565(135, 206, 250)

# Constants
WIDTH, HEIGHT = 320, 240
CHUNK_HEIGHT = 40  # smaller chunk = slightly faster update
GRAVITY = 2
FLAP_STRENGTH = -12
PIPE_WIDTH = 30
GAP_HEIGHT = 70
PIPE_SPEED = 3
BIRD_SIZE = 20

# Chunk buffer and FrameBuffer
buf = bytearray(WIDTH * CHUNK_HEIGHT * 2)
fbuf = FrameBuffer(buf, WIDTH, CHUNK_HEIGHT, RGB565)

# BGR color conversion for framebuffer
def to_bgr(color565):
    return ((color565 & 0xFF) << 8) | (color565 >> 8)

SKY = to_bgr(color565(135, 206, 250))
PIPE = to_bgr(color565(0, 200, 0))
BIRD = to_bgr(color565(255, 255, 0))

# Game state
bird_y = HEIGHT // 2
bird_vy = 0
pipes = []
score = 0
running = True

def reset_pipes():
    pipes.clear()
    for i in range(3):
        x = WIDTH + i * 120
        gap_y = randint(30, HEIGHT - GAP_HEIGHT - 30)
        pipes.append((x, gap_y))

def update_display():
    for y_off in range(0, HEIGHT, CHUNK_HEIGHT):
        fbuf.fill(SKY)

        # Pipes
        for x, gap_y in pipes:
            # Top
            if y_off < gap_y:
                pipe_h = min(gap_y - y_off, CHUNK_HEIGHT)
                if pipe_h > 0:
                    fbuf.fill_rect(x, 0, PIPE_WIDTH, pipe_h, PIPE)
            # Bottom
            bottom_start = gap_y + GAP_HEIGHT
            if y_off + CHUNK_HEIGHT > bottom_start:
                y_draw = max(0, bottom_start - y_off)
                pipe_h = min(HEIGHT - bottom_start, CHUNK_HEIGHT - y_draw)
                if pipe_h > 0:
                    fbuf.fill_rect(x, y_draw, PIPE_WIDTH, pipe_h, PIPE)

        # Bird
        if bird_y + BIRD_SIZE > y_off and bird_y < y_off + CHUNK_HEIGHT:
            fbuf.fill_rect(40, bird_y - y_off, BIRD_SIZE, BIRD_SIZE, BIRD)

        # Push to screen
        display.draw_sprite(buf, 0, y_off, WIDTH, CHUNK_HEIGHT)

reset_pipes()

# Main loop
last_a_state = 1  # Button unpressed at start
while running:
    current_a = a.value()
    if last_a_state == 1 and current_a == 0:
        bird_vy = FLAP_STRENGTH
    last_a_state = current_a

    bird_vy += GRAVITY
    bird_y += bird_vy

    # Move pipes
    pipes = [(x - PIPE_SPEED, gap_y) for x, gap_y in pipes]
    if pipes[0][0] + PIPE_WIDTH < 0:
        pipes.pop(0)
        x = pipes[-1][0] + 120
        gap_y = randint(30, HEIGHT - GAP_HEIGHT - 30)
        pipes.append((x, gap_y))
        score += 1

    # Collision
    if bird_y < 0 or bird_y + BIRD_SIZE > HEIGHT:
        running = False
    for x, gap_y in pipes:
        if 40 + BIRD_SIZE > x and 40 < x + PIPE_WIDTH:
            if bird_y < gap_y or bird_y + BIRD_SIZE > gap_y + GAP_HEIGHT:
                running = False

    update_display()
    sleep(1/60)

# Game over text (non-buffered)
display.draw_text(100, 120, 'GAME OVER', espresso_dolce, 0xa000, bgcolor)
display.draw_text8x8(86, 148, 'Press A to restart', fontcolor, bgcolor)
display.draw_text8x8(100, 160, 'Press B to exit', fontcolor, bgcolor)
sleep(1)

while True:
    if not a.value():
        exec(open("flappy_bird.py").read())
    if not b.value():
        exec(open("ui.py").read())
