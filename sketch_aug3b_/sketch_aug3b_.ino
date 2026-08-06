#include <WiFi.h>
#include <WebSocketsClient.h>
#include <Wire.h>
#include <MPU6050_light.h>

const char* ssid = "Redmi 12C";
const char* password = "1234567890";


const char* wsHost = "10.220.202.182";
const uint16_t wsPort = 8000;
const char* wsPath = "/ws/imu";

WebSocketsClient webSocket;
MPU6050 mpu(Wire);

unsigned long lastSend = 0;
const int SEND_INTERVAL_MS = 50;

float yawOffset = 0;

void webSocketEvent(WStype_t type, uint8_t *payload, size_t length)
{
  Serial.print("WebSocket Event: ");
  Serial.println(type);

  switch(type)
  {
    case WStype_DISCONNECTED:
      Serial.println("WebSocket Disconnected");
      break;

    case WStype_CONNECTED:
      Serial.println("WebSocket Connected");
      break;

    case WStype_TEXT:
      Serial.print("Received: ");
      Serial.println((char*)payload);
      break;

    case WStype_ERROR:
      Serial.println("WebSocket Error");
      break;

    default:
      break;
  }
}

void setup()
{
  Serial.begin(115200);
  delay(1000);

  Wire.begin();

  Serial.println();
  Serial.println("Connecting to WiFi...");

  WiFi.begin(ssid, password);

  while (WiFi.status() != WL_CONNECTED)
  {
    delay(500);
    Serial.print(".");
  }

  Serial.println();
  Serial.println("WiFi Connected!");

  Serial.print("ESP32 IP: ");
  Serial.println(WiFi.localIP());

  byte status = mpu.begin();

  while (status != 0)
  {
    Serial.println("MPU6050 not found...");
    delay(1000);
    status = mpu.begin();
  }

  delay(1000);

  Serial.println("Calibrating MPU...");
  mpu.calcOffsets();

  yawOffset = mpu.getAngleZ();

  Serial.println("MPU6050 Ready");
  Serial.println("Yaw Zeroed");

  Serial.println("Connecting to WebSocket...");

  webSocket.begin(wsHost, wsPort, wsPath);

  webSocket.onEvent(webSocketEvent);

  webSocket.setReconnectInterval(3000);
}

void loop()
{
  webSocket.loop();

  mpu.update();

  if (millis() - lastSend >= SEND_INTERVAL_MS)
  {
    lastSend = millis();

    float yaw = mpu.getAngleZ() - yawOffset;
    float pitch = mpu.getAngleY();
    float roll = mpu.getAngleX();

    String json =
      "{\"yaw\":" + String(yaw, 2) +
      ",\"pitch\":" + String(pitch, 2) +
      ",\"roll\":" + String(roll, 2) +
      ",\"t\":" + String(millis()) +
      "}";

    // Print JSON before sending
    Serial.print("Sending: ");
    Serial.println(json);

    webSocket.sendTXT(json);
  }
}