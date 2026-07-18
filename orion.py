#!/usr/bin/env python3
"""
Orion - Ultimate Hydra Automation Toolkit
Created by Kaisan Ur Rahman

An interactive, beginner-friendly CLI wrapper around THC-Hydra for
AUTHORIZED security testing and educational purposes only.
"""

import os
import sys
import shutil
import subprocess
import platform

# --------------------------------------------------------------------------
# Constants
# --------------------------------------------------------------------------

VERSION = "1.0.0"
AUTHOR = "Kaisan Ur Rahman"

BANNER = r"""
   ____  _____ _____ ____  _   _
  / __ \|  __ \_   _/ __ \| \ | |
 | |  | | |__) || || |  | |  \| |
 | |  | |  _  / | || |  | | . ` |
 | |__| | | \ \_| || |__| | |\  |
  \____/|_|  \_\_____\____/|_| \_|

"""

DESCRIPTION = "Orion: Ultimate Hydra Automation Toolkit — Making brute-forcing easy and efficient."

DISCLAIMER = (
    "  LEGAL / ETHICAL WARNING\n"
    "  ------------------------\n"
    "  Orion is a wrapper around THC-Hydra intended STRICTLY for authorized\n"
    "  security testing, CTFs, labs, and educational use on systems you own\n"
    "  or have explicit written permission to test.\n"
    "  Unauthorized access to computer systems is illegal in most countries.\n"
    "  You are solely responsible for how you use this tool.\n"
)

# Supported protocols mapped to a short description and whether they
# typically require a service/form path (e.g. HTTP-POST-FORM).
PROTOCOLS = {
    "1": {"name": "ssh", "label": "SSH", "needs_path": False, "default_port": 22},
    "2": {"name": "ftp", "label": "FTP", "needs_path": False, "default_port": 21},
    "3": {"name": "telnet", "label": "Telnet", "needs_path": False, "default_port": 23},
    "4": {"name": "mysql", "label": "MySQL", "needs_path": False, "default_port": 3306},
    "5": {"name": "rdp", "label": "RDP", "needs_path": False, "default_port": 3389},
    "6": {"name": "smb", "label": "SMB", "needs_path": False, "default_port": 445},
    "7": {"name": "http-post-form", "label": "HTTP POST FORM", "needs_path": True, "default_port": 80},
    "8": {"name": "http-get-form", "label": "HTTP GET FORM", "needs_path": True, "default_port": 80},
    "9": {"name": "pop3", "label": "POP3", "needs_path": False, "default_port": 110},
    "10": {"name": "imap", "label": "IMAP", "needs_path": False, "default_port": 143},
}

REQUIRED_MODULES = ["shutil", "subprocess", "os", "sys", "platform"]  # all stdlib


# --------------------------------------------------------------------------
# Utility / Presentation helpers
# --------------------------------------------------------------------------

def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def print_banner():
    clear_screen()
    print(BANNER)
    print(f"        Created by {AUTHOR}")
    print(f"        {DESCRIPTION}")
    print(f"        Version: {VERSION}")
    print("-" * 70)
    print(DISCLAIMER)
    print("-" * 70)


def is_termux():
    """Detect if we're running inside a Termux environment on Android."""
    return "com.termux" in os.environ.get("PREFIX", "") or "termux" in os.environ.get("PREFIX", "").lower()


def print_section(title):
    print("\n" + "=" * 70)
    print(f" {title}")
    print("=" * 70)


# --------------------------------------------------------------------------
# Dependency checks
# --------------------------------------------------------------------------

def check_python_modules():
    """Verify all required (stdlib) modules are importable. Gracefully warns
    if, for some reason, a module is unavailable in this Python build."""
    missing = []
    for mod in REQUIRED_MODULES:
        try:
            __import__(mod)
        except ImportError:
            missing.append(mod)

    if missing:
        print_section("Missing Python Modules")
        print("The following required modules could not be imported:")
        for m in missing:
            print(f"  - {m}")
        print("\nThese are normally part of the Python standard library.")
        print("Try reinstalling Python or running:")
        print(f"  pip install {' '.join(missing)}")
        return False
    return True


def check_hydra_installed():
    """Return True if the 'hydra' binary is found on PATH."""
    return shutil.which("hydra") is not None


