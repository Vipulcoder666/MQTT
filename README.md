# Decoupled AI Surveillance System (MQTT + YOLOv8)

A professional, enterprise-level IoT Surveillance System that offloads heavy AI computation from edge devices (Raspberry Pi) to a Central Server. Built using Python, OpenCV, YOLOv8, and Paho-MQTT.

## 🌟 Why this Architecture?
Running raw YOLOv8 on a Raspberry Pi results in low FPS and overheating. To solve this, this project uses a **Server-Side AI** approach:
1. **High Accuracy & Speed:** The Central Server (Laptop/PC) uses its powerful CPU/GPU to run YOLOv8 smoothly.
2. **Scalability:** A single server can process RTSP streams from multiple IP cameras and manage multiple Raspberry Pis simultaneously.
3. **Decoupling:** Hardware control (Pi) and AI processing (Server) are completely decoupled. If the camera drops, the Pi continues to function and wait for commands.

## 🏗️ System Components

1. **Central Server (`server_ai.py`):** 
   - The "Brain" of the system (runs on PC/Laptop).
   - Connects directly to the IP Camera via RTSP.
   - Runs YOLOv8 object detection in real-time.
   - If an intruder (person) is detected, it publishes a `trigger_alarm` MQTT command.

2. **MQTT Broker (`test.mosquitto.org`):**
   - The communication middleware ensuring ultra-fast, low-latency (<100ms) message delivery between Server and Pi.

3. **Hardware Node / Raspberry Pi (`mqtt.main.py`):**
   - The "Actuator" (runs on Raspberry Pi).
   - Constantly listens to the MQTT broker.
   - Triggers physical actions (Relays, Buzzers, Lights) the moment it receives a command from the Server.

---

## 🚀 How to Run the Project

### Phase 1: Running the Central Server (On your Laptop/PC)
The Server will read the RTSP feed, run YOLOv8, and act as the AI engine.

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Vipulcoder666/MQTT.git
   cd MQTT
   ```
2. **Activate Virtual Environment:**
   ```powershell
   # On Windows
   .\venv\Scripts\Activate.ps1
   ```
3. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
4. **Run the Server AI Engine:**
   ```bash
   python -m server.server_ai
   ```
   *(A video window will open showing the live feed with AI bounding boxes. If a person is detected, an alert command is sent to the Pi).*

---

### Phase 2: Running the Hardware Node (On Raspberry Pi)
The Pi will wait for AI commands and trigger physical alarms.

1. **SSH into the Raspberry Pi:**
   ```bash
   ssh pi_username@pi_ip_address
   ```
2. **Download Code on Pi:**
   ```bash
   git clone https://github.com/Vipulcoder666/MQTT.git
   cd MQTT
   ```
3. **Install Minimal Dependencies:**
   *(The Pi doesn't need heavy AI libraries like torch or opencv)*
   ```bash
   pip install paho-mqtt python-dotenv
   ```
4. **Run the Pi Listening Script:**
   ```bash
   python -m mqtt.main
   ```
   *(When the Server detects a person, you will see `🔔🔔 PI ALARM TRIGGERED` on this Pi terminal).*

---

## 🛠️ Modifying for Your Hardware
To connect an actual physical Buzzer or Relay to the Raspberry Pi:
1. Open `mqtt/handlers.py`
2. Navigate to the `_handle_trigger_alarm` function.
3. Import `RPi.GPIO` and add your hardware HIGH/LOW logic inside that function!
