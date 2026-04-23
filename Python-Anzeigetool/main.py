from models.pedals_panel import PedalsPanel
from udp_listener import listen_udp
from models.game_state import GameState
from overlay.overlay import GameInfoPanel
from models.Delta_Panel import DeltaPanel

from PyQt5 import QtWidgets
import sys
import threading
import ctypes

game_state = GameState()


def udp_thread():
    for json_data in listen_udp():
        game_state.update(json_data)


threading.Thread(target=udp_thread, daemon=True).start()

app = QtWidgets.QApplication(sys.argv)

game_info = GameInfoPanel(game_state)
game_info.show()

delta = DeltaPanel(game_state)
delta.show()

pedals = PedalsPanel(game_state)
pedals.show()

for win in [game_info, delta, pedals]:
    hwnd = int(win.winId())
    ctypes.windll.user32.SetWindowPos(hwnd, -1, 0, 0, 0, 0, 0x0003)

sys.exit(app.exec_())