import serial
import sqlite3
import time

SERIAL_PORT = 'COM3' 
BAUD_RATE = 9600

# Setup SQLite database
conn = sqlite3.connect("temperature_data.db")
cursor = conn.cursor()

# Create table if it doesn't exist
cursor.execute('''
CREATE TABLE IF NOT EXISTS temperature_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT NOT NULL,
    temperature REAL NOT NULL
)
''')
conn.commit()

def read_serial_and_store():
    with serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1) as ser:
        print(f"Opened serial port {SERIAL_PORT} at {BAUD_RATE} baud.")
        while True:
            line = ser.readline().decode('utf-8').strip()
            if line:
                try:
                    temperature = float(line)
                    timestamp = time.strftime('%Y-%m-%d %H:%M:%S')
                    cursor.execute('INSERT INTO temperature_log (timestamp, temperature) VALUES (?, ?)',
                                   (timestamp, temperature))
                    conn.commit()
                    print(f"{timestamp} - Temperature: {temperature}°C saved to database.")
                except ValueError:
                    # Handle any lines that aren't floats (e.g. garbled data)
                    print(f"Invalid data received: {line}")

if __name__ == "__main__":
    try:
        read_serial_and_store()
    except KeyboardInterrupt:
        print("Exiting...")
    finally:
        conn.close()
