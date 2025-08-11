/*
  ESP32 LED controlling with firebase
  RX2(16)-LED1
  D4-LED2
  D18-LED3
  D2-LED4
  D23-LED5
*/

#include <Arduino.h>
#if defined(ESP32)
  #include <WiFi.h>
#elif defined(ESP8266)
  #include <ESP8266WiFi.h>
#endif
#include <Firebase_ESP_Client.h>

#include "addons/TokenHelper.h"
#include "addons/RTDBHelper.h"

#define WIFI_SSID "**********"
#define WIFI_PASSWORD "**********"
#define API_KEY "AI************************Sk"
#define DATABASE_URL "py************************firebaseio.com" 

FirebaseData fbdo;
FirebaseAuth auth;
FirebaseConfig config;

unsigned long sendDataPrevMillis = 0;
int count = 0;
bool signupOK = false;
int state = 2;
void setup(){
  Serial.begin(115200);
  pinMode(16, OUTPUT);
  pinMode(4, OUTPUT);
  pinMode(18, OUTPUT);
  pinMode(2, OUTPUT);
  pinMode(23, OUTPUT);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  Serial.print("Connecting to Wi-Fi");
  while (WiFi.status() != WL_CONNECTED){
    Serial.print(".");
    delay(300);
  }
  Serial.println();
  Serial.print("Connected with IP: ");
  Serial.println(WiFi.localIP());
  Serial.println();

  config.api_key = API_KEY;
  config.database_url = DATABASE_URL;

  if (Firebase.signUp(&config, &auth, "", "")){
    Serial.println("ok");
    signupOK = true;
  }
  else{
    Serial.printf("%s\n", config.signer.signupError.message.c_str());
  }
  config.token_status_callback = tokenStatusCallback; //see addons/TokenHelper.h
  
  Firebase.begin(&config, &auth);
  Firebase.reconnectWiFi(true);
}

void loop(){
  if (Firebase.ready() && signupOK && (millis() - sendDataPrevMillis > 2000 || sendDataPrevMillis == 0)){
    sendDataPrevMillis = millis();
    if (Firebase.RTDB.getInt(&fbdo,"/py/D1")){
      int a=fbdo.intData();
      Serial.println(a);
      switch (a) {
        case 10:
          digitalWrite(16, LOW);
          break;
      
        case 11:
          digitalWrite(16, HIGH);
          break;
      
        case 20:
          digitalWrite(4, LOW);
          break;
      
        case 21:
          digitalWrite(4, HIGH);
          break;
      
        case 30:
          digitalWrite(18, LOW);
          break;
      
        case 31:
          digitalWrite(18, HIGH);
          break;
      
        case 40:
          digitalWrite(2, LOW);
          break;
      
        case 41:
          digitalWrite(2, HIGH);
          break;
      
        case 50:
          digitalWrite(23, LOW);
          break;
      
        case 51:
          digitalWrite(23, HIGH);
          break;
      
        default:
          break;
      }
    }
    else {
      Serial.println("FAILED: " + fbdo.errorReason());
    }
  }
  delay(200);
}
