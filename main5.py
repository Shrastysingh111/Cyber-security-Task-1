import socket
import struct
import textwrap
from datetime import datetime

class SimplePacketAnalyzer:
    """
    Simple Network Packet Analyzer for educational purposes
    """
    
    def __init__(self):
        self.packet_count = 0
    
    def decode_ip_address(self, addr_bytes):
        """Convert IP address bytes to string"""
        return '.'.join(map(str, addr_bytes))
    
    def decode_mac_address(self, mac_bytes):
        """Convert MAC address bytes to string"""
        return ':'.join(f'{b:02x}' for b in mac_bytes).upper()
    
    def parse_ip_header(self, data):
        """Parse IP header"""
        # IP header first 20 bytes
        version_ihl = data[0]
        version = version_ihl >> 4
        ihl = (version_ihl & 0x0F) * 4
        
        # Extract fields
        ttl = data[8]
        protocol = data[9]
        src_ip = self.decode_ip_address(data[12:16])
        dst_ip = self.decode_ip_address(data[16:20])
        
        # Get payload (data after IP header)
        payload = data[ihl:]
        
        return {
            'version': version,
            'header_length': ihl,
            'ttl': ttl,
            'protocol': protocol,
            'src_ip': src_ip,
            'dst_ip': dst_ip,
            'payload': payload
        }
    
    def parse_tcp_header(self, data):
        """Parse TCP header"""
        src_port = struct.unpack('!H', data[0:2])[0]
        dst_port = struct.unpack('!H', data[2:4])[0]
        seq_num = struct.unpack('!I', data[4:8])[0]
        ack_num = struct.unpack('!I', data[8:12])[0]
        
        # Parse flags
        flags = data[13]
        syn = (flags & 0x02) >> 1
        ack = (flags & 0x10) >> 4
        fin = flags & 0x01
        rst = (flags & 0x04) >> 2
        
        # Header length
        data_offset = (data[12] >> 4) * 4
        payload = data[data_offset:]
        
        return {
            'src_port': src_port,
            'dst_port': dst_port,
            'seq_num': seq_num,
            'ack_num': ack_num,
            'syn': syn,
            'ack': ack,
            'fin': fin,
            'rst': rst,
            'payload': payload
        }
    
    def parse_udp_header(self, data):
        """Parse UDP header"""
        src_port = struct.unpack('!H', data[0:2])[0]
        dst_port = struct.unpack('!H', data[2:4])[0]
        length = struct.unpack('!H', data[4:6])[0]
        payload = data[8:]
        
        return {
            'src_port': src_port,
            'dst_port': dst_port,
            'length': length,
            'payload': payload
        }
    
    def get_protocol_name(self, protocol_num):
        """Get protocol name from number"""
        protocols = {
            1: 'ICMP',
            6: 'TCP',
            17: 'UDP',
            2: 'IGMP',
            89: 'OSPF'
        }
        return protocols.get(protocol_num, f'Unknown({protocol_num})')
    
    def get_service_name(self, port):
        """Get common service name from port"""
        services = {
            20: 'FTP-Data', 21: 'FTP', 22: 'SSH', 23: 'Telnet',
            25: 'SMTP', 53: 'DNS', 80: 'HTTP', 110: 'POP3',
            143: 'IMAP', 443: 'HTTPS', 993: 'IMAPS', 995: 'POP3S',
            3306: 'MySQL', 3389: 'RDP', 5432: 'PostgreSQL'
        }
        return services.get(port, 'Unknown')
    
    def format_payload(self, data, max_length=100):
        """Format payload for display"""
        if not data:
            return "(No payload data)"
        
        # Try to decode as text
        try:
            text = data.decode('utf-8', errors='ignore')
            # Keep only printable characters
            text = ''.join(c if c.isprintable() else '.' for c in text)
            if len(text) > max_length:
                text = text[:max_length] + "..."
            return f"Text: {text}"
        except:
            # Show hex if not text
            hex_data = data[:min(50, len(data))].hex()
            if len(data) > 50:
                hex_data += "..."
            return f"Hex: {hex_data}"
    
    def analyze_packet(self, raw_data):
        """Analyze a single packet"""
        self.packet_count += 1
        
        print(f"\n{'='*70}")
        print(f"PACKET #{self.packet_count} - {datetime.now().strftime('%H:%M:%S.%f')[:-3]}")
        print(f"{'='*70}")
        
        # Parse Ethernet header (first 14 bytes)
        dest_mac = self.decode_mac_address(raw_data[0:6])
        src_mac = self.decode_mac_address(raw_data[6:12])
        eth_type = struct.unpack('!H', raw_data[12:14])[0]
        
        print(f"\n[ETHERNET]")
        print(f"  Source MAC: {src_mac}")
        print(f"  Dest MAC:   {dest_mac}")
        print(f"  Type:       0x{eth_type:04x}")
        
        # Only process IPv4 packets (type 0x0800)
        if eth_type == 0x0800:
            ip_data = self.parse_ip_header(raw_data[14:])
            
            print(f"\n[IP HEADER]")
            print(f"  Version:    {ip_data['version']}")
            print(f"  TTL:        {ip_data['ttl']}")
            print(f"  Protocol:   {self.get_protocol_name(ip_data['protocol'])}")
            print(f"  Source IP:  {ip_data['src_ip']}")
            print(f"  Dest IP:    {ip_data['dst_ip']}")
            
            protocol = ip_data['protocol']
            payload = ip_data['payload']
            
            # Process TCP packets
            if protocol == 6:  # TCP
                tcp = self.parse_tcp_header(payload)
                
                print(f"\n[TCP SEGMENT]")
                print(f"  Source Port:      {tcp['src_port']} ({self.get_service_name(tcp['src_port'])})")
                print(f"  Dest Port:        {tcp['dst_port']} ({self.get_service_name(tcp['dst_port'])})")
                print(f"  Sequence Num:     {tcp['seq_num']}")
                print(f"  Acknowledgement:  {tcp['ack_num']}")
                
                # TCP Flags
                flags = []
                if tcp['syn']: flags.append('SYN')
                if tcp['ack']: flags.append('ACK')
                if tcp['fin']: flags.append('FIN')
                if tcp['rst']: flags.append('RST')
                print(f"  Flags:            {' | '.join(flags) if flags else 'None'}")
                
                # Payload
                if tcp['payload']:
                    print(f"\n[PAYLOAD]")
                    print(f"  {self.format_payload(tcp['payload'])}")
            
            # Process UDP packets
            elif protocol == 17:  # UDP
                udp = self.parse_udp_header(payload)
                
                print(f"\n[UDP DATAGRAM]")
                print(f"  Source Port:  {udp['src_port']} ({self.get_service_name(udp['src_port'])})")
                print(f"  Dest Port:    {udp['dst_port']} ({self.get_service_name(udp['dst_port'])})")
                print(f"  Length:       {udp['length']} bytes")
                
                # Payload
                if udp['payload']:
                    print(f"\n[PAYLOAD]")
                    print(f"  {self.format_payload(udp['payload'])}")
            
            # Process ICMP packets
            elif protocol == 1:  # ICMP
                icmp_type = payload[0]
                icmp_code = payload[1]
                
                print(f"\n[ICMP PACKET]")
                print(f"  Type:  {icmp_type} ({'Echo Request' if icmp_type == 8 else 'Echo Reply' if icmp_type == 0 else 'Unknown'})")
                print(f"  Code:  {icmp_code}")
            
            else:
                print(f"\n[OTHER PROTOCOL]")
                print(f"  Protocol: {protocol}")
                if len(payload) > 0:
                    print(f"  Data: {self.format_payload(payload[:100])}")
        
        else:
            print(f"\n[INFO] Non-IPv4 packet (type: 0x{eth_type:04x})")

