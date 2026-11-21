# Design: Port MOB Flipper firmware to LilyGO T-Embed CC1101

**Date:** 2026-07-23
**Board slug:** `lilygo_t_embed_cc1101`
**Status:** approved, implementing

## Constraints (from user)

- **NEW_v2 is read-only.** `C:\Users\stone\Downloads\_fzcard_work\NEW_v2\` is a learning/reference
  base only. Nothing in it (zip or extraction) may be modified.
- **New working tree:** `C:\Users\stone\tembed-mob\src\` — a full copy of `NEW_v2\src`. All new
  work lands here. Only the new board target is added; existing files are edited only where the
  board registry requires it (fam_config.py, and CMake board wiring if needed).
- **Standalone**, not dual-boot. MOB takes the whole 16MB flash; the existing Bruce install on the
  device is overwritten. (User's explicit choice.)
- **Full bring-up:** create board target → green build → flash COM11 (MAC-guarded) → verify on
  hardware, iterating on display/input.

## Target hardware — LilyGO T-Embed CC1101 ("Plus", `T_EMBED_1101`)

Authoritative pinout from `C:\Users\stone\bruce\boards\lilygo-t-embed-cc1101\pins_arduino.h`.

- **MCU:** ESP32-S3, 16MB flash, **8MB OPI PSRAM** (`qio_opi`). Native USB-Serial/JTAG. COM11,
  MAC `90:70:69:0a:e5:b8`.
- **Shared SPI bus:** MOSI 9 / MISO 10 / SCK 11 (LCD, CC1101, nRF24, SD share it, separate CS).
- **Display:** ST7789 **170×320**, CS 41 / DC 16 / RST 40 / BL 21, inversion on, landscape
  (Bruce ROTATION 3). **`PIN_POWER_ON = GPIO15` must be driven HIGH** or screen + peripherals stay
  dark → maps to the port's `BOARD_PIN_PWR_EN`.
- **CC1101:** SS 12, GDO0 3, GDO2 38, SW1 47, SW0 48.
- **nRF24:** CSN 44, CE 43.
- **SD:** CS 13 (shared SPI). Real microSD = `/ext`.
- **I2C (Grove + fuel gauge):** SDA 8, SCL 18. BQ27220 fuel gauge @ 0x55 (real).
- **Encoder:** A=4, B=5, select=encoder KEY GPIO0, Back button GPIO6, active-LOW.
- **IR:** TX 2, RX 1. **RGB:** WS2812B on GPIO14 (8 LEDs). **NFC:** PN532 IRQ 17 / RST 45 (I2C).
- **Pin clashes → speaker OFF for first bring-up:** WCLK(40)==TFT_RST(40); MCLK(39)==Mic_CLK(39).

## Deliverable files (added to the copy only)

1. `components/furi_hal/boards/board_lilygo_t_embed_cc1101.h` — modeled on
   `board_m5stack_cardputer_adv.h`. ST7789 170×320 landscape (gaps derived, likely one HW tweak),
   `BOARD_PIN_PWR_EN 15`, real CC1101 + nRF24 on the SD SPI host, LCD on its own host, BQ27220
   present (no `BOARD_POWER_SKIP_I2C`), `BOARD_HAS_ENCODER 1`, `BOARD_HAS_SPEAKER 0`.
2. `targets/lilygo_t_embed_cc1101/target_input.c` — **new encoder input driver**: quadrature
   decode GPIO4/5 → Up/Down; GPIO0 press → OK; GPIO6 → Back. Active-LOW, debounce + hold-repeat.
   Modeled on `targets/m5stick_s3/target_input.c` button handling + a quadrature state machine.
3. `sdkconfig.defaults.lilygo_t_embed_cc1101` — esp32s3 base, 16MB flash, OPI PSRAM on, BLE on,
   USB-Serial/JTAG console.
4. `partitions_lilygo_t_embed.csv` — standalone single large app (~6MB) + coredump. `/ext` = SD.
5. `fam_config.py` — register `lilygo_t_embed_cc1101`; app set ≈ Cardputer-ADV (SubGHz + nRF24 +
   IR + NFC + SD), drop LFRFID (no 125k front-end) and wolf3d initially.
6. `build_lilygo_t_embed.bat` — clone of `build_m5stick_s3.bat`, 16MB merge output.

## Risk points (each may need one hardware iteration)

- LCD gap/rotation offsets (170-in-240 centering).
- Which SPI host the shared radios + SD land on vs the LCD (must not share the LCD host).
- Encoder direction / detent ratio.
- `BOARD_PIN_PWR_EN` actually driven high by the HAL at init (verify in furi_hal).

## Collaboration note

I can flash and read serial logs but cannot see the screen or feel the encoder. Display-geometry
and encoder-feel iterations depend on the user reporting what the device shows/does.
