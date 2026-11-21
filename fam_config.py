import os

MANIFEST_ROOTS = [
    "components",
    "applications",
    "applications_user",
    "port_apps",
]

APP_SOURCE_OVERRIDES = {
    "desktop": "applications",
    "storage": "applications",
}

APPS = [
    "input",
    "notification",
    "gui",
    "dialogs",
    "locale",
    "cli",
    "cli_vcp",
    "storage",
    "storage_start",
    "power",
    "power_start",
    "power_settings",
    "loader",
    "loader_start",
    "notification_settings",
    "desktop",
    "archive",
    "about",
    "bt_settings",
    "example_apps_data",
    "example_apps_assets",
    "example_number_input",
    "clock",
    "qrcode",
    "power_monitor",
    "bad_usb",
    "subghz",
    "cli_subghz",
    "subghz_load_dangerous_settings",
    "passport",
    "nfc",
    "infrared",
    "lfrfid",
    "wlan",
    "nrf24",
    "ble_spam",
    "wiegand",
    "bus_tools",
    "can_commander",
    "pin_config",
    "device_name",
    "defender",
    "lan_attack",
    "js_app",
    "js_event_loop",
    "js_gui",
    "js_gui__loading",
    "js_gui__empty_screen",
    "js_gui__submenu",
    "js_gui__text_input",
    "js_gui__number_input",
    "js_gui__button_panel",
    "js_gui__popup",
    "js_gui__button_menu",
    "js_gui__menu",
    "js_gui__vi_list",
    "js_gui__byte_input",
    "js_gui__text_box",
    "js_gui__dialog",
    "js_gui__file_picker",
    "js_gui__widget",
    "js_gui__icon",
    "js_notification",
    "js_math",
    "js_storage",
    "js_subghz",
    "js_infrared",
    "js_blebeacon",
    # js_serial, js_gpio, js_i2c, js_spi excluded - need HAL porting
    "key_copier",
    # red-team FAPs (bundled in applications_user/)
    # "fz_nrf24_jammer",  # removed per user request
    # "proto_pirate",  # removed — car decoders live in the main SubGhz app now
    #                    (Radio Settings -> Automotive toggle; registry in
    #                    lib/subghz/protocols/protocol_items.c)
    "findmy",
    # red-team FAPs (external, from xMasterX/all-the-plugins)
    "radio_scanner",
    "fox_rf_jammer",  # Fox RF jammer (CW/noise TX), ported from Fox FW
    "mifare_fuzzer",
    "nfc_magic",
    # Cap LoRa-1262 addon (SX1262 LoRa + ATGM336H GNSS)
    "wardriver",
    # WiFi STA + TCP dial-out reverse shell (authorized testing only)
    "reverse_shell",
    "lora_monitor",
    "meshtastic_sniffer",
    # M5Stack Unit RFID2 (WS1850S 13.56MHz over I2C)
    "rfid2_reader",
    # Pwnagotchi-style WiFi handshake harvester
    "flippergotchi",
    # Kit-out: already-ported games that shipped disabled. Only the collision-free
    # ones are enabled — blackjack/dice/tamagotchi/t_embed_snake/flipper_xremote
    # duplicate globals/icons of other apps when compiled into one image (they are
    # designed as standalone .faps) and are left off.
    "asteroids",
    "game15",
    "flipper_pong",
    "snake20",
    "tetris",
    "texas_holdem",
    # Tier A batch: previously-disabled ports re-enabled after verifying their
    # fap_icon_assets symbols don't collide with the enabled set (checked against
    # global assets_icons.h + all enabled asset dirs). appid != dir for dice.
    "blackjack",
    "dice_app",
    # "tamagotchi_p1",  # removed per user request
    # Education app (github.com/PerfectoWeb/flipper-pocketlab): pure UI/scene app,
    # no radios/BLE; content is const->flash. EXTERNAL->MENUEXTERNAL in its .fam.
    "pocketlab",
    # Offline SubGhz BinRAW classifier (github.com/maxwalks/subhound): reads
    # /ext/subghz/*.sub, 17-stage heuristic classifier; no live radio. src in flipper-app/.
    "subhound",
]

# Boards without NFC / IR hardware – exclude the corresponding apps
_board = os.environ.get("FLIPPER_BOARD", "")
# M5Stack StickS3 has no onboard NFC. T-Embed CC1101 phase 1 keeps NFC (PN532) off.
_boards_without_nfc = {"m5stick_s3", "lilygo_t_embed_cc1101"}
_boards_without_ir = set()
# Neither Cardputer has an RDM6300/RFID front-end (BOARD_HAS_RFID=0); StickS3 has none
# either; the T-Embed CC1101 has no 125 kHz front-end.
_boards_without_lfrfid = {
    "m5stack_cardputer", "m5stack_cardputer_adv", "m5stick_s3", "lilygo_t_embed_cc1101"}

