import logging
from mqtt.mqtt_client import MQTTConnection
from mqtt.protocol import MQTTMessage

logger = logging.getLogger(__name__)

class MQTTPublisher:
    """
    Handles publishing MQTT messages.
    Wraps the underlying MQTTConnection to send structured MQTTMessage objects.
    """
    def __init__(self, connection: MQTTConnection):
        self.connection = connection

    def publish(self, topic: str, message: MQTTMessage, qos: int = 1, retain: bool = False) -> bool:
        """
        Serialize and publish an MQTTMessage object to the given topic.
        
        Args:
            topic (str): The MQTT topic to publish to.
            message (MQTTMessage): The structured message object to send.
            qos (int): Quality of Service level (0, 1, or 2). Defaults to 1 (At least once).
            retain (bool): Whether the broker should retain the message. Defaults to False.
            
        Returns:
            bool: True if the publish call was successful, False otherwise.
        """
        try:
            payload = message.to_json()
            # Paho's publish() returns an MQTTMessageInfo object
            result = self.connection.client.publish(topic, payload, qos=qos, retain=retain)
            
            # Check the return code (rc). 0 means successful queueing.
            if result.rc == 0:
                logger.debug(f"Successfully published '{message.type}' message to topic '{topic}'")
                return True
            else:
                logger.error(f"Failed to publish to topic '{topic}'. Return code: {result.rc}")
                return False
                
        except Exception as e:
            logger.error(f"Exception occurred while publishing to {topic}: {e}", exc_info=True)
            return False
