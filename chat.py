
import sys, struct, threading
from scapy.all import Ether, Raw, sendp, sniff, get_if_hwaddr

IFACE = "eth0"
ETYPE = 0x88b5
MY_MAC = get_if_hwaddr(IFACE)

if len(sys.argv) != 3:
    print("Usage: python3 chat.py <your_name> <peer_mac>")
    sys.exit(1)

NAME = sys.argv[1].encode()
PEER = sys.argv[2]

def build(text):
    t = text.encode()
    header = struct.pack("!BBH", 0x01, len(NAME), len(t))
    return header + NAME + t

def parse(data):
    mtype, nlen, tlen = struct.unpack("!BBH", data[:4])
    name = data[4:4+nlen].decode(errors="replace")
    text = data[4+nlen:4+nlen+tlen].decode(errors="replace")
    return mtype, name, text

def on_frame(pkt):
    if pkt.src == MY_MAC or Raw not in pkt:
        return
    try:
        mtype, name, text = parse(bytes(pkt[Raw].load))
    except Exception:
        return
    print(f"\r[{name} @ {pkt.src}] {text}\n> ", end="", flush=True)

def listen():
    sniff(iface=IFACE, filter=f"ether proto {ETYPE}", prn=on_frame, store=False)

threading.Thread(target=listen, daemon=True).start()
print(f"Chatting as {NAME.decode()} ({MY_MAC}) -> {PEER}. Type a message, Ctrl+C to quit.")

try:
    while True:
        text = input("> ")
        if text:
            frame = Ether(src=MY_MAC, dst=PEER, type=ETYPE) / Raw(load=build(text))
            sendp(frame, iface=IFACE, verbose=False)
except (KeyboardInterrupt, EOFError):
    print("\nBye.")
