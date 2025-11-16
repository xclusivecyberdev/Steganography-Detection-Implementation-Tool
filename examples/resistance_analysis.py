"""
Detection Resistance Analysis
Analyzes how well different steganography methods resist detection
"""

import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.image.lsb_stego import LSBSteganography
from src.image.dct_stego import DCTSteganography
from src.steganalysis.detectors import ImageSteganalysis
from src.steganalysis.statistics import StatisticalAnalyzer
from PIL import Image
import numpy as np
import json


def create_test_image(path, size=(512, 512)):
    """Create a realistic test image"""
    # Create a more natural-looking image with gradients and patterns
    height, width = size
    img_array = np.zeros((height, width, 3), dtype=np.uint8)

    # Add gradients and patterns
    for i in range(height):
        for j in range(width):
            img_array[i, j] = [
                (i * 255) // height,
                (j * 255) // width,
                ((i + j) * 255) // (height + width)
            ]

    # Add some noise
    noise = np.random.randint(-30, 30, (height, width, 3))
    img_array = np.clip(img_array.astype(np.int16) + noise, 0, 255).astype(np.uint8)

    img = Image.fromarray(img_array)
    img.save(path, 'PNG')
    return path


def analyze_method_resistance(method_name, encode_func, decode_func, cover_path,
                              message, test_params):
    """
    Analyze detection resistance for a specific method

    Args:
        method_name: Name of the steganography method
        encode_func: Function to encode message
        decode_func: Function to decode message
        cover_path: Path to cover image
        message: Message to hide
        test_params: Parameters for encoding

    Returns:
        Dictionary with analysis results
    """
    print(f"\n{'=' * 70}")
    print(f"ANALYZING: {method_name}")
    print(f"{'=' * 70}")

    stego_path = f"/tmp/stego_{method_name.replace(' ', '_').lower()}.png"

    # Encode message
    print("\n1. Encoding message...")
    try:
        stats = encode_func(cover_path, message, stego_path, **test_params)
        print(f"   ✓ Encoding successful")
        print(f"   Utilization: {stats.get('utilization', 0):.2f}%")
    except Exception as e:
        print(f"   ✗ Encoding failed: {e}")
        return {'method': method_name, 'error': str(e)}

    # Verify decoding
    print("\n2. Verifying decoding...")
    try:
        decoded = decode_func(stego_path, **test_params)
        if decoded == message:
            print("   ✓ Decoding successful - message intact")
        else:
            print("   ⚠ Decoding successful but message corrupted")
    except Exception as e:
        print(f"   ✗ Decoding failed: {e}")

    # Statistical analysis
    print("\n3. Statistical Analysis...")
    stat_analyzer = StatisticalAnalyzer()
    stat_results = stat_analyzer.analyze_image_statistics(cover_path, stego_path)

    print(f"   MSE: {stat_results['comparison']['mse']:.6f}")
    print(f"   PSNR: {stat_results['comparison']['psnr']:.2f} dB")
    print(f"   Changed pixels: {stat_results['comparison']['changed_pixels']}")
    print(f"   Change %: {stat_results['comparison']['change_percentage']:.4f}%")

    # Detection analysis
    print("\n4. Running Detection Tests...")
    detector = ImageSteganalysis()
    detection_results = detector.analyze_image(stego_path)

    print(f"   Tests run: {detection_results['total_tests']}")
    print(f"   Suspicious tests: {detection_results['suspicious_tests']}")
    print(f"   Overall verdict: {'SUSPICIOUS' if detection_results['overall_suspicious'] else 'CLEAN'}")

    # Print individual test results
    print("\n5. Individual Test Results:")
    for test in detection_results['tests']:
        if 'error' not in test:
            status = "FAIL" if test.get('suspicious') else "PASS"
            print(f"   {test['test']}: {status}")

    # Calculate resistance score
    resistance_score = calculate_resistance_score(stat_results, detection_results)
    print(f"\n6. Resistance Score: {resistance_score:.1f}/100")

    return {
        'method': method_name,
        'statistics': stat_results['comparison'],
        'detection': detection_results,
        'resistance_score': resistance_score
    }


def calculate_resistance_score(stat_results, detection_results):
    """
    Calculate overall resistance score (0-100)

    Higher score = better resistance to detection
    """
    score = 100.0

    # Penalty for high PSNR deviation (lower PSNR = more visible changes)
    psnr = stat_results['comparison']['psnr']
    if psnr < 30:
        score -= 30
    elif psnr < 40:
        score -= 15
    elif psnr < 50:
        score -= 5

    # Penalty for high change percentage
    change_pct = stat_results['comparison']['change_percentage']
    if change_pct > 50:
        score -= 20
    elif change_pct > 25:
        score -= 10
    elif change_pct > 10:
        score -= 5

    # Penalty for suspicious tests
    suspicious_tests = detection_results['suspicious_tests']
    total_tests = detection_results['total_tests']

    if suspicious_tests > 0:
        penalty = (suspicious_tests / total_tests) * 40
        score -= penalty

    return max(0, score)


