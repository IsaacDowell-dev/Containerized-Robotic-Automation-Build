from pycomm3 import LogixDriver
from threading import Thread, Event
from queue import Queue
from time import sleep

from loggerclient import LoggerClient, LoggerConfig

LOGGER_CONFIG = LoggerConfig(
    service_name = "plc-bridge",
    log_ingest_url = "http://192.168.5.23:8000/api/ingest/batch",
    host_ip = "192.168.5.23",
)

logger = LoggerClient(LOGGER_CONFIG)

stop_event = Event()

# Producer: reads tags from the controller plc and puts them onto a buffer
def controller_tag_reader(buffer, controller_ip):
    logger.info("Starting Controller PLC Reader Thread.")
    try:
        with LogixDriver(controller_ip) as plc:
            logger.info(f"Connected to the Controller PLC at IP:{controller_ip}")
            while not(stop_event.is_set()):
                # 1. Read required tags from the Controller PLC
                tag_values = {
                    'START': plc.read('Local:1:I.Data.8').value, # Start push button
                    'STOP': not(plc.read('Local:1:I.Data.9').value), # Stop push button
                    'GREEN': plc.read('Local:1:O.Data.0').value, # Green Light - nominal temperature of SenseHAT IMU
                    'ORANGE': plc.read('Local:1:O.Data.5').value, # Orange Light - IMU has overheated
                }

                # 2. Place the tags into the shared buffer
                buffer.put(tag_values)
                
                # 3. Log the collected tags
                logger.info(f"Collected tags: {tag_values}")
                
                # Sleep for a moment, as to not overdue
                sleep(2)
            logger.info("Thread stopped gracefully!")
    except Exception as e:
        logger.error(f"Controller PLC Connection error: {e}")

# Consumer: reads tags from the buffer and prints them to the screen
def robot_tag_writer(buffer, robot_ip):
    logger.info("Starting Robot PLC Writer Thread.")
    try:
        with LogixDriver(robot_ip) as plc:
            logger.info(f"Connected to the Robot Arm PLC at IP:{robot_ip}")
            while not(stop_event.is_set()):
                # 1. Read the current tags array from the front of the queue
                tag_values = buffer.get()
        
                # 2. Check to see if the received item is empty
                if tag_values == None:
                    break
        
                # 3. Write the tags to the robot arm plc
                plc.write(
                        ('PLC_IN_6', tag_values['START']),       # Starts/resets robot
                        ('PLC_IN_7', tag_values['STOP']),        # Stops the robot after its currrent cycle
                        ('PLC_IN_11', tag_values['GREEN']),     # Lets the robot know it can go 100% speed
                        ('PLC_IN_12', tag_values['ORANGE']),    # Tells the robot to halt until temperature goes down
                )

            logger.info("Robot PLC Writer thread stopped gracefully!")
    except Exception as e:
        logger.error(f"Robot PLC Connection error: {e}")

# Main entrypoint: pull environment variables and establish consumer-producer threads and shared memory
def main():
    print("Starting")
    logger.info("Starting PLC bridge program...")
    controller_ip = "192.168.6.32"
    robot_ip = "192.168.6.43"

    # Instantiate a shared memory buffer
    buffer = Queue()
    
    # 1. Start the robot plc tag writer (consumer)
    consumer_thread = Thread(target=robot_tag_writer, args=(buffer, robot_ip, ), daemon=True)
    consumer_thread.start()

    # 2. Start controller plc tag reader (producer)
    producer_thread = Thread(target=controller_tag_reader, args=(buffer, controller_ip, ), daemon=True)
    producer_thread.start()

    # 3. Wait for both threads to finish
    try:
        while consumer_thread.is_alive() and producer_thread.is_alive():
            consumer_thread.join(timeout=0.1)
            producer_thread.join(timeout=0.1)
    except KeyboardInterrupt:
        print("[MAIN] KeyboardInterruption detected; shutting down...")

if __name__ == "__main__":
    main()
