# Auto-generated interactive plugin for Nmap (port-focused)
# import os for filesystem and path operations
import os
# import shlex to safely split user-provided option strings
import shlex
# import subprocess to spawn nmap and capture output
import subprocess
# import sys for parity / potential future use
import sys
# import datetime to timestamp saved result files
from datetime import datetime

# ensure output dir under project root (kali-hacking-framework/output)
OUTPUT_DIR = os.path.join(os.getcwd(), "output")


# metadata dictionary describing this plugin and the nmap executable
metadata = {
    'name': 'nmap',
    'exe': 'nmap',
    'category': 'port_scanning',
    'description': 'Nmap network scanner'
}

# print a colored banner/header for the plugin
def print_banner():
    # ANSI cyan color code
    CYAN = "\033[96m"
    # ANSI yellow color code
    YELLOW = "\033[93m"
    # ANSI reset escape code
    RESET = "\033[0m"
    # title text for banner
    title = "NMAP"
    # subtitle text for banner
    subtitle = "Port scanner - Interactive plugin"
    # try to render ASCII art if pyfiglet is installed
    
    try:
        # import pyfiglet dynamically to avoid hard dependency
        import pyfiglet
        
        # render title in small font
        art = pyfiglet.figlet_format(title, font="small")
        
        # print ASCII art and subtitle with colors
        print(f"{CYAN}{art}{RESET}{YELLOW}{subtitle}{RESET}\n")
        
    # fallback if pyfiglet is not available
    except Exception:
        # simple boxed banner fallback
        banner = (
            "##########################\n"
            f"#   {title.center(18)}   #\n"
            "##########################\n"
            f"{subtitle}\n"
        )
        
        # print fallback banner with cyan color
        print(f"{CYAN}{banner}{RESET}")

# interactive loop presenting nmap scan options and handling runs
def build_args():
    docstring = """
    Interactive loop for selecting/running nmap scans.
    - 0 / b -> go back to parent menu (returns None)
    - After a run finishes you can repeat it, choose another scan, or go back.
    """
    # print decorative banner for plugin
    print_banner()

    # available menu options for nmap scans
    options = [
        "[1]. Basic scan (SYN) - top 1000 ports",
        "[2]. Full port scan (1-65535)",
        "[3]. UDP scan",
        "[4]. Service version detection (-sV)",
        "[5]. Aggressive scan (-A)",
        "[6]. Ping scan (-sn) - host discovery",
        "[7]. Custom nmap command",
        "[8]. Comprehensive scan (sv -p- -A)",
        "[0]. Back to main menu"
    ]

    # main menu loop
    while True:
        # prompt header
        print("\nSelect the nmap scan you want to run:")
        
        # print each available option
        for tool in options:
            print(tool)

        # read and normalize user choice
        choice_raw = input("\nEnter choice (0-7) or 'b' to go back: ").strip().lower()
        
        # handle back/exit commands
        if choice_raw in ("0", "b", "back"):
            return None
        
        # validate numeric input for menu selection
        try:
            choice = int(choice_raw)
        except ValueError:
            # inform user of invalid input and restart loop
            print("Please enter a valid number (0-7) or 'b' to go back.")
            continue

        # build the actual nmap command based on chosen option
        cmd = runCmd(choice)
        
        # if runCmd returned None, restart menu
        if not cmd:
            continue

        # run / repeat loop for the selected scan command
        while True:
            # attempt to start the nmap subprocess
            try:
                proc = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    bufsize=1
                )
            # handle missing executable case gracefully
            except FileNotFoundError:
                print(f"Executable not found: {cmd[0]}")
                break

            # collect output lines for optional saving
            output_lines = []
            # stream output lines live to terminal
            try:
                # ensure stdout is present
                if proc.stdout is not None:
                    # iterate over stdout lines as they are produced
                    for line in proc.stdout:
                        # print line without adding extra newline
                        print(line, end="")
                        
                        # store line for potential saving
                        output_lines.append(line)
                        
                # wait for the process to finish execution
                proc.wait()
                
            # handle user interrupt (Ctrl-C)
            except KeyboardInterrupt:
                proc.terminate()
                proc.wait()
                print("\nScan interrupted by user.")

            # aggregate captured output into a single string
            result_stdout = "".join(output_lines)

            # ask user whether to save the run output to file
            save_choice = input("Do you want to save the results? (y/n): ").strip().lower()
            
            # if user opts to save, write to OUTPUT_DIR with timestamped default name
            if save_choice == 'y':
                # create output directory if absent
                os.makedirs(OUTPUT_DIR, exist_ok=True)
                
                # default filename containing timestamp
                default_name = f"nmap_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
                
                # allow user to override the filename
                filename = input(f"Enter filename to save results [{default_name}]: ").strip()
                
                # fallback to default if user provided no filename
                if not filename:
                    filename = default_name
                    
                # build full path for saving results
                fullpath = os.path.join(OUTPUT_DIR, filename)
                try:
                    # open file and write captured output
                    with open(fullpath, "w", encoding="utf-8", errors="replace") as f:
                        if result_stdout:
                            f.write(result_stdout)
                            
                    # notify user where results were saved
                    print(f"Results saved to {fullpath}")
                    
                # handle file write error gracefully
                except OSError as e:
                    print(f"Failed to save results: {e}")
            else:
                # user chose not to save output
                print("Results not saved.")

            # prompt user for next action after run completes
            next_action = input("\nWhat next? [r]epeat, [s]elect another scan, [b]ack to main menu: ").strip().lower()
            
            # if user requests repeat, continue inner loop to re-run same command
            if next_action in ('r', 'repeat'):
                continue
            
            # if user wants to select another scan, break inner loop and return to menu
            if next_action in ('s', 'select', 'another'):
                break
            
            # if user wants to go back to main menu, exit plugin
            if next_action in ('b', 'back', '0'):
                return None
            
            # fallback invalid input handling
            print("Invalid choice, returning to scan menu.")
            # break to return to outer menu loop
            break

