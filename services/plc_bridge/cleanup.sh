#!/bin/bash
PID_FILE="/tmp/plc_bridge.pid"

if [ -f "$PID_FILE" ]; then
	PID=$(cat "$PID_FILE")
	if kill -0 "$PID" 2>/dev/null; then
		kill "$PID"
		rm "$PID_FILE"
		echo "Stopped script with PID $PID"
	else
		echo "Script was not running, cleaning up PID file."
		rm "$PID_FILE"
	fi
else
	echo "Script was not running, and no PID found."
fi
