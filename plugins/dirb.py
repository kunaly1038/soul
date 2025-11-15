# Auto-generated interactive plugin for Dirb (complete)
# Comment: import os for filesystem and path operations
import os
# Comment: import shlex to safely split user-provided option strings
import shlex
# Comment: import subprocess to spawn dirb and capture output
import subprocess
# Comment: import sys for parity / potential future use
import sys
# Comment: import datetime to timestamp saved result files
from datetime import datetime

# Comment: ensure output dir under project root (kali-hacking-framework/output)
OUTPUT_DIR = os.path.join(os.getcwd(), "output")

# Comment: metadata describing this plugin and the dirb executable
metadata = {
    'name': 'web_dirb',
    'exe': 'dirb',
    'category': 'web',
    'description': 'Dirb directory scanner for web applications'
}

# Comment: print a colored banner/header for the plugin
def print_banner():
    # Comment: ANSI cyan color code
    CYAN = "\033[96m"
    # Comment: ANSI yellow color code
    YELLOW = "\033[93m"
    # Comment: ANSI reset escape code
    RESET = "\033[0m"
    # Comment: title text for banner
    title = "DIRB"
    # Comment: subtitle text for banner
    subtitle = "Web directory brute forcer - Interactive plugin"
    # Comment: try to render ASCII art if pyfiglet is installed
    try:
        # Comment: import pyfiglet dynamically to avoid hard dependency
        import pyfiglet
        # Comment: render title in small font
        art = pyfiglet.figlet_format(title, font="small")
        # Comment: print ASCII art and subtitle with colors
        print(f"{CYAN}{art}{RESET}{YELLOW}{subtitle}{RESET}\n")
    # Comment: fallback if pyfiglet is not available
    except Exception:
        # Comment: simple boxed banner fallback
        banner = (
            "##########################\n"
            f"#   {title.center(18)}   #\n"
            "##########################\n"
            f"{subtitle}\n"
        )
        # Comment: print fallback banner with cyan color
        print(f"{CYAN}{banner}{RESET}")

# Comment: search common locations and return a sorted list of wordlist file paths
def find_wordlists():
    # Comment: candidate directories to scan for wordlists
    candidate_dirs = [
        "/usr/share/wordlists",
        "/usr/share/dirb",
        "/usr/share/dirb/wordlists",
        "/usr/share/seclists/Discovery/Web-Content",
        os.path.expanduser("~/.wordlists"),
        os.getcwd()
    ]
    # Comment: list to collect found file paths
    found = []
    # Comment: set to avoid duplicate entries
    seen = set()
    # Comment: iterate over candidate directories
    for d in candidate_dirs:
        # Comment: skip directory if it doesn't exist
        if not os.path.isdir(d):
            continue
        # Comment: walk directory tree to find files
        for root, _, files in os.walk(d):
            # Comment: inspect each filename found
            for fn in files:
                # Comment: consider common wordlist extensions or extensionless files
                if fn.lower().endswith((".txt", ".lst", ".dic", ".wordlist")) or "." not in fn:
                    # Comment: build absolute path for the file
                    path = os.path.join(root, fn)
                    # Comment: add path if not already recorded
                    if path not in seen:
                        seen.add(path)
                        found.append(path)
    # Comment: sort found paths for deterministic ordering
    found.sort()
    # Comment: return the sorted list of wordlists
    return found

# Comment: display discovered wordlists to the user and wait for confirmation
def show_wordlists():
    # Comment: retrieve candidate wordlists
    lists = find_wordlists()
    # Comment: if none found inform the user and pause
    if not lists:
        print("No wordlists found in common locations.")
        input("Press Enter to return to the menu...")
        return
    # Comment: print header before listing
    print("\nDetected wordlists:")
    # Comment: enumerate and print each wordlist path with index
    for i, p in enumerate(lists, 1):
        print(f"[{i}] {p}")
    # Comment: additional instruction for the user
    print("\nYou can copy a path or note the number to use it in option 2.")
    # Comment: wait for user acknowledgement before returning
    input("Press Enter to return to the menu...")

