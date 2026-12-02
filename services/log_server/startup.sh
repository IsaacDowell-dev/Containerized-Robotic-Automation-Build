#!/bin/bash
clear

docker build -t log-server-image:latest .
docker run -d --name log-server-container --network host -p 8000:8000 log-server-image:latest

sleep 5

docker logs log-server-container
