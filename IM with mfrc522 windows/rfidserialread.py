import serial
import serial.tools.list_ports
import time
PORT = None  
BAUD = 115200 

def find_esp_port():
    ports = serial.tools.list_ports.comports()
    for port in ports:
        if "USB" in port.description or "CP210" in port.description or "CH340" in port.description:
            return port.device
    return ports[0].device if ports else None

def main():
    global PORT
    if PORT is None:
        PORT = find_esp_port()
    if not PORT:
        print("NPF")
        return

    print(f"Connected to {PORT} at {BAUD} baud.")
    try:
        with serial.Serial(PORT, BAUD, timeout=1) as ser:
            time.sleep(2)  
            while True:
                line = ser.readline().decode('utf-8', errors='ignore').strip()
                if line:
                    print(line)
    except Exception as e:
        print(f"Error: {e}")
if __name__ == "__main__":
    main()
