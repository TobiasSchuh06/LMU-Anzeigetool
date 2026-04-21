from udp_listener import listen_udp
from models.game_state import GameState
from overlay.overlay import run_overlay
import threading

game_state = GameState()


def udp_thread():
    for json_data in listen_udp():
        game_state.update(json_data)


threading.Thread(target=udp_thread, daemon=True).start()

run_overlay(game_state)