from machine import Pin, SPI
from modules.ili9341 import Display

spi = SPI(0, baudrate=40_000_000, sck=Pin(18), mosi=Pin(19), miso=Pin(16))
display = Display(spi, dc=Pin(20), cs=Pin(17), rst=Pin(21), width=320, height=240, rotation=90)