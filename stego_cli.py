#!/usr/bin/env python3
"""
Steganography Toolkit - Command Line Interface
Main CLI for steganography operations
"""

import argparse
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from src.image.lsb_stego import LSBSteganography
from src.image.dct_stego import DCTSteganography
from src.audio.wav_stego import WAVSteganography
from src.text.text_stego import ZeroWidthSteganography, WhitespaceSteganography
from src.steganalysis.detectors import ImageSteganalysis, AudioSteganalysis, TextSteganalysis
from src.steganalysis.statistics import StatisticalAnalyzer
import json


def encode_image(args):
    """Encode message in image"""
    print(f"Encoding message into {args.cover}...")

    if args.method == 'lsb':
        stego = LSBSteganography()
        stats = stego.encode(
            args.cover,
            args.message or open(args.message_file).read(),
            args.output,
            password=args.password,
            bits_per_channel=args.bits
        )
    else:  # dct
        stego = DCTSteganography(quality=args.quality)
        stats = stego.encode(
            args.cover,
            args.message or open(args.message_file).read(),
            args.output,
            password=args.password
        )

    print("✓ Encoding successful!")
    print(f"  Output: {args.output}")
    print(f"  Message size: {stats['message_size']} bytes")
    print(f"  Capacity: {stats['capacity']} bytes")
    print(f"  Utilization: {stats['utilization']:.2f}%")


def decode_image(args):
    """Decode message from image"""
    print(f"Decoding message from {args.stego}...")

    if args.method == 'lsb':
        stego = LSBSteganography()
        message = stego.decode(args.stego, password=args.password, bits_per_channel=args.bits)
    else:  # dct
        stego = DCTSteganography()
        message = stego.decode(args.stego, password=args.password)

    print("✓ Decoding successful!")
    print(f"\nDecoded message:\n{message}")

    if args.output:
        with open(args.output, 'w') as f:
            f.write(message)
        print(f"\nMessage saved to: {args.output}")


def encode_audio(args):
    """Encode message in audio"""
    print(f"Encoding message into {args.cover}...")

    wav = WAVSteganography()
    stats = wav.encode(
        args.cover,
        args.message or open(args.message_file).read(),
        args.output,
        password=args.password,
        bits_per_sample=args.bits
    )

    print("✓ Encoding successful!")
    print(f"  Output: {args.output}")
    print(f"  Message size: {stats['message_size']} bytes")
    print(f"  Capacity: {stats['capacity']} bytes")
    print(f"  Utilization: {stats['utilization']:.2f}%")


def decode_audio(args):
    """Decode message from audio"""
    print(f"Decoding message from {args.stego}...")

    wav = WAVSteganography()
    message = wav.decode(args.stego, password=args.password, bits_per_sample=args.bits)

    print("✓ Decoding successful!")
    print(f"\nDecoded message:\n{message}")

    if args.output:
        with open(args.output, 'w') as f:
            f.write(message)
        print(f"\nMessage saved to: {args.output}")


def analyze_file(args):
    """Analyze file for steganography"""
    print(f"Analyzing {args.file}...")

    ext = os.path.splitext(args.file)[1].lower()

    if ext in ['.png', '.jpg', '.jpeg', '.bmp']:
        analyzer = ImageSteganalysis()
        results = analyzer.analyze_image(args.file)
    elif ext == '.wav':
        analyzer = AudioSteganalysis()
        results = analyzer.analyze_audio(args.file)
    else:
        print(f"Unsupported file type: {ext}")
        return

    print("\n" + "=" * 70)
    print("ANALYSIS RESULTS")
    print("=" * 70)

    print(f"\nOverall verdict: {'SUSPICIOUS' if results['overall_suspicious'] else 'CLEAN'}")
    print(f"Suspicious tests: {results['suspicious_tests']}/{results['total_tests']}")

    print("\nDetailed results:")
    for test in results['tests']:
        if 'error' not in test:
            status = "SUSPICIOUS" if test.get('suspicious') else "CLEAN"
            print(f"  {test['test']}: {status}")

    if args.output:
        with open(args.output, 'w') as f:
            json.dump(results, f, indent=2)
        print(f"\nDetailed results saved to: {args.output}")


