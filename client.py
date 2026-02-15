"""Simple chat client.

Usage: python client.py --host HOST --port PORT --user USER

Connects to server and allows interactive sending. Incoming messages are printed.
"""

import socket
import threading
import json
import argparse
import sys


def recv_thread(conn):
    """Receiver thread: read newline-delimited JSON messages from `conn`
    and print them to stdout (handles 'chat' and 'notice' types).
    """
    buffer = b""
    try:
        while True:
            chunk = conn.recv(4096)
            if not chunk:
                print('\n[disconnected]')
                break
            buffer += chunk
            while b"\n" in buffer:
                line, buffer = buffer.split(b"\n", 1)
                try:
                    msg = json.loads(line.decode('utf-8'))
                except json.JSONDecodeError:
                    continue
                mtype = msg.get('type')
                user = msg.get('user')
                text = msg.get('text')
                if mtype == 'chat':
                    print(f"{user}: {text}")
                elif mtype == 'notice':
                    print(f"* {text}")
    except Exception as e:
        print(f"Receive error: {e}")


def main(host, port, user):
    """Main client function: connect to server, send a join message, start
    a receiver thread, and read user input to send chat/list/exit commands.
    """
    conn = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    conn.connect((host, port))
    # send join
    conn.sendall((json.dumps({'type': 'join', 'user': user}) + '\n').encode('utf-8'))
    t = threading.Thread(target=recv_thread, args=(conn,), daemon=True)
    t.start()
    try:
        while True:
            line = input()
            if not line:
                continue
            if line.strip().lower() in ('/quit', '/exit'):
                conn.sendall((json.dumps({'type': 'exit', 'user': user}) + '\n').encode('utf-8'))
                break
            if line.strip().lower() == '/list':
                conn.sendall((json.dumps({'type': 'list', 'user': user}) + '\n').encode('utf-8'))
                continue
            if line.strip().lower() == '/history':
                conn.sendall((json.dumps({'type': 'history', 'user': user}) + '\n').encode('utf-8'))
                continue
            conn.sendall((json.dumps({'type': 'chat', 'user': user, 'text': line}) + '\n').encode('utf-8'))
    except (KeyboardInterrupt, EOFError):
        conn.sendall((json.dumps({'type': 'exit', 'user': user}) + '\n').encode('utf-8'))
    finally:
        conn.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--host', default='127.0.0.1')
    parser.add_argument('--port', default=5000, type=int)
    parser.add_argument('--user', required=True)
    args = parser.parse_args()
    main(args.host, args.port, args.user)
