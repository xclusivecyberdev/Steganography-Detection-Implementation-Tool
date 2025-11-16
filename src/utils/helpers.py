"""
Helper utilities for file operations and calculations
"""

import os
from typing import Tuple, List
import struct


def calculate_file_capacity(file_path: str, method: str = 'lsb') -> int:
    """
    Calculate the maximum data capacity for a file

    Args:
        file_path: Path to the file
        method: Steganography method ('lsb', 'dct', 'audio')

    Returns:
        Maximum capacity in bytes
    """
    file_size = os.path.getsize(file_path)
    ext = os.path.splitext(file_path)[1].lower()

    if method == 'lsb':
        if ext in ['.png', '.bmp']:
            # Approximate: 1 bit per color channel
            # For safety, assume 1/8 of file size
            return file_size // 8
        elif ext == '.wav':
            # Approximate: 1 bit per sample
            return file_size // 8
    elif method == 'dct':
        # DCT method typically has lower capacity
        return file_size // 20

    return 0


def prepare_message_with_metadata(message: bytes) -> bytes:
    """
    Prepare message with length metadata
    Format: [4 bytes length][message]
    """
    length = len(message)
    return struct.pack('>I', length) + message


def extract_message_with_metadata(data: bytes) -> Tuple[bytes, int]:
    """
    Extract message and its length from data with metadata

    Returns:
        Tuple of (message, total_bytes_read)
    """
    if len(data) < 4:
        raise ValueError("Insufficient data to extract message length")

    # Extract length (first 4 bytes)
    length = struct.unpack('>I', data[:4])[0]

    if len(data) < 4 + length:
        raise ValueError(f"Insufficient data. Expected {length} bytes, got {len(data) - 4}")

    # Extract message
    message = data[4:4 + length]

    return message, 4 + length


def get_file_extension(file_path: str) -> str:
    """Get lowercase file extension"""
    return os.path.splitext(file_path)[1].lower()


def validate_file_type(file_path: str, allowed_extensions: List[str]) -> bool:
    """Validate if file has allowed extension"""
    ext = get_file_extension(file_path)
    return ext in allowed_extensions


def ensure_directory(directory: str):
    """Ensure directory exists, create if not"""
    os.makedirs(directory, exist_ok=True)


class ProgressTracker:
    """Simple progress tracking for batch operations"""

    def __init__(self, total: int, description: str = "Processing"):
        self.total = total
        self.current = 0
        self.description = description

    def update(self, increment: int = 1):
        """Update progress"""
        self.current += increment
        percentage = (self.current / self.total) * 100
        print(f"\r{self.description}: {self.current}/{self.total} ({percentage:.1f}%)", end='')
        if self.current >= self.total:
            print()  # New line when complete

    def finish(self):
        """Mark as finished"""
        self.current = self.total
        self.update(0)
