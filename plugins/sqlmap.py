# Auto-generated plugin for SQLMap

metadata = {
    'name': 'sqlmap',
    'exe': 'sqlmap',
    'category': 'web',
    'description': 'Automated SQL injection tool'
}

def build_args(user_args):
    # forward through; example: -u "http://target/vuln?id=1" --batch
    return user_args