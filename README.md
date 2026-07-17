# MQTT AI Surveillance System

This project contains the communication module for a Raspberry Pi-based AI Surveillance System. It features a complete MQTT architecture for telemetry data and command-and-control operations.

## Architecture
- **Raspberry Pi Module:** Publishes heartbeat and detection telemetry. Subscribes to commands (e.g. restart camera).
- **Server Module:** Subscribes to telemetry from all edge devices. Issues commands to remote nodes.
- **Protocol:** Strict JSON schema with unique request IDs and ISO 8601 timestamps.

## Setup
1. Create virtual environment: `python -m venv venv`
2. Install dependencies: `pip install -r requirements.txt`
3. Configure `.env` file with broker details.

## Running
- **Device Node:** `python -m mqtt.main`
- **Control Server:** `python -m server.server_main`
