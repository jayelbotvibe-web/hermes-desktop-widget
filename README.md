# hermes-desktop-widget

Dark-themed desktop system monitor widget for Linux. Lightweight, draggable, and actually works on **Wayland** (via XWayland).

Shows real-time lab stats: CPU, RAM, processes, disk usage, Docker containers, VM status, VPN status, and network throughput.

![screenshot]()

## Why this exists

Most Linux desktop widgets break on Wayland because they rely on client-side window positioning — which Wayland compositors ignore. This widget solves that by running through **XWayland** (`QT_QPA_PLATFORM=xcb`), where positioning actually works. No centering bugs, no disappearing windows.

## Features

- **CPU** usage + temperature
- **RAM** usage with used/total
- **Top 5 processes** by memory
- **Disk** usage for multiple mount points
- **Lab status** — Docker containers, LUKS mounts, VMware VMs, WireGuard VPN
- **Network** — interface IP, upload/download speeds
- **Dark theme** with curved progress bars and transparency
- **Draggable** — saves position on release, persists across restarts
- **Auto-starts** on login
- **System tray** icon with show/hide/exit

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
- **Right-click** the tray icon (or left-click) to show/hide
- **Exit** from the tray menu

## Customizing

Edit the `WIDTH`, `HEIGHT`, colors, or data sections at the top of the script. The data functions (`docker_count`, `vm_running`, `vpn_up`, etc.) are self-contained and easy to modify.

## Why XWayland?

Wayland intentionally prevents apps from positioning their own windows — a security choice that breaks desktop widgets. Running with `QT_QPA_PLATFORM=xcb` routes through XWayland, the X11 compatibility layer, where window positioning works normally. No hacks, no layer-shell protocols, just works.

## License

MIT — free for personal and commercial use.
