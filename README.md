RELIABLE UDP FILE TRANSFER PROTOCOL
------------------------------------
PROJECT OVERVIEW
------------------------------------
This project implements a reliable file transfer protocl over UDP using Python socket programming. 
Since UDP does not inherently guarantee packet delivery, ordering, or retransmission, this project implements these reliability mechanisms using Stop and Wait Automatic Repeat Request (ARQ). 

The protocol was successfully tested between two physical computers connected to the same local network.

FEATURES:
- Reliable file transfer over UDP
- Stop and Wait ARQ
- Custom binary packet headers
- File segmentation and reassembly
- Sequence numbers and acknowledgements
- Automatic retransmissions
- Duplicate packet detection
- CRC32 packet error detection
- SHA-256 file integrity verification
- Configurable packet loss
- Transfer performance statistics
- Support for binary and text files

PROJECT STRUCTURE
protocol.py -> Defines packet structure, constants, packet creation, and validation
sender.py   -> Reads and segmentations files, transmits packets, and handles retransmissions
receiver.py -> Receives, validates, acknowledges, and reconstructs files


PROTOCOL CONFIGURATION
---------------------------------
Transport Protocol     => UDP
IP Version             => IPv4
Port                   => 5000
Chunk Size             => 1024
Timeout                => 300 ms
Max Retransmissions    => 20
Custom Header Size     => 11 Bytes
Reliability Algorithm  => Stop and Wait ARQ

This protocol uses four packet types:
- START: Contains file metadata
- DATA:  Contains a chunk of the original file
- ACK:   Acknowledges successful packet reception
- FIN:   Indicates the end of the file transfer

REQUIREMENTS:
- Python 3
- Two computers connected to the same local network, or one computer for localhost testing
- UDP port 5000 accessible on the receiving computer

#####No external Python libraries are required

How to Run:
------------------------------------
1.) Start the receiver
On the receiving computer, run:
_python receiver.py 0_

The receiver will listen for incoming UDP packets on port 5000

2.) Start the sender
On the sending computer, run:
_python sender.py receiverIP fileToSend_
Replace the IP address with the receiver's actual IPv4 address and specify the file to transfer (FILE MUST BE IN SAME DIRECTORY AS PYTHON FILES, OTHERWISE SPECIFY LOCATION)

3.) To introduce a 20% probability of packet loss, start the receiver using:
_python receiver.py 0.2_
The sender will automatically retransmit unacknowledged packets

4.) Verify the Received File
After a successful transfer, the receiver saves the reconstructed file with the prefix received
For example:
sample.txt becomes received_sample.txt
The receiver verifies the file size and SHA-256 hash before saving the file
Restart the receiver before starting another transfer

PERFORMANCE EVALUATION
------------------------------------
The sender reports the following statistics:
- Total bytes transferred
- Number of DATA packets
- Number of retransmissions
- Total transfer time
- Throughput in KiB/s
- SHA-256 file hash

These measurements can be used to evaluate the effects of packet loss on transfer performance

LIMITATIONS:
-----------------------------------
- Only one unacknowledged packet can be outstanding at a time
- The retransmission timeout is fixed
- Extreme packet loss may cause transfer failure
- No congestion control
- No encryption or authentication
- Files are stored in memory during transfer
- The receiver handles one file transfer per execution

THIS PROJECT WAS DEVELOPED AS A FINAL PROJECT FOR A COMPUTER NETWORKS COURSE TO DEMONSTRATE RELIABLE COMMUNICATION MECHANISMS TRHOUGH AN ACTUAL NETWORKING IMPLEMENTATION















