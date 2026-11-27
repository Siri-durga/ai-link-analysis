from __future__ import annotations

import ipaddress
import socket
from urllib.parse import urlparse, urlunparse


class SSRFValidationError(ValueError):
    """Raised when a URL fails SSRF safety checks."""
    pass


class InvalidURLError(ValueError):
    """Raised when a URL format is malformed or invalid."""
    pass


# Cloud metadata and link-local address constants
BLOCKED_IP_NETWORKS = [
    # IPv4 Private & Loopback
    ipaddress.ip_network("0.0.0.0/8"),
    ipaddress.ip_network("10.0.0.0/8"),
    ipaddress.ip_network("100.64.0.0/10"),     # CGNAT
    ipaddress.ip_network("127.0.0.0/8"),      # Loopback
    ipaddress.ip_network("169.254.0.0/16"),   # Link-local / AWS / GCP / Azure metadata
    ipaddress.ip_network("172.16.0.0/12"),    # Private
    ipaddress.ip_network("192.0.0.0/24"),     # IETF Protocol Assignments
    ipaddress.ip_network("192.0.2.0/24"),     # TEST-NET-1
    ipaddress.ip_network("192.88.99.0/24"),   # 6to4 Relay
    ipaddress.ip_network("192.168.0.0/16"),   # Private
    ipaddress.ip_network("198.18.0.0/15"),    # Network benchmark tests
    ipaddress.ip_network("198.51.100.0/24"),  # TEST-NET-2
    ipaddress.ip_network("203.0.113.0/24"),   # TEST-NET-3
    ipaddress.ip_network("224.0.0.0/4"),      # Multicast
    ipaddress.ip_network("240.0.0.0/4"),      # Reserved
    ipaddress.ip_network("255.255.255.255/32"), # Broadcast
    
    # IPv6
    ipaddress.ip_network("::/128"),           # Unspecified
    ipaddress.ip_network("::1/128"),          # Loopback
    ipaddress.ip_network("100::/64"),         # Discard prefix
    ipaddress.ip_network("fc00::/7"),         # Unique local address (ULA)
    ipaddress.ip_network("fe80::/10"),        # Link-local
    ipaddress.ip_network("ff00::/8"),         # Multicast
    ipaddress.ip_network("2001:db8::/32"),    # Documentation
    ipaddress.ip_network("fd00:ec2::/32"),    # AWS IMDSv6
]

BLOCKED_HOSTNAMES = {
    "localhost",
    "metadata.google.internal",
    "metadata",
    "instance-data",
}

BLOCKED_DOMAIN_SUFFIXES = (
    ".local",
    ".internal",
    ".arpa",
    ".localhost",
    ".lan",
)


def is_ip_blocked(ip: ipaddress.IPv4Address | ipaddress.IPv6Address) -> bool:
    """Check if an IP address falls into private, loopback, multicast, or cloud metadata ranges."""
    # Check if IPv6 is an IPv4-mapped address (::ffff:127.0.0.1)
    if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped:
        ip = ip.ipv4_mapped

    if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_multicast or ip.is_reserved or ip.is_unspecified:
        return True

    for net in BLOCKED_IP_NETWORKS:
        try:
            if ip in net:
                return True
        except TypeError:
            continue

    return False


def validate_url_ssrf(url_str: str) -> tuple[str, list[str]]:
    """
    Validates URL against SSRF vulnerabilities:
    - Must be http or https scheme.
    - Reject embedded user credentials (user:pass@host).
    - Rejects disallowed ports (only standard 80, 443 or typical safe web ports permitted).
    - Resolves hostname via DNS to verify all returned IPs (both IPv4 and IPv6).
    - Blocks private, loopback, link-local, multicast, cloud metadata IPs.
    
    Returns:
        tuple[normalized_url, resolved_ip_list]
    Raises:
        InvalidURLError: For malformed syntax, disallowed schemes, or embedded credentials.
        SSRFValidationError: For blocked IPs, metadata services, or private hostnames.
    """
    if not url_str or not isinstance(url_str, str):
        raise InvalidURLError("URL must be a non-empty string.")

    cleaned_url = url_str.strip()
    try:
        parsed = urlparse(cleaned_url)
    except Exception as e:
        raise InvalidURLError(f"Malformed URL: {e}")

    # Enforce scheme
    if parsed.scheme.lower() not in ("http", "https"):
        raise InvalidURLError(f"Disallowed scheme '{parsed.scheme}'. Only http and https are permitted.")

    # Reject credentials
    if parsed.username or parsed.password:
        raise SSRFValidationError("Credentials in URLs are rejected for security.")

    hostname = parsed.hostname
    if not hostname:
        raise InvalidURLError("URL is missing a valid hostname.")

    hostname_lower = hostname.lower().strip("[]")

    # Block well-known internal/metadata hostnames
    if hostname_lower in BLOCKED_HOSTNAMES:
        raise SSRFValidationError(f"Access to internal host '{hostname}' is blocked.")

    for suffix in BLOCKED_DOMAIN_SUFFIXES:
        if hostname_lower.endswith(suffix):
            raise SSRFValidationError(f"Access to internal domain suffix '{suffix}' is blocked.")

    # Port restriction: only allow standard web ports
    port = parsed.port
    if port is None:
        port = 80 if parsed.scheme.lower() == "http" else 443
    elif port not in (80, 443, 8080, 8443):
        raise SSRFValidationError(f"Port {port} is not permitted. Only 80, 443, 8080, 8443 are allowed.")

    # If the hostname is a direct IP literal
    try:
        direct_ip = ipaddress.ip_address(hostname_lower)
        if is_ip_blocked(direct_ip):
            raise SSRFValidationError(f"Target IP address '{direct_ip}' is private or reserved.")
        resolved_ips = [str(direct_ip)]
    except ValueError:
        # Hostname is a domain name, resolve via DNS
        resolved_ips = []
        try:
            addr_info = socket.getaddrinfo(hostname, port, type=socket.SOCK_STREAM)
            for item in addr_info:
                sockaddr = item[4]
                ip_str = sockaddr[0]
                ip_obj = ipaddress.ip_address(ip_str)
                if is_ip_blocked(ip_obj):
                    raise SSRFValidationError(
                        f"Resolved IP '{ip_str}' for host '{hostname}' is within a private or blocked range."
                    )
                if ip_str not in resolved_ips:
                    resolved_ips.append(ip_str)
        except socket.gaierror as e:
            raise InvalidURLError(f"DNS resolution failed for hostname '{hostname}': {e}")

    if not resolved_ips:
        raise SSRFValidationError(f"Could not resolve any valid public IP address for '{hostname}'.")

    # Normalize URL: canonical lowercased scheme, hostname, clean path
    path = parsed.path if parsed.path else "/"
    normalized = urlunparse((
        parsed.scheme.lower(),
        f"{hostname_lower}:{port}" if parsed.port and parsed.port not in (80, 443) else hostname_lower,
        path,
        parsed.params,
        parsed.query,
        ""  # Strip fragment for server requests
    ))

    return normalized, resolved_ips
