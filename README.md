# Pixel Buds for Omarchy

An Omarchy bar widget for Google Pixel Buds Pro 2: bud and case battery,
charging state, in-ear wear, media pause/resume when you take a bud out, and a
popup with the same sound and control settings as the phone app.

## Requirements

- Omarchy 4.5 or 4.6+ (Omarchy shell)
- Python 3
- BlueZ (`bluetooth`)
- The [`pixelbuds-wear`](https://github.com/19wburnett/pixelbuds-linux)
  daemon for wear detection and the settings controls. Without it the widget
  can still show battery through `pbwatch`/`pbpctrl` fallbacks, but the
  controls are disabled.

## Install

1. Install the daemon from
   [pixelbuds-linux](https://github.com/19wburnett/pixelbuds-linux) (there is a
   PKGBUILD in `packaging/`, or build with `cargo build --release` and install
   the systemd user unit).
2. Add this widget:

   ```sh
   omarchy plugin add https://github.com/19wburnett/omarchy-pixelbuds --enable
   ```

3. If the buds are not discovered automatically, pin the address:

   ```json
   // ~/.config/pixelbuds-wear/config.json
   {"mac": "AA:BB:CC:DD:EE:FF"}
   ```

   or set `PIXELBUDS_MAC`.

## Usage

- The bar shows left, right and case battery.
- Click it for the popup: battery tiles, wear state, **Sound** (ANC, 5-band EQ,
  mono, volume EQ, balance), **Controls** (multipoint, in-ear detection, speech
  detection, volume alerts, gestures, hold action, wear behaviors), **Wellness**
  (live dB and eartip fit test), **Device** (firmware and serial numbers) and
  **History** (battery graph). Sections are collapsed by default.
- Taking a bud out pauses media; putting it back in resumes it if the daemon was
  the one that paused it.

## How it works

The daemon keeps a single Maestro-protocol connection to the buds and publishes
state to `$XDG_RUNTIME_DIR/pixelbuds-wear.json`. `battery.py` reads that file
and falls back to `pbpctrl` / `pbwatch` when the daemon is unavailable.
Controls go through `pbctl.py` to the daemon's Unix socket.

## Notes and limitations

- The charging case has no Bluetooth radio: its level and charging state are
  only reported while a bud is inside it. Otherwise the widget shows the last
  known value as `Last seen`.
- The Maestro control channel accepts one client. If a phone's Pixel Buds
  service holds it, the daemon retries and the widget shows `Held by phone`.
  Disconnect the buds on the phone (Bluetooth can stay on) to free it.
- In-ear detection comes from the buds' on-head detection over Maestro.

## Remove

```sh
omarchy plugin remove io.github.19wburnett.pixelbuds
systemctl --user disable --now pixelbuds-wear.service
```

## License

MIT
