# Auto-generated plugin example for Metasploit Framework console
metadata = {
    'name': 'msfconsole',
    'exe': 'msfconsole',
    'category': 'exploit_framework',
    'description': 'Metasploit Framework console'
}

def build_args(user_args):
    # Example: run in console with -q -x "use exploit/...; set RHOST ...; run"
    return user_args