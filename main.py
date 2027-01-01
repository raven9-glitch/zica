import os
import sys
import platform as plat

# Detect platform and set environment variables BEFORE importing Kivy
if plat.system() == 'Linux' and 'ANDROID_ROOT' in os.environ:
    # Running on Android
    os.environ['SDL_VIDEODRIVER'] = 'android'
    os.environ['KIVY_WINDOW'] = 'sdl2'
    os.environ['PANGOCAIRO_BACKEND'] = 'fontconfig'
    print("MAIN: Detected Android, set SDL_VIDEODRIVER=android")
else:
    # Running on desktop Linux
    os.environ['SDL_VIDEODRIVER'] = 'x11'
    os.environ['KIVY_WINDOW'] = 'sdl2'
    print("MAIN: Detected desktop Linux, set SDL_VIDEODRIVER=x11")

# Now import the app
from app.main_node import ZicaNodeApp

if __name__ == '__main__':
    ZicaNodeApp().run()
