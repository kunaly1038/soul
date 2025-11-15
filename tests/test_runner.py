import unittest
from kali_hacking_framework import PluginManager, run_subprocess

class TestRunner(unittest.TestCase):

    def setUp(self):
        self.pm = PluginManager()

    def test_run_subprocess(self):
        # Example test case for running a subprocess
        plugin = self.pm.get('nmap')
        args = ['-sP', '127.0.0.1']
        result = run_subprocess(plugin, args)
        self.assertEqual(result['rc'], 0)
        self.assertIn('Nmap', result['stdout'])

    def test_plugin_loading(self):
        # Test that plugins are loaded correctly
        plugins = self.pm.list()
        self.assertGreater(len(plugins), 0)

if __name__ == '__main__':
    unittest.main()