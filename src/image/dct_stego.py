"""
DCT-based Image Steganography
Uses Discrete Cosine Transform to hide data in frequency domain
More robust to compression than LSB
"""

import numpy as np
from PIL import Image
import cv2
from typing import Optional, Tuple
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from src.utils.crypto import CryptoHandler, bytes_to_binary, binary_to_bytes
from src.utils.helpers import prepare_message_with_metadata, extract_message_with_metadata


class DCTSteganography:
    """DCT-based steganography for JPEG images"""

    def __init__(self, quality: int = 90):
        self.crypto = CryptoHandler()
        self.delimiter = '1111111111111110'
        self.quality = quality  # JPEG quality for saving
        self.block_size = 8  # DCT block size

    def calculate_capacity(self, image_path: str) -> int:
        """
        Calculate maximum capacity of image in bytes

        Args:
            image_path: Path to image file

        Returns:
            Maximum capacity in bytes
        """
        img = cv2.imread(image_path, cv2.IMREAD_COLOR)
        height, width = img.shape[:2]

        # Number of 8x8 blocks
        blocks_h = height // self.block_size
        blocks_w = width // self.block_size

        # Each block can store a few bits (conservatively 1 bit per block per channel)
        total_blocks = blocks_h * blocks_w * 3  # 3 color channels

        # Reserve space for metadata
        max_bits = total_blocks - 32 - len(self.delimiter)

        return max_bits // 8

    def _apply_dct(self, block: np.ndarray) -> np.ndarray:
        """Apply DCT to 8x8 block"""
        return cv2.dct(np.float32(block))

    def _apply_idct(self, block: np.ndarray) -> np.ndarray:
        """Apply inverse DCT to 8x8 block"""
        return cv2.idct(block)

    def _embed_bit_in_block(self, dct_block: np.ndarray, bit: str) -> np.ndarray:
        """
        Embed a bit in DCT block by modifying mid-frequency coefficient

        Args:
            dct_block: 8x8 DCT block
            bit: '0' or '1'

        Returns:
            Modified DCT block
        """
        # Use middle frequency coefficients (more robust than high freq, less visible than low freq)
        # Position (4, 3) is a good middle-frequency position
        coeff_pos = (4, 3)

        # Quantization step
        q = 10

        # Get coefficient
        coeff = dct_block[coeff_pos]

        # Quantize
        quantized = round(coeff / q)

        # Embed bit in LSB of quantized coefficient
        if bit == '1':
            if quantized % 2 == 0:
                quantized += 1
        else:  # bit == '0'
            if quantized % 2 == 1:
                quantized += 1

        # Dequantize
        dct_block[coeff_pos] = quantized * q

        return dct_block

    def _extract_bit_from_block(self, dct_block: np.ndarray) -> str:
        """
        Extract embedded bit from DCT block

        Args:
            dct_block: 8x8 DCT block

        Returns:
            Extracted bit ('0' or '1')
        """
        coeff_pos = (4, 3)
        q = 10

        # Get and quantize coefficient
        coeff = dct_block[coeff_pos]
        quantized = round(coeff / q)

        # Extract LSB
        return '1' if quantized % 2 == 1 else '0'

    def encode(self, image_path: str, message: str, output_path: str,
               password: Optional[str] = None) -> dict:
        """
        Encode message into image using DCT

        Args:
            image_path: Path to cover image
            message: Message to hide
            output_path: Path to save stego image
            password: Optional password for encryption

        Returns:
            Dictionary with encoding statistics
        """
        # Load image
        img = cv2.imread(image_path, cv2.IMREAD_COLOR)
        if img is None:
            raise ValueError(f"Could not load image: {image_path}")

        height, width, channels = img.shape

        # Ensure dimensions are multiples of block_size
        height = (height // self.block_size) * self.block_size
        width = (width // self.block_size) * self.block_size
        img = img[:height, :width]

        # Convert message to bytes
        message_bytes = message.encode('utf-8')

        # Encrypt if password provided
        if password:
            message_bytes = self.crypto.encrypt(message_bytes, password)

        # Add metadata
        message_with_metadata = prepare_message_with_metadata(message_bytes)

        # Convert to binary
        binary_message = bytes_to_binary(message_with_metadata) + self.delimiter

        # Check capacity
        capacity = self.calculate_capacity(image_path)
        if len(message_bytes) > capacity:
            raise ValueError(f"Message too large. Max capacity: {capacity} bytes, "
                           f"Message size: {len(message_bytes)} bytes")

        # Process each channel
        stego_img = img.copy().astype(np.float32)
        bit_idx = 0

        for channel in range(channels):
            if bit_idx >= len(binary_message):
                break

            for i in range(0, height, self.block_size):
                if bit_idx >= len(binary_message):
                    break

                for j in range(0, width, self.block_size):
                    if bit_idx >= len(binary_message):
                        break

                    # Extract block
                    block = stego_img[i:i+self.block_size, j:j+self.block_size, channel]

                    # Apply DCT
                    dct_block = self._apply_dct(block)

                    # Embed bit
                    dct_block = self._embed_bit_in_block(dct_block, binary_message[bit_idx])

                    # Apply inverse DCT
                    modified_block = self._apply_idct(dct_block)

                    # Update image
                    stego_img[i:i+self.block_size, j:j+self.block_size, channel] = modified_block

                    bit_idx += 1

        # Clip values and convert back to uint8
        stego_img = np.clip(stego_img, 0, 255).astype(np.uint8)

        # Save image
        cv2.imwrite(output_path, stego_img, [cv2.IMWRITE_JPEG_QUALITY, self.quality])

        return {
            'original_size': os.path.getsize(image_path),
            'stego_size': os.path.getsize(output_path),
            'message_size': len(message_bytes),
            'capacity': capacity,
            'utilization': (len(message_bytes) / capacity) * 100,
            'encrypted': password is not None,
            'method': 'DCT'
        }

    def decode(self, stego_path: str, password: Optional[str] = None) -> str:
        """
        Decode message from stego image

        Args:
            stego_path: Path to stego image
            password: Optional password for decryption

        Returns:
            Decoded message
        """
        # Load stego image
        img = cv2.imread(stego_path, cv2.IMREAD_COLOR)
        if img is None:
            raise ValueError(f"Could not load image: {stego_path}")

        height, width, channels = img.shape

        # Extract bits
        binary_message = ''
        found_delimiter = False

        for channel in range(channels):
            if found_delimiter:
                break

            for i in range(0, height, self.block_size):
                if found_delimiter:
                    break

                for j in range(0, width, self.block_size):
                    # Extract block
                    block = img[i:i+self.block_size, j:j+self.block_size, channel].astype(np.float32)

                    if block.shape[0] != self.block_size or block.shape[1] != self.block_size:
                        continue

                    # Apply DCT
                    dct_block = self._apply_dct(block)

                    # Extract bit
                    bit = self._extract_bit_from_block(dct_block)
                    binary_message += bit

                    # Check for delimiter
                    if binary_message.endswith(self.delimiter):
                        binary_message = binary_message[:-len(self.delimiter)]
                        found_delimiter = True
                        break

        if not found_delimiter:
            raise ValueError("Delimiter not found. Image may not contain hidden message.")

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