def print_hydra_install_instructions():
    print_section("Hydra Not Found")
    print("Orion requires THC-Hydra to be installed on your system.\n")

    print("If you're using Termux (Android):")
    print("  pkg update && pkg upgrade -y")
    print("  pkg install hydra -y\n")

    print("If you're using Debian / Kali Linux / Ubuntu:")
    print("  sudo apt update")
    print("  sudo apt install hydra -y\n")

    print("If you're using Arch Linux:")
    print("  sudo pacman -S hydra\n")

    print("If you're using macOS (Homebrew):")
    print("  brew install hydra\n")

    print("After installation, re-run Orion.")


def run_dependency_checks():
    print_section("Running Pre-flight Checks")

    modules_ok = check_python_modules()
    if modules_ok:
        print("[OK] Required Python modules are available.")

    hydra_ok = check_hydra_installed()
    if hydra_ok:
        print("[OK] Hydra binary detected on PATH.")
    else:
        print("[FAIL] Hydra is NOT installed.")
        print_hydra_install_instructions()

    if not (modules_ok and hydra_ok):
        print("\nOrion cannot continue until the issues above are resolved.")
        sys.exit(1)

    print("[OK] All pre-flight checks passed.\n")


# --------------------------------------------------------------------------
# Input helpers
# --------------------------------------------------------------------------

def prompt(text, default=None, required=True):
    suffix = f" [{default}]" if default is not None else ""
    while True:
        val = input(f"{text}{suffix}: ").strip()
        if not val and default is not None:
            return default
        if not val and required:
            print("  This field is required. Please try again.")
            continue
        return val


def prompt_yes_no(text, default_yes=True):
    suffix = "[Y/n]" if default_yes else "[y/N]"
    while True:
        val = input(f"{text} {suffix}: ").strip().lower()
        if not val:
            return default_yes
        if val in ("y", "yes"):
            return True
        if val in ("n", "no"):
            return False
        print("  Please answer y or n.")


def validate_file_path(path):
    return os.path.isfile(path)


def select_protocol():
    print_section("Select Target Protocol")
    for key in sorted(PROTOCOLS, key=lambda k: int(k)):
        info = PROTOCOLS[key]
        print(f"  {key}. {info['label']} (default port {info['default_port']})")

    while True:
        choice = input("\nEnter your choice (number): ").strip()
        if choice in PROTOCOLS:
            return PROTOCOLS[choice]
        print("  Invalid choice. Please select a valid option.")


def get_thread_count(default_threads):
    while True:
        raw = prompt("Number of parallel tasks/threads (-t)", default=str(default_threads))
        if raw.isdigit() and int(raw) > 0:
            return int(raw)
        print("  Please enter a positive integer.")


def get_port(default_port):
    while True:
        raw = prompt("Target port", default=str(default_port))
        if raw.isdigit() and 0 < int(raw) <= 65535:
            return int(raw)
        print("  Please enter a valid port number (1-65535).")


# --------------------------------------------------------------------------
# Command construction
# --------------------------------------------------------------------------

def gather_inputs():
    protocol = select_protocol()

    print_section("Target Information")
    target = prompt("Target IP address or domain")

    print_section("Credentials")
    print("You can supply a single username OR a path to a username list file.")
    user_mode = prompt_yes_no("Use a username LIST file instead of a single username?", default_yes=False)

    if user_mode:
        while True:
            user_list = prompt("Path to username list file")
            if validate_file_path(user_list):
                username_arg = ("-L", user_list)
                break
            print(f"  File not found: {user_list}")
    else:
        single_user = prompt("Username")
        username_arg = ("-l", single_user)

    while True:
        pass_list = prompt("Path to password wordlist file")
        if validate_file_path(pass_list):
            break
        print(f"  File not found: {pass_list}")
    password_arg = ("-P", pass_list)

    print_section("Optional Settings")

    default_threads = 4 if is_termux() else 16
    if is_termux():
        print("Termux environment detected — defaulting to a safe, lower thread count.")
    threads = get_thread_count(default_threads)

    port = get_port(protocol["default_port"])

    extra_path = None
    if protocol["needs_path"]:
        print_section(f"{protocol['label']} Specific Settings")
        print("Format required by Hydra for HTTP form modules:")
        print("  /path/to/form:username_field=^USER^&password_field=^PASS^:Failure_condition_string\n")
        extra_path = prompt("Enter the full form string (see format above)")

    verbose = prompt_yes_no("Enable verbose output (-V, show each attempt)?", default_yes=False)
    ssl_mode = False
    if protocol["name"] in ("http-post-form", "http-get-form"):
        ssl_mode = prompt_yes_no("Target uses HTTPS/SSL?", default_yes=False)

    stop_on_success = prompt_yes_no("Stop after first valid credential is found (-f)?", default_yes=True)

    return {
        "protocol": protocol,
        "target": target,
        "username_arg": username_arg,
        "password_arg": password_arg,
        "threads": threads,
        "port": port,
        "extra_path": extra_path,
        "verbose": verbose,
        "ssl_mode": ssl_mode,
        "stop_on_success": stop_on_success,
    }


