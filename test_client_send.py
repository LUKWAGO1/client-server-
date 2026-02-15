"""Automated test client: connects, joins as 'testbot', sends a chat message, reads responses briefly, then exits."""
import socket
import json
import time

HOST = '127.0.0.1'
PORT = 5000

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.settimeout(5)
try:
    s.connect((HOST, PORT))
    s.sendall((json.dumps({'type': 'join', 'user': 'testbot'}) + '\n').encode('utf-8'))
    time.sleep(0.1)
    s.sendall((json.dumps({'type': 'chat', 'user': 'testbot', 'text': 'hello from testbot'}) + '\n').encode('utf-8'))
    # read responses for a short time
    end = time.time() + 2.0
    buffer = b''
    while time.time() < end:
        try:
            chunk = s.recv(4096)
            if not chunk:
                break
            buffer += chunk
            while b'\n' in buffer:
                line, buffer = buffer.split(b'\n', 1)
                try:
                    msg = json.loads(line.decode('utf-8'))
                except Exception:
                    continue
                print('RECV>', msg)
        except socket.timeout:
            continue
    s.sendall((json.dumps({'type': 'exit', 'user': 'testbot'}) + '\n').encode('utf-8'))
finally:
    s.close()
    print('test client finished')
