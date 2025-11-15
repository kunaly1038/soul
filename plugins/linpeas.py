# Interactive plugin for LinPEAS (local privilege escalation enumerator)
# Comment: interactive LinPEAS helper plugin with download/upload/run functionality
# import os for path and filesystem operations
import os
# import shlex to safely quote/split shell strings
import shlex
# subprocess to spawn external commands (ssh, scp, run scripts)
import subprocess
# sys imported (kept for potential use)
import sys
# datetime to timestamp saved output files
from datetime import datetime
# urlretrieve to download raw script from github
from urllib.request import urlretrieve
# stat to manipulate file permission bits
import stat

# ensure output dir under project root (compute path to ../output)
OUTPUT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "output"))

# create output directory if it does not exist
os.makedirs(OUTPUT_DIR, exist_ok=True)

# metadata dict describing this plugin
metadata = {
    "name": "linpeas",
    "exe": "linpeas.sh",
    "category": "privilege_escalation",
    "description": "linPEAS helper: download, upload and run linpeas.sh"
}

# URL to the raw linpeas.sh script in the PEASS-ng repository
LINPEAS_RAW = "https://raw.githubusercontent.com/carlospolop/PEASS-ng/master/linPEAS/linpeas.sh"
LINPEAS_RAW_DOWNLOAD = "https://github.com/peass-ng/PEASS-ng/releases/latest/download/linpeas.sh"

# url = "https://github.com/peass-ng/PEASS-ng/tree/master/linPEAS"

# function to print a small banner for this plugin
def print_banner():
    # ANSI color for cyan
    CYAN = "\033[96m"
    # ANSI color for yellow
    YELLOW = "\033[93m"
    # ANSI reset code
    RESET = "\033[0m"
    # title text to show in banner
    title = "LINPEAS"
    # subtitle text to show in banner
    subtitle = "Download / Upload / Run linpeas.sh"
    
    # try to use pyfiglet for fancy ASCII art
    try:
        import pyfiglet
        art = pyfiglet.figlet_format(title, font="small")
        print(f"{CYAN}{art}{RESET}{YELLOW}{subtitle}{RESET}\n")
        
    # fallback to a simple banner if pyfiglet isn't available
    except Exception:
        print(f"{CYAN}== {title} =={RESET}\n{YELLOW}{subtitle}{RESET}\n")

# function to find candidate local linpeas script paths
def find_linpeas():
    # candidate paths to check for linpeas script
    candidates = [
        os.path.join(os.getcwd(), "linpeas.sh"),
        os.path.join(os.getcwd(), "linpeas"),
        os.path.join(os.path.expanduser("~"), "linpeas.sh"),
        "/usr/local/bin/linpeas.sh",
        "/usr/bin/linpeas.sh",
        "/opt/linpeas/linpeas.sh",
    ]
    
    # return only those candidates that exist as files
    found = [p for p in candidates if os.path.isfile(p)]
    return found

# download linpeas raw script to destination and make it executable
def download_linpeas(dest: str) -> bool:
    
    cmd = ["wget", LINPEAS_RAW_DOWNLOAD]
    
    # try/catch to handle download errors
    try:
        # if destination file exists, inform user and remove it
        if(os.path.exists(dest)):
            print(f"File {dest} already exists.")
            choice = input(f"Do you wnat to overwrite it? (y/n):")
            
            # if user want to donwload it and overwrite, remove existing file
            if choice == 'y':
                os.remove(dest)
                print("Downloading...")
                
                # ensure destination directory exists (use '.' if dirname is empty)
                os.makedirs(os.path.dirname(dest) or ".", exist_ok=True)
                
                # inform user about download
                print(f"Downloading linpeas to {dest} ...")
                
                # build wget command to download the file
                subprocess.call(cmd)
                
                # get current file mode
                st = os.stat(dest)
                
                # add executable bit to the file permissions
                os.chmod(dest, st.st_mode | stat.S_IEXEC)
                
                # success message
                print("Download complete.")
                return True
        return False
        
    
    # handle any exception and report failure
    except Exception as e:
        print(f"Download failed: {e}")
        return False

# upload local_path to remote via scp user@host:remote_path
def upload_linpeas(local_path: str, remote_user: str, remote_host: str, remote_path: str) -> bool:
    # build scp command list
    cmd = ["scp", local_path, f"{remote_user}@{remote_host}:{remote_path}"]
    
    # show the command being run
    print("Running:", " ".join(shlex.quote(x) for x in cmd))
    try:
        # run scp and return success status (0 == success)
        rc = subprocess.call(cmd)
        return rc == 0
    
    # print error on exception
    except Exception as e:
        print(f"SCP failed: {e}")
        return False

