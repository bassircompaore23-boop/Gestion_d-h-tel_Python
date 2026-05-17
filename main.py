# main.py
import sys
import os

# Solution robuste pour les imports
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(current_dir)

# Import absolu
from utils.ui.main_window import MainWindow

if __name__ == "__main__":
    app = MainWindow()
    app.run()