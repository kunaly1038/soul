# Interactive plugin for Hydra (network logon cracker)
# import os for filesystem & path operations
import os
# import shlex to safely split and quote shell-like strings
import shlex
# import subprocess to spawn external processes and capture output
import subprocess
# import sys for potential future use (kept for parity with other plugins)
import sys
# import datetime to timestamp saved result files
from datetime import datetime

# ensure output directory path under project root for saved results
OUTPUT_DIR = os.path.join(os.getcwd(), "output")

# metadata dictionary describing this plugin (name, executable, category, description)
metadata = {
    "name": "hydra",
    "exe": "hydra",
    "category": "bruteforce",
    "description": "Hydra network logon cracker (interactive)"
}

# function to print a colored ASCII banner for the plugin
def print_banner():
    # ANSI color code for cyan
    CYAN = "\033[96m"
    # ANSI color code for yellow
    YELLOW = "\033[93m"
    # ANSI escape code to reset colors
    RESET = "\033[0m"
    # title text shown in banner
    title = "HYDRA"
    # subtitle text shown below ASCII art
    subtitle = "Network logon cracker - Interactive plugin"
    # try to import pyfiglet to render ASCII art (optional)
    try:
        import pyfiglet
        # render title with pyfiglet
        art = pyfiglet.figlet_format(title, font="small")
        # print the rendered ASCII art with colors and subtitle
        print(f"{CYAN}{art}{RESET}{YELLOW}{subtitle}{RESET}\n")
    # fallback if pyfiglet is not installed or errors
    except Exception:
        # simple ASCII banner string fallback
        banner = (
            "##########################\n"
            f"#   {title.center(18)}   #\n"
            "##########################\n"
            f"{subtitle}\n"
        )
        # print the fallback banner with cyan color
        print(f"{CYAN}{banner}{RESET}")

# function to search common directories for candidate wordlists
def find_wordlists():
    # list of directories to search for wordlists
    candidate_dirs = [
        "/usr/share/wordlists",
        "/usr/share/dirb",
        "/usr/share/seclists/Passwords",
        os.path.expanduser("~/.wordlists"),
        os.getcwd()
    ]
    # initialize result list
    found = []
    # set to avoid duplicates
    seen = set()
    # iterate through candidate directories
    for d in candidate_dirs:
        # skip non-existent directories
        if not os.path.isdir(d):
            continue
        # walk directory tree
        for root, _, files in os.walk(d):
            # iterate files in each directory
            for fn in files:
                # filter by common wordlist extensions or files without an extension
                if fn.lower().endswith((".txt", ".lst", ".pw", ".passwords")) or "." not in fn:
                    # build absolute path to file
                    path = os.path.join(root, fn)
                    # add to results if not already seen
                    if path not in seen:
                        seen.add(path)
                        found.append(path)
    # sort the found list for consistent ordering
    found.sort()
    # return found wordlist paths
    return found

# simple helper to print detected wordlists and wait for user acknowledgement
def show_wordlists():
    # get discovered wordlists
    lists = find_wordlists()
    # if none found, inform user
    if not lists:
        print("No wordlists found in common locations.")
        input("Press Enter to return to the menu...")
        return
    # print header
    print("\nDetected wordlists:")
    # enumerate and print each found path
    for i, p in enumerate(lists, 1):
        print(f"[{i}] {p}")
    # pause so user can read the list
    input("Press Enter to return to the menu...")

