# Auto-generated interactive plugin for Gobuster (web-focused)
# import os for filesystem and path operations
import os
# import shlex to split user-provided command strings safely
import shlex
# import subprocess to spawn gobuster process and capture output
import subprocess
# import sys kept for parity / potential future use
import sys
# import datetime to timestamp saved result files
from datetime import datetime

# ensure output dir under project root (kali-hacking-framework/output)
OUTPUT_DIR = os.path.join(os.getcwd(), "output")

# metadata dictionary describing this plugin and executable
metadata = {
    "name": "web_gobuster",
    "exe": "gobuster",
    "category": "web",
    "description": "Gobuster directory / vhost / dns scanner"
}

# function to print a colored banner for the plugin
def print_banner():
    # ANSI color code for cyan
    CYAN = "\033[96m"
    # ANSI color code for yellow
    YELLOW = "\033[93m"
    # ANSI reset code
    RESET = "\033[0m"
    # title text for banner
    title = "GOBUSTER"
    # subtitle text for banner
    subtitle = "Web fuzzing - Interactive plugin"
    # attempt to render ASCII art if pyfiglet is available
    try:
        # import pyfiglet for ASCII art rendering
        import pyfiglet
        # render the title using a small font
        art = pyfiglet.figlet_format(title, font="small")
        # print the ASCII art with colors and subtitle
        print(f"{CYAN}{art}{RESET}{YELLOW}{subtitle}{RESET}\n")
    # fallback behavior if pyfiglet isn't available or errors occur
    except Exception:
        # simple banner string used as fallback
        banner = (
            "############################\n"
            f"#   {title.center(22)}   #\n"
            "############################\n"
            f"{subtitle}\n"
        )
        # print fallback banner with cyan color
        print(f"{CYAN}{banner}{RESET}")

# search common locations for candidate wordlists and return a sorted list
def find_wordlists():
    # candidate directories to search for wordlists
    candidate_dirs = [
        "/usr/share/wordlists",
        "/usr/share/dirb",
        "/usr/share/seclists/Discovery/Web-Content",
        "/usr/share/seclists/Discovery/DNS",
        os.path.expanduser("~/.wordlists"),
        os.getcwd()
    ]
    # initialize result list
    found = []
    # set to avoid duplicate paths
    seen = set()
    # iterate candidate directories
    for d in candidate_dirs:
        # skip directories that do not exist
        if not os.path.isdir(d):
            continue
        # walk directory tree to find files
        for root, _, files in os.walk(d):
            # inspect each file
            for fn in files:
                # consider common wordlist file extensions or files without extension
                if fn.lower().endswith((".txt", ".lst", ".dic", ".wordlist")) or "." not in fn:
                    # build the full file path
                    path = os.path.join(root, fn)
                    # add unseen paths to results
                    if path not in seen:
                        seen.add(path)
                        found.append(path)
    # sort results for consistent ordering
    found.sort()
    # return the found wordlist paths
    return found

# display discovered wordlists and wait for user to continue
def show_wordlists():
    # find wordlists using helper
    lists = find_wordlists()
    # if none found notify user
    if not lists:
        print("No wordlists found in common locations.")
        # pause until user presses Enter
        input("Press Enter to return to the menu...")
        return
    # print header for detected wordlists
    print("\nDetected wordlists:")
    # enumerate and print each path with index
    for i, p in enumerate(lists, 1):
        print(f"[{i}] {p}")
    # provide instruction to user about usage
    print("\nYou can copy a path or note the number to use it in options.")
    # wait for user acknowledgement
    input("Press Enter to return to the menu...")

