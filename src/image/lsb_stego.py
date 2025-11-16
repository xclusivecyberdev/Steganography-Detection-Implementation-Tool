"""
LSB (Least Significant Bit) Image Steganography
Hides data in the least significant bits of image pixels
"""

import numpy as np
from PIL import Image
from typing import Optional, Tuple
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from src.utils.crypto import CryptoHandler, bytes_to_binary, binary_to_bytes
from src.utils.helpers import prepare_message_with_metadata, extract_message_with_metadata


class LSBSteganography:
    """LSB steganography for PNG and BMP images"""

    def __init__(self):
        self.crypto = CryptoHandler()
        self.delimiter = '1111111111111110'  # Binary delimiter to mark end

    def calculate_capacity(self, image_path: str) -> int:
        """
        Calculate maximum capacity of image in bytes

        Args:
            image_path: Path to image file

        Returns:
            Maximum capacity in bytes
        """
        img = Image.open(image_path)
        img_array = np.array(img)

        # Total number of pixels
        total_pixels = img_array.size

        # We can use 1 bit per color channel
        # Reserve some bits for metadata (4 bytes for length + delimiter)
        max_bits = total_pixels - (32 + len(self.delimiter))

        return max_bits // 8

    def encode(self, image_path: str, message: str, output_path: str,
               password: Optional[str] = None, bits_per_channel: int = 1) -> dict:
        """
        Encode message into image using LSB

        Args:
            image_path: Path to cover image
            message: Message to hide
            output_path: Path to save stego image
            password: Optional password for encryption
            bits_per_channel: Number of LSBs to use (1-4)

        Returns:
            Dictionary with encoding statistics
        """
        # Validate bits per channel
        if bits_per_channel < 1 or bits_per_channel > 4:
            raise ValueError("bits_per_channel must be between 1 and 4")

        # Load image
        img = Image.open(image_path)
        img_array = np.array(img, dtype=np.uint8)

        # Convert message to bytes
        message_bytes = message.encode('utf-8')

        # Encrypt if password provided
        if password:
            message_bytes = self.crypto.encrypt(message_bytes, password)

        # Add metadata (length)
        message_with_metadata = prepare_message_with_metadata(message_bytes)

        # Convert to binary
        binary_message = bytes_to_binary(message_with_metadata) + self.delimiter

        # Check capacity
        total_pixels = img_array.size
        max_bits = total_pixels * bits_per_channel

        if len(binary_message) > max_bits:
            raise ValueError(f"Message too large. Max capacity: {max_bits // 8} bytes, "
                           f"Message size: {len(message_bytes)} bytes")

        # Flatten image array
        flat_img = img_array.flatten()

        # Create bit mask for LSB replacement
        mask = (0xFF << bits_per_channel) & 0xFF

        # Encode message
        msg_idx = 0
        for i in range(len(flat_img)):
            if msg_idx >= len(binary_message):
                break

            # Clear LSBs
            flat_img[i] = flat_img[i] & mask

            # Get next bits from message
            bits_to_embed = min(bits_per_channel, len(binary_message) - msg_idx)
            bits = binary_message[msg_idx:msg_idx + bits_to_embed]

            # Pad if necessary
            if len(bits) < bits_per_channel:
                bits = bits + '0' * (bits_per_channel - len(bits))

            # Embed bits
            flat_img[i] = flat_img[i] | int(bits, 2)
            msg_idx += bits_to_embed

        # Reshape and save
        stego_img = flat_img.reshape(img_array.shape)
        result_img = Image.fromarray(stego_img)
        result_img.save(output_path, format='PNG')

        return {
            'original_size': os.path.getsize(image_path),
            'stego_size': os.path.getsize(output_path),
            'message_size': len(message_bytes),
            'capacity': self.calculate_capacity(image_path),
            'utilization': (len(message_bytes) / self.calculate_capacity(image_path)) * 100,
            'encrypted': password is not None,
            'bits_per_channel': bits_per_channel
        }

    def decode(self, stego_path: str, password: Optional[str] = None,
               bits_per_channel: int = 1) -> str:
        """
        Decode message from stego image

        Args:
            stego_path: Path to stego image
            password: Optional password for decryption
            bits_per_channel: Number of LSBs used (1-4)

        Returns:
            Decoded message
        """
        # Load stego image
        img = Image.open(stego_path)
        img_array = np.array(img, dtype=np.uint8)

        # Flatten image
        flat_img = img_array.flatten()

        # Create mask for extracting LSBs
        mask = (1 << bits_per_channel) - 1

        # Extract bits
        binary_message = ''
        for pixel in flat_img:
            bits = format(pixel & mask, f'0{bits_per_channel}b')
            binary_message += bits

            # Check for delimiter
            if binary_message.endswith(self.delimiter):
                binary_message = binary_message[:-len(self.delimiter)]
                break

        # Convert binary to bytes
        message_bytes = binary_to_bytes(binary_message)

        # Extract message with metadata
        try:
            extracted_message, _ = extract_message_with_metadata(message_bytes)
        except ValueError as e:
            raise ValueError(f"Failed to extract message: {e}")

        # Decrypt if password provided
        if password:
            extracted_message = self.crypto.decrypt(extracted_message, password)

        # Convert to string
        return extracted_message.decode('utf-8')

    def encode_file(self, image_path: str, file_path: str, output_path: str,
                    password: Optional[str] = None) -> dict:
        """
        Encode entire file into image

        Args:
            image_path: Path to cover image
            file_path: Path to file to hide
            output_path: Path to save stego image
            password: Optional password for encryption

        Returns:
            Dictionary with encoding statistics
        """
        # Read file
        with open(file_path, 'rb') as f:
            file_data = f.read()

        # Encrypt if password provided
        if password:
            file_data = self.crypto.encrypt(file_data, password)

        # Load image
        img = Image.open(image_path)
        img_array = np.array(img, dtype=np.uint8)

        # Add metadata
        message_with_metadata = prepare_message_with_metadata(file_data)

        # Convert to binary
        binary_message = bytes_to_binary(message_with_metadata) + self.delimiter

        # Check capacity
        total_pixels = img_array.size
        if len(binary_message) > total_pixels:
            raise ValueError(f"File too large. Max capacity: {total_pixels // 8} bytes, "
                           f"File size: {len(file_data)} bytes")

        # Flatten and encode
        flat_img = img_array.flatten()
        for i in range(len(binary_message)):
            flat_img[i] = (flat_img[i] & 0xFE) | int(binary_message[i])

        # Reshape and save
        stego_img = flat_img.reshape(img_array.shape)
        result_img = Image.fromarray(stego_img)
        result_img.save(output_path, format='PNG')

        return {
            'file_size': len(file_data),
            'capacity': self.calculate_capacity(image_path),
            'encrypted': password is not None
        }

    def decode_file(self, stego_path: str, output_path: str,
                    password: Optional[str] = None):
        """
        Decode file from stego image

        Args:
            stego_path: Path to stego image
            output_path: Path to save extracted file
            password: Optional password for decryption
        """
        # Load and extract
        img = Image.open(stego_path)
        img_array = np.array(img, dtype=np.uint8)
        flat_img = img_array.flatten()

        # Extract bits
        binary_message = ''
        for pixel in flat_img:
            binary_message += str(pixel & 1)
            if binary_message.endswith(self.delimiter):
                binary_message = binary_message[:-len(self.delimiter)]
                break

        # Convert to bytes
        message_bytes = binary_to_bytes(binary_message)

        # Extract with metadata
        extracted_data, _ = extract_message_with_metadata(message_bytes)

        # Decrypt if needed
        if password:
            extracted_data = self.crypto.decrypt(extracted_data, password)

        # Save file
        with open(output_path, 'wb') as f:
            f.write(extracted_data)
