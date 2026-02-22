from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import paho.mqtt.client as mqtt
import logging
import os
from dotenv import load_dotenv

# Configuración de logs para ver qué pasa en la terminal
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

load_dotenv()

app = FastAPI(title="Mirage API")

# Variable global para rastrear el estado del Wemos
# Se inicializa como False (Offline)
wemos_status = {"online": False}

# Configuración de CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción lo limitaremos a tu dominio/IP
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Lógica de Callbacks MQTT ---

def on_connect(client, userdata, flags, rc):
    """Se ejecuta cuando el backend se conecta al broker Mosquitto."""
    if rc == 0:
        logger.info("Conectado al broker MQTT exitosamente")
        # Nos suscribimos al tópico de disponibilidad
        client.subscribe("mirage/citofono/disponible")
        logger.info("Suscrito al tópico: mirage/citofono/disponible")
    else:
        logger.error(f"Fallo de conexión, código de retorno: {rc}")

def on_message(client, userdata, msg):
    """Se ejecuta cuando llega cualquier mensaje de los tópicos suscritos."""
    if msg.topic == "mirage/citofono/disponible":
        payload = msg.payload.decode()
        # Si el Wemos envía "1" está online, si envía "0" (Last Will) está offline
        wemos_status["online"] = (payload == "1")
        status_text = "ONLINE" if wemos_status["online"] else "OFFLINE"
        logger.info(f"Estado del dispositivo Mirage actualizado: {status_text}")

# --- Configuración del Cliente MQTT ---

MQTT_BROKER = os.getenv("MQTT_BROKER", "localhost")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
MQTT_USER = os.getenv("MQTT_USER")
MQTT_PASS = os.getenv("MQTT_PASS")

# Inicializar cliente MQTT
mqtt_client = mqtt.Client()

# Asignar los callbacks definidos arriba
mqtt_client.on_connect = on_connect
mqtt_client.on_message = on_message

if MQTT_USER and MQTT_PASS:
    mqtt_client.username_pw_set(MQTT_USER, MQTT_PASS)

try:
    mqtt_client.connect(MQTT_BROKER, MQTT_PORT, 60)
    mqtt_client.loop_start()
    logger.info("Conectado al broker MQTT exitosamente")
except Exception as e:
    logger.error(f"Error conectando al broker: {e}")

# --- Endpoints de la API ---

@app.get("/")
async def root():
    return {
        "message": "Mirage API Online",
        "wemos_connected": wemos_status["online"]
    }

@app.get("/status")
async def get_status():
    """Endpoint para que el Frontend consulte si el Wemos está operativo."""
    return {"online": wemos_status["online"]}

@app.post("/open/{door_id}")
async def open_door(door_id: str):
    # Validar que sea una de las puertas configuradas en el citófono Golmar
    if door_id not in ["p1", "p2"]:
        raise HTTPException(status_code=400, detail="Puerta no válida")

    # Opcional: Podrías bloquear la petición si el Wemos está offline
    # if not wemos_status["online"]:
    #    raise HTTPException(status_code=503, detail="Dispositivo Mirage fuera de línea")

    topic = f"mirage/citofono/{door_id}/cmd"
    result = mqtt_client.publish(topic, "1")
    
    if result.rc == mqtt.MQTT_ERR_SUCCESS:
        logger.info(f"Comando enviado a {topic}")
        return {"status": "success", "message": f"Apertura de {door_id} enviada"}
    else:
        logger.error("Error al publicar en MQTT")
        raise HTTPException(status_code=500, detail="Error interno de comunicación MQTT")