# interactive loop for selecting and running gobuster scans
def build_args():
    # docstring describing loop behavior and options
    """
    Interactive loop for selecting/running gobuster scans.
    - 0 / b -> go back to parent menu (returns None)
    - After a run finishes you can repeat it, choose another run, or go back.
    """
    # print the plugin banner
    print_banner()

    # list of available gobuster actions for the menu
    options = [
        "[1]. Directory scan (dir mode) - default wordlist",
        "[2]. Directory scan with custom wordlist",
        "[3]. Directory scan with extensions (-x)",
        "[4]. VHost scan (vhost mode)",
        "[5]. DNS subdomain scan (dns mode)",
        "[6]. Custom gobuster command",
        "[7]. Show wordlist paths",
        "[0]. Back to main menu"
    ]

    # main menu loop
    while True:
        # prompt header
        print("\nSelect the gobuster action to run:")
        # print each option line
        for tool in options:
            print(tool)

        # read user's raw choice and normalize
        choice_raw = input("\nEnter choice (0-7) or 'b' to go back: ").strip().lower()
        # handle back/cancel choices
        if choice_raw in ("0", "b", "back"):
            return None
        # validate numeric input
        try:
            choice = int(choice_raw)
        except ValueError:
            # inform user of invalid entry and continue loop
            print("Please enter a valid number (0-7) or 'b' to go back.")
            continue

        # show detected wordlists if requested
        if choice == 7:
            show_wordlists()
            continue

        # build gobuster command for chosen action
        cmd = runCmd(choice)
        # if runCmd returned None (invalid or cancelled) restart menu
        if not cmd:
            continue

        # run / repeat loop for the selected gobuster command
        while True:
            # attempt to start subprocess for gobuster
            try:
                proc = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    bufsize=1
                )
            # handle missing gobuster executable
            except FileNotFoundError:
                print(f"Executable not found: {cmd[0]}")
                break

            # collect output lines for optional saving
            output_lines = []
            # stream process output live to terminal
            try:
                # ensure stdout is available
                if proc.stdout is not None:
                    # iterate lines as produced
                    for line in proc.stdout:
                        # print line without adding extra newline
                        print(line, end="")        # stream live to terminal
                        # store line for saving later
                        output_lines.append(line)
                # wait for process termination
                proc.wait()
            # handle user interrupt (Ctrl-C)
            except KeyboardInterrupt:
                proc.terminate()
                proc.wait()
                print("\nScan interrupted by user.")

            # join collected output into a single string
            result_stdout = "".join(output_lines)

            # detect gobuster printing usage/help (often indicates missing subcommand/args)
            help_indicators = ("USAGE:", "COMMANDS:", "NAME:", "GLOBAL OPTIONS", "HELP, H")
            # check if any help indicator appears in the output (case-insensitive)
            showed_help = any(indicator in result_stdout.upper() for indicator in help_indicators)

            # if gobuster showed help, prompt user for next step
            if showed_help:
                print("\nGobuster printed its help/usage — probably missing subcommand or arguments.")
                choice_after_help = input("Choose: [r]etry this gobuster action, [s]elect another gobuster action, [b]ack to main menu: ").strip().lower()
                # if user wants to retry, repeat inner loop (re-run same cmd)
                if choice_after_help in ("r", "retry"):
                    # continue to rerun the same command
                    continue
                # if user wants to select another action, break inner loop to return to menu
                if choice_after_help in ("s", "select", "another"):
                    break
                # otherwise go back to main menu
                return None

            # prompt whether to save scan results to file
            save_choice = input("Do you want to save the results? (y/n): ").strip().lower()
            # if user chose to save, write the collected output to output directory
            if save_choice == "y":
                # ensure output directory exists
                os.makedirs(OUTPUT_DIR, exist_ok=True)
                # default filename using timestamp
                default_name = f"gobuster_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
                # allow user to provide custom filename
                filename = input(f"Enter filename to save results [{default_name}]: ").strip()
                # use default if user did not provide filename
                if not filename:
                    filename = default_name
                # construct full path for saving
                fullpath = os.path.join(OUTPUT_DIR, filename)
                try:
                    # open file and write output
                    with open(fullpath, "w", encoding="utf-8", errors="replace") as f:
                        if result_stdout:
                            f.write(result_stdout)
                    # notify user of saved file
                    print(f"Results saved to {fullpath}")
                # handle file write error
                except OSError as e:
                    print(f"Failed to save results: {e}")
            else:
                # user chose not to save result
                print("Results not saved.")

            # decide next action after finishing a run
            next_action = input("\nWhat next? [r]epeat this run, [s]elect another, [b]ack to main menu: ").strip().lower()
            # repeat run case
            if next_action in ("r", "repeat"):
                # continue to re-run same command
                continue
            # select another action case
            if next_action in ("s", "select", "another"):
                # break inner loop to re-show menu
                break
            # back to main menu case
            if next_action in ("b", "back", "0"):
                return None
            # default fallback when invalid choice provided
            print("Invalid choice, returning to gobuster menu.")
            # break to go back to outer menu
            break  # go back to outer menu

