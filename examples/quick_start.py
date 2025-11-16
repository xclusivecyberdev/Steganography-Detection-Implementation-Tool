"""
Quick Start Guide - Simple examples to get started
"""

import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.image.lsb_stego import LSBSteganography
from PIL import Image
import numpy as np


def create_sample_image():
    """Create a simple test image"""
    print("Creating sample image...")
    img_array = np.random.randint(50, 200, (300, 400, 3), dtype=np.uint8)
    img = Image.fromarray(img_array)
    img.save('/tmp/sample_cover.png')
    print("✓ Sample image created: /tmp/sample_cover.png\n")
    return '/tmp/sample_cover.png'


def example_1_basic_hiding():
    """Example 1: Hide a simple message"""
    print("=" * 70)
    print("EXAMPLE 1: Basic Message Hiding")
    print("=" * 70 + "\n")

    # Create cover image
    cover = create_sample_image()

    # Initialize steganography
    lsb = LSBSteganography()

    # Your secret message
    secret = "Hello! This is my first hidden message."
    print(f"Secret message: '{secret}'")

    # Hide the message
    print("\nHiding message...")
    lsb.encode(cover, secret, '/tmp/stego.png')
    print("✓ Message hidden in: /tmp/stego.png")

    # Extract the message
    print("\nExtracting message...")
    decoded = lsb.decode('/tmp/stego.png')
    print(f"✓ Decoded message: '{decoded}'")

    # Verify
    if decoded == secret:
        print("\n✓ SUCCESS! Messages match perfectly.\n")
    else:
        print("\n✗ ERROR: Messages don't match!\n")


def example_2_password_protection():
    """Example 2: Hide message with password protection"""
    print("=" * 70)
    print("EXAMPLE 2: Password-Protected Message")
    print("=" * 70 + "\n")

    cover = create_sample_image()
    lsb = LSBSteganography()

    secret = "This message is protected with a password!"
    password = "mySecretPassword123"

    print(f"Secret message: '{secret}'")
    print(f"Password: '{password}'")

    # Encode with password
    print("\nEncoding with password...")
    lsb.encode(cover, secret, '/tmp/stego_encrypted.png', password=password)
    print("✓ Encrypted message hidden")

    # Try to decode without password (will fail/give garbage)
    print("\nTrying to decode WITHOUT password...")
    try:
        wrong = lsb.decode('/tmp/stego_encrypted.png')
        print(f"Without password: {wrong[:50]}... (garbage data)")
    except Exception as e:
        print(f"✓ Correctly failed: {str(e)[:50]}...")

    # Decode with correct password
    print("\nDecoding WITH correct password...")
    decoded = lsb.decode('/tmp/stego_encrypted.png', password=password)
    print(f"✓ Decoded message: '{decoded}'")

    if decoded == secret:
        print("\n✓ SUCCESS! Password protection works.\n")


def example_3_capacity_check():
    """Example 3: Check how much data you can hide"""
    print("=" * 70)
    print("EXAMPLE 3: Checking Capacity")
    print("=" * 70 + "\n")

    cover = create_sample_image()
    lsb = LSBSteganography()

    # Check capacity
    capacity = lsb.calculate_capacity(cover)

    print(f"Cover image: /tmp/sample_cover.png")
    print(f"Maximum capacity: {capacity} bytes")
    print(f"That's approximately: {capacity} characters")
    print(f"Or about: {capacity // 100} average sentences")

    # Try hiding different sized messages
    print("\nTrying different message sizes:")

    sizes = [50, 100, 500]
    for size in sizes:
        if size <= capacity:
            msg = "A" * size
            try:
                lsb.encode(cover, msg, f'/tmp/test_{size}.png')
                utilization = (size / capacity) * 100
                print(f"  {size} bytes: ✓ Success (utilization: {utilization:.1f}%)")
            except:
                print(f"  {size} bytes: ✗ Failed")
        else:
            print(f"  {size} bytes: ✗ Too large (exceeds capacity)")

    print()


