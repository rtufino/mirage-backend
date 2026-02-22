# Mirage Backend - API de Control de Accesos

Este es el núcleo lógico del sistema **Mirage**, encargado de gestionar la comunicación entre la interfaz de usuario (PWA) y el hardware (Wemos D1 Mini) mediante el protocolo MQTT. Está desarrollado con **FastAPI** para garantizar una respuesta asíncrona de alto rendimiento con un consumo mínimo de recursos.

## 🚀 Tecnologías
* **Lenguaje:** Python 3.12+
* **Framework:** FastAPI.
* **Comunicación:** MQTT (Paho-MQTT).
* **Gestión de Procesos:** Systemd (Servicio nativo de Ubuntu).
* **Servidor Web/Proxy:** Nginx.

## 🛠️ Requisitos previos
* Servidor con **Ubuntu 24.04**.
* **Mosquitto MQTT Broker** instalado y configurado con autenticación.
* Python 3 y el módulo `venv` para entornos virtuales.

## 📁 Estructura del Proyecto
```text
backend/
├── main.py            # Lógica principal de la API y callbacks MQTT
├── .env               # Variables de entorno (credenciales)
├── venv/              # Entorno virtual de Python
└── requirements.txt   # Dependencias (fastapi, uvicorn, paho-mqtt, python-dotenv)
```

## ⚙️ Configuración (.env)

Crea un archivo .env en la raíz del directorio backend con las siguientes variables:

```text
MQTT_BROKER=localhost
MQTT_PORT=1883
MQTT_USER=admin
MQTT_PASS=SECRETO
```

## 📡 Endpoints de la API

La API expone los siguientes puntos de acceso para el control y monitoreo:

| Método | Ruta | Descripción|
|---|---|---|
|GET|/|Comprobación de salud y estado de conexión del Wemos.|
|GET|/status|Retorna el estado actual de disponibilidad del dispositivo.|
|POST|/open/{door_id}|Envía el comando de apertura (p1 o p2) al tópico MQTT correspondiente.|

## .📟 Tópicos MQTT

El backend interactúa con los siguientes tópicos:
* Suscripción: mirage/citofono/disponible (Monitorea el estado online/offline del hardware).
* Publicación: mirage/citofono/{door_id}/cmd (Envía el pulso de activación a los relés).

## 🛰️ Despliegue en Producción

Para garantizar que la API se ejecute de forma permanente en el servidor local sin interferir con otras aplicaciones de Python o PostgreSQL, se utiliza un servicio de sistema:

1. Activar el servicio:

```bash
sudo systemctl enable mirage-api.service
sudo systemctl start mirage-api.service
```

2. Monitoreo de Logs:

```bash
journalctl -u mirage-api.service -f
```

## 🔐 Seguridad y Notas

* Aislamiento: El backend corre en un entorno virtual (venv) para evitar conflictos de librerías.
* CORS: Configurado para permitir peticiones desde el frontend de la PWA.
* Monitoreo en Tiempo Real: El sistema utiliza el callback on_message de MQTT para detectar desconexiones instantáneas del Wemos (Last Will and Testament).
