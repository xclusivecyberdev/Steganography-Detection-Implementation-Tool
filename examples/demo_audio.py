"""
Audio Steganography Demonstration
Shows encoding and decoding in WAV files
"""

import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.audio.wav_stego import WAVSteganography
import numpy as np
import wave


def create_test_audio(path, duration=3, sample_rate=44100):
    """Create a test WAV file with simple tone"""
    # Generate a simple sine wave
    t = np.linspace(0, duration, int(sample_rate * duration))
    frequency = 440  # A4 note
    audio_data = (np.sin(2 * np.pi * frequency * t) * 32767 * 0.3).astype(np.int16)

    # Write WAV file
    with wave.open(path, 'w') as wav:
        wav.setnchannels(1)  # Mono
        wav.setsampwidth(2)  # 16-bit
        wav.setframerate(sample_rate)
        wav.writeframes(audio_data.tobytes())

    print(f"Created test audio: {path} ({duration}s, {sample_rate}Hz)")


def demo_audio_basic():
    """Demonstrate basic audio steganography"""
    print("=" * 70)
    print("AUDIO STEGANOGRAPHY DEMO - BASIC")
    print("=" * 70)

    wav_stego = WAVSteganography()

    # Create test audio
    cover_path = "/tmp/cover_audio.wav"
    stego_path = "/tmp/stego_audio.wav"
    create_test_audio(cover_path)

    # Message to hide
    secret_message = "This is a secret message hidden in audio!"

    print(f"\nOriginal message: {secret_message}")
    print(f"Message length: {len(secret_message)} characters")

    # Get audio info
    info = wav_stego.get_audio_info(cover_path)
    print(f"\nAudio info:")
    print(f"  Channels: {info['channels']}")
    print(f"  Sample rate: {info['frame_rate']} Hz")
    print(f"  Duration: {info['duration']:.2f} seconds")

    # Calculate capacity
    capacity = wav_stego.calculate_capacity(cover_path)
    print(f"  Capacity: {capacity} bytes")

    # Encode
    print("\nEncoding message...")
    stats = wav_stego.encode(cover_path, secret_message, stego_path)

    print(f"✓ Encoding successful!")
    print(f"  Utilization: {stats['utilization']:.2f}%")

    # Decode
    print("\nDecoding message...")
    decoded_message = wav_stego.decode(stego_path)

    print(f"✓ Decoding successful!")
    print(f"  Decoded message: {decoded_message}")

    # Verify
    if decoded_message == secret_message:
        print("\n✓ SUCCESS: Original and decoded messages match!")
    else:
        print("\n✗ ERROR: Messages don't match!")

    print("\n" + "=" * 70)


def demo_audio_encrypted():
    """Demonstrate encrypted audio steganography"""
    print("\n" + "=" * 70)
    print("AUDIO STEGANOGRAPHY DEMO - WITH ENCRYPTION")
    print("=" * 70)

    wav_stego = WAVSteganography()

    # Create test audio
    cover_path = "/tmp/cover_audio_enc.wav"
    stego_path = "/tmp/stego_audio_enc.wav"
    create_test_audio(cover_path, duration=5)

    # Message and password
    secret_message = "Encrypted audio steganography is very secure!"
    password = "audioPassword789"

    print(f"\nOriginal message: {secret_message}")
    print(f"Password: {password}")

    # Encode with password
    print("\nEncoding with encryption...")
    stats = wav_stego.encode(cover_path, secret_message, stego_path, password=password)

    print(f"✓ Encoding successful!")
    print(f"  Encrypted: {stats['encrypted']}")

    # Decode with password
    print("\nDecoding with password...")
    decoded_message = wav_stego.decode(stego_path, password=password)

    print(f"✓ Decoding successful!")
    print(f"  Decoded message: {decoded_message}")

    if decoded_message == secret_message:
        print("\n✓ SUCCESS: Original and decoded messages match!")

    print("\n" + "=" * 70)


def demo_audio_capacity():
    """Demonstrate audio capacity with different parameters"""
    print("\n" + "=" * 70)
    print("AUDIO STEGANOGRAPHY DEMO - CAPACITY ANALYSIS")
    print("=" * 70)

    wav_stego = WAVSteganography()

    # Create audio files with different durations
    durations = [1, 3, 5, 10]

    print("\nCapacity analysis for different audio durations:\n")

    for duration in durations:
        path = f"/tmp/audio_{duration}s.wav"
        create_test_audio(path, duration=duration)

        capacity = wav_stego.calculate_capacity(path, bits_per_sample=1)
        info = wav_stego.get_audio_info(path)

        print(f"{duration}s audio:")
        print(f"  Samples: {info['n_frames']}")
        print(f"  Capacity (1 bit/sample): {capacity} bytes")
        print(f"  Can hide ~{capacity // 100} characters (with encryption overhead)")
        print()

    print("=" * 70)


if __name__ == "__main__":
    demo_audio_basic()
    demo_audio_encrypted()
    demo_audio_capacity()
    print("\nAll audio demonstrations completed!")
