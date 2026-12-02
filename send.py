
from scapy.all import Ether, Raw, sendp

frame = Ether(src="5a:27:2f:bd:40:de", dst="ae:b9:e9:1a:1a:48", type=0x88b5) / Raw(load=b"hello from chat-a")
sendp(frame, iface="eth0")
