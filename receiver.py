
import socket
import random
import hashlib
import json
import sys
import time
from pathlib import Path

from protocol import (
    create_packet, parse_packet,
    DATA, ACK, START, FIN,
    PORT, TIMEOUT, MAX_RETRIES
)


def main():
    loss_rate = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0

    if not 0 <= loss_rate < 1:
        raise ValueError("loss rate must be between 0 and 1")

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(("0.0.0.0", PORT))
    sock.settimeout(0.5)

    expected_seq = 0
    received_data = bytearray()
    metadata = None
    sender_address = None

    dropped_packets = 0
    duplicates = 0
    corrupted_packets = 0

    finished = False
    finish_deadline = None

    print(f"Listening on UDP port {PORT}")
    print(f"Packet loss rate: {loss_rate * 100:.0f}%")

    try:
        while True:
            if finished and time.monotonic() >= finish_deadline:
                break

            try:
                packet, address = sock.recvfrom(2048)
            except socket.timeout:
                continue

            if sender_address is not None:
                if address != sender_address:
                    continue

            result = parse_packet(packet)

            if result is None:
                corrupted_packets += 1
                print("[CORRUPTED] Packet discarded")
                continue

            seq, packet_type, payload = result

            if random.random() < loss_rate:
                dropped_packets += 1
                print(f"[DROPPED] SEQ={seq}")
                continue

            if seq < expected_seq:
                duplicates += 1
                print(f"[DUPLICATE] SEQ={seq}")

                sock.sendto(
                    create_packet(seq, ACK),
                    address
                )
                continue

            if seq != expected_seq or finished:
                continue

            if packet_type == START and expected_seq == 0:
                metadata = json.loads(payload.decode())
                sender_address = address

                print(f"[START] {metadata['filename']}")
                print(f"Expected bytes: {metadata['size']}")

            elif packet_type == DATA and metadata is not None:
                received_data.extend(payload)

                print(
                    f"[RECEIVED] SEQ={seq}, "
                    f"bytes={len(payload)}"
                )

            elif packet_type == FIN and metadata is not None:
                received_hash = hashlib.sha256(
                    received_data
                ).hexdigest()

                valid = (
                    received_hash == metadata["sha256"]
                    and len(received_data) == metadata["size"]
                )

                if not valid:
                    print("[ERROR] File integrity check failed")
                    break

                filename = Path(metadata["filename"]).name
                output_path = Path("received_" + filename)

                output_path.write_bytes(received_data)

                print("\n| Transfer Complete |")
                print(" -------------------")
                print(f"Saved as: {output_path}")
                print(f"Bytes received: {len(received_data)}")
                print(f"Dropped packets: {dropped_packets}")
                print(f"Duplicate packets: {duplicates}")
                print(f"Corrupted packets: {corrupted_packets}")
                print(f"SHA-256: {received_hash}")
                print("File integrity: VERIFIED")

                finished = True

                finish_deadline = (
                    time.monotonic()
                    + TIMEOUT * (MAX_RETRIES + 2)
                )

            else:
                continue

            sock.sendto(
                create_packet(seq, ACK),
                address
            )

            print(f"[ACK SENT] SEQ={seq}")

            expected_seq += 1

    finally:
        sock.close()


if __name__ == "__main__":
    main()
