import time
import logging
import threading
import sys

# Setup logging first so imports can log immediately if needed
from mqtt.utils import setup_logger
setup_logger(logging.INFO)

from mqtt.config import MQTTConfig
from mqtt.mqtt_client import MQTTConnection
from mqtt.publisher import MQTTPublisher
from mqtt.subscriber import MQTTSubscriber
from mqtt.handlers import CommandHandler
from mqtt.protocol import build_connect, build_heartbeat, build_detection, build_disconnect

logger = logging.getLogger(__name__)

def run_device_loop():
    """
    Simulates the main loop of the Raspberry Pi AI Surveillance System.
    It manages the connection, publishes periodic health and telemetry data,
    and listens for server commands.
    """
    # 1. Initialize Configuration
    config = MQTTConfig(
        broker_address="test.mosquitto.org",  # Public sandbox broker for testing
        broker_port=1883,
        client_id="rpi_surveillance_cam_01",
        keepalive=60
    )

    # 2. Initialize Core Connection Manager
    connection = MQTTConnection(config)
    
    # 3. Initialize Publisher and Subscriber Wrappers
    publisher = MQTTPublisher(connection)
    subscriber = MQTTSubscriber(connection)
    
    # 4. Setup Message Handlers (Business Logic)
    cmd_handler = CommandHandler(publisher=publisher, client_id=config.client_id)
    
    # Subscribe to the topic meant for this specific device
    command_topic = f"device/{config.client_id}/command"
    subscriber.subscribe(command_topic, cmd_handler.handle_command)

    # 5. Connect to the Broker (Asynchronous)
    logger.info("Initializing Raspberry Pi MQTT Client...")
    connection.connect(async_mode=True)
    
    # Wait briefly to ensure connection is established before publishing
    time.sleep(2)
    
    # 6. Publish the initial Connect message
    connect_msg = build_connect(client_id=config.client_id)
    publisher.publish(f"status/{config.client_id}/connect", connect_msg)
    
    try:
        logger.info("Device loop started. Press Ctrl+C to stop.")
        loop_count = 0
        
        while True:
            # Publish a heartbeat every 10 seconds
            if loop_count % 10 == 0:
                hb_msg = build_heartbeat(client_id=config.client_id, uptime=loop_count)
                publisher.publish(f"status/{config.client_id}/heartbeat", hb_msg)
            
            # Simulate a detection event every 15 seconds
            if loop_count > 0 and loop_count % 15 == 0:
                detection_data = {
                    "object": "person",
                    "confidence": 0.94,
                    "bounding_box": [100, 150, 400, 500]
                }
                det_msg = build_detection(camera_id="cam_front", detection_data=detection_data)
                publisher.publish(f"telemetry/{config.client_id}/detection", det_msg)
                logger.info(f"Published mock detection data")
                
            time.sleep(1)
            loop_count += 1
            
    except KeyboardInterrupt:
        logger.info("Keyboard interrupt received. Shutting down cleanly...")
    finally:
        # Publish graceful disconnect message
        disconnect_msg = build_disconnect(client_id=config.client_id)
        publisher.publish(f"status/{config.client_id}/disconnect", disconnect_msg)
        
        # Stop background network loop and disconnect
        connection.disconnect()
        logger.info("System shutdown complete.")

if __name__ == "__main__":
    run_device_loop()
