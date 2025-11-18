#include <SPI.h>
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

// Definición de pines
#define OLED_RESET    18  // Pin de Reset (RES)
#define OLED_DC       19  // Pin de Data/Command (DC)
#define OLED_CS       17  // Pin de Chip Select (CS)
#define OLED_CLK      20  // Pin de Clock (SCK)
#define OLED_MOSI     3   // Pin de Data (MOSI)

// Inicialización de la pantalla OLED
Adafruit_SSD1306 display(OLED_MOSI, OLED_CLK, OLED_DC, OLED_RESET, OLED_CS);

void setup() {
  Serial.begin(115200);  // Inicia la comunicación serial
  display.begin(SSD1306_SWITCHCAPVCC);  // Inicia el display OLED
  display.clearDisplay();  // Limpia la pantalla OLED
  display.setTextSize(1);  // Tamaño del texto
  display.setTextColor(WHITE);  // Color del texto
  display.setCursor(0, 0);  // Posición del cursor
  display.println("Esperando texto...");
  display.display();  // Muestra el texto
}

void loop() {
  if (Serial.available()) {
    String text = Serial.readStringUntil('\n');
    display.clearDisplay();  // Limpia la pantalla antes de mostrar nuevo texto
    display.setCursor(0, 0);  // Posición del cursor
    display.println(text);  // Muestra el texto recibido
    display.display();  // Actualiza la pantalla OLED
  }
}
