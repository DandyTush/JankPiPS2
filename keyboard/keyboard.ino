#include <ps2dev.h>    //Emulate a PS/2 device
#include <SoftwareSerial.h>
#include <SPI.h>

#define KEY_DATA 2
#define KEY_CLK 3

#define controller_serial Serial


PS2dev keyboard(KEY_CLK,KEY_DATA);  //clock, data

void setup()
{
  
  controller_serial.begin( 115200 );
  //controller_serial.println("Start");

  keyboard.keyboard_init();
    
  delay( 200 );
}

void handleKeyboardLeds() {
    //Handle PS2 communication and react to keyboard led change
  //This should be done at least once each 10ms
  unsigned char leds;
  if(keyboard.keyboard_handle(&leds)) {
    Serial.print("LEDS");
    Serial.println(leds, HEX);
    //digitalWrite(LED_BUILTIN, leds);
  }
}

static char delim[] = " ";


void keyDown(uint8_t key, bool isSpecial) {
  if(key == 0x7E) {
    keyboard.keyboard_pausebreak();
  } else if(isSpecial) {
    keyboard.keyboard_press_special(key);
  } else {
    keyboard.keyboard_press(key);
  }
}

void keyUp(uint8_t key, bool isSpecial) {
  if(key == 0x7E) {
    //noop
  } else if(isSpecial) {
    keyboard.keyboard_release_special(key);
  } else {
    keyboard.keyboard_release(key);
  }
}

void serialPoll() {
  if(controller_serial.available()) {
    String inputString = controller_serial.readStringUntil('\n');
    controller_serial.println("R");
    inputString.trim();
    char *ptr = strtok(inputString.c_str(), delim);
    if(ptr[0] == 'K') {
        ptr = strtok(NULL, delim);
        bool isDown = ptr[0] == 'D';
        ptr = strtok(NULL, delim);
        bool isSpecial = ptr[0] == 'S';
        ptr = strtok(NULL, delim);
        uint8_t key = (uint8_t)strtol(ptr, NULL, 0);
        //controller_serial.print("Parsed: ");
        //controller_serial.println(key);
        if(isDown) {
          keyDown(key, isSpecial);
        } else {
          keyUp(key, isSpecial);
        }
        //handleKeyboardLeds();
    } else if (ptr[0] == 'M') {
        //controller_serial.println("Mouse event");
    } else {
        //controller_serial.println("Unknown control");
    }
  }

}

void loop()
{
  handleKeyboardLeds();
  unsigned long StartTime = millis();
  while(millis() - StartTime < 10)
     serialPoll();
}
