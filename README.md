![Seven Projects — vision, voice and Arduino](banner.svg)

# Seven Projects Offline

Draw with a fingertip, count passing vehicles or turn a pinch into a physical light control. One numbered menu runs all seven projects locally. The camera, microphone and Arduino are optional for different parts of the lab.

**[Windows setup](#windows)** · **[Ubuntu setup](#ubuntu)** · **[Project controls](#project-controls)** · **[Wiring](#wiring)** · **[Troubleshooting](#troubleshooting)**

## Pick your package

Use the platform ZIP from [Releases](https://github.com/magalaxmi-captain/Seven-Projects-Offline/releases) for offline use. The GitHub source archive contains code and detector weights. The platform ZIPs also include Python packages, speech and landmark models, and the Uno uploader.

| Platform | Package | Launch |
|---|---|---|
| Windows 10 or 11 x64 | [Download Windows ZIP](https://github.com/magalaxmi-captain/Seven-Projects-Offline/archive/refs/tags/v1.0.0-Windows.zip) | Double-click `START.bat` |
| Ubuntu Desktop 24.04 x86-64 | [Download Ubuntu ZIP](https://github.com/magalaxmi-captain/Seven-Projects-Offline/archive/refs/tags/v1.0.0-Ubuntu.zip) | Run `bash start.sh` |

**First run** — Extract everything into a writable folder. Choose **6**, press Enter for camera 0 and face the camera. A green box should follow your face. Focus the video window and press **Q** to return. Choose **0** to exit.

### Windows

1. Use Extract All to a short path such as `C:\Seven`. Keep the runtime folder beside the launcher. Python 3.11 is bundled.
2. Allow desktop apps to use your camera and microphone in Privacy settings.
3. Open `START.bat`. If you get a DLL error, install the bundled Microsoft `vc_redist.x64.exe` and restart the launcher. Windows N editions may require the Media Feature Pack.
4. For a camera-free diagnostic, open Command Prompt in the extracted folder and run `runtime\python.exe check.py`.

### Ubuntu

Use a graphical desktop with Python 3.12, OpenGL, X11 or XWayland and PulseAudio or PipeWire with Pulse compatibility. The ZIP includes Python libraries. Ubuntu supplies the interpreter and desktop services.

```bash
# In the extracted folder
python3.12 --version
bash start.sh check.py
bash start.sh
```

If system components are missing, install them before going offline. The last three packages support spoken replies and optional app commands.

```bash
sudo apt update
sudo apt install python3.12 libgl1 libglib2.0-0t64 libxcb-xinerama0 libpulse0 speech-dispatcher gnome-calculator gnome-text-editor
```

## Project controls

For vision projects enter a camera number or a local video filename. The video plays as fast as inference allows. Use **Q** or **Esc** in the video window to leave.

| Key | Project | Try this |
|---|---|---|
| 1 | Air Draw | Point upward with the index finger and fold the middle finger to draw. Raise both to move. Use **1–3** for colors, **C** to clear and **S** for a PNG. |
| 2 | Object detection | Show everyday objects such as a bottle, chair or person. MobileNet SSD displays detections across 20 classes above a 45% threshold. |
| 3 | LED brightness | Spread thumb and index finger to brighten the LED. Pinch or remove your hand to turn it off. |
| 4 | Drowsiness demo | Watch the eye ratio while seated. Set the limit between open and closed readings using **+** or **−**. Closure below the limit for 1.5 seconds triggers an alert. |
| 5 | Jarvis | Press Enter and speak for up to three seconds or type one of the listed English commands. Try “what time is it”, “flip a coin” or “open calculator”. Say or type “stop” to exit. |
| 6 | Face detection | Look straight ahead in even light. The counter detects frontal faces without identifying individuals. |
| 7 | Vehicle counting | Use a fixed view with traffic moving up or down across the center line. Cars, buses, bicycles and motorbikes count once per track. |

Drawings and crossing logs appear in `output/`. Each CSV row gives the frame, track ID, class and direction. Occlusion and missed detections can cause inaccurate counts. Jarvis uses a fixed command vocabulary and can mishear background noise.

> [!WARNING]
> Use project 4 only as a seated bench demonstration. Never rely on it while driving. Lost tracking resets the timer and silences the alarm. Glasses, head angle, lighting and low frame rates can cause missed or false alerts.

## Wiring

**Simulation** — For 3 or 4, press Enter at the port prompt to use just the screen and computer audio. The Uno is optional.

**Parts** — Arduino Uno R3 with ATmega328P, USB data cable, breadboard, jumpers, one standard red LED, one 330 Ω resistor, a low-current passive piezo transducer rated for 5 V and one 1 kΩ resistor. Use a bare passive piezo rated below 10 mA. Avoid speakers, active buzzers, motors and high-power lamps.

Unplug USB before wiring. Push each component leg into a separate breadboard row. Connect the Uno GND pin to the negative rail. Both circuits can share that rail.

```text
UNO R3                        BREADBOARD
D9 (PWM) ── 330 Ω ── LED long leg (+)   short leg (−) ── GND rail
D8       ── 1 kΩ  ── piezo (+)            piezo (−) ── GND rail
GND      ───────────────────────────────────────────── GND rail
```

1. Check polarity and resistor placement. Power the Uno only through the PC USB cable. Keep the buzzer away from your ears.
2. Find the port in Device Manager → Ports on Windows or run `ls /dev/ttyACM* /dev/ttyUSB*` on Ubuntu. Compare before and after plugging in. Close any serial monitor.
3. Choose **8**, enter the port (for example `COM4` or `/dev/ttyACM0`) and type **UNO**. This overwrites the existing sketch. Wait for verification. Both projects use the same firmware. Alternatively, open [Controller.ino](Controller/Controller.ino) in Arduino IDE, select Arduino Uno and the port, then upload.
4. Choose **9**, enter the port and select **L**. The LED should step through three brightness levels and go dark. Repeat with **B** for a short tone. A confirmation reports serial communication only. Check the light and sound yourself.
5. Choose **3** or **4**, enter the same port and select the camera. For the alarm test, have someone observe the screen as you close your eyes for two seconds. Open them to reset. Stop with **Q** before unplugging.

The sketch uses 115200 baud and newline-delimited integers. Values 0–255 set PWM and 256 sounds the piezo. Outputs reset after 1.5 seconds without valid data.

## Troubleshooting

| Symptom | Check |
|---|---|
| Camera unavailable | Close other camera apps, allow permissions or try camera 1. |
| No Uno response | Use a data cable, confirm the port and board model, and retry upload. Clone boards may need a USB driver. |
| Linux permission denied | For serial access run `sudo usermod -aG dialout "$USER"`, then sign out and back in. For cameras check membership of the video group. |
| Silent Jarvis | Check the default microphone and output. Windows uses SAPI, Ubuntu uses spd-say. Try typed commands first. |
| Missing models | Extract the whole platform ZIP. Keep net.bin and net.txt beside vision.py. |

### Source and credits

[main.py](main.py) handles menus, serial setup and voice commands. [vision.py](vision.py) contains inference and tracking. [check.py](check.py) tests model loading and a synthetic line crossing without a camera.

To run from source with internet access, create an isolated Python 3.11 or 3.12 environment, install `pip install -r requirements.txt`, then run `python main.py`. Use Arduino IDE for source-only uploads.

Models and libraries include [MobileNet SSD](https://github.com/chuanqi305/MobileNet-SSD) ([license](MODEL-LICENSE.txt)), OpenCV, MediaPipe, NumPy, PocketSphinx and pySerial. Release packages retain upstream notices. The bundled MediaPipe initialization skips optional modules. Firmware uses [Arduino AVR core 1.8.6](https://github.com/arduino/ArduinoCore-avr/tree/1.8.6). Uploader sources are available from [Arduino AVRDUDE](https://github.com/arduino/avrdude-build-script) for Windows 8.0-arduino.1 and Linux 6.3.0-arduino17.

Original project by [Manodasruthi](https://github.com/Manodasruthi/Seven-Projects-Offline). See [original MIT license](ORIGINAL-LICENSE).
