import unittest
from plugins.information_netdiscover import metadata as netdiscover_metadata
from plugins.port_nmap import metadata as nmap_metadata
from plugins.port_netcat import metadata as netcat_metadata
from plugins.web_gobuster import metadata as gobuster_metadata
from plugins.web_dirb import metadata as dirb_metadata
from plugins.web_sqlmap import metadata as sqlmap_metadata
from plugins.priv_linpeas import metadata as linpeas_metadata
from plugins.exploit_metasploit import metadata as metasploit_metadata

class TestPlugins(unittest.TestCase):

    def test_netdiscover_metadata(self):
        self.assertEqual(netdiscover_metadata['name'], 'netdiscover')
        self.assertEqual(netdiscover_metadata['exe'], 'netdiscover')
        self.assertEqual(netdiscover_metadata['category'], 'information_gathering')
        self.assertIn('description', netdiscover_metadata)

    def test_nmap_metadata(self):
        self.assertEqual(nmap_metadata['name'], 'nmap')
        self.assertEqual(nmap_metadata['exe'], 'nmap')
        self.assertEqual(nmap_metadata['category'], 'port_scanning')
        self.assertIn('description', nmap_metadata)

    def test_netcat_metadata(self):
        self.assertEqual(netcat_metadata['name'], 'nc')
        self.assertEqual(netcat_metadata['exe'], 'nc')
        self.assertEqual(netcat_metadata['category'], 'port_scanning')
        self.assertIn('description', netcat_metadata)

    def test_gobuster_metadata(self):
        self.assertEqual(gobuster_metadata['name'], 'gobuster')
        self.assertEqual(gobuster_metadata['exe'], 'gobuster')
        self.assertEqual(gobuster_metadata['category'], 'web')
        self.assertIn('description', gobuster_metadata)

    def test_dirb_metadata(self):
        self.assertEqual(dirb_metadata['name'], 'dirb')
        self.assertEqual(dirb_metadata['exe'], 'dirb')
        self.assertEqual(dirb_metadata['category'], 'web')
        self.assertIn('description', dirb_metadata)

    def test_sqlmap_metadata(self):
        self.assertEqual(sqlmap_metadata['name'], 'sqlmap')
        self.assertEqual(sqlmap_metadata['exe'], 'sqlmap')
        self.assertEqual(sqlmap_metadata['category'], 'web')
        self.assertIn('description', sqlmap_metadata)

    def test_linpeas_metadata(self):
        self.assertEqual(linpeas_metadata['name'], 'linpeas')
        self.assertEqual(linpeas_metadata['exe'], 'linpeas.sh')
        self.assertEqual(linpeas_metadata['category'], 'privilege_escalation')
        self.assertIn('description', linpeas_metadata)

    def test_metasploit_metadata(self):
        self.assertEqual(metasploit_metadata['name'], 'msfconsole')
        self.assertEqual(metasploit_metadata['exe'], 'msfconsole')
        self.assertEqual(metasploit_metadata['category'], 'exploit_framework')
        self.assertIn('description', metasploit_metadata)

if __name__ == '__main__':
    unittest.main()