# main interactive menu loop for hydra plugin
def build_args():
    # docstring describing available options
    """
    Interactive loop for running hydra attacks.
    Options:
      1. SSH
      2. FTP
      3. SMB
      4. HTTP-form (simple helper)
      5. Custom hydra command
      6. Show wordlist paths
      0. Back
    """
    # print the plugin banner
    print_banner()
    # list of menu option strings
    options = [
        "[1]. SSH",
        "[2]. FTP",
        "[3]. SMB",
        "[4]. HTTP-form (basic)",
        "[5]. Custom hydra command",
        "[6]. Show wordlist paths",
        "[0]. Back to main menu"
    ]

    # loop until user exits the menu
    while True:
        # prompt header
        print("\nSelect service to target:")
        # print each option line
        for o in options:
            print(o)
        # read raw user input for choice
        choice_raw = input("\nEnter choice (0-6) or 'b' to go back: ").strip().lower()
        # handle back/exit choices
        if choice_raw in ("0", "b", "back"):
            return None
        # try to convert input to integer
        try:
            choice = int(choice_raw)
        except ValueError:
            # invalid numeric input handling
            print("Invalid choice.")
            continue

        # if user selected show wordlists, display them and continue loop
        if choice == 6:
            show_wordlists()
            continue

        # build command based on selected service
        cmd = runCmd(choice)
        # if runCmd returned None (invalid/aborted), restart menu
        if not cmd:
            continue

        # execute the built command and stream output
        while True:
            # try to spawn subprocess for the command
            try:
                proc = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    bufsize=1
                )
            # handle missing executable on system PATH
            except FileNotFoundError:
                print(f"Executable not found: {cmd[0]}")
                break

            # list to accumulate output lines
            output_lines = []
            try:
                # if subprocess has stdout, iterate lines as they arrive
                if proc.stdout is not None:
                    for line in proc.stdout:
                        # print live to console without adding extra newline
                        print(line, end="")
                        # store line for potential saving later
                        output_lines.append(line)
                # wait for process to finish completely
                proc.wait()
            # allow user to interrupt run with Ctrl-C
            except KeyboardInterrupt:
                proc.terminate()
                proc.wait()
                print("\nAttack interrupted by user.")

            # join captured output into single string
            result_stdout = "".join(output_lines)

            # prompt whether to save captured output to file
            save_choice = input("\nDo you want to save the results? (y/n): ").strip().lower()
            # if user chooses to save, write to output directory
            if save_choice == "y":
                # ensure output directory exists
                os.makedirs(OUTPUT_DIR, exist_ok=True)
                # default filename with timestamp
                default_name = f"hydra_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
                # allow user to override filename
                filename = input(f"Enter filename to save results [{default_name}]: ").strip()
                # if no filename entered, use default
                if not filename:
                    filename = default_name
                # build full path to output file
                fullpath = os.path.join(OUTPUT_DIR, filename)
                try:
                    # open file and write captured output
                    with open(fullpath, "w", encoding="utf-8", errors="replace") as f:
                        if result_stdout:
                            f.write(result_stdout)
                    # inform user of saved location
                    print(f"Results saved to {fullpath}")
                # handle file write errors gracefully
                except OSError as e:
                    print(f"Failed to save results: {e}")
            else:
                # user chose not to save
                print("Results not saved.")

            # prompt user for next action after run completes
            next_action = input("\nWhat next? [r]epeat, [s]elect another service, [b]ack to main menu: ").strip().lower()
            # if repeat, continue inner loop to run same command again
            if next_action in ("r", "repeat"):
                continue
            # if select another, break inner loop and return to service menu
            if next_action in ("s", "select", "another"):
                break
            # if back, exit plugin
            if next_action in ("b", "back", "0"):
                return None
            # default fallback: break to menu
            break

