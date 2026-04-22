# Python Chat Server Project

This project features three distinct chat modes: 1-to-1 messaging, network-wide broadcasting, and end-to-end encrypted 1-to-1 communication. It includes an easy-to-use wrapper (`instance.py`) to launch the various client and server scripts.

## Prerequisites

- Python 3.x
- The `cryptography` library is required for the encrypted chat mode:
  `pip install cryptography`

## How to Use `instance.py`

The `instance.py` script uses a 3-digit code to launch the correct program, mode, and user type.

**Usage:** `python3 instance.py <code_string>`

**Code Structure:**
- **Digit 1 (Program):** `0` = 1-to-1 | `1` = Broadcast | `2` = Encrypted
- **Digit 2 (Mode):** `0` = Simulation (Localhost) | `1` = Over the Air (LAN)
- **Digit 3 (User):** `0` = Client | `1` = Server

**Examples:**
- `python3 instance.py 001` -> Starts **1-to-1 Server** in **Simulation** mode.
- `python3 instance.py 110` -> Starts **Broadcast Client** in **Over the Air** mode.
- `python3 instance.py e` -> Exits the menu.

If running instance.py does not work, you can run the scripts individually.

**Examples:**
- `python3 11server.py 1` -> Starts **1-to-1 Server** in **Over the Air** mode.
- `python3 11client.py 1` -> Starts **1-to-1 Client** in **Over the Air** mode.
- `python3 broad_cast_server.py 0` -> Starts **Broadcast Server** in **Simulation** mode.

*Note: All Over the Air (OTA) modes operate on port `55555`.*

---

## Network & Connectivity Troubleshooting

When running "Over the Air" (OTA) modes across multiple machines, you may encounter connectivity hiccups.

### 1. Subnet & Network Isolation
- **Same Subnet:** Ensure both the server and client machines are connected to the same local network subnet (e.g., both IP addresses start with `192.168.1.x`).
- **AP/Client Isolation:** Many public, university, or guest Wi-Fi networks enable "Client Isolation" (or AP Isolation), which prevents devices on the same network from communicating with each other. If the server is unreachable on a public network, switch to a private router or use a mobile hotspot.

### 2. Firewall Configuration (Port 55555)

If clients cannot connect, the server's OS firewall is likely blocking incoming TCP connections on port 55555.

**Linux (Mint / Ubuntu):**
Allow the port using Uncomplicated Firewall (UFW):
`sudo ufw allow 55555/tcp`

**Linux (Fedora / RHEL):**
Allow the port using firewalld:
`sudo firewall-cmd --zone=public --add-port=55555/tcp --permanent`
`sudo firewall-cmd --reload`

**Windows:**
Run this command in an Administrator PowerShell to open the port:
`New-NetFirewallRule -DisplayName "Python Chat App" -Direction Inbound -LocalPort 55555 -Protocol TCP -Action Allow`

**Mac OS:**
macOS typically prompts you to allow incoming network connections the first time the script runs. If blocked, adjust manually:
1. Open **System Settings** > **Network** > **Firewall**.
2. Click **Options**.
3. Ensure "Block all incoming connections" is disabled.
4. Add your terminal application (or Python) to the list of allowed apps.
