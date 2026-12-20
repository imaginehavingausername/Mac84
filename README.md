# Mac84

**Control your Mac from a TI-84 Plus CE.** Mac84 mirrors your Mac's screen onto the
calculator over USB. From the keypad you can point, click, drag, scroll, zoom, type,
copy and paste, open Mission Control, and switch Spaces.

> **Version 5 (v0.3.8):** the pointer speeds up while you hold an arrow, there are six
> zoom levels, and it starts by showing the whole screen.
> Tested on **macOS Tahoe 26.7.3** (English) with a TI-84 Plus CE Python on OS 5.8.0.022.

Mac84 has two parts: **MAC84**, a C program for the calculator (`calculator/`), and
**the bridge**, a Python program for the Mac (`mac/`). The bridge sends only the parts
of the screen that changed; your keypresses come back as real mouse and keyboard
events. Nothing leaves the USB cable.

## What you need

- A TI-84 Plus CE and a USB cable that carries data (USB-C Macs need an adapter).
- A Mac with Python 3.9 or newer (`xcode-select --install` provides it).
- On the calculator: [TI Connect CE](https://education.ti.com/en/products/computer-software/ti-connect-ce-sw)
  to send files, [arTIfiCE](https://yvantt.github.io/arTIfiCE/) to run native programs,
  and the [CE C libraries](https://github.com/CE-Programming/libraries/releases/latest) (`clibs.8xg`).

## Setup

1. **Calculator:** with TI Connect CE, send `clibs.8xg`, arTIfiCE (follow its page for
   your OS version) and `calculator/bin/MAC84.8xp`. Then **quit TI Connect CE**, which
   otherwise holds on to the USB connection.
2. **Mac:**

   ```sh
   git clone https://github.com/imaginehavingausername/Mac84.git
   cd Mac84
   zsh mac/install_autostart.command
   ```

3. **Permissions:** in System Settings → Privacy & Security, allow Terminal under
   **Screen & System Audio Recording**, **Accessibility** and **Automation → System
   Events**, then reopen Terminal.
4. **Run:** plug in the calculator (a Terminal window opens), then start arTIfiCE and
   choose **MAC84**. The screen fills in after a few seconds. Press `mode` to quit.

> Native programs can crash or reset the calculator. Back up anything important first.

## Controls

| Key | Action |
| --- | --- |
| Arrows / `2nd` + arrows | Move the pointer (hold to speed up) / pan the view |
| `trace` / `graph` / `zoom` | Left click / right click / double-click |
| `2nd` + `trace` | Drag lock: arrows drag, `trace` drops |
| `+` / `−` | Zoom in / out around the pointer |
| `^` / `÷` | Scroll up / down |
| `y=` | Quick Look in Finder, Look Up elsewhere |
| `window` / `2nd` + `window` | Mission Control / App Exposé |
| `vars` / `clear` | Space to the left / right |
| `enter` / `2nd` + `clear` | Return / Escape |
| `math` / `apps` / `prgm` | Cut / Copy / Paste |
| `x,t,θ,n` / `2nd` + `x,t,θ,n` | Undo / Redo |
| `2nd` + `alpha` | Select all |
| `alpha` | Text editor: type up to 100 characters, `enter` types them on the Mac |
| `mode` | Quit |

In the editor, keys type the green letters printed above them; `2nd` + `alpha`
cycles abc → ABC → 123 → symbols, `2nd` + `0` is a space, and `del` / `clear`
erase.

## While it runs

To keep the screen still (and the link fast), the bridge hides the clock's seconds
and turns on **Reduce motion** and **Prefer non-blinking cursor** (System Settings
opens briefly to do it). Everything goes back when you quit. If the bridge was
interrupted, it's restored on the next run, or with
`./.venv/bin/python mac/mac84_bridge.py --restore-settings`. Add `--no-mac-settings`
to leave your settings alone.

Auto-start opens the bridge whenever the calculator is plugged in and closes it when
you unplug. Turn it off with `zsh mac/uninstall_autostart.command`.

## Troubleshooting

| Problem | Try |
| --- | --- |
| `No bridge after 80 sec` | Start the bridge sooner, or check auto-start's log: `~/Library/Application Support/Mac84/autostart.log` |
| Bridge can't find the calculator | Quit TI Connect CE, use a data cable, try `--list-ports` |
| Can't lock the serial port | Another bridge is already running; only one at a time |
| Blank image, or the pointer doesn't move | Screen Recording or Accessibility permission for Terminal |
| `WARNING` about the calculator version | Send `calculator/bin/MAC84.8xp` again |
| `MAC84 v0.3.8 STOPPED` on the calculator | Note the reason shown, press `clear`, start again |

To run the bridge by hand, with a detailed log:
`./.venv/bin/python mac/mac84_bridge.py --port auto --pace 0.003 --verbose`

## Wireless (optional)

A Bluetooth version that works through a small ESP32 board plugged into the
calculator is in [Releases](https://github.com/imaginehavingausername/Mac84/releases)
as `Mac84-Wireless-v1.14.zip`. Set up the wired version first; the zip's README has
the rest.

## For developers

Run the 113 tests (mocks only; they never touch your real settings):
`./.venv/bin/python -m unittest discover -s tests`. To rebuild `MAC84.8xp`, install
[CEdev](https://ce-programming.github.io/toolchain/static/getting-started.html) (v15.0)
and run `make` in `calculator/`.

## Acknowledgments

- [CE C/C++ Toolchain and libraries](https://github.com/CE-Programming/toolchain) by
  the CE-Programming team, which provide the USB serial driver MAC84 is built on.
- [arTIfiCE](https://yvantt.github.io/arTIfiCE/) by YvanTT, which lets current
  calculator OS versions run native programs.

## License

MIT. See [LICENSE](LICENSE).
