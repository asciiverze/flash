import os
import sys
import subprocess
import threading
import cmd
import serial
from subprocess import Popen, PIPE, STDOUT
from pathlib import Path

from luma.core.interface.serial import i2c
from luma.oled.device import ssd1306
from luma.core.render import canvas
from PIL import ImageFont, Image

from appdata.banner import welcome
from utils.logger import get_logger
from utils.colored import println

logger = get_logger(__name__)



class OLEDDisplay:
    def __init__(self, i2c_port=1, i2c_address=0x3C):
        

        self.serial = i2c(port=i2c_port, address=i2c_address)
        self.device = ssd1306(self.serial, width=128, height=64)

        # Unicode-fähige TTF Font laden
        # Nutze eine System-Schriftart oder lokale ttf
        try:
            self.font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 10)
        except:
            # Fallback
            self.font = ImageFont.load_default()

    def show_text(self, text):
        # Nicht-druckbare Zeichen entfernen
        safe_text = ''.join(c if 32 <= ord(c) <= 126 else '?' for c in text)

        with canvas(self.device) as draw:
            lines = safe_text.split('\n')
            y = 0
            line_height = 12  # passt zu TrueType Font Größe
            for line in lines:
                draw.text((0, y), line, font=self.font, fill=255)
                y += line_height

    def welcome(self):
        welcome_text = "Willkommen zur\nFritzbox 7520\nFlashing Utility!"
        self.show_text(welcome_text)


class Terminal(cmd.Cmd):
    """Firmware Flashing Tool - Terminal Interface"""

    intro = welcome()
    prompt = 'fftool> '
    doc_header = 'Commands (type help <command>):'
    undoc_header = 'No help available.'

    def __init__(self):
        super().__init__()
        self.oled = OLEDDisplay()
        self.oled.welcome()

    # --- bestehende Methoden wie do_run, do_uart, do_exit --- #

    def detect_uart_port(self):
        port = "/dev/serial0"
        try:
            ser = serial.Serial(port, 115200, timeout=1)
            println(f"UART port detected: {port}")
            logger.info(f"UART port detected: {port}")
            return ser
        except Exception as e:
            println(f"Error opening UART {port}: {e}")
            logger.error(f"UART detection failed: {e}")
            return None

    def uart_shell(self, ser):
        def read_from_uart():
            while True:
                data = ser.readline().decode(errors="ignore").strip()
                if data:
                    println(data)        # farbig auf Konsole
                    self.oled.show_text(data)  # auf OLED ausgeben

        thread = threading.Thread(target=read_from_uart, daemon=True)
        thread.start()

        while True:
            try:
                cmd_input = input("> ")
                if cmd_input.lower() in ["exit", "quit"]:
                    break
                ser.write((cmd_input + "\n").encode())
            except KeyboardInterrupt:
                break

    # --- NEU: do_flash ---
    def do_flash(self, arg):
        """
        Flash Fritzbox 7520 über UART.
        Detektiert den UART-Port, öffnet eine interaktive Shell,
        und zeigt alle Ein-/Ausgaben auf OLED und Konsole an.
        """
        println("Starting flash process...")
        logger.info("Flash process started")

        # UART-Port detektieren
        ser = self.detect_uart_port()
        if not ser:
            println("UART port not found! Aborting.")
            return

        println(f"UART connected: {ser.port}")
        logger.info(f"UART connected: {ser.port}")

        # Interaktive UART-Shell starten
        println("Entering UART shell (type 'exit' to quit)...")
        self.uart_shell(ser)

        # Optional: Firmware senden (Template)
        # firmware_path = arg.strip()
        # if firmware_path and os.path.exists(firmware_path):
        #     println(f"Sending firmware: {firmware_path}")
        #     # TODO: Senden via ser.write() in Paketen
        #     logger.info(f"Firmware sent: {firmware_path}")s

        println("Flash process finished")
        logger.info("Flash process finished")


def loop():
    try:
        Terminal().cmdloop()
    except KeyboardInterrupt:
        println("\nExiting...")
        sys.exit(0)


if __name__ == '__main__':
    loop()