def compare_methods():
    """Compare different steganography methods"""
    print("=" * 70)
    print("DETECTION RESISTANCE COMPARISON")
    print("=" * 70)

    # Create cover image
    cover_path = "/tmp/cover_comparison.png"
    create_test_image(cover_path)

    # Test message
    message = "This is a test message for resistance analysis."

    results = []

    # Test 1: LSB with 1 bit per channel
    lsb = LSBSteganography()
    result = analyze_method_resistance(
        "LSB (1 bit/channel)",
        lsb.encode,
        lambda path, **kwargs: lsb.decode(path, bits_per_channel=1),
        cover_path,
        message,
        {'bits_per_channel': 1}
    )
    results.append(result)

    # Test 2: LSB with 2 bits per channel
    result = analyze_method_resistance(
        "LSB (2 bits/channel)",
        lsb.encode,
        lambda path, **kwargs: lsb.decode(path, bits_per_channel=2),
        cover_path,
        message,
        {'bits_per_channel': 2}
    )
    results.append(result)

    # Test 3: DCT
    dct = DCTSteganography()
    result = analyze_method_resistance(
        "DCT",
        dct.encode,
        dct.decode,
        cover_path,
        message,
        {}
    )
    results.append(result)

    # Summary comparison
    print("\n" + "=" * 70)
    print("SUMMARY COMPARISON")
    print("=" * 70)

    print("\nResistance Scores (higher is better):")
    sorted_results = sorted(results, key=lambda x: x.get('resistance_score', 0), reverse=True)

    for i, result in enumerate(sorted_results, 1):
        score = result.get('resistance_score', 0)
        method = result['method']
        print(f"{i}. {method}: {score:.1f}/100")

    print("\nDetection Statistics:")
    for result in sorted_results:
        if 'detection' in result:
            method = result['method']
            det = result['detection']
            print(f"\n{method}:")
            print(f"  Suspicious tests: {det['suspicious_tests']}/{det['total_tests']}")
            print(f"  Verdict: {'SUSPICIOUS' if det['overall_suspicious'] else 'CLEAN'}")

    print("\nStatistical Metrics:")
    for result in sorted_results:
        if 'statistics' in result:
            method = result['method']
            stats = result['statistics']
            print(f"\n{method}:")
            print(f"  PSNR: {stats['psnr']:.2f} dB")
            print(f"  MSE: {stats['mse']:.6f}")
            print(f"  Changed pixels: {stats['change_percentage']:.4f}%")

    # Save results
    output_file = "/tmp/resistance_analysis.json"
    with open(output_file, 'w') as f:
        json.dump(results, f, indent=2)

    print(f"\nDetailed results saved to: {output_file}")

    # Recommendations
    print("\n" + "=" * 70)
    print("RECOMMENDATIONS")
    print("=" * 70)

    best = sorted_results[0]
    print(f"\nBest overall: {best['method']}")
    print(f"Resistance score: {best.get('resistance_score', 0):.1f}/100")

    print("\nGeneral recommendations:")
    print("  • LSB (1 bit): Best resistance, lower capacity")
    print("  • LSB (2 bits): Moderate resistance, higher capacity")
    print("  • DCT: Good for JPEG, robust to compression")
    print("  • Always use encryption for additional security")
    print("  • Keep payload size low (< 50% capacity) for better resistance")


def analyze_capacity_vs_detection():
    """Analyze tradeoff between capacity usage and detection risk"""
    print("\n" + "=" * 70)
    print("CAPACITY vs DETECTION RISK ANALYSIS")
    print("=" * 70)

    lsb = LSBSteganography()
    detector = ImageSteganalysis()

    cover_path = "/tmp/cover_capacity_test.png"
    create_test_image(cover_path, (512, 512))

    capacity = lsb.calculate_capacity(cover_path)
    print(f"\nImage capacity: {capacity} bytes")

    # Test different capacity utilizations
    utilizations = [10, 25, 50, 75, 90]

    print("\nTesting different capacity utilizations:\n")

    for util_pct in utilizations:
        # Create message of specific size
        target_size = int((capacity * util_pct) / 100)
        message = "X" * target_size

        stego_path = f"/tmp/stego_util_{util_pct}.png"

        try:
            stats = lsb.encode(cover_path, message, stego_path, bits_per_channel=1)
            detection = detector.analyze_image(stego_path)

            print(f"Utilization: {util_pct}%")
            print(f"  Message size: {target_size} bytes")
            print(f"  Suspicious tests: {detection['suspicious_tests']}/{detection['total_tests']}")
            print(f"  Verdict: {'SUSPICIOUS' if detection['overall_suspicious'] else 'CLEAN'}")
            print()

        except Exception as e:
            print(f"Utilization: {util_pct}% - Failed: {e}\n")

    print("Conclusion:")
    print("  Lower utilization = Lower detection risk")
    print("  Recommended: Keep utilization below 50% for better stealth")


if __name__ == "__main__":
    compare_methods()
    analyze_capacity_vs_detection()

    print("\n" + "=" * 70)
    print("ANALYSIS COMPLETE")
    print("=" * 70)
    print("\nKey Takeaways:")
    print("1. LSB with fewer bits per channel provides better resistance")
    print("2. DCT method is more robust to compression")
    print("3. Lower capacity utilization reduces detection risk")
    print("4. Statistical tests can detect high-payload embeddings")
    print("5. Encryption adds security but doesn't improve detection resistance")
