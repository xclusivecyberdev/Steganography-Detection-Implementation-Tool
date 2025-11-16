"""
DCT Image Steganography Demonstration
Shows encoding and decoding with DCT method
"""

import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.image.dct_stego import DCTSteganography
import numpy as np
import cv2


def create_test_image_jpeg(path, width=512, height=512):
    """Create a test JPEG image"""
    img_array = np.random.randint(0, 256, (height, width, 3), dtype=np.uint8)
    cv2.imwrite(path, img_array, [cv2.IMWRITE_JPEG_QUALITY, 90])
    print(f"Created test image: {path}")


def demo_dct_basic():
    """Demonstrate basic DCT steganography"""
    print("=" * 70)
    print("DCT STEGANOGRAPHY DEMO - BASIC")
    print("=" * 70)

    dct = DCTSteganography(quality=90)

    # Create test image
    cover_path = "/tmp/cover_dct.jpg"
    stego_path = "/tmp/stego_dct.jpg"
    create_test_image_jpeg(cover_path)

    # Message to hide
    secret_message = "This message is hidden using DCT steganography!"

    print(f"\nOriginal message: {secret_message}")
    print(f"Message length: {len(secret_message)} characters")

    # Calculate capacity
    capacity = dct.calculate_capacity(cover_path)
    print(f"Image capacity: {capacity} bytes")

    # Encode
    print("\nEncoding message...")
    stats = dct.encode(cover_path, secret_message, stego_path)

    print(f"✓ Encoding successful!")
    print(f"  Method: {stats['method']}")
    print(f"  Utilization: {stats['utilization']:.2f}%")

    # Decode
    print("\nDecoding message...")
    decoded_message = dct.decode(stego_path)

    print(f"✓ Decoding successful!")
    print(f"  Decoded message: {decoded_message}")

    # Verify
    if decoded_message == secret_message:
        print("\n✓ SUCCESS: Original and decoded messages match!")
    else:
        print("\n✗ ERROR: Messages don't match!")

    print("\n" + "=" * 70)


def demo_dct_compression_resistance():
    """Demonstrate DCT resistance to JPEG compression"""
    print("\n" + "=" * 70)
    print("DCT STEGANOGRAPHY DEMO - COMPRESSION RESISTANCE")
    print("=" * 70)

    dct = DCTSteganography(quality=90)

    # Create test image
    cover_path = "/tmp/cover_dct_comp.jpg"
    stego_path = "/tmp/stego_dct_comp.jpg"
    compressed_path = "/tmp/stego_dct_compressed.jpg"
    create_test_image_jpeg(cover_path, 640, 480)

    # Message
    secret_message = "DCT is more robust to compression than LSB!"

    print(f"\nOriginal message: {secret_message}")

    # Encode
    print("\nEncoding message...")
    dct.encode(cover_path, secret_message, stego_path)
    print("✓ Encoding complete")

    # Apply light compression
    print("\nApplying JPEG compression...")
    img = cv2.imread(stego_path)
    cv2.imwrite(compressed_path, img, [cv2.IMWRITE_JPEG_QUALITY, 85])
    print("✓ Compression applied (quality: 85)")

    # Try to decode from compressed image
    print("\nDecoding from compressed image...")
    try:
        decoded_message = dct.decode(compressed_path)
        print(f"✓ Decoding successful!")
        print(f"  Decoded message: {decoded_message}")

        if decoded_message == secret_message:
            print("\n✓ SUCCESS: Message survived compression!")
        else:
            print("\n⚠ WARNING: Message partially corrupted")
    except Exception as e:
        print(f"\n✗ Decoding failed: {str(e)[:100]}...")
        print("Note: DCT method provides better resistance but may still fail with heavy compression")

    print("\n" + "=" * 70)


def demo_dct_encrypted():
    """Demonstrate encrypted DCT steganography"""
    print("\n" + "=" * 70)
    print("DCT STEGANOGRAPHY DEMO - WITH ENCRYPTION")
    print("=" * 70)

    dct = DCTSteganography(quality=95)

    # Create test image
    cover_path = "/tmp/cover_dct_enc.jpg"
    stego_path = "/tmp/stego_dct_enc.jpg"
    create_test_image_jpeg(cover_path)

    # Message and password
    secret_message = "Encrypted DCT steganography combines security with robustness!"
    password = "strongPassword456"

    print(f"\nOriginal message: {secret_message}")
    print(f"Password: {password}")

    # Encode with password
    print("\nEncoding with encryption...")
    stats = dct.encode(cover_path, secret_message, stego_path, password=password)

    print(f"✓ Encoding successful!")
    print(f"  Encrypted: {stats['encrypted']}")

    # Decode with password
    print("\nDecoding with password...")
    decoded_message = dct.decode(stego_path, password=password)

    print(f"✓ Decoding successful!")
    print(f"  Decoded message: {decoded_message}")

    if decoded_message == secret_message:
        print("\n✓ SUCCESS: Original and decoded messages match!")

    print("\n" + "=" * 70)


if __name__ == "__main__":
    demo_dct_basic()
    demo_dct_compression_resistance()
    demo_dct_encrypted()
    print("\nAll DCT demonstrations completed!")
