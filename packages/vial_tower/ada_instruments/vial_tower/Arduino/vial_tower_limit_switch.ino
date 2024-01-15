int vialTower1 = 12; // Vial Tower 1
int vialTower2 = 11; // Vial Tower 2
int vialTower3 = 10; // Vial Tower 3
int vialTower4 = 9; // Vial Tower 4

String COMMAND_VIAL_TOWER_1_STATUS = "VIAL_TOWER_0_STATUS";
String COMMAND_VIAL_TOWER_2_STATUS = "VIAL_TOWER_1_STATUS";
String COMMAND_VIAL_TOWER_3_STATUS = "VIAL_TOWER_2_STATUS";
String COMMAND_VIAL_TOWER_4_STATUS = "VIAL_TOWER_3_STATUS";
String COMMAND_PING = "PING";

int status1 = 0;
int status2 = 0;
int status3 = 0;
int status4 = 0;


void setup() {
  // Serial at Arduino Mega Baud rate
  pinMode(vialTower1, INPUT);
  pinMode(vialTower2, INPUT);
  pinMode(vialTower3, INPUT);
  pinMode(vialTower4, INPUT);
  Serial.begin(115200);
}

void loop() {
  // Reads serial commands from pc
  readSerial();
  delay(100);
}


void readSerial() {
  if (Serial.available() > 0) {
    // read string until newline
    String input = Serial.readStringUntil('\n');
    // Reads hall sensor voltages and sends to PC
    if (input.substring(0, COMMAND_VIAL_TOWER_1_STATUS.length()) == COMMAND_VIAL_TOWER_1_STATUS) {
      delay(100);
      status1 = digitalRead(vialTower1);
      Serial.println(status1);
    }
    else if (input.substring(0, COMMAND_VIAL_TOWER_2_STATUS.length()) == COMMAND_VIAL_TOWER_2_STATUS) {
      delay(100);
      status2 = digitalRead(vialTower2);
      Serial.println(status2);
    }
    else if (input.substring(0, COMMAND_VIAL_TOWER_3_STATUS.length()) == COMMAND_VIAL_TOWER_3_STATUS) {
      delay(100);
      status3 = digitalRead(vialTower3);
      Serial.println(status3);
    }
    else if (input.substring(0, COMMAND_VIAL_TOWER_4_STATUS.length()) == COMMAND_VIAL_TOWER_4_STATUS) {
      delay(100);
      status4 = digitalRead(vialTower4);
      Serial.println(status4);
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
