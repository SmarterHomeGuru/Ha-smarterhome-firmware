# SmarterHome Firmware for Home Assistant

See when your smart home devices have new firmware, what changed in plain English, and whether
other owners had problems with it. Data comes from the [SmarterHome.guru firmware tracker](https://www.smarterhome.guru/firmware),
which checks each maker's official release notes.

SmarterHome Firmware adds a **firmware update entity** to each device that Home Assistant already
knows and the tracker covers. It shows up in **Settings → Updates** and on the device page, with
release notes, owner reports ("worked fine" / "had problems") and a link to the version history.

Each entity is named after the device it tracks. On Home Assistant 2026.8 and later, which always
puts the device name first, a Tapo C310 called "Tapo C310" gets **Tapo C310 SmarterHome Firmware**
(`update.tapo_c310_smarterhome_firmware`). On earlier versions it is **SmarterHome Firmware Tapo C310**
(`update.smarterhome_firmware_tapo_c310`). Rename the device and the entity's name follows; the entity
id stays put, as everywhere in Home Assistant.

It **never installs anything**. Update with the maker's app or the device's own integration, as usual.

## What it covers

Devices whose integration reports a firmware version and whose maker the tracker follows, including:

- Shelly (Gen1 and Gen2+), Reolink cameras, TP-Link Kasa and Tapo, Philips Hue bridges
- Aqara, IKEA and other Zigbee devices through ZHA or Zigbee2MQTT, where the tracker lists the model
- ESPHome, Zigbee2MQTT, Tasmota, WLED, Frigate, deCONZ, Music Assistant, Home Assistant OS
- Sonos (latest version shown; Sonos numbers its versions differently in Home Assistant, so no "update available" flag)

Cloud-only devices (Ring, Blink, Wyze, most Wi-Fi plugs) usually don't report a version to Home
Assistant, so they're not covered. **Settings → Devices & services → SmarterHome Firmware → ⋮ →
Download diagnostics** lists which of your devices matched and which didn't.

When the version your device reports can't be lined up with the maker's numbering, the entity
shows the latest version but does not claim an update is available. A wrong alert is worse than none.

## Privacy

Every 6 hours the integration downloads one public file,
`https://www.smarterhome.guru/api/firmware-catalog.json`. It is the same file for everyone.
Matching your devices happens on your Home Assistant. Nothing about your devices, your home or
you is sent. The site sets no cookies on that request and sees only an IP address and the
integration's version.

## Data terms

The firmware data comes from the [SmarterHome.guru firmware tracker](https://www.smarterhome.guru/firmware). It is
free to use, including in your own apps and projects, with credit to SmarterHome.guru and a link to
https://www.smarterhome.guru/firmware. Please don't sell the data or republish the whole catalog. Full terms:
https://www.smarterhome.guru/terms#firmware-data. The integration's code is MIT licensed (see `LICENSE`).

## Install

[![Open your Home Assistant instance and open this repository in the Marketplace (or HACS).](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=SmarterHomeGuru&repository=ha-smarterhome-firmware&category=integration)

The button opens this repository in your Home Assistant: in the **Marketplace** on 2026.11 and
newer, or in HACS on older versions. Select **Install**, restart Home Assistant when asked, then add it:

[![Open your Home Assistant instance and start setting up SmarterHome Firmware.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=smarterhome_firmware)

Without the buttons:

- **Home Assistant 2026.11 and newer** (HACS is built in as the Marketplace): Settings →
  Marketplace → **Add from link** → enter `SmarterHomeGuru/ha-smarterhome-firmware` → Add → open
  **SmarterHome Firmware** → Install. Adding a repository by link asks you to connect GitHub once.
  Restart when asked (Settings → System → Repairs), then Settings → Devices & services → Add
  integration → SmarterHome Firmware.
- **Home Assistant 2026.10 and older, with [HACS](https://hacs.xyz)**: HACS → ⋮ → Custom
  repositories → add `https://github.com/SmarterHomeGuru/ha-smarterhome-firmware` (type
  Integration) → install **SmarterHome Firmware** → restart → Settings → Devices & services →
  Add integration → SmarterHome Firmware.
- **Manual**: copy `custom_components/smarterhome_firmware` into your `config/custom_components/`
  and restart.

### Options

- **Skip devices whose own integration already offers firmware updates** (on by default), so
  ESPHome, Shelly or Zigbee2MQTT devices don't get two update entities. Turn it off to see our
  notes and owner reports next to theirs.
- **Include beta and preview releases** (off by default).

## Phone notifications

Import the blueprint:

[![Open your Home Assistant instance and show the blueprint import dialog.](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FSmarterHomeGuru%2Fha-smarterhome-firmware%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fsmarterhome_firmware%2Fnotify_new_firmware.yaml)

Pick the firmware entities to watch and your phone. You get "Hue Bridge v2 6.5.1978688000 is
out. 2 owners reported problems. Read before updating." Tap it to open the release notes. You can
limit it to releases with reported problems.

## Missing a device?

Open an issue with the manufacturer and model from the diagnostics file. Brands are added to the
tracker over time.

## Changes

- **0.2.1:** fixes from the Marketplace review: devices that appear while Home Assistant is starting
  now get their firmware entity right away (the startup listener runs on the event loop), and the
  device-change debouncer logs properly. Also for Home Assistant 2026.8 and later, where a device
  belongs to one integration: entities now sit on the tracked device itself instead of on an empty
  copy of it, the copies 0.2.0 made are removed on upgrade (entity ids stay), and names follow Home
  Assistant's own style ("Tapo C310 SmarterHome Firmware").
- **0.2.0:** entities are named after their device ("SmarterHome Firmware Tapo C310",
  `update.smarterhome_firmware_tapo_c310`). Entity ids that 0.1.0 generated are renamed once on
  upgrade; ids you changed yourself are left alone. Automations that named an old 0.1.0 entity id
  need the new one.
- **0.1.0:** first release.
