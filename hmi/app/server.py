from flask import Flask, render_template
from pycomm3 import LogixDriver

app = Flask(__name__)

controlPLCIP = "192.168.6.32"

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/start", methods=["POST"])
def start():
    print("Starting...")

    try:
        with LogixDriver(controlPLCIP) as controlPLC:
            controlPLC.write(("PLC_IN_6", True))
            return "Started"
    except Exception as e:
        print(e)
        return e

@app.route("/stop", methods=["POST"])
def stop():
    print("Stopping...")

    try:
        with LogixDriver(controlPLCIP) as controlPLC:
            controlPLC.write(("PLC_IN_7", False))
            return "Stopped"
    except Exception as e:
        print(e)
        return e

@app.route("/health", methods=["GET"])
def healthRequest():
    return str(healthCheck())

def healthCheck():
    try:
        with LogixDriver(controlPLCIP) as controlPLC:
            if controlPLC.connected:
                print("Connected")
                return True
            else:
                print("Failed to connect")
                return False
    except Exception as err:
        print(err)
        return False

if __name__ == "__main__":
    app.run(debug=True)