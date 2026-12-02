#!/bin/bash

docker build -t hmi:1.0 .
docker run -d --name hmi --network host -p 8000:8000 hmi:latest