# function to build hydra command arguments based on chosen service
def runCmd(choice):
    # pick executable name from metadata (default 'hydra')
    exe = metadata.get("exe", "hydra")

    # helper to resolve a numeric wordlist selection into a file path
    def resolve_wordlist(w):
        # if empty input, return empty string
        if not w:
            return ""
        # if user provided a number, map to find_wordlists() results
        if w.isdigit():
            lists = find_wordlists()
            idx = int(w) - 1
            if 0 <= idx < len(lists):
                return lists[idx]
            # fallback empty if index invalid
            return ""
        # otherwise return the provided string as-is
        return w

    # choice 1: SSH brute force configuration
    if choice == 1:  # SSH
        # prompt target host/IP
        target = input("Enter target (host or ip): ").strip()
        # prompt username or path to user-file
        user = input("Enter username (or path to single-user file): ").strip()
        # prompt password list path or index
        pw = input("Enter password list path or number from 'Show wordlist paths': ").strip()
        # resolve numeric wordlist selection if provided
        pw = resolve_wordlist(pw)
        # require a password list
        if not pw:
            print("Password wordlist required.")
            return None
        # threads (parallel connections)
        threads = input("Threads (default 4): ").strip() or "4"
        # if user input points to an existing file, use -L (list) flag, else -l single user
        if os.path.isfile(user):
            args = ["-L", user, "-P", pw, "-t", threads, f"ssh://{target}"]
        else:
            args = ["-l", user, "-P", pw, "-t", threads, f"ssh://{target}"]
    # choice 2: FTP brute force configuration
    elif choice == 2:  # FTP
        # prompt details similar to SSH flow
        target = input("Enter target (host or ip): ").strip()
        user = input("Enter username (or path to userfile): ").strip()
        pw = input("Enter password list path or number from 'Show wordlist paths': ").strip()
        pw = resolve_wordlist(pw)
        if not pw:
            print("Password wordlist required.")
            return None
        threads = input("Threads (default 4): ").strip() or "4"
        # build ftp service target using ftp:// scheme
        if os.path.isfile(user):
            args = ["-L", user, "-P", pw, "-t", threads, f"ftp://{target}"]
        else:
            args = ["-l", user, "-P", pw, "-t", threads, f"ftp://{target}"]
    # choice 3: SMB brute force configuration
    elif choice == 3:  # SMB (use smb://host)
        # prompt target and credentials
        target = input("Enter target (host or ip): ").strip()
        user = input("Enter username (or path to userfile): ").strip()
        pw = input("Enter password list path or number from 'Show wordlist paths': ").strip()
        pw = resolve_wordlist(pw)
        # require password list
        if not pw:
            print("Password wordlist required.")
            return None
        # threads for parallelism
        threads = input("Threads (default 4): ").strip() or "4"
        # build SMB service string using smb://
        if os.path.isfile(user):
            args = ["-L", user, "-P", pw, "-t", threads, f"smb://{target}"]
        else:
            args = ["-l", user, "-P", pw, "-t", threads, f"smb://{target}"]
    # choice 4: HTTP-form brute force helper
    elif choice == 4:  # HTTP-form (basic helper)
        # prompt the host/target
        target = input("Enter target host (host or ip): ").strip()
        # prompt form path on target
        path = input("Enter form path (e.g. /login): ").strip()
        # prompt form data template that includes ^USER^ and ^PASS^ placeholders
        form = input("Enter form data template with ^USER^ and ^PASS^ (e.g. username=^USER^&password=^PASS^): ").strip()
        # prompt username (or username file)
        user = input("Enter username (or path to userfile): ").strip()
        # prompt password list or selection number
        pw = input("Enter password list path or number from 'Show wordlist paths': ").strip()
        # resolve numeric selection to path
        pw = resolve_wordlist(pw)
        # require both form template and password list
        if not pw or not form:
            print("Form and password wordlist required.")
            return None
        # threads setting
        threads = input("Threads (default 4): ").strip() or "4"
        # prompt for failure string used to detect unsuccessful login
        failure = input("Enter failure string to detect login failure (e.g. 'Invalid'): ").strip()
        # hydra's service identifier for HTTP POST form attacks
        service = "http-post-form"
        # build the post specification expected by hydra: path:postdata:failure
        post_spec = f"{path}:{form}:{failure}" if failure else f"{path}:{form}"
        # target argument is the host (hydra expects host + service + spec)
        target_arg = f"{target}"
        # if username input is a file, use -L flag, otherwise -l single username
        if os.path.isfile(user):
            args = ["-L", user, "-P", pw, "-t", threads, target_arg, service, post_spec]
        else:
            args = ["-l", user, "-P", pw, "-t", threads, target_arg, service, post_spec]
    # choice 5: custom hydra arguments provided raw by user
    elif choice == 5:  # Custom
        # ask user to paste the full hydra arguments string
        custom = input("Enter custom hydra args (e.g. -L users.txt -P pass.txt -t 16 ssh://10.0.0.1): ").strip()
        # split the provided string safely into argv-style list
        args = shlex.split(custom) if custom else []
        # if nothing provided, cancel
        if not args:
            print("No options provided.")
            return None
        # if the user included the hydra executable as first token, return that list as-is
        if args[0] == exe:
            return args
    # invalid choice handler
    else:
        print("Invalid choice.")
        return None

    # assemble final command list starting with executable
    cmd = [exe] + args
    # show the exact command that will be executed (quoted)
    print(f"Executing command: {' '.join(shlex.quote(x) for x in cmd)}")
    # return the command list for execution by caller
    return cmd