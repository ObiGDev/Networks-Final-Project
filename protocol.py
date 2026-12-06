import struct
import zlib

#packet types
DATA = 0
ACK = 1
START = 2
FIN = 3

#config
CHUNK_SIZE = 1024
TIMEOUT = 0.3
MAX_RETRIES = 20
PORT = 5000

# byte order
HEADER_FORMAT = "!IBHI"
HEADER_SIZE = struct.calcsize(HEADER_FORMAT)


def create_packet(seq, packet_type, payload=b""):
    length = len(payload)

    #calculate checksum
    prefix = struct.pack("!IBH", seq, packet_type, length)
    checksum = zlib.crc32(prefix + payload)

    header = struct.pack(
        HEADER_FORMAT,
        seq,
        packet_type,
        length,
        checksum
    )

    return header + payload

def parse_packet(packet):
    if len(packet) < HEADER_SIZE:
        return None

    seq, packet_type, length, checksum = struct.unpack(
        HEADER_FORMAT,
        packet[:HEADER_SIZE]
    )

    payload = packet[HEADER_SIZE:]

    if len(payload) != length:
        return None

    prefix = struct.pack("!IBH", seq, packet_type, length)

    if zlib.crc32(prefix + payload) != checksum:
        return None

    return seq, packet_type, payload