# construct nmap command list for the chosen scan_number
def runCmd(scan_number):
    # get configured executable name from metadata, default to 'nmap'
    exe = metadata.get('exe', 'nmap')

    # handle basic SYN scan of top 1000 ports
    if scan_number == 1:
        # prompt user for target host/IP/CIDR
        target = input("Enter target (host, IP, or CIDR): ").strip()
        
        # validate that target was provided
        if not target:
            print("No target provided.")
            return None
        
        # build args list for basic SYN scan
        args = ["-sS", target]
        
    # handle full port scan from 1 to 65535
    elif scan_number == 2:
        # prompt user for target host/IP/CIDR
        target = input("Enter target (host, IP, or CIDR): ").strip()
        
        # validate that target was provided
        if not target:
            print("No target provided.")
            return None
        
        # build args list with full port range
        args = ["-sS", "-p", "1-65535", target]
        
    # handle UDP port scan
    elif scan_number == 3:
        # prompt user for target host/IP/CIDR
        target = input("Enter target (host, IP, or CIDR): ").strip()
        
        # validate that target was provided
        if not target:
            print("No target provided.")
            return None
        
        # build args list for UDP scan
        args = ["-sU", target]
    # handle service/version detection scan
    elif scan_number == 4:
        # prompt user for target host/IP/CIDR
        target = input("Enter target (host, IP, or CIDR): ").strip()
        
        # validate that target was provided
        if not target:
            print("No target provided.")
            return None
        
        # build args list with service version detection
        args = ["-sS", "-sV", target]
        
    # handle aggressive scan (OS detection, scripts, timing, version detection)
    elif scan_number == 5:
        # prompt user for target host/IP/CIDR
        target = input("Enter target (host, IP, or CIDR): ").strip()
        
        # validate that target was provided
        if not target:
            print("No target provided.")
            return None
        
        # build args list for aggressive scan
        args = ["-A", target]
        
    # handle ping scan for host discovery
    elif scan_number == 6:
        # prompt user for target host/IP/CIDR/network
        target = input("Enter target (host, IP, CIDR, or network): ").strip()
        
        # validate that target was provided
        if not target:
            print("No target provided.")
            return None
        
        # build args list for ping scan (no port scan)
        args = ["-sn", target]
        
    # handle custom nmap command provided raw by user
    elif scan_number == 7:
        # prompt for custom nmap options and target
        custom = input("Enter custom nmap options and target (e.g. -sS -p 80,443 -sV example.com): ").strip()
        
        # split the custom string safely into argv list
        args = shlex.split(custom) if custom else []
        
    # handle custom nmap command provided raw by user
    elif scan_number == 8:
        # prompt user for target host/IP/CIDR
        target = input("Enter target (host, IP, or CIDR): ").strip()
        
        # validate that target was provided
        if not target:
            print("No target provided.")
            return None
        
        # build args list with full pordt range
        print(f"Running the: nmap -sV -p- -A {target}")
        args = ["-sV", "-p-", "-A", target]
        # print(args)?
        
    # invalid selection handling
    else:
        print("Invalid scan number selected.")
        return None

    # if no args constructed, cancel this selection
    if not args:
        print("No options/target provided, cancelling this selection.")
        return None

    # assemble final command starting with executable
    cmd = [exe] + args
    
    # show the exact command to be executed for user confirmation
    print(f"Executing command: {' '.join(shlex.quote(x) for x in cmd)}")
    
    # return the command list to caller
    return cmd