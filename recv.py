
from scapy.all import sniff, Raw

def show(pkt):
    print("From:", pkt.src, "To:", pkt.dst)
    print("Payload:", pkt[Raw].load)

print("Listening on eth0...")
sniff(iface="eth0", filter="ether proto 0x88b5", prn=show)
