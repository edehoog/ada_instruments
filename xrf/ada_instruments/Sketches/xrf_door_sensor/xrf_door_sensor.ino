int hallOpen = A1; // Hall effect sensor 1
float hallOpenValue = 0; // Read voltage from hall effect sensor 1
int hallClosed = A0; // Hall effect sensor 2
float hallClosedValue = 0; // Read voltage from hall effect sensor 2

char strhallOpenValue[6]; // buffer for read voltage from hall effect sensor 1
char strhallClosedValue[6]; // buffer for read voltage from hall effect sensor 2
char voltages[12]; // buffer for string to be sent to XRF Arduino Controller

String COMMAND_XRF_DOOR = "XRF_DOOR_STATUS"; // Sensor voltages polling command from XRF Arduino Controller
String COMMAND_PING = "PING"; // Initial connection polling command from XRF Arduino Controller

void setup() {
  // Serial at Arduino Mega Baud rate
  Serial.begin(115200);
}

void loop() {
  // Reads serial commands from pc
  readSerial();
}


void readSerial() {
  if (Serial.available() > 0) {
    // read string until newline
    String input = Serial.readStringUntil('\n');
    // Reads hall sensor voltages and sends to PC
    if (input.substring(0, COMMAND_XRF_DOOR.length()) == COMMAND_XRF_DOOR) {
      doorStatus();
    } 
    // Confirms connection with PC
    else if (input.substring(0, COMMAND_PING.length()) == COMMAND_PING) {
      ping();
    }
    // Not a valid command
    else {
       Serial.print("INVALID INPUT: ");
       Serial.println(input);
    }
  }
}

void ping(){
  Serial.println("Arduino is active and listening.");
}

void doorStatus(){
  hallOpenValue = analogRead(hallOpen) * (5.0/1023.0);
  hallClosedValue = analogRead(hallClosed) * (5.0/1023.0);
  dtostrf(hallOpenValue, 4, 2, strhallOpenValue);
  dtostrf(hallClosedValue, 4, 2, strhallClosedValue);
  sprintf(voltages, "%s,%s", strhallOpenValue, strhallClosedValue);
  Serial.println(voltages);
}




