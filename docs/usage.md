# Usage Instructions for Kali Hacking Framework

## Overview
The Kali Hacking Framework is an interactive tool designed to facilitate penetration testing and security assessments. It provides a user-friendly interface to run various hacking tools and manage their outputs efficiently.

## Installation
To install the Kali Hacking Framework, follow these steps:

1. Clone the repository:
   ```
   git clone https://github.com/yourusername/kali-hacking-framework.git
   cd kali-hacking-framework
   ```

2. Install the required dependencies:
   ```
   pip install -r requirements.txt
   ```

3. (Optional) Run the installer script to install common tools:
   ```
   ./install.sh
   ```

## Usage
To run the Kali Hacking Framework, execute the following command in your terminal:
```
python3 soulRecon.py
```

### Interactive Mode
- Upon starting, you will be presented with an interactive menu.
- You can select tools by their number or choose to run all tools.
- Follow the prompts to configure arguments, save outputs, and manage session variables.

### Non-Interactive Mode
You can also run tools in a non-interactive manner using command-line arguments:
```
python3 soulRecon.py --run <tool_name> [args]
```
For example, to run Nmap:
```
python3 soulRecon.py --run nmap -- -sC -sV 10.10.10.10
```

### Plugin Management
- To list available plugins, use:
```
python3 soulRecon.py --list
```
- To create example plugins, run:
```
python3 soulRecon.py --bootstrap-plugins
```

## Output
The output from the tools will be saved in the `output/` directory, organized by tool name. You can specify a custom filename for the output if desired.

## Security Reminder
Always ensure you have permission to scan and test the systems you are targeting. Unauthorized access is illegal and unethical.