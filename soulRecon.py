import os
from plugins import nmap
from plugins import gobuster
from plugins import dirb
import shlex
import sys
import importlib
import subprocess
from typing import Optional

# enable readline for line-editing, arrow keys and history
try:
    import readline
    readline.parse_and_bind("tab: complete")
    histfile = os.path.expanduser("~/.soulrecon_history")
    try:
        readline.read_history_file(histfile)
    except FileNotFoundError:
        pass
    import atexit
    atexit.register(lambda: readline.write_history_file(histfile))
except Exception:
    # if missing on some systems, install: sudo apt install -y python3-readline
    pass

# small utility to print a colorful banner
def print_banner():
    CYAN = "\033[96m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RESET = "\033[0m"
    title = "KALI FRAMEWORK"
    subtitle = "Recon & Scanning Toolkit"
    try:
        import pyfiglet
        art = pyfiglet.figlet_format(title, font="slant")
        print(f"{CYAN}{art}{RESET}{YELLOW}{subtitle}{RESET}\n")
    except Exception:
        # fallback simple banner
        banner = (
            "#############################################\n"
            f"#   {title.center(37)}   #\n"
            "#############################################\n"
            f"{subtitle}\n"
        )
        print(f"{CYAN}{banner}{RESET}") 

def load_plugin(mod_name: str):
    """Import a plugin module from plugins.<mod_name> or return None."""
    try:
        return importlib.import_module(f"plugins.{mod_name}")
    except ModuleNotFoundError:
        return None

def run_plugin_by_module(mod):
    """Call a plugin's interactive entry if present, otherwise try reasonable fallbacks."""
    if mod is None:
        return False
    # prefer build_args (interactive) if available
    for fn in ("build_args", "main", "run", "cli"):
        if hasattr(mod, fn):
            try:
                getattr(mod, fn)()
                return True
            except Exception as e:
                print(f"Error running {mod.__name__}.{fn}: {e}")
                return False
    # fallback to metadata exe if present
    exe = None
    if hasattr(mod, "metadata") and isinstance(mod.metadata, dict):
        exe = mod.metadata.get("exe") or mod.metadata.get("name")
    if exe:
        try:
            subprocess.run([exe])
            return True
        except FileNotFoundError:
            print(f"Executable not found: {exe}")
            return False
    return False

def selectTool(tool_number):
    """
    Attempt to import and call corresponding plugin for each menu option.
    Falls back to os.system with the tool name when a plugin is not available.
    """
    mapping = {
        1: "nmap",   # Nmap plugin
        2: "dirb",    # Dirb plugin (interactive)
        3: "gobuster",    # gobuster plugin/module if present
        4: "john",        # john (may be external)
        5: "linpeas",     # linpeas plugin or external script
        6: "burpsuite",   # burpsuite external
        7: "hydra",       # hydra plugin/executable
        8: "nikto",       # nikto plugin/executable
        9: "sqlmap",      # sqlmap plugin/executable
        10: "maltego",    # maltego external
    }

    if tool_number == 0:
        return

    mod_name = mapping.get(tool_number)
    if not mod_name:
        print("Invalid tool number selected.")
        return

    # If it's the already-imported nmap plugin, call directly for clarity
    # if mod_name == "nmap":
    #     try:
    #         nmap.build_args()
    #         return
    #     except Exception as e:
    #         print(f"Error running nmap.build_args(): {e}")
    #         return

    mod = load_plugin(mod_name)
    if mod:
        ok = run_plugin_by_module(mod)
        if ok:
            return

    # plugin not found or failed — try to run the executable name via os.system
    exe_name = mod_name  # default executable name
    if mod and hasattr(mod, "metadata") and isinstance(mod.metadata, dict):
        exe_name = mod.metadata.get("exe", exe_name)
    print(f"Plugin '{mod_name}' not available or failed — attempting to run the executable '{exe_name}' via shell.")
    try:
        os.system(exe_name)
    except Exception as e:
        print(f"Failed to run {exe_name}: {e}")

def showTools():
    tools = [
        "[1]. Nmap - Network Mapper",
        "[2]. DirB - Directory/File Brute Forcer",
        "[3]. Gobuster - Directory/File Brute Forcer",
        "[4]. John the Ripper - Password Cracker",
        "[5]. LinPEAS - Linux Privilege Escalation Script",
        "[6]. Burp Suite - Web Vulnerability Scanner",
        "[7]. Hydra - Network Logon Cracker",
        "[8]. Nikto - Web Server Scanner",
        "[9]. SQLmap - Automated SQL Injection Tool",
        "[10]. Maltego - Open-Source Intelligence and Forensics",
        "[0]. Exit"
    ]
    
    print("\nAvailable Hacking Tools in Kali Linux:")
    for tool in tools:
        print(tool)
    try:
        choice = int(input("\nSelect a tool by entering its number (0-10): ").strip())
    except ValueError:
        print("Please enter a valid number.")
        return None
    return choice
        
if __name__ == "__main__":
    print_banner()
    while True:
        choice = showTools()
        if choice is None:
            continue
        if choice == 0:
            print("Exiting.")
            break
        try:
            selectTool(choice)
        except KeyboardInterrupt:
            print("\nInterrupted by user.")
        except Exception as e:
            print(f"Error running tool: {e}")
        # ask whether to continue
        cont = input("\nDo you want to continue? (y/n): ").strip().lower()
        if cont not in ("y", "yes"):
            print("Exiting.")
            break