import sys
import logging
import time

# Re-use our core MQTT module
from mqtt.utils import setup_logger
from mqtt.config import MQTTConfig
from mqtt.mqtt_client import MQTTConnection
from mqtt.publisher import MQTTPublisher
from mqtt.subscriber import MQTTSubscriber
from mqtt.protocol import build_command

from server.server_handlers import ServerEventHandler

# Setting up standard server logger
setup_logger(logging.INFO)
logger = logging.getLogger("SERVER")

def main():
    print("="*60)
    print(" 🖥️ AI SURVEILLANCE - SERVER CONTROL CENTER ")
    print("="*60)

    # 1. Server Configuration
    config = MQTTConfig(
        broker_address="test.mosquitto.org", 
        broker_port=1883,
        client_id="main_control_server_01"
    )

    # 2. Setup the Core Tools
    connection = MQTTConnection(config)
    publisher = MQTTPublisher(connection)
    subscriber = MQTTSubscriber(connection)
    
    # 3. Setup the Brain (Handlers)
    handler = ServerEventHandler()
    
    # Subscribe using wildcards '+' to listen to ANY Pi client
    # Example: status/rpi_surveillance_cam_01/heartbeat will match status/+/+
    subscriber.subscribe("status/+/+", handler.handle_status)
    subscriber.subscribe("telemetry/+/+", handler.handle_telemetry)
    subscriber.subscribe("response/+/+", handler.handle_response)

    # 4. Connect to Broker
    logger.info("Connecting to central broker...")
    # async_mode=True means the networking runs in the background
    connection.connect(async_mode=True)
    time.sleep(2)  # Give it a second to establish connection
    
    print("\n" + "-"*40)
    print("✅ SERVER IS ONLINE AND LISTENING")
    print("Commands you can type below:")
    print("  'restart' - Tell the Pi to restart its camera")
    print("  'status'  - Ask the Pi for its memory/CPU usage")
    print("  'quit'    - Shut down this server")
    print("-" * 40)

    target_pi_id = "rpi_surveillance_cam_01"

    try:
        # 5. Interactive terminal loop
        while True:
            # We pause here and wait for the user to type something
            user_input = input("\n[TYPE COMMAND] > ").strip().lower()
            
            if user_input == "quit":
                break
                
            elif user_input == "restart":
                cmd_msg = build_command("restart_camera", {"camera_id": "cam_front"})
                publisher.publish(f"device/{target_pi_id}/command", cmd_msg)
                print(f"📡 Sent 'restart' command to {target_pi_id}")
                
            elif user_input == "status":
                cmd_msg = build_command("get_status")
                publisher.publish(f"device/{target_pi_id}/command", cmd_msg)
                print(f"📡 Sent 'status' command to {target_pi_id}")
                
            elif user_input == "":
                continue
                
            else:
                print("⚠️ Unknown command. Try 'restart' or 'status'.")
                
    except KeyboardInterrupt:
        print("\nShutting down by user...")
    finally:
        connection.disconnect()
        print("Server is now offline.")

if __name__ == "__main__":
    main()
