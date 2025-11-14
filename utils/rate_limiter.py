"""
Rate Limiter for CV ATS Analyzer

Implements IP-based rate limiting to prevent abuse and ensure fair usage.
Default limit: 10 analyses per hour per IP address.
"""

import time
from collections import defaultdict
from threading import Lock
from typing import Dict, Tuple


class RateLimiter:
    """
    Simple in-memory rate limiter using sliding window algorithm.

    Tracks API usage per IP address and enforces limits.
    """

    def __init__(self, max_requests: int = 10, window_seconds: int = 3600):
        """
        Initialize rate limiter.

        Args:
            max_requests (int): Maximum number of requests allowed per window
            window_seconds (int): Time window in seconds (default: 1 hour)
        """
        self.max_requests = max_requests
        self.window_seconds = window_seconds

        # Dictionary to store request timestamps per IP
        # Format: {ip_address: [timestamp1, timestamp2, ...]}
        self._requests: Dict[str, list] = defaultdict(list)

        # Lock for thread-safe operations
        self._lock = Lock()

    def is_allowed(self, ip_address: str) -> Tuple[bool, int, int]:
        """
        Check if a request from the given IP address is allowed.

        Args:
            ip_address (str): Client IP address

        Returns:
            Tuple[bool, int, int]:
                - allowed (bool): Whether the request is allowed
                - remaining (int): Number of remaining requests
                - reset_time (int): Seconds until the limit resets
        """
        with self._lock:
            current_time = time.time()

            # Remove timestamps outside the current window
            self._clean_old_requests(ip_address, current_time)

            # Get current request count
            request_count = len(self._requests[ip_address])

            # Calculate remaining requests
            remaining = max(0, self.max_requests - request_count)

            # Calculate reset time (time until oldest request expires)
            if self._requests[ip_address]:
                oldest_request = self._requests[ip_address][0]
                reset_time = int((oldest_request + self.window_seconds) - current_time)
            else:
                reset_time = 0

            # Check if request is allowed
            if request_count < self.max_requests:
                # Allow the request and record timestamp
                self._requests[ip_address].append(current_time)
                return True, remaining - 1, reset_time
            else:
                # Deny the request
                return False, 0, reset_time

    def _clean_old_requests(self, ip_address: str, current_time: float) -> None:
        """
        Remove timestamps outside the current time window.

        Args:
            ip_address (str): Client IP address
            current_time (float): Current timestamp
        """
        cutoff_time = current_time - self.window_seconds

        # Filter out old timestamps
        self._requests[ip_address] = [
            timestamp for timestamp in self._requests[ip_address]
            if timestamp > cutoff_time
        ]

        # Clean up empty entries
        if not self._requests[ip_address]:
            del self._requests[ip_address]

    def reset_ip(self, ip_address: str) -> None:
        """
        Reset rate limit for a specific IP address.

        Args:
            ip_address (str): Client IP address to reset
        """
        with self._lock:
            if ip_address in self._requests:
                del self._requests[ip_address]

    def get_usage(self, ip_address: str) -> Dict[str, int]:
        """
        Get current usage statistics for an IP address.

        Args:
            ip_address (str): Client IP address

        Returns:
            Dict[str, int]: Usage statistics
        """
        with self._lock:
            current_time = time.time()
            self._clean_old_requests(ip_address, current_time)

            request_count = len(self._requests[ip_address])
            remaining = max(0, self.max_requests - request_count)

            if self._requests[ip_address]:
                oldest_request = self._requests[ip_address][0]
                reset_time = int((oldest_request + self.window_seconds) - current_time)
            else:
                reset_time = 0

            return {
                'limit': self.max_requests,
                'used': request_count,
                'remaining': remaining,
                'reset_in_seconds': reset_time
            }

    def cleanup_all(self) -> int:
        """
        Clean up all expired entries across all IP addresses.

        Returns:
            int: Number of IP addresses cleaned up
        """
        with self._lock:
            current_time = time.time()
            ips_to_clean = list(self._requests.keys())

            for ip_address in ips_to_clean:
                self._clean_old_requests(ip_address, current_time)

            return len(ips_to_clean) - len(self._requests)


# Global rate limiter instance
# Can be imported and used across the application
_global_limiter = RateLimiter(max_requests=10, window_seconds=3600)


def get_rate_limiter() -> RateLimiter:
    """
    Get the global rate limiter instance.

    Returns:
        RateLimiter: Global rate limiter instance
    """
    return _global_limiter


def check_rate_limit(ip_address: str) -> Tuple[bool, Dict[str, int]]:
    """
    Convenience function to check rate limit for an IP address.

    Args:
        ip_address (str): Client IP address

    Returns:
        Tuple[bool, Dict[str, int]]:
            - allowed (bool): Whether the request is allowed
            - info (dict): Rate limit information
    """
    limiter = get_rate_limiter()
    allowed, remaining, reset_time = limiter.is_allowed(ip_address)

    info = {
        'allowed': allowed,
        'limit': limiter.max_requests,
        'remaining': remaining,
        'reset_in_seconds': reset_time
    }

    return allowed, info
