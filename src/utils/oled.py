from luma.core.interface.serial import i2c
from luma.oled.device import ssd1306
from PIL import ImageFont, ImageDraw, Image

# Standard I²C auf Raspberry Pi: SDA=GPIO2, SCL=GPIO3
serial = i2c(port=1, address=0x3C)
oled = ssd1306(serial)

font = ImageFont.load_default()

def oled_print(text):
    image = Image.new("1", (oled.width, oled.height))
    draw = ImageDraw.Draw(image)
    draw.text((0, 0), text, font=font, fill=255)
    oled.display(image)
