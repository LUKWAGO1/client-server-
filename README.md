
# Overview

This repository contains a simple client-server chat application implemented in Python. The purpose is to demonstrate fundamental networking concepts: TCP connections, message formats, concurrent server handling, and basic request/response behavior.

What this software does
- A server (`server.py`) accepts multiple TCP client connections.
- Clients (`client.py`) connect to the server, send chat messages, and receive messages broadcast from other connected users in real time.

Design goals
- Keep the protocol human-readable (JSON) and simple to parse.
- Use threads on the server to allow multiple simultaneous clients.
- Use newline-delimited JSON messages so streams can be parsed incrementally.

Video demo: replace this link with your uploaded demonstration (4–5 minutes including a talking-head intro)

[Software Demo Video](https://youtu.be/P0fgmykGUVM)

## Quick status

- Server implemented: `server.py`
- Interactive client implemented: `client.py`
- Automated smoke test: `test_client_send.py`

## Files

- `server.py` — threaded TCP server
- `client.py` — interactive client (type messages, `/quit` or `/exit` to leave)
- `test_client_send.py` — automated test client that joins, sends a message, and exits
- `run_demo.ps1` — PowerShell helper that launches server and two clients (adjust Python path if needed)
- `README.md` — this file

## How to run

Open a PowerShell terminal in the project folder.

Start the server (default host 127.0.0.1, port 5000):

```powershell
python server.py
```

Start an interactive client in a second terminal (replace USERNAME):
# Overview

As a software engineer, I’m expanding my knowledge of network programming and concurrent communication by building hands-on applications that show how distributed systems communicate in real time.

For this project, I created a multi-user messaging system in Python using socket programming and threading to support real-time communication. The server handles multiple client connections at the same time and broadcasts messages to all connected users. It also allows users to check who is currently online with the `/list` command and view past messages using the `/history` command.

To run the application, start the server by executing `python server.py`. After the server is running, launch client instances with `python client.py --user <name>`, replacing `<name>` with the desired username. Each client provides an interactive interface where users can type and send messages by pressing Enter, and the server delivers those messages to all connected participants.


{Describe your purpose for writing this software.}

My purpose was to learn and demonstrate TCP networking, concurrent servers, and simple protocol design in Python. The project shows how to structure a message protocol, handle multiple clients with threads, and persist chat history to a local file.

{Provide a link to your YouTube demonstration.  It should be a 4-5 minute demo of the software running (you will need to show two pieces of software running and communicating with each other) and a walkthrough of the code.}

[Software Demo Video](https://youtu.be/P0fgmykGUVM)

# Network Communication

{Describe the architecture that you used (client/server or peer-to-peer)}

Architecture: Client-Server — a single server that accepts multiple clients and coordinates message distribution.

{Identify if you are using TCP or UDP and what port numbers are used.}

Transport: TCP. Default host: `127.0.0.1`. Default port: `5000`. Host/port are configurable via `--host` and `--port`.

{Identify the format of messages being sent between the client and server or the messages sent between two peers.}

Message format: newline-delimited JSON (NDJSON). Each message is a JSON object terminated with a newline. The server and client parse the stream by splitting on newlines and decoding JSON.

# Development Environment

{Describe the tools that you used to develop the software}

Tools: Visual Studio Code (editor), PowerShell (terminal), Python 3.11 (interpreter).

{Describe the programming language that you used and any libraries.}

Language & libraries: Python 3.x using standard library only: `socket`, `threading`, `json`, `argparse`, `logging`, `datetime`.

# Useful Websites

{Make a list of websites that you found helpful in this project}
* [Python socket library](https://docs.python.org/3/library/socket.html)
* [NDJSON (newline-delimited JSON)](https://ndjson.org/)
* [RFC Editor (general networking references)](https://www.rfc-editor.org/)
* [OSI model overview](https://en.wikipedia.org/wiki/OSI_model)

# Future Work

{Make a list of things that you need to fix, improve, and add in the future.}
* Add a nicer client UI and pretty-print history
* Auto-send recent history on client `join`
* Add authentication / `/nick` support
* Add unit tests and more robust logging
Supported message/request types (examples):
