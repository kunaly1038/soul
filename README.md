# Kali Hacking Framework

## Overview
The Kali Hacking Framework is an interactive tool designed to facilitate penetration testing and security assessments. It provides a modular architecture that allows users to run various hacking tools through a unified interface. The framework supports plugins for different tools, enabling easy integration and management of security testing utilities.

## Installation
To set up the Kali Hacking Framework, follow these steps:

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
To run the framework, execute the main script:

```
python3 soulRecon.py
```

### Command-Line Options
- `--list`: List all available plugins.
- `--run <tool> [args]`: Run a specific tool with optional arguments.
- `--bootstrap-plugins`: Create example plugin files in the plugins directory.

### Example
To run the Nmap tool for network scanning, use the following command:

```
python3 soulRecon.py --run nmap -- -sC -sV 10.10.10.10
```

## Contributing
Contributions are welcome! Please submit a pull request or open an issue for any enhancements or bug fixes.

## License
This project is licensed under the MIT License. See the LICENSE file for more details.