# Wolf3D shares Doom's requirements (PSRAM, ST7789 320xN, I2S speaker).
# Both Cardputer boards excluded (no PSRAM); StickS3 excluded (135x240 panel, Phase-0
# speaker off).
_boards_without_wolf3d = {
    "m5stack_cardputer", "m5stack_cardputer_adv", "m5stick_s3", "lilygo_t_embed_cc1101"}

if _board in _boards_without_nfc:
    APPS = [a for a in APPS if a != "nfc"]

if _board in _boards_without_lfrfid:
    APPS = [a for a in APPS if a != "lfrfid"]

# m5stack_cardputer (standard) has no CC1101 (BOARD_HAS_SUBGHZ=0) → excluded.
# m5stack_cardputer_adv ships SubGHz (BOARD_HAS_SUBGHZ=1) → NOT excluded.
# StickS3 gets its CC1101 from the pingequa RF Pack S3 on SPI3
# (BOARD_HAS_SUBGHZ=1) → NOT excluded.
_boards_without_subghz = {"m5stack_cardputer"}

# NRF24 plugs into the slot. Standard Cardputer has none
# (BOARD_HAS_NRF24=0); Cardputer-ADV does (BOARD_HAS_NRF24=1) → NOT excluded.
# StickS3's RF Pack S3 carries an nRF24 (CS=8/CE=1, CS-muxed on SPI3 alongside
# the CC1101; BOARD_HAS_NRF24=1) → NOT excluded.
_boards_without_nrf24 = {"m5stack_cardputer"}

if _board in _boards_without_ir:
    APPS = [a for a in APPS if a not in ("infrared", "js_infrared")]

if _board in _boards_without_subghz:
    APPS = [a for a in APPS if a not in ("subghz", "cli_subghz", "subghz_load_dangerous_settings", "js_subghz")]

if _board in _boards_without_nrf24:
    APPS = [a for a in APPS if a not in ("nrf24",)]

# M5Stack StickS3: no LoRa / GPS. Strip apps needing hardware this board lacks;
# core services + WiFi/BLE + IR + SubGHz + nRF24 + RFID2 + games/tools + JS +
# pocketlab/subhound remain.
if _board == "m5stick_s3":
    _stick_drop = {
        # Full NFC app is PN532-only (furi_hal_nfc.c); we have the WS1850S RFID2
        # unit (rfid2_reader, kept) and later the ST25R3916 (bus_tools). These
        # Mifare/key apps still need magic-card / extra backends; the core "nfc"
        # app now works via the ST25R3916 backend (M5Stack NFC Unit @0x50), so
        # it is kept (un-dropped) on the StickS3.
        "mifare_fuzzer", "nfc_magic", "key_copier",
        # LoRa / GPS / mesh (Cap-LoRa-1262 addon)
        "lora_monitor", "meshtastic_sniffer", "wardriver",
        # external-HW / heavy
        "wiegand", "doom", "wolf3d",
    }
    # CC1101 (RF Pack S3 on SPI3) is enabled and HW-verified, so the SubGHz-
    # dependent apps link and run: radio_scanner, can_commander, and defender
    # (its RF-jammer scene needs the subghz library) are all kept. (proto_pirate
    # removed globally — car decoders are in the main SubGhz Automotive registry.)
    APPS = [a for a in APPS if a not in _stick_drop]

# LilyGO T-Embed CC1101 (phase 1): real CC1101 + nRF24 + IR + SD + WiFi/BLE + games/
# tools/JS all kept. Dropped: NFC/RFID apps (PN532 deferred to phase 2, no 125 kHz or
# WS1850S front-end) and LoRa/GPS apps (no Cap LoRa-1262 SX1262 addon on this board).
if _board == "lilygo_t_embed_cc1101":
    _tembed_drop = {
        "mifare_fuzzer", "nfc_magic", "key_copier", "rfid2_reader",
        "lora_monitor", "meshtastic_sniffer", "wardriver",
        "wiegand",
    }
    APPS = [a for a in APPS if a not in _tembed_drop]

# NOTE: cli_vcp and dolphin look like easy RAM wins (~4KB stack each) but both
# are hard-wired into the desktop service: desktop.c calls cli_vcp_enable/disable
# directly (USB-Storage/qFlipper toggles) and lists "dolphin" in its `requires`
# while opening RECORD_DOLPHIN. Dropping either breaks the link / hangs the UI,
# so they stay. The real RAM wins are BLE-off (~68KB) + smaller WiFi buffers.

# qFlipper, USB-Storage and "Switch to Bruce" live in the desktop lock menu
# (applications/services/desktop) which gates them itself.
# Bruce is gated behind a runtime ota_1-partition check.

if _board in _boards_without_wolf3d:
    APPS = [a for a in APPS if a != "wolf3d"]

EXTRA_EXT_APPS = []
TARGET_HW = 32
AUTORUN_APP = ""
