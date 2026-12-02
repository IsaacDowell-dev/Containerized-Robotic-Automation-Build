from flask import Flask, render_template
from pycomm3 import LogixDriver
import subprocess

app = Flask(__name__)

controlPLCIP = "192.168.6.32"
hatPiIP = "192.168.5.23"
robotPLCIP = "192.168.6.41"

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/health/control", methods=["GET"])
def controlHealth():
    try:
        with LogixDriver(controlPLCIP) as controlPLC:
            return str(controlPLC.connected)
    except Exception as err:
        print(f"Control Health Check Error: {err}")
    return str(False)

@app.route("/health/hat", methods=["GET"])
def hatHealth():
    pingCommand = ["ping", "-c 1", hatPiIP]
    result = subprocess.run(pingCommand, capture_output=True)
    print("Result: ", result)

    if result is not None:
        return str(True)
    return str(False)

@app.route("/health/robot", methods=["GET"])
def robotHealth():
    try:
        with LogixDriver(robotPLCIP) as robotPLC:
            return str(robotPLC.connected)
    except Exception as err:
        print(f"Robot Health Check Error: {err}")
    return str(False)

if __name__ == "__main__":
    app.run(debug=True)