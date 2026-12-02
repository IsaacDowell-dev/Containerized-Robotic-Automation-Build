#!/bin/bash
SCRIPT="src/read_temperature_sensor.py"
PID_FILE="/tmp/read_temp.pid"
REQUIRMENTS="./requirements.txt"

# Create a new VENV if it is not already created
if [ ! -d .venv ]; then
	python3 -m venv --system-site-packages .venv
fi

# Activate the venv
source .venv/bin/activate

# Install requirements
pip install -r requirements.txt

# Check to see if the script is already running
if [ -f "$PID_FILE" ]; then
	echo "Script is already running with PID $(cat $PID_FILE)"
	exit 1
fi

# Run the script in the background
LOG_FILE="./app.log"
nohup python "$SCRIPT" > "$LOG_FILE" 2>&1 &

# Save the PID
echo $! > "$PID_FILE"
echo "Started script with PID $!"
