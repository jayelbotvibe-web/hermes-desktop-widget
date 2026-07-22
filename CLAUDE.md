# CLAUDE.md — hermes-desktop-widget

A single-file dark-themed desktop system monitor for Linux, written specifically to work on
Wayland by routing through XWayland (`QT_QPA_PLATFORM=xcb`) so window positioning actually
functions. Shows CPU + temperature, RAM, top-5 processes by memory, disk usage, network
throughput, and Hermes lab status (Docker container count, LUKS mounts, VMware VM, VPN).
Draggable, position persists, has a tray icon.

## Commands

No build, test, or lint. To run:

```bash
QT_QPA_PLATFORM=xcb python3 hermes-monitor
```

**The `QT_QPA_PLATFORM=xcb` prefix is required on Wayland** — without it, positioning
breaks, which is the entire premise of the project. Autostart via a
`~/.config/autostart/hermes-monitor.desktop` heredoc given in the README.

## Stack

One Python 3 script, `hermes-monitor` (337 lines), executable, no `.py` extension.
Dependencies are `PyQt5` and `psutil`, declared only in the README
(`sudo apt install python3-pyqt5 python3-psutil`). No requirements.txt, no setup.py.

Config persists at `~/.config/hermes-monitor/config.json` — window position only.

## Architecture

Three tracked files: `hermes-monitor` (the whole app), `README.md`, `LICENSE` (MIT).

Inside the script: config/colour constants at the top (`WIDTH, HEIGHT = 370, 560`), then
standalone data helpers (`cpu_temp`, `net_speed`, `docker_count`, `vm_running`, `vpn_up`,
`disk_mount`), then the QWidget class, then `if __name__ == '__main__'`. The README says
the data helpers are the intended customization point.

## Relationship to the other Hermes repos

Weaker than the name suggests. The README never mentions the labs and links no sibling
repo — it presents as a generic monitor. But the code **is** lab-aware and hardcoded to one
machine:

- disk panel monitors `/`, `/home/niel/pentest`, `/home/niel/forensics`
- lab READY logic checks those same LUKS mountpoints
- VPN status reads `/sys/class/net/wg0/operstate`
- VM status shells out to `vmrun -T ws list`

So the "Hermes" name is largely branding, but it does duplicate
`hermes-lab-management-dashboard`'s status-check logic in a different toolkit (PyQt5 vs
GTK). Worth deciding whether both should exist.

## Gotchas

- **Hardcoded `/home/niel/pentest` and `/home/niel/forensics`.** On any other machine those
  panels simply show nothing. Not parameterized.
- Requires `docker` and `vmrun` on PATH; both calls are wrapped in try/except so absence
  degrades silently rather than erroring.
- **The README install command is broken.** Its `curl` line fetches
  `raw.githubusercontent.com/jayelbotvibe-web/hermes-monitor/main/hermes-monitor` — wrong
  repo name (renamed to `hermes-desktop-widget` in commit `bfaea0d`) *and* wrong branch
  (this repo's default is `master`, not `main`).
- README has an empty screenshot embed: `![screenshot]()`.
- README claims "tested on Ubuntu 26.04 + GNOME 50", inconsistent with the sibling repos
  which target Ubuntu 24.04.
- No destructive operations — read-only monitoring, no sudo.

## State

Small finished prototype, **dormant**. Two commits total: initial (2026-06-26) and the
rename (2026-06-27). Nothing since. Clean tree on `master` (note: not `main`). No CI, no
TODO/FIXME.

Functionally complete for its author. The broken install URL suggests nobody has installed
it from the README since the rename — worth fixing or archiving.
