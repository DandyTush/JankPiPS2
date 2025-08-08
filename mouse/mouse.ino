
#define controller_serial Serial

static int states[8] = {HIGH, HIGH, HIGH, LOW, LOW, LOW, LOW, HIGH};
int xState = 0;
int yState = 0;

static int quadDelayMicros = 300;
static char delim[] = " ";

void delta(int d, int& state, int pin1, int pin2) {
  int incr = d > 0? 1 : -1;
  for(int i=0; i<abs(d); i++) {
    state = (state + incr + 4) % 4;
    digitalWrite(pin1, states[state*2]);
    digitalWrite(pin2, states[state*2+1]);
    delayMicroseconds(quadDelayMicros);
  }
}

void moveL(int xDelta, int yDelta) {
  // First move X then Y. This is actually noticeable.
  delta(xDelta, xState, 4, 5);
  delta(yDelta, yState, 6, 7);
}

int direction(int a) {
  if(a == 0) {
    return 0;
  }
  return a > 0 ? 1 : -1;
}

void moveDiag(int xDelta, int yDelta) {
  while(xDelta != 0 || yDelta != 0) {
    int xDir = direction(xDelta);
    int yDir = direction(yDelta);
    xState = (xState + xDir + 4) % 4;
    yState = (yState + yDir + 4) % 4;
    xDelta -= xDir;
    yDelta -= yDir;
    digitalWrite(4, states[xState*2]);
    digitalWrite(5, states[xState*2+1]);
    digitalWrite(6, states[yState*2]);
    digitalWrite(7, states[yState*2+1]);
    delayMicroseconds(quadDelayMicros);
  }
}

// the setup function runs once when you press reset or power the board
void setup() {
  // initialize digital pin LED_BUILTIN as an output.
  pinMode(4, OUTPUT);
  pinMode(5, OUTPUT);
  pinMode(6, OUTPUT);
  pinMode(7, OUTPUT);
  pinMode(8, OUTPUT);
  pinMode(9, OUTPUT);
  controller_serial.begin(115200);
}

void serialPoll() {
  if(controller_serial.available()) {
    String inputString = controller_serial.readStringUntil('\n');
    controller_serial.println("R");
    inputString.trim();
    char *ptr = strtok(inputString.c_str(), delim);
    if(ptr[0] == 'M') {
        ptr = strtok(NULL, delim);
        bool leftDown = ptr[0] == 'L';
        ptr = strtok(NULL, delim);
       bool rightDown = ptr[0]  == 'R';
        ptr = strtok(NULL, delim);
        long xDelta = -strtol(ptr, NULL, 0);
        ptr = strtok(NULL, delim);
        long yDelta = strtol(ptr, NULL, 0);
        digitalWrite(9, leftDown ? HIGH : LOW);
        digitalWrite(8, rightDown ? HIGH : LOW);
        moveDiag(xDelta, yDelta);
    }
  }
}

void loop() {
  serialPoll();
}