def example_4_visual_comparison():
    """Example 4: Compare original and stego images"""
    print("=" * 70)
    print("EXAMPLE 4: Visual Comparison")
    print("=" * 70 + "\n")

    from src.steganalysis.statistics import StatisticalAnalyzer

    cover = create_sample_image()
    lsb = LSBSteganography()
    analyzer = StatisticalAnalyzer()

    # Hide message
    secret = "This is a test message for visual comparison."
    lsb.encode(cover, secret, '/tmp/stego_compare.png')

    # Analyze differences
    print("Analyzing differences between original and stego images...")
    stats = analyzer.analyze_image_statistics(cover, '/tmp/stego_compare.png')

    print(f"\nStatistical comparison:")
    print(f"  MSE (Mean Squared Error): {stats['comparison']['mse']:.6f}")
    print(f"  PSNR (Peak Signal-to-Noise Ratio): {stats['comparison']['psnr']:.2f} dB")
    print(f"  Changed pixels: {stats['comparison']['changed_pixels']}")
    print(f"  Change percentage: {stats['comparison']['change_percentage']:.4f}%")

    print(f"\nInterpretation:")
    print(f"  PSNR > 40 dB: Excellent quality (imperceptible)")
    print(f"  PSNR 30-40 dB: Good quality (minimal visible changes)")
    print(f"  PSNR < 30 dB: Visible changes")

    if stats['comparison']['psnr'] > 40:
        print(f"\n✓ Your stego image has excellent quality!")
    print()


def example_5_detection_test():
    """Example 5: Test if hidden data can be detected"""
    print("=" * 70)
    print("EXAMPLE 5: Detection Test")
    print("=" * 70 + "\n")

    from src.steganalysis.detectors import ImageSteganalysis

    cover = create_sample_image()
    lsb = LSBSteganography()
    detector = ImageSteganalysis()

    # Create clean and stego images
    secret = "Testing detection!" * 10  # Larger message for easier detection
    lsb.encode(cover, secret, '/tmp/stego_detect.png')

    print("Testing detection on clean image...")
    clean_results = detector.analyze_image(cover)
    print(f"  Clean image: {'SUSPICIOUS' if clean_results['overall_suspicious'] else 'CLEAN'}")

    print("\nTesting detection on stego image...")
    stego_results = detector.analyze_image('/tmp/stego_detect.png')
    print(f"  Stego image: {'SUSPICIOUS' if stego_results['overall_suspicious'] else 'CLEAN'}")
    print(f"  Suspicious tests: {stego_results['suspicious_tests']}/{stego_results['total_tests']}")

    print("\nNote: Detection depends on message size and image characteristics.")
    print("Smaller messages are harder to detect.\n")


def main():
    """Run all examples"""
    print("\n" + "=" * 70)
    print("STEGANOGRAPHY TOOLKIT - QUICK START GUIDE")
    print("=" * 70 + "\n")

    print("This guide will walk you through 5 basic examples.\n")
    input("Press Enter to start...")

    example_1_basic_hiding()
    input("Press Enter for next example...")

    example_2_password_protection()
    input("Press Enter for next example...")

    example_3_capacity_check()
    input("Press Enter for next example...")

    example_4_visual_comparison()
    input("Press Enter for next example...")

    example_5_detection_test()

    print("=" * 70)
    print("QUICK START COMPLETE!")
    print("=" * 70)
    print("\nYou've learned:")
    print("  ✓ How to hide messages in images")
    print("  ✓ How to use password protection")
    print("  ✓ How to check capacity")
    print("  ✓ How to analyze image quality")
    print("  ✓ How detection works")
    print("\nNext steps:")
    print("  • Try the GUI: python gui.py")
    print("  • Run other demos in examples/")
    print("  • Read the full README.md")
    print("  • Experiment with audio and text steganography")
    print()


if __name__ == "__main__":
    main()
