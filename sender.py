import socket
import time
import hashlib
import json
import sys
from pathlib import Path

from protocol import (
    create_packet, parse_packet,
    DATA, ACK, START, FIN,
    CHUNK_SIZE, TIMEOUT, MAX_RETRIES, PORT
)

def send_reliable(sock, seq, packet_type, payload=b""):
    packet = create_packet(seq, packet_type, payload)

    for attempt in range(MAX_RETRIES + 1):

        sock.send(packet)
        print(f"[SEND] SEQ={seq}, attempt={attempt + 1}")
        deadline = time.monotonic() + TIMEOUT
        while time.monotonic() < deadline:
            reamining = deadline - time.monotonic()
            sock.settimeout(max(reamining, 0.001))

            try:
                response = sock.recv(2048)
            except socket.timeout:
                break
            result = parse_packet(response)

            if result is None:
                continue

            ack_seq, ack_type, _ = result
            if ack_type == ACK and ack_seq == seq:
                print(f"[ACK] SEQ={seq}")
                return attempt
        print(f"[TIMEOUT] SEQ={seq}")

    raise RuntimeError(f"Transfer failed at packet {seq}")

def main():
    if len(sys.argv) != 3:
        print("Usage: python sendy.py <receiver_ip> <file>")
        return
    receiver_ip = sys.argv[1]
    file_path = Path(sys.argv[2])

    file_data = file_path.read_bytes()
    file_hash = hashlib.sha256(file_data).hexdigest()

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.connect((receiver_ip, PORT))

    seq = 0
    retransmissions = 0
    data_packets = 0

    start_time = time.monotonic()

    try:
        metadata = json.dumps({
            "filename": file_path.name,
            "size": len(file_data),
            "sha256": file_hash
        }).encode()
        retransmissions += send_reliable(
            sock, seq, START, metadata
        )

        seq += 1

        for offset in range(0, len(file_data), CHUNK_SIZE):
            chunk = file_data[offset:offset + CHUNK_SIZE]

            retransmissions += send_reliable(
                sock, seq, DATA, chunk
            )

            seq += 1
            data_packets += 1

        retransmissions += send_reliable(sock, seq, FIN)

        elapsed = time.monotonic() - start_time
        throughput = len(file_data) / elapsed / 1024

        print("\n| Transfer Stats |")
        print(" ----------------")
        print(f"File: {file_path.name}")
        print(f"Bytes: {len(file_data)}")
        print(f"Data packets: {data_packets}")
        print(f"Retransmissions: {retransmissions}")
        print(f"Transfer time: {elapsed:.3f} seconds")
        print(f"Throughput: {throughput:.2f} KiB/s")
        print(f"SHA-256: {file_hash}")
        print("Transfer acknowledged successfully!")

    finally:
        sock.close()

if __name__ == "__main__":
    main()