# Comment: interactive loop presenting dirb scan options and handling runs
def build_args():
    # Comment: docstring describing interactive behavior
    """
    Interactive loop for selecting/running dirb scans.
    - 0 / b -> go back to parent menu (returns None)
    - After a run finishes you can repeat it, choose another scan, or go back.
    """
    # Comment: print decorative banner for plugin
    print_banner()

    # Comment: available menu options
    options = [
        "[1]. Default scan (common wordlist)",
        "[2]. Scan with custom wordlist",
        "[3]. Scan with extensions (e.g. .php,.html)",
        "[4]. Custom dirb options",
        "[5]. Show wordlist paths",
        "[0]. Back to main menu"
    ]

    # Comment: main menu loop
    while True:
        # Comment: prompt header
        print("\nSelect the scan you want to run:")
        # Comment: print each available option
        for tool in options:
            print(tool)

        # Comment: read and normalize user choice
        choice_raw = input("\nEnter choice (0-5) or 'b' to go back: ").strip().lower()
        # Comment: handle back/exit commands
        if choice_raw in ("0", "b", "back"):
            return None
        # Comment: validate numeric input for menu selection
        try:
            choice = int(choice_raw)
        except ValueError:
            # Comment: inform user of invalid input and restart loop
            print("Please enter a valid number (0-5) or 'b' to go back.")
            continue

        # Comment: show wordlists if user selected that option
        if choice == 5:
            show_wordlists()
            continue

        # Comment: build the actual dirb command based on chosen option
        cmd = runCmd(choice)
        # Comment: if runCmd returned None, restart menu
        if not cmd:
            continue

        # Comment: run / repeat loop for the selected scan command
        while True:
            # Comment: attempt to start the dirb subprocess
            try:
                proc = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    bufsize=1
                )
            # Comment: handle missing executable case gracefully
            except FileNotFoundError:
                print(f"Executable not found: {cmd[0]}")
                break

            # Comment: collect output lines for optional saving
            output_lines = []
            # Comment: stream output lines live to terminal
            try:
                # Comment: ensure stdout is present
                if proc.stdout is not None:
                    # Comment: iterate over stdout lines as they are produced
                    for line in proc.stdout:
                        # Comment: print line without adding extra newline
                        print(line, end="")
                        # Comment: store line for potential saving
                        output_lines.append(line)
                # Comment: wait for the process to finish execution
                proc.wait()
            # Comment: handle user interrupt (Ctrl-C)
            except KeyboardInterrupt:
                proc.terminate()
                proc.wait()
                print("\nScan interrupted by user.")

            # Comment: aggregate captured output into a single string
            result_stdout = "".join(output_lines)

            # Comment: ask user whether to save the run output to file
            save_choice = input("Do you want to save the results? (y/n): ").strip().lower()
            # Comment: if user opts to save, write to OUTPUT_DIR with timestamped default name
            if save_choice == 'y':
                # Comment: create output directory if absent
                os.makedirs(OUTPUT_DIR, exist_ok=True)
                # Comment: default filename containing timestamp
                default_name = f"dirb_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
                # Comment: allow user to override the filename
                filename = input(f"Enter filename to save results [{default_name}]: ").strip()
                # Comment: fallback to default if user provided no filename
                if not filename:
                    filename = default_name
                # Comment: build full path for saving results
                fullpath = os.path.join(OUTPUT_DIR, filename)
                try:
                    # Comment: open file and write captured output
                    with open(fullpath, "w", encoding="utf-8", errors="replace") as f:
                        if result_stdout:
                            f.write(result_stdout)
                    # Comment: notify user where results were saved
                    print(f"Results saved to {fullpath}")
                # Comment: handle file write error gracefully
                except OSError as e:
                    print(f"Failed to save results: {e}")
            else:
                # Comment: user chose not to save output
                print("Results not saved.")

            # Comment: prompt user for next action after run completes
            next_action = input("\nWhat next? [r]epeat, [s]elect another scan, [b]ack to main menu: ").strip().lower()
            # Comment: if user requests repeat, continue inner loop to re-run same command
            if next_action in ('r', 'repeat'):
                continue
            # Comment: if user wants to select another scan, break inner loop and return to menu
            if next_action in ('s', 'select', 'another'):
                break
            # Comment: if user wants to go back to main menu, exit plugin
            if next_action in ('b', 'back', '0'):
                return None
            # Comment: fallback invalid input handling
            print("Invalid choice, returning to scan menu.")
            # Comment: break to return to outer menu loop
            break

# Comment: construct dirb command list for the chosen scan_number
def runCmd(scan_number):
    # Comment: get configured executable name from metadata, default to 'dirb'
    exe = metadata.get('exe', 'dirb')
    # Comment: handle default scan using common wordlist
    if scan_number == 1:
        # Comment: ask for target URL
        target = input("Enter target URL (e.g. http://example.com): ").strip()
        # Comment: args list for default scan (dirb target uses built-in or default wordlist)
        args = [target]
    # Comment: handle custom wordlist scan
    elif scan_number == 2:
        # Comment: prompt for target URL
        target = input("Enter target URL: ").strip()
        # Comment: prompt for wordlist path (optional)
        wordlist = input("Enter full path to wordlist (or leave empty for default): ").strip()
        # Comment: if provided, include wordlist in args
        if wordlist:
            args = [target, wordlist]
        else:
            args = [target]
    # Comment: handle extensions option (pass -X exts to dirb)
    elif scan_number == 3:
        # Comment: prompt for target URL
        target = input("Enter target URL: ").strip()
        # Comment: prompt for comma separated extensions (without leading dots)
        exts = input("Enter comma separated extensions (e.g. php,html,asp): ").strip()
        # Comment: include -X option if extensions provided
        if exts:
            args = ["-X", exts, target]
        else:
            args = [target]
    # Comment: allow user to provide custom dirb options/arguments
    elif scan_number == 4:
        # Comment: prompt for a raw custom options string
        custom = input("Enter custom dirb options and args (e.g. -r -S http://example.com /path/to/wordlist): ").strip()
        # Comment: split the custom string safely into argv list
        args = shlex.split(custom) if custom else []
    # Comment: invalid selection handling
    else:
        print("Invalid scan number selected.")
        return None

    # Comment: if no args constructed, cancel this selection
    if not args:
        print("No target/options provided, cancelling this selection.")
        return None

    # Comment: assemble final command starting with executable
    cmd = [exe] + args
    # Comment: show the exact command to be executed for user confirmation
    print(f"Executing command: {' '.join(shlex.quote(x) for x in cmd)}")
    # Comment: return the command list to caller
    return cmd