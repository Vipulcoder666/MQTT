import os
from dataclasses import dataclass
from dotenv import load_dotenv

# Load variables from the .env file into the environment
load_dotenv()

@dataclass
class MQTTConfig:
    """
    Configuration data class for MQTT connection parameters.
    Values can be overridden using environment variables for production deployments.
    """
    broker_address: str = os.getenv("MQTT_BROKER_ADDRESS", "localhost")
    broker_port: int = int(os.getenv("MQTT_BROKER_PORT", 1883))
    client_id: str = os.getenv("MQTT_CLIENT_ID", "rpi_surveillance_01")
    username: str = os.getenv("MQTT_USERNAME", "")
    password: str = os.getenv("MQTT_PASSWORD", "")
    keepalive: int = int(os.getenv("MQTT_KEEPALIVE", 60))
    tls_enabled: bool = os.getenv("MQTT_TLS_ENABLED", "False").lower() in ("true", "1", "yes")
