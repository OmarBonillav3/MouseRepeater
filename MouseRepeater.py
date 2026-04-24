import os
import json
import msvcrt
import pyautogui
import keyboard
import time
from pynput import mouse as pmouse
from threading import Lock

pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0

RECORDS_DIR  = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'records')
MOVE_THROTTLE = 0.016  # ~60fps

STATE_PLAYING = "PLAYING"
STATE_PAUSED  = "PAUSED"


# ─────────────────────────────────────────────
#  UTILIDADES
# ─────────────────────────────────────────────

def cls():
    os.system('cls')


def countdown(seconds=5):
    for i in range(seconds, 0, -1):
        print(f"  Comenzando en {i}...", end='\r', flush=True)
        time.sleep(1)
    print("  Comenzando en 0...             \n")


def header(title="MouseRepeater"):
    print("=" * 50)
    print(f"   {title}")
    print("=" * 50)


def navigate_menu(title, items, subtitle="Flechas = navegar  |  Enter = seleccionar  |  ESC = salir"):
    """Muestra un menu navegable con flechas. Devuelve el indice seleccionado o -1 si ESC."""
    selected = 0

    def draw():
        cls()
        header(title)
        print(f"  {subtitle}\n")
        for i, item in enumerate(items):
            prefix = " >  " if i == selected else "    "
            print(f"{prefix}{item}")
        print()

    draw()
    while True:
        ch = msvcrt.getwch()
        if ch in ('\x00', '\xe0'):   # prefijo de tecla especial (flechas, F-keys)
            ch2 = msvcrt.getwch()
            if ch2 == 'H':           # flecha arriba
                selected = (selected - 1) % len(items)
                draw()
            elif ch2 == 'P':         # flecha abajo
                selected = (selected + 1) % len(items)
                draw()
        elif ch == '\r':             # Enter
            return selected
        elif ch == '\x1b':           # ESC
            return -1


# ─────────────────────────────────────────────
#  GRABACION
# ─────────────────────────────────────────────

def record_session():
    """Graba movimientos y clicks. Devuelve lista de eventos o None si cancela."""
    recorded        = []
    last_move_time  = 0
    recording_start = time.time()
    stop_flag       = [False]

    def on_move(x, y):
        nonlocal last_move_time
        now = time.time()
        if now - last_move_time < MOVE_THROTTLE:
            return
        last_move_time = now
        recorded.append(('move', x, y, now - recording_start))

    def on_click(x, y, button, pressed):
        t   = time.time() - recording_start
        btn = 'left' if button == pmouse.Button.left else 'right'
        recorded.append(('click', x, y, btn, pressed, t))

    def on_f8():
        stop_flag[0] = True

    listener = pmouse.Listener(on_move=on_move, on_click=on_click)
    listener.start()
    keyboard.add_hotkey('f8', on_f8)

    print("[GRABANDO]  Mueve el mouse y haz clicks.")
    print("F8 = terminar grabacion  |  ESC = cancelar\n")

    cancelled = False
    try:
        while not stop_flag[0]:
            if keyboard.is_pressed('esc'):
                cancelled = True
                break
            elapsed = time.time() - recording_start
            print(f"  {elapsed:6.1f}s  |  {len(recorded):5} eventos", end='\r', flush=True)
            time.sleep(0.1)
    except KeyboardInterrupt:
        cancelled = True

    listener.stop()
    try:
        keyboard.remove_hotkey('f8')
    except Exception:
        pass

    print()
    if cancelled or not recorded:
        return None
    return recorded


# ─────────────────────────────────────────────
#  REPRODUCCION
# ─────────────────────────────────────────────

