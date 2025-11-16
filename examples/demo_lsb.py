"""
LSB Image Steganography Demonstration
Shows encoding and decoding with LSB method
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.image.lsb_stego import LSBSteganography
from PIL import Image
import numpy as np


def create_test_image(path, width=400, height=300):
    """Create a test image"""
    # Create a random image
    img_array = np.random.randint(0, 256, (height, width, 3), dtype=np.uint8)
    img = Image.fromarray(img_array)
    img.save(path, 'PNG')
    print(f"Created test image: {path}")


def demo_lsb_basic():
    """Demonstrate basic LSB steganography"""
    print("=" * 70)
    print("LSB STEGANOGRAPHY DEMO - BASIC")
    print("=" * 70)

    lsb = LSBSteganography()

    # Create test image
    cover_path = "/tmp/cover_lsb.png"
    stego_path = "/tmp/stego_lsb.png"
    create_test_image(cover_path)

    # Message to hide
    secret_message = "This is a secret message hidden using LSB steganography!"

    print(f"\nOriginal message: {secret_message}")
    print(f"Message length: {len(secret_message)} characters")

    # Calculate capacity
    capacity = lsb.calculate_capacity(cover_path)
    print(f"Image capacity: {capacity} bytes")

    # Encode
    print("\nEncoding message...")
    stats = lsb.encode(cover_path, secret_message, stego_path)

    print(f"✓ Encoding successful!")
    print(f"  Utilization: {stats['utilization']:.2f}%")
    print(f"  Bits per channel: {stats['bits_per_channel']}")

    # Decode
    print("\nDecoding message...")
    decoded_message = lsb.decode(stego_path)

    print(f"✓ Decoding successful!")
    print(f"  Decoded message: {decoded_message}")

    # Verify
    if decoded_message == secret_message:
        print("\n✓ SUCCESS: Original and decoded messages match!")
    else:
        print("\n✗ ERROR: Messages don't match!")

    print("\n" + "=" * 70)


def demo_lsb_encrypted():
    """Demonstrate encrypted LSB steganography"""
    print("\n" + "=" * 70)
    print("LSB STEGANOGRAPHY DEMO - WITH ENCRYPTION")
    print("=" * 70)

    lsb = LSBSteganography()

    # Create test image
    cover_path = "/tmp/cover_lsb_enc.png"
    stego_path = "/tmp/stego_lsb_enc.png"
    create_test_image(cover_path)

    # Message and password
    secret_message = "This message is encrypted with a password!"
    password = "mySecretPassword123"

    print(f"\nOriginal message: {secret_message}")
    print(f"Password: {password}")

    # Encode with password
    print("\nEncoding with encryption...")
    stats = lsb.encode(cover_path, secret_message, stego_path, password=password)

    print(f"✓ Encoding successful!")
    print(f"  Encrypted: {stats['encrypted']}")

    # Try to decode without password (should fail)
    print("\nTrying to decode without password...")
    try:
        decoded = lsb.decode(stego_path)
        print(f"Decoded (no password): {decoded}")
    except Exception as e:
        print(f"✓ Correctly failed without password: {str(e)[:50]}...")

    # Decode with correct password
    print("\nDecoding with correct password...")
    decoded_message = lsb.decode(stego_path, password=password)

    print(f"✓ Decoding successful!")
    print(f"  Decoded message: {decoded_message}")

    # Verify
    if decoded_message == secret_message:
        print("\n✓ SUCCESS: Original and decoded messages match!")
    else:
        print("\n✗ ERROR: Messages don't match!")

    print("\n" + "=" * 70)


def demo_lsb_multi_bit():
    """Demonstrate multi-bit LSB steganography"""
    print("\n" + "=" * 70)
    print("LSB STEGANOGRAPHY DEMO - MULTI-BIT")
    print("=" * 70)

    lsb = LSBSteganography()

    # Create test image
    cover_path = "/tmp/cover_lsb_multi.png"
    create_test_image(cover_path, 800, 600)

    # Long message
    secret_message = "A" * 1000  # 1000 character message

    print(f"\nMessage length: {len(secret_message)} characters")

    # Test different bits per channel
    for bits in [1, 2, 3, 4]:
        stego_path = f"/tmp/stego_lsb_{bits}bit.png"

        print(f"\n--- Using {bits} bit(s) per channel ---")

        try:
            stats = lsb.encode(cover_path, secret_message, stego_path, bits_per_channel=bits)
            decoded = lsb.decode(stego_path, bits_per_channel=bits)

            print(f"  ✓ Success!")
            print(f"  Capacity: {stats['capacity']} bytes")
            print(f"  Utilization: {stats['utilization']:.2f}%")
            print(f"  Match: {decoded == secret_message}")

        except Exception as e:
            print(f"  ✗ Failed: {str(e)[:50]}...")

    print("\n" + "=" * 70)


if __name__ == "__main__":
    demo_lsb_basic()
    demo_lsb_encrypted()
    demo_lsb_multi_bit()
    print("\nAll LSB demonstrations completed!")
