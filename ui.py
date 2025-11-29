import os
from machine import Pin
from utime import sleep, localtime, time
from modules.xglcd_font import XglcdFont

from modules.hardware import display

left = Pin(3, Pin.IN, Pin.PULL_UP)
up = Pin(4, Pin.IN, Pin.PULL_UP)
right = Pin(6, Pin.IN, Pin.PULL_UP)
down = Pin(5, Pin.IN, Pin.PULL_UP)
a = Pin(7, Pin.IN, Pin.PULL_UP)
b = Pin(8, Pin.IN, Pin.PULL_UP)

espresso_dolce = XglcdFont('fonts/EspressoDolce18x24.c', 18, 24)
print('Loading fixed_font')

selPosXY = [[7, 289, 7],
            [7, 23, 67]]
selSizeXY = [[45, 24, 98],
             [45, 24, 98]]
sel = 2
preSel = sel

gameImage = [
    '/images/snake_ex2.raw',
    '/images/flappy_bird.raw',
    '/images/pac-man.raw',
    '/images/pico_world_race.raw',
    '/images/shooting_master.raw',
    '/images/grand_theft_auto.raw',
    '/images/space_invaders.raw'
]
gameName = [
    'Snake EX2',
    'Flappy Bird',
    'Pac-Man',
    'World Race',
    'Shooting Master',
    'Grand Theft Auto',
    'Space Invaders'
]
gameSel = 0

fontcolor = 0xffff
bgcolor = 0x01ac
def battery_icon(x, y, charge):
    display.draw_hline(x, y, 15, 0xffff)
    display.draw_hline(x, y+7, 15, 0xffff)
    display.draw_vline(x, y, 8, 0xffff)
    display.draw_vline(x+13, y, 8, 0xffff)
    display.draw_vline(x+14, y+2, 4, 0xffff)
    display.draw_vline(x+15, y+2, 4, 0xffff) # drawing the battery shape
    
    if charge == 0:
        color = 0xf96c
    elif charge == 1:
        color = 0xf644
    else:
        color = 0x07d4 # defining the the color of the bar
    
    display.fill_rectangle(x+2, y+2, 10, 4, bgcolor)
    display.draw_hline(x+2, y+2, 1+3*charge, color)
    display.draw_hline(x+2, y+3, 2+3*charge, color)
    display.draw_hline(x+2, y+4, 3+3*charge, color)
    display.draw_hline(x+2, y+5, 4+3*charge, color) # % bar filling
    
def refresh_display():

    display.fill_rectangle(0, 0, 320, 60, 0x01ac) # profile banner
    display.draw_image('/images/profile.raw', 8, 8, 44, 44) # profile avatar
    display.draw_image('/images/setting.raw', 290, 24, 22, 22) #setting
    display.draw_text(60, 12, 'ELECTRO-Abi', espresso_dolce, fontcolor, bgcolor) # Profile name
    display.draw_text8x8(60, 40, 'Pro player', fontcolor, bgcolor) # Gamer summary
    
    display.draw_image('/images/bgL.raw', 0, 60, 160, 180) # bg
    display.draw_image('/images/bgR.raw', 160, 60, 160, 180) # bg

def refresh_gameBar():
    if gameSel+2 <= len(gameName)-1:
        display.draw_image(gameImage[gameSel+2], 216, 68, 96, 96) #game 3
    else:
        display.draw_image('/images/bgR.raw', 160, 60, 160, 180) # bg
    if gameSel+1 <= len(gameName)-1:
        display.draw_image(gameImage[gameSel+1], 112, 68, 96, 96) #game 2
    else:
        display.draw_image('/images/bgL.raw', 0, 60, 160, 180) # bg
    display.draw_image(gameImage[gameSel], 8, 68, 96, 96) #game 1
    
    display.fill_rectangle(8, 178, 200, 24, bgcolor)
    display.draw_text(8, 178, gameName[gameSel], espresso_dolce, fontcolor, bgcolor) # game name

def refresh_selection():
    display.draw_rectangle(selPosXY[0][preSel], selPosXY[1][preSel], selSizeXY[0][preSel], selSizeXY[1][preSel], 0x01ac) #bg color sqr to fill the selection box
    display.draw_rectangle(selPosXY[0][preSel]-1, selPosXY[1][preSel]-1, selSizeXY[0][preSel]+2, selSizeXY[1][preSel]+2, 0x01ac) #bg color sqr to fill the selection box
    display.draw_rectangle(selPosXY[0][sel], selPosXY[1][sel], selSizeXY[0][sel], selSizeXY[1][sel], 0xffff) #selection box
    display.draw_rectangle(selPosXY[0][sel]-1, selPosXY[1][sel]-1, selSizeXY[0][sel]+2, selSizeXY[1][sel]+2, 0xffff) #selection box

def selection():
    global sel, preSel, gameSel

    if left.value() == 0:
        while left.value() == 0:
            pass
        if sel == 0:
            pass
        elif sel == 2:
            if gameSel != 0:
                gameSel -=1
                refresh_gameBar()
                refresh_selection()
        else:
            preSel = sel
            sel -= 1
            refresh_selection()
    if right.value() == 0:
        while right.value() == 0:
            pass
        if sel == 1:
            pass
        elif sel == 2:
            if gameSel != len(gameName)-1:
                gameSel += 1
                refresh_gameBar()
                refresh_selection()
        else:
            preSel = sel
            sel += 1
            refresh_selection()
    if up.value() == 0:
        while up.value() == 0:
            pass
        if sel != 0:
            preSel = sel
            sel = 0
            refresh_selection()
    if down.value() == 0:
        while down.value() == 0:
            pass
        if sel != 2:
            preSel = sel
            sel = 2
            refresh_selection()

refresh_display()
refresh_gameBar()
refresh_selection()

t = time() + 1
while True:
    lt = localtime()
    hr = str(lt[3]) if len(str(lt[3])) == 2 else '0' + str(lt[3])
    mins = str(lt[4]) if len(str(lt[4])) == 2 else '0' + str(lt[4])
    cloak = hr + ':' + mins
    display.draw_text8x8(272, 8, cloak, 0xffff, 0x01ac) # actual time
    
    if t <= time():
        t = time() + 1
        charge = time() % 3
        battery_icon(252, 8, charge)

    selection()
    if not a.value():
        while not a.value():
            selection()
        if gameSel == 0:
            exec(open("snake_game.py").read())
        if gameSel == 1:
            exec(open("flappy_bird.py").read())

    sleep(1/60)