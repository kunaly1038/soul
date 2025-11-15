# Auto-generated plugin for Netdiscover

metadata = {
    'name': 'netdiscover',
    'exe': 'netdiscover',
    'category': 'information_gathering',
    'description': 'ARP/NET discovery (fast local scan)'
}

def build_args(user_args):
    # netdiscover common flags: -r <range> or -i <iface>
    return user_args