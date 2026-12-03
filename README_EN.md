<div align="center">

# 🚀 Coolersoft-by-ASC (NEXUS HUB v3.5)

**Hardware & software ARGB lighting and 4-pin PWM fan controller powered by Arduino Nano for motherboards lacking built-in headers (Intel X99 and similar platforms).**

[![Download EXE](https://img.shields.io/badge/DOWNLOAD_APP-(.EXE)-00ffff?style=for-the-badge&logo=windows&logoColor=black)](../../releases)
[![CH340 Driver](https://img.shields.io/badge/CH340_DRIVER-USB--SERIAL-ff007f?style=for-the-badge&logo=arduino&logoColor=white)](./drivers)
[![Arduino](https://img.shields.io/badge/Arduino_Nano-ATmega328P-00979D?style=for-the-badge&logo=arduino&logoColor=white)](#-wiring--pinout)
[![Python](https://img.shields.io/badge/Python_3.10+-CustomTkinter-3776AB?style=for-the-badge&logo=python&logoColor=white)](#-building-from-source)

<br>

[**🇷🇺 Русский**](./README.md) &nbsp;|&nbsp; [**🇬🇧 English**](./README_EN.md)

<br>

<img src="assets/1.png" alt="NEXUS HUB v3.5 Main Window" width="850">

</div>

---

## 💡 About the Project

Users of **Intel X99 / X79** motherboards and budget builds often face a common limitation: their boards lack `5V ARGB` (3-pin) headers or granular PWM fan curve controls for external multi-fan splitter hubs.

**Coolersoft-by-ASC** solves this completely. A standard splitter hub (broadcasting signals to up to 8 fans simultaneously) is wired directly to an **Arduino Nano (ATmega328P)**, while all lighting and cooling controls are handled on Windows via the **NEXUS Hardware Control Center v3.5** desktop app over USB.

> [!NOTE]
> The app is packaged as a standalone `.exe` executable — no Python installation required. Grab the pre-built binary from **[Releases](../../releases)**, and find the USB-Serial driver for CH340-based Arduino boards inside the **[drivers/](./drivers)** folder.

---

## ✨ Key Features

### 🌈 Lighting Control (WS2812B / 5V ARGB)
* **70 Dynamic Effects:** From classic Rainbow, *Fire2012*, and Digital Matrix to Cyberpunk, Plasma, DNA Spiral, Heartbeat, and Strobe.
* **Quick Palette & Static Colors:** 8 instant color presets + an **Ice Stabilization** button (calibrated crisp cool white).
* **Precision Color Pickers:**
  * *Quantum Spectrum* — instant hue selection from a continuous color bar.
  * *Advanced Color Lab* — fine-tune colors via HEX input, *Saturation*, and *Value/Brightness* sliders.
* **🎨 Custom Paint (Mode M70):** An interactive node matrix allowing you to manually paint every individual LED on your fans (configured for 12 LEDs per fan channel by default).
* **Real-Time Adjustments:** Smooth sliders for master brightness and animation speed.

### 🌀 Cooling Control (4-pin PWM)
* **25 kHz Ultrasonic PWM:** The firmware configures the ATmega328P's 16-bit hardware Timer1 to output a **25 kHz** PWM signal (the official Intel 4-pin fan specification), completely eliminating coil whine and motor hum at low RPMs.
* **Stall Protection:** A software minimum duty-cycle clamp prevents fans from stalling or pulsing at low speeds.
* **Synchronized Speed Control:** Adjust the RPM of all hub-connected fans simultaneously from `0%` to `100%`.

### 🖥️ NEXUS HUB v3.5 UI
* **4 Window Themes:** *Cyber-Neon*, *OLED Black*, translucent *iOS Glass*, and *Retro Matrix*.
* **4 Neon Accents:** *Cyan*, *Magenta*, *Lime*, and *Orange*.
* **Window Transparency (Alpha):** Adjustable from `30%` to `100%`.

---

## 📸 Interface Gallery

<table>
  <tr>
    <td align="center" width="50%">
      <b>🎛️ Precision Color Pickers (RGB / HEX / HSV)</b><br><br>
      <img src="assets/2.png" alt="Quantum Spectrum & Advanced Color Lab" width="100%">
    </td>
    <td align="center" width="50%">
      <b>🎨 Custom Paint (Per-LED Coloring)</b><br><br>
      <img src="assets/3.png" alt="Custom Paint" width="100%">
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <b>🌀 Fan Speed Control (25 kHz PWM)</b><br><br>
      <img src="assets/4.png" alt="Fan Control" width="100%">
    </td>
    <td align="center" width="50%">
      <b>⚙️ UI Themes & Transparency Settings</b><br><br>
      <img src="assets/5.png" alt="NEXUS Settings" width="100%">
    </td>
  </tr>
</table>

---

## 🛠️ Wiring & Pinout

You will need an **Arduino Nano (ATmega328P)** and a standard 4-pin PWM + 5V ARGB splitter hub.

| Arduino Nano Pin | Function | Connection |
| :--- | :--- | :--- |
| **`D6`** | ARGB Data Signal | `DATA` input on the ARGB hub *(a 330–470 Ω inline resistor is recommended)* |
| **`D9`** | 25 kHz PWM Signal | `PWM` control wire (usually blue or green) from the fan hub |
| **`GND`** | Common Ground | Hub / PC PSU `GND` line *(must share a common ground!)* |
| **`Mini/Type-C USB`** | Power & Serial Data | Any available USB port on your motherboard |

> [!WARNING]
> **Power Safety:** Never power 8 ARGB fans directly from the Arduino Nano's `5V` pin — doing so will burn out the onboard voltage regulator. LEDs and fan motors must be powered by your PC PSU (via the hub's SATA/Molex connector). Only connect the data lines (`D6`, `D9`) and common ground (`GND`) to the Arduino.

---

## 🚀 Setup & Installation

### Step 1. Driver & Arduino Firmware
1. If using a **CH340**-based Arduino Nano clone, install the driver provided in the [`drivers/`](./drivers) folder.
2. Open the `.ino` sketch in **Arduino IDE**.
3. Install the **FastLED** library (*Sketch → Include Library → Manage Libraries*).
4. If needed, update `#define NUM_LEDS 12` to match the LED count of your fans.
5. Select **Arduino Nano** *(Processor: ATmega328P or Old Bootloader)* and upload the firmware.

### Step 2. Running the Desktop App
1. Open Windows **Device Manager** → expand *Ports (COM & LPT)* and note your Arduino's COM port (e.g., `COM6`).
2. Download the pre-compiled `.exe` from **[Releases](../../releases)** and launch it.

> [!TIP]
> The pre-built `.exe` defaults to **`COM6`**. If Windows assigns a different port number to your board, either reassign it to `COM6` in *Device Manager* (*Port Settings → Advanced → COM Port Number*), or edit `COM_PORT = 'COM6'` in the Python source file.

---

## 💻 Building from Source

If you want to customize the UI or compile the `.exe` yourself:

```bash
# 1. Clone the repository
git clone https://github.com/ASCTeam-prog/Coolersoft-by-ASC.git
cd Coolersoft-by-ASC

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the application
python main.py
```

---

## 📡 Serial Protocol (UART 115200 baud)

For developers looking to build custom clients or integrate this controller elsewhere, the firmware accepts newline-terminated (`
`) ASCII commands:

| Command | Example | Description |
| :--- | :--- | :--- |
| `M<0-69>` | `M2` | Activate dynamic lighting effect #0–69 |
| `M70` | `M70` | Switch to manual Custom Paint mode and clear all LEDs |
| `C<R>,<G>,<B>` | `C0,255,255` | Set static RGB color (used in `M0` and accent effects) |
| `P<ID>,<R>,<G>,<B>` | `P3,255,0,127` | Paint a specific LED `ID` while in `M70` mode |
| `B<0-255>` | `B180` | Set global LED brightness |
| `S<5-100>` | `S25` | Set animation frame delay (speed) |
| `F<0-255>` | `F128` | Set fan PWM duty cycle (`0` = full stop) |
