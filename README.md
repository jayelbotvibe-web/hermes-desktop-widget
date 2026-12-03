# hermes-desktop-widget

Midnight-blue desktop system monitor for Linux. Draggable, with live charts and support for **Wayland** through XWayland.

Shows real-time lab stats: CPU, RAM, processes, disk usage, Docker containers, VM status, VPN status, and network throughput.

![Hermes Lab wallpaper colors](design-previews/hermes-square-installed.png)

The screenshot shows the widget running; its system readings update automatically.

## Why this exists

Most Linux desktop widgets break on Wayland because they rely on client-side window positioning — which Wayland compositors ignore. This widget solves that by running through **XWayland** (`QT_QPA_PLATFORM=xcb`), where positioning actually works. No centering bugs, no disappearing windows.

## Features

- **CPU** usage, temperature, and two minutes of history
- **RAM, GPU, and VRAM** in a compact resource strip
- **Top 5 processes** by memory, with PID and CPU usage
- **Storage** cards for the system drive and SSD, plus lab mount status
- **Lab status** — Docker containers, LUKS mounts, VMware VMs, WireGuard VPN
- **Network** — active interface, IP, upload/download speeds, and a history graph
- **Dark theme** with blue and violet accents, square corners, and progress bars
- **Translucent surfaces** let the wallpaper show through while text stays opaque
- **Background sampling** keeps hardware and lab commands outside the UI thread
- **Draggable** — saves position on release, persists across restarts
- **Auto-starts** on login
- **Optional system tray** icon with show/hide/exit

## Requirements

- Linux with XWayland or X11 (tested on Ubuntu 26.04 + GNOME 50 + Wayland)
- Python 3
- `python3-pyqt5`
- `python3-psutil`

## Install

```bash
# Install dependencies
sudo apt install python3-pyqt5 python3-psutil

# Download the widget
curl -o ~/.local/bin/hermes-monitor https://raw.githubusercontent.com/jayelbotvibe-web/hermes-desktop-widget/master/hermes-monitor
chmod +x ~/.local/bin/hermes-monitor

# Run it
QT_QPA_PLATFORM=xcb python3 ~/.local/bin/hermes-monitor
```

## Autostart

```bash
mkdir -p ~/.config/autostart
cat > ~/.config/autostart/hermes-monitor.desktop << 'EOF'
[Desktop Entry]
Type=Application
Exec=env QT_QPA_PLATFORM=xcb python3 /home/$USER/.local/bin/hermes-monitor
Hidden=false
NoDisplay=false
X-GNOME-Autostart-enabled=true
Name=HermesMonitor
Comment=System monitor widget
EOF
```

## Usage

- **Drag** anywhere — position saves automatically
- **Right-click** the widget to exit
- Enable the optional tray with `"tray_enabled": true` in `~/.config/hermes-monitor/config.json`, then restart the widget
- The widget restores its position and fits it inside the available desktop area

## Customizing

Edit the color constants or `DISKS` list near the top of the script to change accents or monitored volumes. The layout is drawn at 420 × 924 pixels. `Sampler` collects live readings in a worker thread; `HermesMonitor` draws the interface and handles dragging, position persistence, and the optional tray.

## Verification

```bash
python3 -m unittest discover -s tests -v
```

The checks cover removable drives, network counter resets and interface changes,
missing GPU data, repeated Qt rendering, and saved window positions.

## Why XWayland?

Wayland intentionally prevents apps from positioning their own windows — a security choice that breaks desktop widgets. Running with `QT_QPA_PLATFORM=xcb` routes through XWayland, the X11 compatibility layer, where window positioning works normally. No hacks, no layer-shell protocols, just works.

## License

MIT — free for personal and commercial use.
