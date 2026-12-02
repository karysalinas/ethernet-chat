# Ethernet Chat

A two-way chat program that runs directly on raw Ethernet frames (OSI Layer 2). It uses no IP addresses and no TCP or UDP. Messages go from one MAC address to another using a custom EtherType and a small custom message format.

Built for my Computer Networks final project, using Python, Scapy, and Docker.

## What this project does

Most applications talk over IP, so the link layer stays hidden. This project skips IP entirely. Each message is wrapped in an Ethernet frame addressed to the other machine's MAC address, with the experimental EtherType `0x88b5`. Wireshark and tcpdump show these frames, and the hex output shows the custom header bytes on the wire.

## Network topology

Two Ubuntu containers (`chat-a` and `chat-b`) on a Docker network called `chatnet`, which acts as a virtual Layer 2 segment.

![Topology diagram](topology.png)

| Node  | Chat name | Interface | MAC address (example) |
|-------|-----------|-----------|-----------------------|
| chat-a | Alice    | eth0      | 5a:27:2f:bd:40:de     |
| chat-b | Bob      | eth0      | ae:b9:e9:1a:1a:48     |

Your MAC addresses will be different. Docker assigns new ones when containers are created, so look them up in step 3 below.

## Requirements

- Docker Desktop (tested on macOS)
- Nothing else needed on the host. Python, Scapy, and tcpdump are installed inside the containers.

## Setup

### 1. Create the network and containers

Run each `docker run` command in its own terminal tab:

```
docker network create chatnet
docker run -it --name chat-a --network chatnet --cap-add NET_RAW --cap-add NET_ADMIN ubuntu bash
docker run -it --name chat-b --network chatnet --cap-add NET_RAW --cap-add NET_ADMIN ubuntu bash
```

`NET_RAW` and `NET_ADMIN` allow the containers to send and capture raw frames.

### 2. Install tools inside each container

```
apt update && apt install -y python3-scapy tcpdump iproute2
```

If it asks for a time zone, pick any one. It does not affect the project.

### 3. Find each container's MAC address

Inside each container, run:

```
ip link
```

Find the `eth0` entry. The `link/ether` value on the line below it is that container's MAC address. Write both down.

### 4. Copy the code into the containers

In a regular terminal on your computer (not inside a container), from the folder containing this repo:

```
docker cp chat.py chat-a:/chat.py
docker cp chat.py chat-b:/chat.py
```

## Running the chat

In `chat-a`, use chat-b's MAC as the peer:

```
python3 chat.py Alice <chat-b MAC>
```

In `chat-b`, use chat-a's MAC as the peer:

```
python3 chat.py Bob <chat-a MAC>
```

Type a message in either window and press Enter. It appears in the other window. Press Ctrl+C to quit.

Example with the MACs from the table above:

```
python3 chat.py Alice ae:b9:e9:1a:1a:48
python3 chat.py Bob 5a:27:2f:bd:40:de
```

![Chat demo](chat-demo.png)

## Message format

Each chat message is one Ethernet frame:

```
| Dest MAC (6B) | Src MAC (6B) | EtherType 0x88b5 (2B) | Payload ... |
```

The payload is our custom format:

| Field        | Size     | Description                          |
|--------------|----------|--------------------------------------|
| Message type | 1 byte   | `0x01` = chat message                |
| Name length  | 1 byte   | Length of the sender name in bytes   |
| Text length  | 2 bytes  | Length of the message text in bytes  |
| Sender name  | variable | UTF-8 name                           |
| Message text | variable | UTF-8 text                           |

The text length field matters because Ethernet pads short frames with zeros. The receiver reads exactly that many bytes and ignores the padding.

## Viewing the frames

In a third terminal, open a shell in either container and capture:

```
docker exec -it chat-a bash
tcpdump -i eth0 -XX ether proto 0x88b5
```

Send a few messages and the raw hex of each frame appears. The `88b5` EtherType and the custom header bytes are visible in the output.

![tcpdump output](tcpdump.png)

## Single-frame test (`send.py` and `recv.py`)

These two scripts were the first proof of concept, to confirm raw frames pass between the containers before building the chat. `send.py` sends one hardcoded frame and `recv.py` prints it.

1. Copy them in: `docker cp recv.py chat-b:/recv.py` and `docker cp send.py chat-a:/send.py`
2. In chat-b: `python3 recv.py`
3. In chat-a: `python3 send.py`

Both scripts have the example MAC addresses hardcoded, so edit `send.py` to use your own.

## Troubleshooting

- **`docker: command not found`**: restart your terminal, or use the terminal built into Docker Desktop.
- **Container name already in use**: the container already exists. Use `docker start -ai chat-a` instead of `docker run`.
- **No messages arrive**: check that both chats use the correct peer MAC and that both containers are on `chatnet`.
- **Files missing after recreating a container**: files live inside the container, so run the `docker cp` commands again.

## Files

| File        | Purpose                                   |
|-------------|-------------------------------------------|
| `chat.py`   | The two-way chat program                  |
| `send.py`   | Sends one test frame                      |
| `recv.py`   | Receives and prints test frames           |
| `topology.png` | Network diagram                        |

## References

- Scapy documentation: https://scapy.readthedocs.io
- freeCodeCamp, "How to Use Scapy in Python for Networking": https://www.freecodecamp.org/news/how-to-use-scapy-python-networking/
- IEEE EtherType registry (0x88b5 is reserved for local experimental use)
- Docker documentation: https://docs.docker.com