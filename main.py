import os
from modules import sdcard
from machine import Pin, SPI
from utime import sleep, time, time_ns
from modules.ili9341 import Display

from modules.hardware import spi, display

cs_display = Pin(17, Pin.OUT)
cs_sd = Pin(12, Pin.OUT)
cs_display.high()
cs_sd.high()

def select_display():
    cs_display.low()
    cs_sd.high()

def select_sd():
    cs_display.high()
    cs_sd.low()

def deselect_both():
    cs_display.high()
    cs_sd.high()

select_display()
display.draw_image("startup/startupTL160x120.raw", 0, 0, 160, 120)
display.draw_image("startup/startupTR160x120.raw", 160, 0, 160, 120)
display.draw_image("startup/startupBL160x120.raw", 0, 120, 160, 120)
display.draw_image("startup/startupBR160x120.raw", 160, 120, 160, 120)

#------------------------------------------------- SD card mounting.
sd_mounted = False

deselect_both()

sleep(0.05)
cs_sd.high()
sleep(0.05)
cs_sd.low()
sleep(0.01)
cs_sd.high()
sleep(0.05)

select_sd()
try:
    sd = sdcard.SDCard(spi, cs_sd)
    os.mount(sd, "/sd")
    print("SD card mounted.")
    sd_mounted = True
except Exception as e:
    print("Failed to mount SD card:", e)
sleep(0.1)

if sd_mounted:
    #------------------------------------------------- Deleting all the files in images folder.
    try:
        os.mkdir("/images")
    except OSError:
        pass

    try:
        for i in os.listdir("/images/"):
            os.remove(f"/images/{i}")
        print("Images folder cleared.")
    except Exception as e:
        print("Failed to clear /images folder:", e)

    #------------------------------------------------- Copying all the images from SD to Pico.
    def preload(path_sd):
        path_pico = path_sd.replace("/sd", "")
        try:
            select_sd()
            with open(path_sd, "rb") as r:
                select_display()
                with open(path_pico, "wb") as w:
                    while True:
                        chunk = r.read(512)
                        if not chunk:
                            break
                        w.write(chunk)
            print(f"Copied {path_sd} -> {path_pico}")
        except Exception as e:
            print(f"Failed to copy {path_sd}:", e)

    start = time_ns()
    for img in os.listdir("/sd/images"):
        preload(f"/sd/images/{img}")
    print(f"Preload to PICO done in {(time_ns() - start)//1_000_000}ms.")

    exec(open("ui.py").read())