def build_hydra_command(cfg):
    cmd = ["hydra"]

    cmd.extend([cfg["username_arg"][0], cfg["username_arg"][1]])
    cmd.extend([cfg["password_arg"][0], cfg["password_arg"][1]])

    cmd.extend(["-t", str(cfg["threads"])])
    cmd.extend(["-s", str(cfg["port"])])

    if cfg["verbose"]:
        cmd.append("-V")

    if cfg["stop_on_success"]:
        cmd.append("-f")

    protocol_name = cfg["protocol"]["name"]
    if cfg["ssl_mode"] and protocol_name == "http-post-form":
        protocol_name = "https-post-form"
    elif cfg["ssl_mode"] and protocol_name == "http-get-form":
        protocol_name = "https-get-form"

    cmd.append(cfg["target"])
    cmd.append(protocol_name)

    if cfg["extra_path"]:
        cmd.append(cfg["extra_path"])

    return cmd


# --------------------------------------------------------------------------
# Execution
# --------------------------------------------------------------------------

def confirm_authorization():
    print_section("Authorization Confirmation")
    print("By proceeding you confirm that you own the target system or have")
    print("explicit written authorization to perform security testing on it.")
    return prompt_yes_no("Do you confirm you are authorized to test this target?", default_yes=False)


def run_hydra(cmd):
    print_section("Executing Hydra Command")
    print("Command to be executed:")
    print("  " + " ".join(cmd))
    print()

    if not prompt_yes_no("Proceed with execution?", default_yes=True):
        print("Execution cancelled by user.")
        return

    try:
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
        )
        for line in process.stdout:
            print(line, end="")
        process.wait()

        print_section("Execution Finished")
        if process.returncode == 0:
            print("Hydra exited normally.")
        else:
            print(f"Hydra exited with return code {process.returncode}.")

    except FileNotFoundError:
        print("[ERROR] Hydra binary could not be executed. Is it still installed?")
    except KeyboardInterrupt:
        print("\n[INTERRUPTED] Hydra execution stopped by user (Ctrl+C).")
        try:
            process.terminate()
        except Exception:
            pass
    except Exception as exc:
        print(f"[ERROR] An unexpected error occurred while running Hydra: {exc}")


# --------------------------------------------------------------------------
# Main menu / control flow
# --------------------------------------------------------------------------

def main_menu():
    while True:
        print_section("Main Menu")
        print("  1. Start a new Hydra attack session")
        print("  2. Re-run dependency checks")
        print("  3. About Orion")
        print("  4. Exit")

        choice = input("\nSelect an option: ").strip()

        if choice == "1":
            cfg = gather_inputs()
            cmd = build_hydra_command(cfg)
            if confirm_authorization():
                run_hydra(cmd)
            else:
                print("\nAuthorization not confirmed. Returning to main menu.")
            input("\nPress Enter to return to the main menu...")
        elif choice == "2":
            run_dependency_checks()
            input("\nPress Enter to return to the main menu...")
        elif choice == "3":
            show_about()
            input("\nPress Enter to return to the main menu...")
        elif choice == "4":
            print("\nThank you for using Orion. Stay ethical. Goodbye!")
            sys.exit(0)
        else:
            print("Invalid option, please try again.")


def show_about():
    print_section("About Orion")
    print(DESCRIPTION)
    print(f"\nCreated by: {AUTHOR}")
    print(f"Version: {VERSION}")
    print(f"Running on: {platform.system()} {platform.release()}")
    print(f"Termux environment: {'Yes' if is_termux() else 'No'}")
    print("\nOrion is a wrapper only. All brute-forcing logic is handled by")
    print("THC-Hydra itself. Orion simply automates command construction,")
    print("dependency checks, and real-time output display.")


def main():
    try:
        print_banner()
        run_dependency_checks()
        main_menu()
    except KeyboardInterrupt:
        print("\n\nOrion interrupted by user. Exiting safely.")
        sys.exit(0)


if __name__ == "__main__":
    main()
