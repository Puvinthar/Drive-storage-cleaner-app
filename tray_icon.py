import pystray
from PIL import Image, ImageDraw
import threading
import sys
import os

class AppTrayIcon:
    def __init__(self, show_action, quit_action):
        self.show_action = show_action
        self.quit_action = quit_action
        self.icon = None

    def create_image(self):
        # Generate an image for the icon
        width = 64
        height = 64
        color1 = "#1a73e8" # Blue
        color2 = "#ffffff" # White

        image = Image.new('RGB', (width, height), color1)
        dc = ImageDraw.Draw(image)
        dc.rectangle(
            (width // 4, height // 4, width * 3 // 4, height * 3 // 4),
            fill=color2
        )
        return image

    def setup_icon(self):
        image = self.create_image()
        menu = pystray.Menu(
            pystray.MenuItem('Show', self.on_show),
            pystray.MenuItem('Quit', self.on_quit)
        )
        self.icon = pystray.Icon("AegisAgent", image, "Aegis Agent", menu)

    def on_show(self, icon, item):
        if self.show_action:
            self.show_action()

    def on_quit(self, icon, item):
        self.icon.stop()
        if self.quit_action:
            self.quit_action()

    def run(self):
        self.setup_icon()
        self.icon.run()

    def run_detached(self):
        """Run the icon in a separate thread."""
        t = threading.Thread(target=self.run, daemon=True)
        t.start()