# run the linpeas script on a remote host via ssh and stream output
def run_remote(remote_user: str, remote_host: str, remote_path: str, use_sudo: bool):
    # build a remote shell command that ensures script is executable then runs it
    cmd_str = f"chmod +x {shlex.quote(remote_path)} && "
    
    # optionally run with sudo
    if use_sudo:
        cmd_str += f"sudo {shlex.quote(remote_path)}"
    else:
        cmd_str += shlex.quote(remote_path)
        
    # build the ssh invocation
    ssh_cmd = ["ssh", f"{remote_user}@{remote_host}", cmd_str]
    
    # display what will be executed
    print("Executing remote command:", " ".join(shlex.quote(x) for x in ssh_cmd))
    try:
        # spawn the ssh process and capture combined stdout/stderr
        proc = subprocess.Popen(ssh_cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
        
    # handle missing ssh binary
    except FileNotFoundError:
        print("ssh executable not found.")
        return None
    
    # container for output lines
    output_lines = []
    try:
        # read and print lines as they arrive
        if proc.stdout is not None:
            for line in proc.stdout:
                print(line, end="")
                output_lines.append(line)
        # wait for the process to finish
        proc.wait()
    # handle user interrupt
    except KeyboardInterrupt:
        proc.terminate()
        proc.wait()
        print("\nInterrupted by user.")
    # return the collected output as a string
    return "".join(output_lines)

# run a local linpeas script and stream output
def run_local(path: str, use_sudo: bool):
    # ensure the provided path exists
    if not os.path.isfile(path):
        print("File not found:", path)
        return None
    
    # default command is to execute the script directly
    cmd = [path]
    
    # if sudo requested, prefix the command
    if use_sudo:
        cmd = ["sudo", path]
        
    # show the command being executed
    print("Executing:", " ".join(shlex.quote(x) for x in cmd))
    try:
        # spawn the process and capture output
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
    
    # handle missing interpreter/executable
    except FileNotFoundError:
        print("Executable not found.")
        return None
    
    # collect streamed output
    output_lines = []
    try:
        # print each line as it arrives and store it
        if proc.stdout is not None:
            for line in proc.stdout:
                print(line, end="")
                output_lines.append(line)
                
        # wait for completion
        proc.wait()
        
    # handle KeyboardInterrupt gracefully
    except KeyboardInterrupt:
        proc.terminate()
        proc.wait()
        print("\nInterrupted by user.")
        
    # return the aggregated output
    return "".join(output_lines)

# main interactive menu for linpeas actions
def build_args():
    # print the plugin banner
    print_banner()
    # list of menu options presented to the user
    options = [
        "[1]. Download linpeas.sh (to ./linpeas.sh)",
        "[2]. Download to custom path",
        "[3]. Run detected linpeas locally",
        "[4]. Run detected linpeas with sudo (local)",
        "[5]. Upload linpeas to remote host (scp)",
        "[6]. Upload + run linpeas on remote host (scp -> ssh)",
        "[7]. Run linpeas already on remote host (ssh only)",
        "[8]. List detected linpeas paths",
        "[0]. Back to main menu"
    ]
    # loop until user chooses to go back
    while True:
        # show menu heading
        print("\nLinPEAS actions:")
        # print each option line
        for o in options:
            print(o)
        # prompt user for choice
        choice = input("\nEnter choice (0-8) or 'b' to go back: ").strip().lower()
        # handle back/exit choices
        if choice in ("0", "b", "back"):
            return None
        # validate numeric input
        if not choice.isdigit():
            print("Invalid input.")
            continue
        # convert choice to integer
        choice = int(choice)

        # option 1: download to ./linpeas.sh
        if choice == 1:
            dest = os.path.join(os.getcwd(), "linpeas.sh")
            ok = download_linpeas(dest)
            if ok:
                print("Saved at", dest)
                return False
                
        # option 2: download to custom path
        elif choice == 2:
            dest = input("Enter destination path: ").strip()
            if not dest:
                print("Invalid path.")
                continue
            ok = download_linpeas(dest)
            if ok:
                print("Saved at", dest)
                
        # options 3 and 4: run local script (with or without sudo)
        elif choice == 3 or choice == 4:
            # discover local scripts
            scripts = find_linpeas()
            if not scripts:
                print("No linpeas found locally. Download first (option 1/2).")
                continue
            
            # auto-select if only one found
            if len(scripts) == 1:
                path = scripts[0]
            else:
                # show list and ask user to pick one
                for i, p in enumerate(scripts, 1):
                    print(f"[{i}] {p}")
                sel = input("Select script number to run: ").strip()
                if not sel.isdigit() or not (1 <= int(sel) <= len(scripts)):
                    print("Invalid selection.")
                    continue
                path = scripts[int(sel) - 1]
                
            # determine sudo usage based on choice
            use_sudo = (choice == 4)
            
            # run locally and collect output
            out = run_local(path, use_sudo)
            if out is None:
                continue
            
            # ask whether to save the output
            save = input("Save output? (y/n): ").strip().lower()
            
            if save == "y":
                # build filename with timestamp
                fname = f"linpeas_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
                full = os.path.join(OUTPUT_DIR, fname)
                
                # write output to file
                with open(full, "w", encoding="utf-8", errors="replace") as f:
                    f.write(out or "")
                print("Saved to", full)
                
        # options 5 and 6: upload (and optionally run) on remote host
        elif choice == 5 or choice == 6:
            # ensure local script exists or offer to download
            scripts = find_linpeas()
            if not scripts:
                dl = input("No local linpeas found — download now? (y/n): ").strip().lower()
                if dl != "y":
                    continue
                dest = os.path.join(os.getcwd(), "linpeas.sh")
                if not download_linpeas(dest):
                    continue
                local_path = dest
            else:
                # select local script if multiple
                if len(scripts) == 1:
                    local_path = scripts[0]
                else:
                    for i, p in enumerate(scripts, 1):
                        print(f"[{i}] {p}")
                    sel = input("Select local script number to upload: ").strip()
                    if not sel.isdigit() or not (1 <= int(sel) <= len(scripts)):
                        print("Invalid selection.")
                        continue
                    local_path = scripts[int(sel) - 1]
            # gather remote connection details
            remote_user = input("Remote user: ").strip()
            remote_host = input("Remote host/IP: ").strip()
            remote_path = input("Remote path (e.g. /tmp/linpeas.sh): ").strip()
            # validate remote info
            if not remote_user or not remote_host or not remote_path:
                print("Missing remote info.")
                continue
            # perform upload and check result
            ok = upload_linpeas(local_path, remote_user, remote_host, remote_path)
            if not ok:
                print("Upload failed.")
                continue
            print("Upload succeeded.")
            # if requested, run remotely after upload
            if choice == 6:
                use_sudo = input("Run on remote with sudo? (y/n): ").strip().lower() == "y"
                out = run_remote(remote_user, remote_host, remote_path, use_sudo)
                if out is None:
                    continue
                # ask whether to save remote output
                save = input("Save remote output? (y/n): ").strip().lower()
                if save == "y":
                    fname = f"linpeas_remote_{remote_host}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
                    full = os.path.join(OUTPUT_DIR, fname)
                    with open(full, "w", encoding="utf-8", errors="replace") as f:
                        f.write(out or "")
                    print("Saved to", full)
        # option 7: run linpeas already present on remote host
        elif choice == 7:
            # get remote details
            remote_user = input("Remote user: ").strip()
            remote_host = input("Remote host/IP: ").strip()
            remote_path = input("Remote path to script (e.g. /tmp/linpeas.sh): ").strip()
            # validate inputs
            if not remote_user or not remote_host or not remote_path:
                print("Missing remote info.")
                continue
            # ask if should run with sudo
            use_sudo = input("Run on remote with sudo? (y/n): ").strip().lower() == "y"
            # execute and collect output
            out = run_remote(remote_user, remote_host, remote_path, use_sudo)
            if out is None:
                continue
            # prompt to save output
            save = input("Save remote output? (y/n): ").strip().lower()
            if save == "y":
                fname = f"linpeas_remote_{remote_host}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
                full = os.path.join(OUTPUT_DIR, fname)
                with open(full, "w", encoding="utf-8", errors="replace") as f:
                    f.write(out or "")
                print("Saved to", full)
        # option 8: list detected local linpeas paths
        elif choice == 8:
            scripts = find_linpeas()
            if not scripts:
                print("No local linpeas found.")
            else:
                print("Detected linpeas paths:")
                for p in scripts:
                    print(p)
        # invalid choice handler
        else:
            print("Invalid choice.")