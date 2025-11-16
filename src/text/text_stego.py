"""
Text Steganography
Multiple techniques for hiding data in text
"""

from typing import Optional, List
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from src.utils.crypto import CryptoHandler, bytes_to_binary, binary_to_bytes


class ZeroWidthSteganography:
    """
    Steganography using zero-width Unicode characters
    Uses zero-width joiner (U+200D) and zero-width non-joiner (U+200C)
    """

    def __init__(self):
        self.crypto = CryptoHandler()
        self.zero = '\u200C'  # Zero-width non-joiner (represents 0)
        self.one = '\u200D'   # Zero-width joiner (represents 1)
        self.delimiter = self.one * 8  # 8 ones as delimiter

    def encode(self, cover_text: str, message: str, password: Optional[str] = None) -> str:
        """
        Encode message into cover text using zero-width characters

        Args:
            cover_text: Cover text to hide message in
            message: Message to hide
            password: Optional password for encryption

        Returns:
            Cover text with hidden message
        """
        # Convert message to bytes
        message_bytes = message.encode('utf-8')

        # Encrypt if password provided
        if password:
            message_bytes = self.crypto.encrypt(message_bytes, password)

        # Convert to binary
        binary = bytes_to_binary(message_bytes)

        # Convert binary to zero-width characters
        hidden_chars = ''
        for bit in binary:
            hidden_chars += self.one if bit == '1' else self.zero

        # Add delimiter
        hidden_chars += self.delimiter

        # Insert hidden characters between words
        words = cover_text.split(' ')

        if len(hidden_chars) > len(words) - 1:
            raise ValueError(f"Cover text too short. Need at least {len(hidden_chars)} spaces, "
                           f"got {len(words) - 1}")

        # Distribute zero-width characters evenly
        chars_per_space = len(hidden_chars) // (len(words) - 1)
        remainder = len(hidden_chars) % (len(words) - 1)

        result = []
        char_idx = 0

        for i, word in enumerate(words):
            result.append(word)

            if i < len(words) - 1:  # Not the last word
                # Calculate how many characters to insert
                num_chars = chars_per_space + (1 if i < remainder else 0)
                end_idx = min(char_idx + num_chars, len(hidden_chars))

                # Insert zero-width characters before the space
                result.append(hidden_chars[char_idx:end_idx])
                result.append(' ')

                char_idx = end_idx

        return ''.join(result)

    def decode(self, stego_text: str, password: Optional[str] = None) -> str:
        """
        Decode message from stego text

        Args:
            stego_text: Text with hidden message
            password: Optional password for decryption

        Returns:
            Decoded message
        """
        # Extract zero-width characters
        binary = ''
        for char in stego_text:
            if char == self.zero:
                binary += '0'
            elif char == self.one:
                binary += '1'

        # Find delimiter
        delimiter_binary = '1' * 8
        if delimiter_binary in binary:
            binary = binary[:binary.index(delimiter_binary)]
        else:
            raise ValueError("Delimiter not found in text")

        # Convert binary to bytes
        message_bytes = binary_to_bytes(binary)

        # Decrypt if password provided
        if password:
            message_bytes = self.crypto.decrypt(message_bytes, password)

        return message_bytes.decode('utf-8')


