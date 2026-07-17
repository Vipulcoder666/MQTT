import time
import logging
import cv2

from mqtt.utils import setup_logger
from mqtt.config import MQTTConfig
from mqtt.mqtt_client import MQTTConnection
from mqtt.publisher import MQTTPublisher
from mqtt.protocol import build_command

# Load YOLOv8 AI Model
try:
    from ultralytics import YOLO
    ai_model = YOLO("yolov8n.pt")
except ImportError:
    ai_model = None

setup_logger(logging.INFO)
logger = logging.getLogger("SERVER_AI")

RTSP_URL = "rtsp://admin:cctv%40321@192.168.1.72:554/cam/realmonitor?channel=6&subtype=0"
TARGET_PI_ID = "rpi_surveillance_cam_01"

def run_server_ai():
    print("="*60)
    print(" 👁️ SERVER AI ENGINE (YOLOv8) ONLINE ")
    print("="*60)
    
    # Initialize MQTT for Server to send commands
    config = MQTTConfig(
        broker_address="test.mosquitto.org",
        broker_port=1883,
        client_id="server_ai_master_01"
    )
    
    connection = MQTTConnection(config)
    publisher = MQTTPublisher(connection)
    
    logger.info("Connecting to central broker...")
    connection.connect(async_mode=True)
    time.sleep(2)
    
    if ai_model is None:
        logger.error("YOLOv8 not found! Please check installation.")
        return
        
    # Connect directly to Camera from Server
    logger.info(f"Connecting directly to Camera: {RTSP_URL}")
    cap = cv2.VideoCapture(RTSP_URL)
    
    if not cap.isOpened():
        logger.error("Failed to connect to Camera. Check IP/Network.")
        return
        
    logger.info("✅ Camera Connected! Server is now running Heavy AI analysis.")
    logger.info("Press 'q' in the video window to quit.")
    
    last_alarm_time = 0.0
    ALARM_COOLDOWN = 10.0 # Send alarm command at most once every 10 seconds to avoid spamming Pi
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                logger.warning("Dropped frame. Retrying...")
                time.sleep(1)
                continue
                
            frame_resized = cv2.resize(frame, (640, 480))
            
            # AI Inference
            results = ai_model.predict(frame_resized, classes=[0], verbose=False)
            person_detected = False
            best_conf = 0.0
            
            if len(results) > 0 and len(results[0].boxes) > 0:
                for box in results[0].boxes:
                    conf = float(box.conf[0])
                    if conf > best_conf:
                        best_conf = conf
                        
                if best_conf > 0.50:
                    person_detected = True
                    
            # Draw boxes on the video frame
            annotated_frame = results[0].plot() if len(results) > 0 else frame_resized
            
            if person_detected:
                current_time = time.time()
                if current_time - last_alarm_time > ALARM_COOLDOWN:
                    logger.warning(f"🚨 INTRUDER DETECTED ({best_conf*100:.1f}%)! Sending ALARM command to Raspberry Pi...")
                    # Tell the Pi to sound the alarm!
                    cmd_msg = build_command("trigger_alarm", {"duration_seconds": 5})
                    publisher.publish(f"device/{TARGET_PI_ID}/command", cmd_msg)
                    last_alarm_time = current_time

            cv2.imshow("Server AI Dashboard", annotated_frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
                
    except KeyboardInterrupt:
        logger.info("Shutting down Server AI...")
    finally:
        cap.release()
        cv2.destroyAllWindows()
        connection.disconnect()
        logger.info("Offline.")
        
if __name__ == "__main__":
    run_server_ai()
