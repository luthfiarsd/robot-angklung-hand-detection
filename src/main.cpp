#include <Arduino.h>

int relayPins[8] = {9, 8, 7, 6, 5, 4, 3, 2};

int delayTime = 200;

void setup()
{

  // Start serial so PC script can send commands (1..8)
  Serial.begin(115200);

  for (int i = 0; i < 8; i++)
  {
    pinMode(relayPins[i], OUTPUT);
    digitalWrite(relayPins[i], HIGH);
  }
}

void playTone(int index, int duration)
{
  digitalWrite(relayPins[index], LOW);
  delay(duration);
  digitalWrite(relayPins[index], HIGH);
  delay(100);
}

// Global state to remember current active note
int currentNote = -1; // -1 means no note playing

void loop()
{
  // Check if new command arrived
  if (Serial.available() > 0)
  {
    int incoming = Serial.read();
    if (incoming >= '1' && incoming <= '8')
    {
      currentNote = (incoming - '1'); // map '1'->0, '2'->1, ... '8'->7
    }
    else
    {
      // If receive any other byte, stop playing
      currentNote = -1;
    }
    // flush any extra bytes
    while (Serial.available() > 0)
      Serial.read();
  }

  // If there's an active note, keep playing it repeatedly
  if (currentNote >= 0 && currentNote < 8)
  {
    playTone(currentNote, delayTime);
    // Small delay between repeats so it's not too fast
  }
  else
  {
    // No note active, idle
    delay(10);
  }
}
