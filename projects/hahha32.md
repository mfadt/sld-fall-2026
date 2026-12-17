# Echolight

- **GitHub**: [@hahha32](https://github.com/hahha32)
- **Repo**: https://github.com/hahha32/echolight
- **Device**: Raspberry Pi 4 Model B driving an ELEGOO UNO R3 over USB serial — KY-023
  analog joystick, four direction LEDs (up / down / left / right), passive buzzer, I2C LCD1602
- **Model(s)**: Claude Opus 5.5 (co-author)
- **Status**: prototype

A joystick rhythm game split across two boards: the Pi is the brain with memory, feeding
the song note by note (from a converted MIDI file or generated music) and keeping high
scores; the UNO does everything that has to be fast and exact — it reads the analog stick
the Pi can't, lights one of four direction LEDs, plays the note on the buzzer and judges
the push. Every hit tightens the reaction window; one wrong or late push ends the run,
and the LCD shows the next four beats as arrows.
