"""Simple threaded TCP chat server.

Protocol: newline-delimited JSON messages with fields: type, user, text
Message types supported: chat, notice, exit

Run: python server.py [--host HOST] [--port PORT]
"""

import socket
import threading
import json
import argparse
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO, format='[%(asctime)s] %(message)s')

clients = []  # list of (conn, addr, user)
clients_lock = threading.Lock()
history_lock = threading.Lock()
HISTORY_FILE = 'chat_history.txt'


def broadcast(message, exclude_conn=None):
    """Send `message` (a dict) to all connected clients except `exclude_conn`.
    Message will be serialized as JSON and terminated with a newline.
    """
    data = (json.dumps(message) + "\n").encode('utf-8')
    with clients_lock:
        for conn, addr, user in clients:
            if conn is exclude_conn:
                continue
            try:
                conn.sendall(data)
            except Exception as e:
                logging.info(f"Failed to send to {addr}: {e}")


def handle_client(conn, addr):
    """Handle a single client connection. Parses newline-delimited JSON messages
    and handles message types: join, chat, list, exit.
    """
    logging.info(f"Connection from {addr}")
    user = None
    buffer = b""
    try:
        while True:
            chunk = conn.recv(4096)
            if not chunk:
                break
            buffer += chunk
            while b"\n" in buffer:
                line, buffer = buffer.split(b"\n", 1)
                try:
                    msg = json.loads(line.decode('utf-8'))
                except json.JSONDecodeError:
                    logging.info(f"Invalid JSON from {addr}")
                    continue
                mtype = msg.get('type')
                # support a client requesting the current user list
                if mtype == 'list':
                    with clients_lock:
                        users = [u for (_c, _a, u) in clients]
                    # send the list only to the requester
                    try:
                        conn.sendall((json.dumps({'type': 'list', 'user': 'server', 'users': users}) + "\n").encode('utf-8'))
                    except Exception:
                        pass
                    continue
                if mtype == 'history':
                    # return last N history entries to requester
                    try:
                        with history_lock:
                            try:
                                with open(HISTORY_FILE, 'r', encoding='utf-8') as hf:
                                    lines = hf.readlines()
                            except FileNotFoundError:
                                lines = []
                        # parse last 100 entries
                        last = lines[-100:]
                        entries = []
                        for L in last:
                            try:
                                entries.append(json.loads(L.strip()))
                            except Exception:
                                continue
                        conn.sendall((json.dumps({'type': 'history', 'user': 'server', 'history': entries}) + "\n").encode('utf-8'))
                    except Exception:
                        pass
                    continue
                if mtype == 'join':
                    user = msg.get('user', str(addr))
                    with clients_lock:
                        clients.append((conn, addr, user))
                    broadcast({'type': 'notice', 'user': 'server', 'text': f"{user} joined"})
                elif mtype == 'chat':
                    text = msg.get('text', '')
                    chat_entry = {'user': msg.get('user', user), 'text': text, 'time': datetime.utcnow().isoformat()}
                    # persist to history file
                    try:
                        with history_lock:
                            with open(HISTORY_FILE, 'a', encoding='utf-8') as hf:
                                hf.write(json.dumps(chat_entry, ensure_ascii=False) + "\n")
                    except Exception:
                        pass
                    broadcast({'type': 'chat', 'user': msg.get('user', user), 'text': text}, exclude_conn=None)
                elif mtype == 'exit':
                    break
                else:
                    logging.info(f"Unknown message type from {addr}: {mtype}")
    except Exception as e:
        logging.info(f"Error with client {addr}: {e}")
    finally:
        logging.info(f"Connection closed {addr}")
        with clients_lock:
            # remove client
            for i, (c, a, u) in enumerate(clients):
                if c is conn:
                    clients.pop(i)
                    break
        if user:
            broadcast({'type': 'notice', 'user': 'server', 'text': f"{user} left"})
        try:
            conn.close()
        except:
            pass


def run_server(host, port):
    """Start the TCP server listening on the given host and port.
    This function runs an accept() loop and spawns a thread per client.
    """
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind((host, port))
    s.listen()
    logging.info(f"Server listening on {host}:{port}")
    try:
        while True:
            conn, addr = s.accept()
            t = threading.Thread(target=handle_client, args=(conn, addr), daemon=True)
            t.start()
    except KeyboardInterrupt:
        logging.info("Shutting down server")
    finally:
        s.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--host', default='127.0.0.1')
    parser.add_argument('--port', default=5000, type=int)
    args = parser.parse_args()
    run_server(args.host, args.port)
