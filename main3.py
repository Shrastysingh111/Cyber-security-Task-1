import socket
import struct
import textwrap
from datetime import datetime

class PacketAnalyzer:
    """
    Network Packet Analyzer for educational purposes
    Captures and analyzes network packets at the IP layer
    """
    
    def __init__(self):
        self.packet_count = 0
        self.protocols = {
            1: 'ICMP',
            6: 'TCP',
            17: 'UDP',
            2: 'IGMP',
            89: 'OSPF'
        }
    
    def ethernet_frame(self, data):
        """
        Parse Ethernet frame header
        """
        dest_mac, src_mac, proto = struct.unpack('! 6s 6s H', data[:14])
        return self.get_mac_addr(dest_mac), self.get_mac_addr(src_mac), socket.htons(proto), data[14:]
    
    def get_mac_addr(self, bytes_addr):
        """
        Convert MAC address bytes to readable format
        """
        bytes_str = map('{:02x}'.format, bytes_addr)
        return ':'.join(bytes_str).upper()
    
    def ipv4_packet(self, data):
        """
        Parse IPv4 packet header
        """
        version_header_length = data[0]
        version = version_header_length >> 4
        header_length = (version_header_length & 15) * 4
        ttl, proto, src, target = struct.unpack('! 8x B B 2x 4s 4s', data[:20])
        return version, header_length, ttl, proto, self.ipv4(src), self.ipv4(target), data[header_length:]
    
    def ipv4(self, addr):
        """
        Convert IPv4 address bytes to readable format
        """
        return '.'.join(map(str, addr))
    
    def tcp_segment(self, data):
        """
        Parse TCP segment
        """
        (src_port, dest_port, sequence, acknowledgment, offset_reserved_flags) = struct.unpack('! H H L L H', data[:14])
        offset = (offset_reserved_flags >> 12) * 4
        flag_urg = (offset_reserved_flags & 32) >> 5
        flag_ack = (offset_reserved_flags & 16) >> 4
        flag_psh = (offset_reserved_flags & 8) >> 3
        flag_rst = (offset_reserved_flags & 4) >> 2
        flag_syn = (offset_reserved_flags & 2) >> 1
        flag_fin = offset_reserved_flags & 1
        
        return src_port, dest_port, sequence, acknowledgment, flag_urg, flag_ack, flag_psh, flag_rst, flag_syn, flag_fin, data[offset:]
    
    def udp_segment(self, data):
        """
        Parse UDP segment
        """
        src_port, dest_port, size = struct.unpack('! H H 2x H', data[:8])
        return src_port, dest_port, size, data[8:]
    
    def icmp_packet(self, data):
        """
        Parse ICMP packet
        """
        icmp_type, code, checksum = struct.unpack('! B B H', data[:4])
        return icmp_type, code, checksum, data[4:]
    
    def format_payload(self, data):
        """
        Format payload data for display
        """
        try:
            # Try to decode as ASCII/UTF-8
            payload = data.decode('utf-8', errors='ignore')
            # Filter out non-printable characters
            payload = ''.join(char if char.isprintable() else '.' for char in payload)
            return payload
        except:
            return 'Binary data (cannot decode)'
    
    def analyze_packet(self, raw_data):
        """
        Main packet analysis function
        """
        self.packet_count += 1
        
        print(f"\n{'='*80}")
        print(f"PACKET #{self.packet_count}")
        print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*80}")
        
        # Parse Ethernet frame
        dest_mac, src_mac, eth_proto, data = self.ethernet_frame(raw_data)
        
        print(f"\n[Ethernet Frame]")
        print(f"  Destination MAC: {dest_mac}")
        print(f"  Source MAC: {src_mac}")
        print(f"  Protocol: {eth_proto}")
        
        # Parse IPv4 if protocol is IP (0x0800)
        if eth_proto == 8:  # IPv4
            version, header_length, ttl, proto, src_ip, dest_ip, data = self.ipv4_packet(data)
            
            print(f"\n[IPv4 Packet]")
            print(f"  Version: {version}")
            print(f"  Header Length: {header_length}")
            print(f"  TTL: {ttl}")
            print(f"  Protocol: {self.protocols.get(proto, 'Unknown')} ({proto})")
            print(f"  Source IP: {src_ip}")
            print(f"  Destination IP: {dest_ip}")
            
            # TCP Protocol
            if proto == 6:
                src_port, dest_port, sequence, ack, urg, ack_flag, psh, rst, syn, fin, data = self.tcp_segment(data)
                
                print(f"\n[TCP Segment]")
                print(f"  Source Port: {src_port}")
                print(f"  Destination Port: {dest_port}")
                print(f"  Sequence Number: {sequence}")
                print(f"  Acknowledgement Number: {ack}")
                print(f"  Flags: URG={urg}, ACK={ack_flag}, PSH={psh}, RST={rst}, SYN={syn}, FIN={fin}")
                
                # Payload data
                if data:
                    payload = self.format_payload(data)
                    print(f"\n[Payload Data]")
                    print(textwrap.fill(payload, width=80, initial_indent='  ', subsequent_indent='  '))
                
                # Identify common services
                self.identify_service(src_port, dest_port)
                
            # UDP Protocol
            elif proto == 17:
                src_port, dest_port, size, data = self.udp_segment(data)
                
                print(f"\n[UDP Segment]")
                print(f"  Source Port: {src_port}")
                print(f"  Destination Port: {dest_port}")
                print(f"  Size: {size} bytes")
                
                # Payload data
                if data:
                    payload = self.format_payload(data)
                    print(f"\n[Payload Data]")
                    print(textwrap.fill(payload, width=80, initial_indent='  ', subsequent_indent='  '))
                
                # Identify common services
                self.identify_service(src_port, dest_port)
                
            # ICMP Protocol
            elif proto == 1:
                icmp_type, code, checksum, data = self.icmp_packet(data)
                
                print(f"\n[ICMP Packet]")
                print(f"  Type: {icmp_type}")
                print(f"  Code: {code}")
                print(f"  Checksum: {checksum}")
                
                if icmp_type == 8:
                    print("  → ICMP Echo Request (Ping)")
                elif icmp_type == 0:
                    print("  → ICMP Echo Reply (Pong)")
                
                # Payload data
                if data:
                    payload = self.format_payload(data)
                    print(f"\n[Payload Data]")
                    print(textwrap.fill(payload, width=80, initial_indent='  ', subsequent_indent='  '))
            
            else:
                print(f"\n[Unknown Protocol]")
                print(f"  Protocol number: {proto}")
                if data:
                    print(f"  Data length: {len(data)} bytes")
    
    def identify_service(self, src_port, dest_port):
        """
        Identify common services based on port numbers
        """
        common_ports = {
            20: 'FTP Data',
            21: 'FTP Control',
            22: 'SSH',
            23: 'Telnet',
            25: 'SMTP',
            53: 'DNS',
            80: 'HTTP',
            110: 'POP3',
            123: 'NTP',
            143: 'IMAP',
            443: 'HTTPS',
            993: 'IMAPS',
            995: 'POP3S',
            3306: 'MySQL',
            3389: 'RDP',
            5432: 'PostgreSQL',
            27017: 'MongoDB'
        }
        
        if src_port in common_ports:
            print(f"  → Source Service: {common_ports[src_port]}")
        if dest_port in common_ports:
            print(f"  → Destination Service: {common_ports[dest_port]}")
    
    def start_sniffing(self, count=10):
        """
        Start capturing packets
        """
        print(f"\n{'='*80}")
        print("NETWORK PACKET ANALYZER")
        print("Educational Tool - Capture packets on your network")
        print(f"{'='*80}")
        print("\n[WARNING] Use this tool only on networks you own or have permission to analyze!")
        print(f"[INFO] Capturing {count} packets...")
        print("[INFO] Press Ctrl+C to stop early\n")
        
        try:
            # Create raw socket
            # For Windows: socket.AF_INET, socket.SOCK_RAW, socket.IPPROTO_IP
            # For Linux/Mac: socket.AF_PACKET, socket.SOCK_RAW, socket.ntohs(0x0003)
            
            try:
                # Linux/Mac
                conn = socket.socket(socket.AF_PACKET, socket.SOCK_RAW, socket.ntohs(3))
            except:
                # Windows (requires admin privileges)
                conn = socket.socket(socket.AF_INET, socket.SOCK_RAW, socket.IPPROTO_IP)
                conn.bind(('0.0.0.0', 0))
                conn.setsockopt(socket.IPPROTO_IP, socket.IP_HDRINCL, 1)
                conn.ioctl(socket.SIO_RCVALL, socket.RCVALL_ON)
            
            captured = 0
            while captured < count:
                try:
                    raw_data, addr = conn.recvfrom(65536)
                    self.analyze_packet(raw_data)
                    captured += 1
                except KeyboardInterrupt:
                    print(f"\n\n[INFO] Stopped by user. Captured {captured} packets.")
                    break
                except Exception as e:
                    print(f"Error: {e}")
                    continue
            
            # Disable promiscuous mode on Windows
            if 'conn' in locals() and hasattr(socket, 'SIO_RCVALL'):
                conn.ioctl(socket.SIO_RCVALL, socket.RCVALL_OFF)
            
            conn.close()
            
        except PermissionError:
            print("\n[ERROR] Permission denied!")
            print("Please run this script with administrator/root privileges:")
            print("  - Windows: Run as Administrator")
            print("  - Linux/Mac: sudo python3 packet_analyzer.py")
        except Exception as e:
            print(f"\n[ERROR] {e}")
            print("\nNote: This tool requires raw socket access.")
            print("Make sure you're running with appropriate permissions.")

