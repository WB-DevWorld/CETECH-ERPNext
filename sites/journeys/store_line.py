"""The line between the Bridge and Medusa, which the journeys can cut. Runs inside the bench container.

The Bridge talks to http://localhost:9000 there, and this passes it on to Medusa on the machine itself. What
the file /tmp/store_line says decides how: `ok` (or no file) passes everything, `down` answers nobody, and
`lose` lets Medusa do what a POST asks and then drops its answer, as a broken connection would.
"""

import socket
import sys
import threading

PORT = 9000
MODE_FILE = "/tmp/store_line"


def mode():
    try:
        with open(MODE_FILE) as f:
            return f.read().strip()
    except OSError:
        return "ok"


def copy(source, target):
    """Everything from one side to the other, until either goes away."""
    try:
        while data := source.recv(65536):
            if target:
                target.sendall(data)
    except OSError:
        pass


def end(*sockets):
    for each in sockets:
        try:
            each.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass
        each.close()


def pass_on(client, address):
    now = mode()
    if now == "down":
        return client.close()
    try:
        store = socket.create_connection(address, 10)
    except OSError:
        return client.close()
    lose = now == "lose" and client.recv(4, socket.MSG_PEEK) == b"POST"
    threading.Thread(target=copy, args=(client, store), daemon=True).start()
    if lose:
        store.recv(1)  # Medusa has done the work and starts to answer. The answer never arrives.
    else:
        copy(store, client)
    end(client, store)


def main(gateway):
    door = socket.create_server(("127.0.0.1", PORT), backlog=128)
    while True:
        client, _ = door.accept()
        threading.Thread(target=pass_on, args=(client, (gateway, PORT)), daemon=True).start()


if __name__ == "__main__":
    main(sys.argv[1])
