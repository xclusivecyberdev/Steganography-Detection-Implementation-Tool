"""
Cryptographic utilities for password protection and encryption
"""

import hashlib
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
from Crypto.Protocol.KDF import PBKDF2
import base64


class CryptoHandler:
    """Handles encryption and decryption of messages"""

    def __init__(self):
        self.key_size = 32  # 256-bit key
        self.salt_size = 16
        self.iterations = 100000

    def derive_key(self, password: str, salt: bytes) -> bytes:
        """Derive encryption key from password using PBKDF2"""
        return PBKDF2(password, salt, dkLen=self.key_size, count=self.iterations)

    def encrypt(self, data: bytes, password: str) -> bytes:
        """
        Encrypt data with password
        Returns: salt + nonce + tag + ciphertext
        """
        # Generate random salt
        salt = get_random_bytes(self.salt_size)

        # Derive key from password
        key = self.derive_key(password, salt)

        # Create cipher
        cipher = AES.new(key, AES.MODE_EAX)
        nonce = cipher.nonce

        # Encrypt data
        ciphertext, tag = cipher.encrypt_and_digest(data)

        # Combine all components
        return salt + nonce + tag + ciphertext

    def decrypt(self, encrypted_data: bytes, password: str) -> bytes:
        """Decrypt data with password"""
        try:
            # Extract components
            salt = encrypted_data[:self.salt_size]
            nonce = encrypted_data[self.salt_size:self.salt_size + 16]
            tag = encrypted_data[self.salt_size + 16:self.salt_size + 32]
            ciphertext = encrypted_data[self.salt_size + 32:]

            # Derive key
            key = self.derive_key(password, salt)

            # Create cipher and decrypt
            cipher = AES.new(key, AES.MODE_EAX, nonce=nonce)
            plaintext = cipher.decrypt_and_verify(ciphertext, tag)

            return plaintext
        except Exception as e:
            raise ValueError(f"Decryption failed. Incorrect password or corrupted data: {e}")

    def hash_data(self, data: bytes) -> str:
        """Generate SHA-256 hash of data"""
        return hashlib.sha256(data).hexdigest()


def text_to_binary(text: str) -> str:
    """Convert text to binary string"""
    return ''.join(format(ord(char), '08b') for char in text)


def binary_to_text(binary: str) -> str:
    """Convert binary string to text"""
    chars = [binary[i:i+8] for i in range(0, len(binary), 8)]
    return ''.join(chr(int(char, 2)) for char in chars if len(char) == 8)


def bytes_to_binary(data: bytes) -> str:
    """Convert bytes to binary string"""
    return ''.join(format(byte, '08b') for byte in data)


def binary_to_bytes(binary: str) -> bytes:
    """Convert binary string to bytes"""
    # Pad binary string to be multiple of 8
    padding = (8 - len(binary) % 8) % 8
    binary = binary + '0' * padding

    bytes_list = [int(binary[i:i+8], 2) for i in range(0, len(binary), 8)]
    return bytes(bytes_list)