def check_capacity(args):
    """Check capacity of file"""
    ext = os.path.splitext(args.file)[1].lower()

    if ext in ['.png', '.bmp']:
        stego = LSBSteganography()
        capacity = stego.calculate_capacity(args.file)
        print(f"Image capacity: {capacity} bytes ({capacity // 1024} KB)")
    elif ext == '.wav':
        wav = WAVSteganography()
        capacity = wav.calculate_capacity(args.file, bits_per_sample=1)
        print(f"Audio capacity: {capacity} bytes ({capacity // 1024} KB)")
    else:
        print(f"Unsupported file type: {ext}")


def main():
    """Main CLI function"""
    parser = argparse.ArgumentParser(
        description='Steganography Toolkit - Hide and detect data in files',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Encode message in image (LSB)
  %(prog)s encode-image -c cover.png -m "Secret" -o stego.png

  # Encode with password
  %(prog)s encode-image -c cover.png -m "Secret" -o stego.png -p password123

  # Decode message
  %(prog)s decode-image -s stego.png -p password123

  # Encode in audio
  %(prog)s encode-audio -c audio.wav -m "Secret" -o stego.wav

  # Analyze file
  %(prog)s analyze -f suspicious.png

  # Check capacity
  %(prog)s capacity -f cover.png
        """
    )

    subparsers = parser.add_subparsers(dest='command', help='Command to execute')

    # Encode image
    encode_img = subparsers.add_parser('encode-image', help='Encode message in image')
    encode_img.add_argument('-c', '--cover', required=True, help='Cover image')
    encode_img.add_argument('-m', '--message', help='Message to hide')
    encode_img.add_argument('-f', '--message-file', help='File containing message')
    encode_img.add_argument('-o', '--output', required=True, help='Output stego image')
    encode_img.add_argument('-p', '--password', help='Password for encryption')
    encode_img.add_argument('--method', choices=['lsb', 'dct'], default='lsb', help='Encoding method')
    encode_img.add_argument('--bits', type=int, default=1, help='Bits per channel (LSB only)')
    encode_img.add_argument('--quality', type=int, default=90, help='JPEG quality (DCT only)')

    # Decode image
    decode_img = subparsers.add_parser('decode-image', help='Decode message from image')
    decode_img.add_argument('-s', '--stego', required=True, help='Stego image')
    decode_img.add_argument('-p', '--password', help='Password for decryption')
    decode_img.add_argument('-o', '--output', help='Output file for message')
    decode_img.add_argument('--method', choices=['lsb', 'dct'], default='lsb', help='Encoding method')
    decode_img.add_argument('--bits', type=int, default=1, help='Bits per channel (LSB only)')

    # Encode audio
    encode_aud = subparsers.add_parser('encode-audio', help='Encode message in audio')
    encode_aud.add_argument('-c', '--cover', required=True, help='Cover audio (WAV)')
    encode_aud.add_argument('-m', '--message', help='Message to hide')
    encode_aud.add_argument('-f', '--message-file', help='File containing message')
    encode_aud.add_argument('-o', '--output', required=True, help='Output stego audio')
    encode_aud.add_argument('-p', '--password', help='Password for encryption')
    encode_aud.add_argument('--bits', type=int, default=1, help='Bits per sample')

    # Decode audio
    decode_aud = subparsers.add_parser('decode-audio', help='Decode message from audio')
    decode_aud.add_argument('-s', '--stego', required=True, help='Stego audio')
    decode_aud.add_argument('-p', '--password', help='Password for decryption')
    decode_aud.add_argument('-o', '--output', help='Output file for message')
    decode_aud.add_argument('--bits', type=int, default=1, help='Bits per sample')

    # Analyze
    analyze = subparsers.add_parser('analyze', help='Analyze file for steganography')
    analyze.add_argument('-f', '--file', required=True, help='File to analyze')
    analyze.add_argument('-o', '--output', help='Output file for results (JSON)')

    # Capacity
    capacity = subparsers.add_parser('capacity', help='Check file capacity')
    capacity.add_argument('-f', '--file', required=True, help='File to check')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    try:
        if args.command == 'encode-image':
            if not args.message and not args.message_file:
                print("Error: Either --message or --message-file is required")
                return
            encode_image(args)
        elif args.command == 'decode-image':
            decode_image(args)
        elif args.command == 'encode-audio':
            if not args.message and not args.message_file:
                print("Error: Either --message or --message-file is required")
                return
            encode_audio(args)
        elif args.command == 'decode-audio':
            decode_audio(args)
        elif args.command == 'analyze':
            analyze_file(args)
        elif args.command == 'capacity':
            check_capacity(args)

    except Exception as e:
        print(f"\n✗ Error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
