import contextlib
import io
import socket
import unittest
from unittest import mock

from padhai import demo


class DemoStory(unittest.TestCase):
    def test_runs_offline_and_is_labelled_synthetic(self):
        output = io.StringIO()
        real_connect = socket.socket.connect

        def local_only(sock, address):
            # asyncio on Windows wakes itself through 127.0.0.1; anything else is a network call
            if isinstance(address, tuple) and address[0] not in ("127.0.0.1", "::1"):
                raise AssertionError(f"network call to {address}")
            return real_connect(sock, address)

        with mock.patch.object(socket.socket, "connect", local_only), contextlib.redirect_stdout(output):
            demo.main()
        text = output.getvalue()
        self.assertIn("SYNTHETIC", text.splitlines()[0])
        self.assertIn("ROOT CAUSE: ‘हातच्याची बेरीज’", text)
        self.assertIn("consent_missing", text)
        self.assertEqual(text.count("{'accepted': 96, 'duplicate': 96}  same class record: True"), 5)
        self.assertIn("event_id_conflict", text)
        self.assertIn("4 children need 'Tens and ones'", text)
        self.assertIn("1 child(ren), 'Numbers up to 100'", text)  # the child who misreads 'ekon-'
        self.assertIn("Pilot results: none yet", text)
