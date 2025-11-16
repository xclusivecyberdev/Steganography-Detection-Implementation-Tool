"""
Audio Steganography for WAV files
Hides data in the least significant bits of audio samples
"""

import wave
import numpy as np
from typing import Optional
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from src.utils.crypto import CryptoHandler, bytes_to_binary, binary_to_bytes
from src.utils.helpers import prepare_message_with_metadata, extract_message_with_metadata


class WAVSteganography:
    """LSB steganography for WAV audio files"""

    def __init__(self):
        self.crypto = CryptoHandler()
        self.delimiter = '1111111111111110'

    def calculate_capacity(self, audio_path: str, bits_per_sample: int = 1) -> int:
        """
        Calculate maximum capacity of audio file in bytes

        Args:
            audio_path: Path to WAV file
            bits_per_sample: Number of LSBs to use per sample

        Returns:
            Maximum capacity in bytes
        """
        with wave.open(audio_path, 'rb') as wav:
            n_frames = wav.getnframes()
            n_channels = wav.getnchannels()

            # Total samples = frames * channels
            total_samples = n_frames * n_channels

            # Total bits available
            max_bits = total_samples * bits_per_sample

            # Reserve space for metadata and delimiter
            max_bits -= (32 + len(self.delimiter))

            return max_bits // 8

    def encode(self, audio_path: str, message: str, output_path: str,
               password: Optional[str] = None, bits_per_sample: int = 1) -> dict:
        """
        Encode message into WAV audio file

        Args:
            audio_path: Path to cover audio file
            message: Message to hide
            output_path: Path to save stego audio file
            password: Optional password for encryption
            bits_per_sample: Number of LSBs to use (1-2 recommended)

        Returns:
            Dictionary with encoding statistics
        """
        # Validate bits_per_sample
        if bits_per_sample < 1 or bits_per_sample > 4:
            raise ValueError("bits_per_sample must be between 1 and 4")

        # Read WAV file
        with wave.open(audio_path, 'rb') as wav:
            params = wav.getparams()
            n_channels = params.nchannels
            sampwidth = params.sampwidth
            framerate = params.framerate
            n_frames = params.nframes

            # Read audio data
            audio_data = wav.readframes(n_frames)

        # Convert to numpy array
        if sampwidth == 1:  # 8-bit
            dtype = np.uint8
        elif sampwidth == 2:  # 16-bit
            dtype = np.int16
        else:
            raise ValueError(f"Unsupported sample width: {sampwidth}")

        audio_array = np.frombuffer(audio_data, dtype=dtype).copy()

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
        capacity = self.calculate_capacity(audio_path, bits_per_sample)
        if len(message_bytes) > capacity:
            raise ValueError(f"Message too large. Max capacity: {capacity} bytes, "
                           f"Message size: {len(message_bytes)} bytes")

        # Create bit mask
        mask = ~((1 << bits_per_sample) - 1)
        if dtype == np.int16:
            mask = np.int16(mask)

        # Encode message
        msg_idx = 0
        for i in range(len(audio_array)):
            if msg_idx >= len(binary_message):
                break

            # Clear LSBs
            audio_array[i] = audio_array[i] & mask

            # Get next bits
            bits_to_embed = min(bits_per_sample, len(binary_message) - msg_idx)
            bits = binary_message[msg_idx:msg_idx + bits_to_embed]

            # Pad if necessary
            if len(bits) < bits_per_sample:
                bits = bits + '0' * (bits_per_sample - len(bits))

            # Embed bits
            value = int(bits, 2)
            if dtype == np.int16 and value >= 2**(bits_per_sample - 1):
                # Handle negative values for signed int16
                value = value - 2**bits_per_sample

            audio_array[i] = audio_array[i] | value
            msg_idx += bits_to_embed

        # Write output WAV file
        with wave.open(output_path, 'wb') as wav:
            wav.setparams(params)
            wav.writeframes(audio_array.tobytes())

        return {
            'original_size': os.path.getsize(audio_path),
            'stego_size': os.path.getsize(output_path),
            'message_size': len(message_bytes),
            'capacity': capacity,
            'utilization': (len(message_bytes) / capacity) * 100,
            'encrypted': password is not None,
            'bits_per_sample': bits_per_sample,
            'sample_rate': framerate,
            'channels': n_channels
        }

    def decode(self, stego_path: str, password: Optional[str] = None,
               bits_per_sample: int = 1) -> str:
        """
        Decode message from stego audio file

        Args:
            stego_path: Path to stego audio file
            password: Optional password for decryption
            bits_per_sample: Number of LSBs used

        Returns:
            Decoded message
        """
        # Read WAV file
        with wave.open(stego_path, 'rb') as wav:
            params = wav.getparams()
            sampwidth = params.sampwidth
            n_frames = params.nframes

            # Read audio data
            audio_data = wav.readframes(n_frames)

        # Convert to numpy array
        if sampwidth == 1:
            dtype = np.uint8
        elif sampwidth == 2:
            dtype = np.int16
        else:
            raise ValueError(f"Unsupported sample width: {sampwidth}")

        audio_array = np.frombuffer(audio_data, dtype=dtype)

        # Create mask for extracting LSBs
        mask = (1 << bits_per_sample) - 1

        # Extract bits
        binary_message = ''
        for sample in audio_array:
            # Extract LSBs
            bits = sample & mask
            if dtype == np.int16 and bits < 0:
                bits = bits + 2**16

            bits_str = format(bits, f'0{bits_per_sample}b')[-bits_per_sample:]
            binary_message += bits_str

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

    def get_audio_info(self, audio_path: str) -> dict:
        """Get audio file information"""
        with wave.open(audio_path, 'rb') as wav:
            params = wav.getparams()
            return {
                'channels': params.nchannels,
                'sample_width': params.sampwidth,
                'frame_rate': params.framerate,
                'n_frames': params.nframes,
                'duration': params.nframes / params.framerate
            }
