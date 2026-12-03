# CRAB: Containerized Robotic Automation Build

# Purpose
Containerized Robotic Automation Build, or C.R.A.B., is a collection of microservices connecting programmable logic controllers, network attached storage, and human-machine interfaces for controlling robotic systems over local area networks. It enables dependable communication between devices, supports additional display units for monitoring and controlling systems across a large physical area, and logs constant system updates to an externally hosted database. Additionally, the system is containerized, allowing for quick deployment and scaling as needed. 

# Scope Overview
For the scope of this semester, our team plans to implement the roots for the entire system. The core functions being implemented in this project are as follows: system network monitoring via a Graphical User Interface (GUI), communication between two Programmable Logic Controllers (PLCs) through a single gateway, control of a robotic arm using physical actuators, control of the robotic arm’s speed via temperature readings from a Sense HAT IMU, and system logging to an externally hosted relational database. 

Due to time limitations for the project, some features were excluded from this version of the system. Some of these features are as follows: deployment of entire system via the use of Docker Swarm, containerization of each service, and single point start-up and shut-down sequences. Each of these features, however, are considered for future work. 

# In-Scope
- Sense HAT Raspberry Pi Role: Bridge between all other connected nodes (HMIPi, Laptop, Robot Arm, PLC), and physical temperature sensor.
- Remote Storage: In-lab NAS server for uploading program logs from the HAT Pi.
- HMI Raspberry Pi Role: Visual dashboard for the current status of the HAT Pi, control PLC, and robot PLC.
- Containerization of all services.

# Out-of-Scope
Due to time limitations, we plan on excluding the implementation of Docker Swarm for automated container deployment to the Raspberry Pis, and will instead opt for a BASH script to automatically SSH into each Pi and start their containers. For similar reasons, we will exclude the Sense HAT IMU temperature sensing as a stop condition for the robot.

# Project Requirements

## Functional Requirements

### Six or More UDP/TCP Sockets
- The system uses 2 UDP sockets. 
- The system uses 5 non-web TCP sockets. 
- The teammate laptop starts the system using 2 SSH connections to both Raspberry Pis. 
- The Sense HAT Pi (server) sends CIP tags to the Robot Arm PLC and Station 2 PLC (clients) using UDP sockets. 

### Multi-Node Distributed Software Execution
- The HMI Raspberry Pi runs the GUI network monitoring service. 
- The Sense HAT Raspberry Pi runs the containerized log aggregation service, temperature reading service, and the PLC bridge service. 
- The in-classroom NAS hosts the database. 
- The Controller PLC and Robot Arm PLC both run ladder logic programs. 
- The Robot Arm runs a Basic program. 

### Real-World Physical or System-Level Inputs and Network State Changes
- The Controller PLC accepts physical actuation to start and stop the Robot Arm’s movement sequence. 
- The Sense HAT Raspberry Pi reads temperature data through an IMU, which controls the Robot Arm’s movement speed. 

### HMI Pi Touchscreen Live User Interface
- The GUI network monitoring service running on the HMI Raspberry Pi displays live network statuses of each device in the system (e.g., PLCs, Pis, etc...). 

### Persistent Log Storage
- The log aggregation service uploads log records to a relational database table hosted on the in-classroom Network Attached Storage (NAS) device. 

### Docker Containerization & Deployment 
- The log aggregation service is containerized using Docker and is started using a start-up script on the Sense HAT Raspberry Pi. 

## Non-Functional Requirements

### GitHub Version Control
- The project uses a GitHub repository for version control and shared access to the codebase. 
- The project uses DockerHub for Docker image version control and remote storage. 

### Unprivileged Socket Port Allocation (1025–65535) 
- The log aggregation service listens on port 8000. 
- The MariaDB database listens on port 3306. 
- The network monitor GUI application listens on port 5000. 
- Both PLCs listen on port 44818. 

### Managing Network Interfaces (eth0) and (wlan0)
- The eth0 interface on the Sense HAT Raspberry Pi will use a Docker bridge network to virtually bind the port to the log aggregation service. 

### Classroom LAN Confinement
- Network communication will not go outside of the 192.168.0/16 subnet in the Sandbox_AP network. 

### Live Linux CLI Auditability and Verification
- “sudo ss –tuapn” verifies project sockets and PIDs. 
- “sudo lsof -nP” verifies port ownership. 
- “ethtool eth0” verifies physical carrier and speed negotiation. 
- “ethtool -S eth0” diagnoses hardware and errors. 
- “./startup.sh” is run in each service directory to start the service in the background. 
- “./cleanup.sh” is run in each service directory to gracefully shut down the service. 

### Under 3-Minute Reboot/Launch Reproducibility
- The system will fully boot in under 2 minutes. 
- The system will boot by running a start-up script on the Sense HAT Raspberry Pi and HMI Raspberry Pi. 
- The system can be replicated entirely from source code backed up to GitHub. 

## UML Diagrams

### System Architecture: Socket-Focused Deployment Diagram
![System Architecture: Deployment Diagram](images/CRAB_DeploymentDiagram.png)

### System Architecture: Network Diagram
![System Architecture: Network Diagram](images/CRAB_NetworkDiagram.png)

### System Architecture: Component Diagram
![System Architecture: Component Diagram](images/CRAB_ComponentDiagram.png)

## Build Instructions
### Preface: 
NOTE: For simplicity of network setup, these instructions assume the user is using a lab computer that is connected to the classroom Sandbox network. If the user’s laptop has access to the Sandbox_AP network, these instructions still apply. 
- Ensure Controller PLC (192.168.6.32) is on and running the ladder logic program. 
- Ensure the Robot Arm is on, and currently waiting for input on line 100 of its program. 

### Deployment: 
1. SSH into the workstation 2 Sense HAT Raspberry Pi (192.168.5.23) and HMI Raspberry Pi (192.168.5.22) on two separate terminals. 
```
ssh admin@<RPI_IP> 
// accept all 
// enter password
```
2. In each terminal, pull the source code from the remote GitHub repository. 
```
git clone https://github.com/IsaacDowell-dev/Containerized-Robotic-Automation- Build.git 
```

### Build: Sense HAT Pi 
1. In the Sense HAT Raspberry Pi SSH terminal, change the current directory to the project directory. 

```
cd Containerized-Robotic-Automation-Build/
```

2. Start the Logging Aggregation Service. 
```
./services/log_server/startup.sh 
```

3. Start the Temperature Reading Service. 
```
./services/temperature_reading_microservice/startup.sh 
```

4. Start the PLC Bridge Service. 
```
./services/plc_bridge/startup.sh 
```

### Build HMI Pi: 
1. In the HMI Raspberry Pi terminal, change the current directory to the project directory. 

```
cd Containerized-Robotic-Automation-Build/
```

2. Start the Health Monitor GUI Server. 
```
./services/hmi/startup.sh 
```

3. On the physical HMI, log into the desktop and open Firefox. Open the url http://localhost:5000

### Shutting the System Down: 
1. In the Sense HAT Raspberry Pi terminal, run the following commands: 
```
./services/temperature_reading_microservice/cleanup.sh 
./services/plc_bridge/cleanup.sh 
./services/log_server/cleanup.sh 
```

2. In the HMI Raspberry Pi terminal, run the following command:
```
./services/hmi/cleanup.sh 
```