def main():
    """
    Main function with user interface
    """
    print("=" * 60)
    print("     NETWORK PACKET ANALYZER")
    print("     Educational Network Sniffer")
    print("=" * 60)
    
    print("\n[ETHICAL WARNING]")
    print("This tool is for EDUCATIONAL PURPOSES only!")
    print("Only use it on:")
    print("  - Your own network")
    print("  - Networks you have explicit permission to test")
    print("  - Your own devices")
    print("\nUnauthorized packet sniffing is ILLEGAL in most jurisdictions!")
    
    print("\n" + "-" * 60)
    print("Setup Instructions:")
    print("  - Windows: Run as Administrator")
    print("  - Linux/Mac: Run with 'sudo'")
    print("-" * 60)
    
    try:
        count = input("\nHow many packets to capture? (default: 10): ").strip()
        if not count:
            count = 10
        else:
            count = int(count)
            count = min(count, 100)  # Limit to 100 packets
    except ValueError:
        count = 10
    
    print(f"\nStarting capture of {count} packets...")
    
    analyzer = PacketAnalyzer()
    analyzer.start_sniffing(count)
    
    print(f"\n[SUMMARY] Total packets captured and analyzed: {analyzer.packet_count}")
    print("Analysis complete!")

if __name__ == "__main__":
    main()