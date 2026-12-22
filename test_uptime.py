"""Offline checks for the public Statping cache writer."""
from email.message import Message
from unittest import TestCase
from unittest.mock import patch
import json

import uptime


class UptimeTests(TestCase):
    def setUp(self):
        connection = patch('uptime.HTTPSConnection')
        self.addCleanup(connection.stop)
        self.client = connection.start().return_value
        self.response = self.client.getresponse.return_value
        self.response.status = 200
        self.response.headers = Message()
        self.response.headers['Content-Type'] = 'application/json'

    def monitor(self, **changes):
        data = {'id': 17, 'public': True, 'online_7_days': 99.98, 'extra': 'ignored'}
        self.response.read.return_value = json.dumps(data | changes).encode()
        return uptime.reading()

    def test_only_public_percentage(self):
        for value in (0, 99.98, 100):
            result = self.monitor(online_7_days=value)
            self.assertEqual(set(result), {'percent', 'updated'})
            self.assertEqual(result['percent'], value)

    def test_invalid_readings(self):
        for value in (None, '100', True, -1, 101, float('nan')):
            with self.assertRaises(ValueError):
                self.monitor(online_7_days=value)
        for fields in ({'id': 1}, {'public': False}):
            with self.assertRaises(ValueError):
                self.monitor(**fields)

    def test_reject_bad_responses(self):
        for body in (b'not JSON', b'null', b'[]', b'x' * 8193):
            self.response.read.return_value = body
            with self.assertRaises(ValueError):
                uptime.reading()
        self.response.status = 302
        with self.assertRaises(ValueError):
            self.monitor()
        self.client.close.assert_called()
