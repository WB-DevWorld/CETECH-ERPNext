"""How the line to the store passes, cuts and loses. No site and no Medusa needed."""

import socket
import sys
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import store_line


class Store:
    """A store that answers one request and keeps it."""

    def __init__(self):
        self.asked = b""
        self.door = socket.create_server(("127.0.0.1", 0))
        self.address = self.door.getsockname()
        self.thread = threading.Thread(target=self.serve, daemon=True)
        self.thread.start()

    def serve(self):
        try:
            client, _ = self.door.accept()
        except OSError:
            return
        self.asked = client.recv(1024)
        client.sendall(b"done")
        client.close()

    def close(self):
        self.door.close()


class StoreLineTest(unittest.TestCase):
    def ask(self, mode, request):
        """What the asker hears, and what the store was asked."""
        store = Store()
        self.addCleanup(store.close)
        asker, line = socket.socketpair()
        self.addCleanup(asker.close)
        asker.settimeout(5)
        asker.sendall(request)
        with patch.object(store_line, "mode", return_value=mode):
            store_line.pass_on(line, store.address)
        try:
            heard = asker.recv(1024)
        except ConnectionResetError:
            heard = b""
        if store.asked or mode != "down":
            store.thread.join(5)
        return heard, store.asked

    def test_open_line_passes_both_ways(self):
        self.assertEqual(self.ask("ok", b"POST /x"), (b"done", b"POST /x"))

    def test_line_that_is_down_answers_nothing_and_asks_nothing(self):
        self.assertEqual(self.ask("down", b"POST /x"), (b"", b""))

    def test_losing_line_lets_the_store_work_and_drops_the_answer(self):
        self.assertEqual(self.ask("lose", b"POST /x"), (b"", b"POST /x"))

    def test_losing_line_still_reads(self):
        self.assertEqual(self.ask("lose", b"GET /x"), (b"done", b"GET /x"))

    def test_no_file_is_an_open_line(self):
        with patch.object(store_line, "MODE_FILE", "/nowhere/at/all"):
            self.assertEqual(store_line.mode(), "ok")


if __name__ == "__main__":
    unittest.main()