def main():
    """Main function with simple interface"""
    print("=" * 70)
    print("     NETWORK PACKET ANALYZER (Educational Tool)")
    print("=" * 70)
    
    print("\n⚠️  ETHICAL WARNING ⚠️")
    print("This tool is for EDUCATIONAL PURPOSES only!")
    print("Only use on YOUR OWN network or with PERMISSION.")
    print("Unauthorized packet sniffing is ILLEGAL.\n")
    
    print("How to use:")
    print("  1. Run as Administrator (Windows) or with sudo (Linux/Mac)")
    print("  2. This will capture packets on your network")
    print("  3. Press Ctrl+C to stop capturing\n")
    
    try:
        count = input("How many packets to capture? (default: 5, max: 20): ").strip()
        if not count:
            count = 5
        else:
            count = int(count)
            count = min(count, 20)  # Limit to 20 packets
    except ValueError:
        count = 5
    
    print(f"\n[*] Starting capture of {count} packets...")
    print("[*] Press Ctrl+C to stop early\n")
    
    analyzer = SimplePacketAnalyzer()
    
    try:
        # Create raw socket
        # Method 1: For Linux/Mac
        try:
            sock = socket.socket(socket.AF_PACKET, socket.SOCK_RAW, socket.ntohs(3))
            print("[✓] Using Linux/Mac packet socket mode")
        except:
            # Method 2: For Windows (requires admin)
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_RAW, socket.IPPROTO_IP)
                sock.bind(('0.0.0.0', 0))
                sock.setsockopt(socket.IPPROTO_IP, socket.IP_HDRINCL, 1)
                # Enable promiscuous mode on Windows
                sock.ioctl(socket.SIO_RCVALL, socket.RCVALL_ON)
                print("[✓] Using Windows raw socket mode (promiscuous enabled)")
            except:
                print("[!] Using alternative method...")
                sock = socket.socket(socket.AF_INET, socket.SOCK_RAW, socket.IPPROTO_RAW)
                print("[✓] Using basic raw socket mode")
        
        # Capture packets
        captured = 0
        while captured < count:
            try:
                # Set timeout to avoid blocking forever
                sock.settimeout(1)
                raw_data, addr = sock.recvfrom(65535)
                analyzer.analyze_packet(raw_data)
                captured += 1
            except socket.timeout:
                continue
            except KeyboardInterrupt:
                print("\n\n[*] Stopped by user")
                break
            except Exception as e:
                print(f"[!] Error: {e}")
                continue
        
        # Clean up - disable promiscuous mode on Windows
        if hasattr(socket, 'SIO_RCVALL'):
            sock.ioctl(socket.SIO_RCVALL, socket.RCVALL_OFF)
        
        sock.close()
        
        print(f"\n{'='*70}")
        print(f"[✓] Capture complete! Total packets: {analyzer.packet_count}")
        print(f"{'='*70}")
        
    except PermissionError:
        print("\n❌ PERMISSION DENIED!")
        print("You need administrator/root privileges to capture packets.")
        print("\nSolutions:")
        print("  - Windows: Right-click Command Prompt → 'Run as Administrator'")
        print("  - Linux/Mac: Run with 'sudo python3 packet_analyzer.py'")
    
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nTroubleshooting:")
        print("  1. Run as Administrator/sudo")
        print("  2. Disable firewall temporarily")
        print("  3. Check if another program is using the network interface")

if __name__ == "__main__":
    main()