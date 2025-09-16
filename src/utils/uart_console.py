import serial

def detect_uart_port():
    # Standardport
    port = "/dev/serial0"
    try:
        ser = serial.Serial(port, 115200, timeout=1)
        return ser
    except Exception as e:
        print(f"Error opening UART {port}: {e}")
        return None


def uart_shell(ser):
    import threading

    def read_from_uart():
        while True:
            data = ser.readline().decode(errors="ignore").strip()
            if data:
                println(data)
                oled_print(data)  # auf OLED ausgeben

    thread = threading.Thread(target=read_from_uart, daemon=True)
    thread.start()

    while True:
        try:
            cmd = input("> ")
            if cmd.lower() in ["exit", "quit"]:
                break
            ser.write((cmd + "\n").encode())
        except KeyboardInterrupt:
            break