# build gobuster command list from user's selected option
def runCmd(choice):
    # get gobuster executable name from metadata
    exe = metadata.get("exe", "gobuster")
    # attempt to find sensible default wordlist if available
    wl_candidates = find_wordlists()
    # pick first candidate as default if list not empty
    default_wordlist = wl_candidates[0] if wl_candidates else ""

    # directory scan using default wordlist
    if choice == 1:
        # prompt target URL
        target = input("Enter target URL (e.g. http://example.com): ").strip()
        # use default wordlist or ask user to provide one
        wordlist = default_wordlist or input("Default wordlist not found; enter full path to wordlist: ").strip()
        # threads option with default 10
        threads = input("Threads (default 10): ").strip() or "10"
        # build args list for dir subcommand
        args = ["dir", "-u", target, "-w", wordlist, "-t", threads]
    # directory scan with custom wordlist
    elif choice == 2:
        # prompt for target URL
        target = input("Enter target URL: ").strip()
        # prompt for wordlist path or numeric index referring to show_wordlists()
        wordlist = input("Enter full path to wordlist (or enter number from 'Show wordlist paths'): ").strip()
        # if user entered a number, map it to a discovered list path
        if wordlist.isdigit():
            lists = find_wordlists()
            idx = int(wordlist) - 1
            # validate index and resolve to actual path
            if 0 <= idx < len(lists):
                wordlist = lists[idx]
            else:
                # invalid index handling
                print("Invalid wordlist index.")
                return None
        # require a wordlist path to proceed
        if not wordlist:
            print("No wordlist provided.")
            return None
        # threads option default
        threads = input("Threads (default 10): ").strip() or "10"
        # build args list for dir subcommand
        args = ["dir", "-u", target, "-w", wordlist, "-t", threads]
    # directory scan with extensions (-x)
    elif choice == 3:
        # prompt for target URL
        target = input("Enter target URL: ").strip()
        # prompt for extension list without dots
        exts = input("Enter comma separated extensions (e.g. php,html,aspx) without dot: ").strip()
        # choose default wordlist or ask user
        wordlist = default_wordlist or input("Default wordlist not found; enter full path to wordlist: ").strip()
        # threads option default
        threads = input("Threads (default 10): ").strip() or "10"
        # include extensions flag if provided
        if exts:
            args = ["dir", "-u", target, "-w", wordlist, "-x", exts, "-t", threads]
        else:
            args = ["dir", "-u", target, "-w", wordlist, "-t", threads]
    # VHost mode for virtual host discovery
    elif choice == 4:
        # prompt for target host (domain)
        target = input("Enter target host (e.g. example.com): ").strip()
        # choose default wordlist or ask user
        wordlist = default_wordlist or input("Default wordlist not found; enter full path to wordlist: ").strip()
        # build args list for vhost subcommand
        args = ["vhost", "-u", target, "-w", wordlist]
    # DNS subdomain bruteforce mode
    elif choice == 5:
        # prompt for domain to bruteforce
        domain = input("Enter domain for DNS bruteforce (e.g. example.com): ").strip()
        # prompt for wordlist path or index
        wordlist = input("Enter full path to wordlist (or number from 'Show wordlist paths'): ").strip()
        # resolve numeric index to path if provided
        if wordlist.isdigit():
            lists = find_wordlists()
            idx = int(wordlist) - 1
            # validate index and resolve
            if 0 <= idx < len(lists):
                wordlist = lists[idx]
            else:
                # invalid index
                print("Invalid wordlist index.")
                return None
        # require wordlist path
        if not wordlist:
            print("No wordlist provided.")
            return None
        # build args list for dns subcommand
        args = ["dns", "-d", domain, "-w", wordlist]
    # custom gobuster command provided raw by user
    elif choice == 6:
        # prompt for custom options string
        custom = input("Enter full gobuster command options (e.g. dir -u http://example.com -w /path/to/wl -t 20): ").strip()
        # split into argv-style list using shlex
        args = shlex.split(custom) if custom else []
    # invalid choice handling
    else:
        print("Invalid choice.")
        return None

    # if args empty, cancel selection
    if not args:
        print("No options provided, cancelling this selection.")
        return None

    # assemble final command starting with executable
    cmd = [exe] + args
    # display the exact command to be executed
    print(f"Executing command: {' '.join(shlex.quote(x) for x in cmd)}")
    # return the command list
    return cmd