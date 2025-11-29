import os
from machine import Pin, SPI
from utime import sleep, time_ns
from random import randint
from modules.xglcd_font import XglcdFont
from modules.ili9341 import color565

from modules.hardware import display

left = Pin(3, Pin.IN, Pin.PULL_UP)
up = Pin(4, Pin.IN, Pin.PULL_UP)
right = Pin(6, Pin.IN, Pin.PULL_UP)
down = Pin(5, Pin.IN, Pin.PULL_UP)
a = Pin(7, Pin.IN, Pin.PULL_UP)
b = Pin(8, Pin.IN, Pin.PULL_UP)

espresso_dolce = XglcdFont('fonts/EspressoDolce18x24.c', 18, 24)
fontcolor = 0x0000
bgcolor = color565(30, 140, 30)

WIDTH = 320
HEIGHT = 240
TILE = 20
ROWS = 180 // TILE
COLS = 300 // TILE
BUSH_SIZE = 10

snake = [(7, 5)]
dir = (0, -1)
temp_dir = dir
food = (randint(0, COLS - 1), randint(0, ROWS - 1))
score = 0
gamerun = True

def draw_snake():
    if len(snake) > 1:

        display.fill_rectangle(snake[-2][0] * TILE + BUSH_SIZE + 2, snake[-2][1] * TILE + BUSH_SIZE + 42, TILE - 4, TILE - 4, color565(0, 0, 255))

        joint = (snake[-1][0] - snake[-2][0], snake[-1][1] - snake[-2][1])
        if joint == (0, -1):
            display.fill_rectangle(snake[-2][0] * TILE + BUSH_SIZE + 2, snake[-2][1] * TILE + BUSH_SIZE + 38, TILE - 4, 4, color565(255, 0, 255))
        elif joint == (1, 0):
            display.fill_rectangle((snake[-2][0] + 1) * TILE + BUSH_SIZE - 2, snake[-2][1] * TILE + BUSH_SIZE + 42, 4, TILE - 4, color565(255, 0, 255))
        elif joint == (0, 1):
            display.fill_rectangle(snake[-2][0] * TILE + BUSH_SIZE + 2, (snake[-2][1] + 1) * TILE + BUSH_SIZE + 38, TILE - 4, 4, color565(255, 0, 255))
        elif joint == (-1, 0):
            display.fill_rectangle(snake[-2][0] * TILE + BUSH_SIZE - 2, snake[-2][1] * TILE + BUSH_SIZE + 42, 4, TILE - 4, color565(255, 0, 255))

    display.fill_rectangle(snake[-1][0] * TILE + BUSH_SIZE + 2, snake[-1][1] * TILE + BUSH_SIZE + 42, TILE - 4, TILE - 4, color565(0, 0, 100))

def draw_food():
    display.fill_rectangle(food[0] * TILE + BUSH_SIZE + 4, food[1] * TILE + BUSH_SIZE  + 44, TILE - 8, TILE - 8, color565(255, 0, 0))

def update_dir():
    global temp_dir
    if not up.value() and dir != (0, 1): temp_dir = (0, -1)
    elif not down.value() and dir != (0, -1): temp_dir = (0, 1)
    elif not left.value() and dir != (1, 0): temp_dir = (-1, 0)
    elif not right.value() and dir != (-1, 0): temp_dir = (1, 0)

def new_food():
    free_spaces = [(x, y) for x in range(COLS) for y in range(ROWS) if (x, y) not in snake]
    return free_spaces[randint(0, len(free_spaces) - 1)] if free_spaces else None

def is_collision(body):
    if body[0] not in range(COLS) or body[1] not in range(ROWS) or body in snake[1:]:
        return True
    return False

def ground():
    display.fill_rectangle(0, 0, WIDTH, 40, color565(30, 140, 30))
    display.fill_rectangle(BUSH_SIZE, 40 + BUSH_SIZE, 320 - 2 * BUSH_SIZE, 200 - 2 * BUSH_SIZE, color565(30, 140, 30))
ground()

def bushes():
    display.fill_rectangle(0, 40, WIDTH, BUSH_SIZE, color565(0, 40, 0))
    display.fill_rectangle(0, HEIGHT - BUSH_SIZE, WIDTH, BUSH_SIZE, color565(0, 40, 0))
    display.fill_rectangle(0, 40, BUSH_SIZE, 200 - BUSH_SIZE, color565(0, 40, 0))
    display.fill_rectangle(WIDTH - BUSH_SIZE, 40, BUSH_SIZE, 200 - BUSH_SIZE, color565(0, 40, 0))
bushes()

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
            display.draw_text8x8(86, 148, 'Press A to restart', fontcolor, bgcolor)
            display.draw_text8x8(100, 160, 'Press B to exit', fontcolor, bgcolor)
            break
        
        prev_tail = (snake[0][0], snake[0][1])
        snake.append(new_head)

        if new_head == food:
            food = new_food()
            score += 10
        else:
            snake.pop(0)

        display.fill_rectangle(prev_tail[0] * TILE + BUSH_SIZE - 2, prev_tail[1] * TILE + BUSH_SIZE + 38, TILE + 4, TILE + 4, color565(30, 140, 30))
        bushes()
        draw_snake()
        draw_food()
        display.draw_text(12, 10, str(score), espresso_dolce, 0x0000, color565(30, 140, 30))
    
    sleep(1/60)

while True:
    if not a.value():
        exec(open("snake_game.py").read())
    if not b.value():
        exec(open("ui.py").read())
