# 🛰️ Orion — Ultimate Hydra Automation Toolkit

**Created by Kaisan Ur Rahman**

> Orion: Ultimate Hydra Automation Toolkit — Making brute-forcing easy and efficient.

Orion is an interactive, beginner-friendly Python CLI wrapper for **THC-Hydra**. It guides you through selecting a protocol, target, credentials, and options, then builds and runs the exact Hydra command for you — with real-time output, dependency checks, and clear setup instructions for both Linux/Kali and Termux.

Orion does not reimplement any brute-forcing logic — it is strictly a convenience layer on top of the official Hydra binary.

---

## ⚠️ Ethical & Legal Disclaimer

**Orion is intended solely for authorized security testing, CTF competitions, security research, and educational use.**

- Only use Orion against systems you **own** or for which you have **explicit, written permission** to test.
- Unauthorized access to computer systems is **illegal** in most jurisdictions and may result in criminal prosecution.
- The author, **Kaisan Ur Rahman**, and any contributors accept **no liability** for misuse of this tool.
- By using Orion, you agree that you are solely responsible for ensuring your actions comply with all applicable laws.

If you do not have authorization to test a target, **do not use this tool against it.**

---

## ✨ Features

- 🎨 Clean ASCII banner and branded CLI experience
- 🔍 Automatic dependency checks (Hydra binary + required Python modules)
- 🧭 Step-by-step install instructions if Hydra is missing (Termux, Kali/Debian, Arch, macOS)
- 🧩 Interactive protocol selection: SSH, FTP, Telnet, MySQL, RDP, SMB, HTTP-POST-FORM, HTTP-GET-FORM, POP3, IMAP
- 👤 Flexible credential input: single username or username list, password wordlist
- ⚙️ Configurable thread count and port, with safe Termux-aware defaults
- 🔐 Built-in authorization confirmation prompt before any attack runs
- 📡 Real-time streaming of Hydra's output directly in your terminal
- 🧱 Zero third-party Python dependencies — pure standard library (`subprocess`, `os`, `sys`, `shutil`, `platform`)
- 🛡️ Graceful error handling for missing wordlists, invalid ports, and interrupted runs

---

## 📋 Requirements

- Python 3.7+
- THC-Hydra installed on your system
- A terminal environment: Linux, Kali Linux, Debian/Ubuntu, macOS, or Termux (Android)

---

## 🛠️ Installation

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/orion.git
cd orion
```

### 2. Install Hydra

Orion will check for Hydra automatically on launch, but you can install it ahead of time:

#### 🐧 Debian / Kali Linux / Ubuntu
```bash
sudo apt update
sudo apt install hydra -y
```

#### 📱 Termux (Android)
```bash
pkg update && pkg upgrade -y
pkg install hydra -y
```

#### 🏹 Arch Linux
```bash
sudo pacman -S hydra
```

#### 🍎 macOS (Homebrew)
```bash
brew install hydra
```

### 3. Run Orion

No extra Python packages are required — Orion uses only the standard library.

```bash
python3 orion.py
```

---

## 🚀 Usage Guide

1. Launch Orion:
   ```bash
   python3 orion.py
   ```
2. Orion displays the banner and runs pre-flight checks (Hydra + Python modules).
3. From the **Main Menu**, choose **"Start a new Hydra attack session"**.
4. Select your target **protocol** (SSH, FTP, HTTP-POST-FORM, etc.).
5. Enter the **target IP/domain**.
6. Provide **credentials**:
   - A single username, or a path to a username list file.
   - A path to your password wordlist.
7. Configure **optional settings**:
   - Thread count (Termux defaults to a lower, safer value automatically).
   - Target port (defaults to the protocol's standard port).
   - For HTTP form protocols, supply the required form string, e.g.:
     ```
     /login:username=^USER^&password=^PASS^:Invalid credentials
     ```
8. Confirm you are **authorized** to test the target.
9. Review the generated Hydra command, confirm execution, and watch real-time results stream to your terminal.

### Example generated command
```bash
hydra -l admin -P /path/to/rockyou.txt -t 16 -s 22 -f 192.168.1.10 ssh
```

---

## 🗂️ Project Structure

```
orion/
├── orion.py       # Main Orion CLI application
└── README.md      # This file
```

---

## 🤝 Contributing

Contributions, bug reports, and feature suggestions are welcome. Please open an issue or pull request on GitHub.

---

## 📜 License

This project is provided for educational and authorized security testing purposes only. Use at your own risk and in compliance with all applicable laws.

---

## 👤 Credits

**Orion** was created by **Kaisan Ur Rahman**.

Built on top of the excellent open-source [THC-Hydra](https://github.com/vanhauser-thc/thc-hydra) project by van Hauser / THC.