class WhitespaceSteganography:
    """
    Steganography using whitespace (spaces and tabs)
    Uses space for 0 and tab for 1
    """

    def __init__(self):
        self.crypto = CryptoHandler()
        self.delimiter = '\t' * 8  # 8 tabs as delimiter

    def encode(self, cover_text: str, message: str, password: Optional[str] = None) -> str:
        """
        Encode message using whitespace at end of lines

        Args:
            cover_text: Cover text to hide message in
            message: Message to hide
            password: Optional password for encryption

        Returns:
            Text with hidden message in trailing whitespace
        """
        # Convert message to bytes
        message_bytes = message.encode('utf-8')

        # Encrypt if password provided
        if password:
            message_bytes = self.crypto.encrypt(message_bytes, password)

        # Convert to binary
        binary = bytes_to_binary(message_bytes)

        # Convert binary to whitespace (space = 0, tab = 1)
        hidden_ws = ''
        for bit in binary:
            hidden_ws += '\t' if bit == '1' else ' '

        # Add delimiter
        hidden_ws += self.delimiter

        # Split text into lines
        lines = cover_text.split('\n')

        if len(hidden_ws) > len(lines):
            raise ValueError(f"Cover text too short. Need at least {len(hidden_ws)} lines, "
                           f"got {len(lines)}")

        # Add whitespace to end of lines
        result = []
        for i, line in enumerate(lines):
            if i < len(hidden_ws):
                result.append(line + hidden_ws[i])
            else:
                result.append(line)

        return '\n'.join(result)

    def decode(self, stego_text: str, password: Optional[str] = None) -> str:
        """
        Decode message from whitespace

        Args:
            stego_text: Text with hidden message
            password: Optional password for decryption

        Returns:
            Decoded message
        """
        # Extract trailing whitespace from each line
        lines = stego_text.split('\n')
        binary = ''

        for line in lines:
            # Get trailing whitespace
            stripped = line.rstrip(' \t')
            trailing = line[len(stripped):]

            # Convert whitespace to binary
            for char in trailing:
                if char == ' ':
                    binary += '0'
                elif char == '\t':
                    binary += '1'

        # Find delimiter
        delimiter_binary = '1' * 8
        if delimiter_binary in binary:
            binary = binary[:binary.index(delimiter_binary)]
        else:
            raise ValueError("Delimiter not found in text")

        # Convert binary to bytes
        message_bytes = binary_to_bytes(binary)

        # Decrypt if password provided
        if password:
            message_bytes = self.crypto.decrypt(message_bytes, password)

        return message_bytes.decode('utf-8')


class CharacterSubstitutionSteganography:
    """
    Steganography using homoglyph character substitution
    Uses visually similar characters to encode data
    """

    def __init__(self):
        self.crypto = CryptoHandler()

        # Homoglyph pairs (normal, substitute)
        self.homoglyphs = {
            'a': ('a', 'а'),  # Latin a, Cyrillic а
            'e': ('e', 'е'),  # Latin e, Cyrillic е
            'o': ('o', 'о'),  # Latin o, Cyrillic о
            'p': ('p', 'р'),  # Latin p, Cyrillic р
            'c': ('c', 'с'),  # Latin c, Cyrillic с
            'x': ('x', 'х'),  # Latin x, Cyrillic х
        }

        self.reverse_map = {}
        for key, (normal, sub) in self.homoglyphs.items():
            self.reverse_map[sub] = normal

    def encode(self, cover_text: str, message: str, password: Optional[str] = None) -> str:
        """
        Encode message using character substitution

        Args:
            cover_text: Cover text
            message: Message to hide
            password: Optional password

        Returns:
            Text with substituted characters
        """
        # Convert message to bytes
        message_bytes = message.encode('utf-8')

        # Encrypt if password provided
        if password:
            message_bytes = self.crypto.encrypt(message_bytes, password)

        # Convert to binary
        binary = bytes_to_binary(message_bytes)

        # Find substitutable characters in cover text
        substitutable_positions = []
        for i, char in enumerate(cover_text.lower()):
            if char in self.homoglyphs:
                substitutable_positions.append(i)

        if len(binary) > len(substitutable_positions):
            raise ValueError(f"Cover text doesn't have enough substitutable characters. "
                           f"Need {len(binary)}, got {len(substitutable_positions)}")

        # Perform substitution
        result = list(cover_text)
        for i, pos in enumerate(substitutable_positions[:len(binary)]):
            if binary[i] == '1':
                char = cover_text[pos]
                char_lower = char.lower()
                if char_lower in self.homoglyphs:
                    _, substitute = self.homoglyphs[char_lower]
                    # Preserve case
                    if char.isupper():
                        substitute = substitute.upper()
                    result[pos] = substitute

        return ''.join(result)

    def decode(self, stego_text: str, password: Optional[str] = None) -> str:
        """
        Decode message from character substitution

        Args:
            stego_text: Text with substituted characters
            password: Optional password

        Returns:
            Decoded message
        """
        # Extract binary from substituted characters
        binary = ''

        for char in stego_text:
            char_lower = char.lower()
            if char_lower in self.reverse_map:
                binary += '1'
            elif char_lower in [normal for normal, _ in self.homoglyphs.values()]:
                binary += '0'

        if not binary:
            raise ValueError("No hidden message found")

        # Convert binary to bytes
        message_bytes = binary_to_bytes(binary)

        # Decrypt if password provided
        if password:
            try:
                message_bytes = self.crypto.decrypt(message_bytes, password)
            except:
                raise ValueError("Failed to decrypt. Incorrect password or no hidden message.")

        return message_bytes.decode('utf-8', errors='ignore')