def play(recorded):
    """Reproduce infinitamente. F8 pausa/reanuda, ESC detiene."""
    state      = STATE_PLAYING
    state_lock = Lock()

    def toggle():
        nonlocal state
        with state_lock:
            if state == STATE_PLAYING:
                state = STATE_PAUSED
                print("\n[PAUSADO]   F8 para reanudar.")
            else:
                state = STATE_PLAYING
                print("[REANUDADO]")

    keyboard.add_hotkey('f8', toggle)
    print(f"[REPRODUCIENDO]  {len(recorded)} eventos  |  F8 = pausar  |  ESC = salir\n")

    iteration = 0
    try:
        while True:
            if keyboard.is_pressed('esc'):
                break

            with state_lock:
                s = state
            if s == STATE_PAUSED:
                time.sleep(0.05)
                continue

            iteration += 1
            print(f"  Iteracion #{iteration}", end='\r', flush=True)

            prev_t = 0
            for event in recorded:
                # Esperar si esta pausado en mitad de la iteracion
                while True:
                    if keyboard.is_pressed('esc'):
                        raise StopIteration
                    with state_lock:
                        s = state
                    if s == STATE_PLAYING:
                        break
                    time.sleep(0.05)

                delay = event[-1] - prev_t
                if delay > 0:
                    time.sleep(delay)
                prev_t = event[-1]

                if event[0] == 'move':
                    pyautogui.moveTo(event[1], event[2], duration=0)
                elif event[0] == 'click':
                    fn = pyautogui.mouseDown if event[4] else pyautogui.mouseUp
                    fn(x=event[1], y=event[2], button=event[3])

    except StopIteration:
        pass
    except pyautogui.FailSafeException:
        print("\n[FAILSAFE]  Mouse en esquina — detenido.")
    except KeyboardInterrupt:
        pass

    try:
        keyboard.remove_hotkey('f8')
    except Exception:
        pass
    print("\n[DETENIDO]\n")


# ─────────────────────────────────────────────
#  OPCIONES DEL MENU
# ─────────────────────────────────────────────

def option_1_ram():
    cls()
    header("Grabar sin guardar")
    print()
    countdown()
    recorded = record_session()
    if not recorded:
        print("Sin eventos grabados. Volviendo al menu...\n")
        time.sleep(1)
        return
    print(f"[FINALIZADO]  {len(recorded)} eventos grabados\n")
    play(recorded)


def option_2_save():
    cls()
    header("Grabar y guardar")
    print()

    name = input("  Nombre del archivo (sin extension): ").strip()
    if not name:
        print("Nombre invalido.\n")
        return

    filepath = os.path.join(RECORDS_DIR, f"{name}.json")
    if os.path.exists(filepath):
        confirm = input(f"  '{name}' ya existe. Sobreescribir? (s/n): ").strip().lower()
        if confirm != 's':
            return

    print()
    countdown()
    recorded = record_session()
    if not recorded:
        print("Sin eventos grabados. Volviendo al menu...\n")
        time.sleep(1)
        return

    data = {
        "name": name,
        "date": time.strftime("%Y-%m-%d %H:%M:%S"),
        "events": [list(e) for e in recorded]
    }
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f)

    print(f"[GUARDADO]  records/{name}.json")
    print(f"[FINALIZADO]  {len(recorded)} eventos grabados\n")
    play(recorded)


def option_3_records():
    files = sorted([f for f in os.listdir(RECORDS_DIR) if f.endswith('.json')])

    if not files:
        cls()
        header("Records")
        print("\n  No hay records guardados.\n")
        print("  Presiona cualquier tecla para volver...")
        msvcrt.getwch()
        return

    idx = navigate_menu(
        title="Records",
        items=[f[:-5] for f in files],
        subtitle="Flechas = navegar  |  Enter = ejecutar  |  ESC = volver"
    )
    if idx == -1:
        return

    filepath = os.path.join(RECORDS_DIR, files[idx])
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)

    recorded = [tuple(e) for e in data['events']]

    cls()
    header(data['name'])
    print(f"\n  Eventos : {len(recorded)}")
    print(f"  Grabado : {data['date']}\n")
    countdown()
    play(recorded)


# ─────────────────────────────────────────────
#  MENU PRINCIPAL
# ─────────────────────────────────────────────

MENU_ITEMS = [
    "Grabar sin guardar",
    "Grabar y guardar",
    "Abrir records",
    "Salir",
]

MENU_ACTIONS = [option_1_ram, option_2_save, option_3_records]


def main():
    os.makedirs(RECORDS_DIR, exist_ok=True)

    while True:
        idx = navigate_menu(title="MouseRepeater", items=MENU_ITEMS)
        if idx == -1 or idx == 3:
            cls()
            print("Hasta luego!\n")
            break
        MENU_ACTIONS[idx]()


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nSaliendo...")
