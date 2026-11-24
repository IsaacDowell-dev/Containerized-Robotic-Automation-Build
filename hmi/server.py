from flask import Flask, render_template
from pymodbus.client import ModbusUdpClient
from pymodbus.exceptions import ModbusException

app = Flask(__name__)

client = ModbusUdpClient(host="192.168.6.32", port=44818)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/start", methods=["POST"])
def start():
    print("Starting...")

    return "Started"

@app.route("/stop", methods=["POST"])
def stop():
    print("Stopping...")

    return "Stopped"

@app.route("/health", methods=["GET"])
def healthRequest():
    return str(healthCheck())

def healthCheck():
    try:
        if not client.connect():
            print("[PLC Comm Err]: Connection failed")
            return False

        response = client.read_holding_registers(address = 0, count = 1, device_id = 0)
        if response.isError():
            print(f"[PLC Comm Err]: {response}")
            return False

        print(f"[PLC Comm OK]: {response}")
    except ModbusException as err:
        print(f"[MODBUS Err]: {err}")
        return False

if __name__ == "__main__":
    app.run(debug=True)