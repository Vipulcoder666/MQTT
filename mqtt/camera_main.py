import time
import logging
import threading
import sys
import cv2

from mqtt.utils import setup_logger
setup_logger(logging.INFO)

from mqtt.config import MQTTConfig
from mqtt.mqtt_client import MQTTConnection
from mqtt.publisher import MQTTPublisher
from mqtt.subscriber import MQTTSubscriber
from mqtt.handlers import CommandHandler
from mqtt.protocol import build_connect, build_heartbeat, build_detection, build_disconnect

logger = logging.getLogger(__name__)

# Load YOLOv8 AI Model (This will auto-download yolov8n.pt if missing)
try:
    from ultralytics import YOLO
    logger.info("🧠 Loading YOLOv8 AI Model... (Please wait)")
    ai_model = YOLO("yolov8n.pt")
except ImportError:
    logger.error("❌ ultralytics library missing. Please install it.")
    ai_model = None

RTSP_URL = "rtsp://admin:cctv%40321@192.168.1.72:554/cam/realmonitor?channel=6&subtype=0"

def run_ai_model(frame):
    """
    Real YOLOv8 AI Model implementation.
    Detects persons in the frame and draws bounding boxes.
    """
    person_detected = False
    best_confidence = 0.0
    best_bbox = []
    plotted_frame = frame
    
    if ai_model is None:
        return False, 0.0, [], frame
        
    # Run prediction (classes=[0] means we only care about class 'person')
    # verbose=False stops it from printing to the console every single frame
    results = ai_model.predict(frame, classes=[0], verbose=False)
    
    if len(results) > 0 and len(results[0].boxes) > 0:
        # Get the highest confidence person detection
        for box in results[0].boxes:
            conf = float(box.conf[0])
            if conf > best_confidence:
                best_confidence = conf
                best_bbox = [int(x) for x in box.xyxy[0].tolist()]
        
        # If confidence is > 50%, we confirm it's a person
        if best_confidence > 0.50:
            person_detected = True
            
        # Plot the bounding boxes directly onto the frame for viewing
        plotted_frame = results[0].plot()
        
    return person_detected, best_confidence, best_bbox, plotted_frame

def run_camera_node():
    """Main loop for the Raspberry Pi with Real RTSP Feed and AI."""
    
    # 1. Initialize MQTT
    config = MQTTConfig(
        broker_address="test.mosquitto.org",
        broker_port=1883,
        client_id="rpi_surveillance_cam_01",
        keepalive=60
    )
    connection = MQTTConnection(config)
    publisher = MQTTPublisher(connection)
    subscriber = MQTTSubscriber(connection)
    cmd_handler = CommandHandler(publisher=publisher, client_id=config.client_id)
    
    subscriber.subscribe(f"device/{config.client_id}/command", cmd_handler.handle_command)

    logger.info("Connecting to MQTT Broker...")
    connection.connect(async_mode=True)
    time.sleep(2)
    
    connect_msg = build_connect(client_id=config.client_id)
    publisher.publish(f"status/{config.client_id}/connect", connect_msg)
    
    # 2. Connect to Camera
    logger.info(f"Connecting to Camera at {RTSP_URL} ...")
    cap = cv2.VideoCapture(RTSP_URL)
    
    if not cap.isOpened():
        logger.error("❌ ERROR: Camera se connect nahi ho paya. URL ya Network check karein.")
        return

    logger.info("✅ Camera Connected! Press 'q' in the video window to quit.")
    
    last_heartbeat_time = time.time()
    last_alert_time = 0.0
    ALERT_COOLDOWN = 5.0 # Seconds between MQTT alerts to avoid spamming the server
    
    try:
        while True:
            current_time = time.time()
            
            # Send Heartbeat every 10 seconds
            if current_time - last_heartbeat_time >= 10.0:
                hb_msg = build_heartbeat(client_id=config.client_id, uptime=int(current_time))
                publisher.publish(f"status/{config.client_id}/heartbeat", hb_msg)
                last_heartbeat_time = current_time

            # Read frame from Camera
            ret, frame = cap.read()
            if not ret:
                logger.warning("Frame read fail hua! Camera connection dropped?")
                time.sleep(1)
                continue
                
            # Resize frame to make AI processing faster
            frame_resized = cv2.resize(frame, (640, 480))
            
            # --- AI PROCESSING ---
            person_detected, conf, bbox, frame_annotated = run_ai_model(frame_resized)
            
            if person_detected:
                # Sirf tab alert bhejo agar pichle alert ko 5 second se zyada ho chuke hain
                if current_time - last_alert_time > ALERT_COOLDOWN:
                    det_msg = build_detection(
                        camera_id="cam_front", 
                        detection_data={"object": "person", "confidence": conf, "bounding_box": bbox}
                    )
                    publisher.publish(f"telemetry/{config.client_id}/detection", det_msg)
                    logger.warning(f"🚨 AI ALERT: Person detected ({conf*100:.1f}%)! Alert sent to Server.")
                    last_alert_time = current_time
            # ----------------------

            # Show the live feed on screen
            cv2.imshow("Live AI Surveillance", frame_annotated)
            
            # Key Presses
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                logger.info("Quit key pressed.")
                break
                
    except KeyboardInterrupt:
        logger.info("Keyboard interrupt received.")
    finally:
        cap.release()
        cv2.destroyAllWindows()
        disconnect_msg = build_disconnect(client_id=config.client_id)
        publisher.publish(f"status/{config.client_id}/disconnect", disconnect_msg)
        connection.disconnect()
        logger.info("System shutdown complete.")

if __name__ == "__main__":
    run_camera_node()
