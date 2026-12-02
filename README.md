# Ethernet Chat
A two-way chat that runs on raw Ethernet frames (Layer 2, no IP).

## Setup
docker network create chatnet
docker run -it --name chat-a --network chatnet --cap-add NET_RAW --cap-add NET_ADMIN ubuntu bash
docker run -it --name chat-b --network chatnet --cap-add NET_RAW --cap-add NET_ADMIN ubuntu bash
(in each container) apt update && apt install -y python3-scapy tcpdump iproute2

## Run
Copy chat.py into each container. Find each MAC with `ip link`.
chat-a: python3 chat.py Alice <chat-b MAC>
chat-b: python3 chat.py Bob <chat-a MAC>

## Message format
EtherType 0x88b5 | type (1B) | name length (1B) | text length (2B) | name | text

## Files
chat.py (chat), send.py / recv.py (single-frame test)
