"""
Steganalysis and Detection Demonstration
Shows various detection techniques
"""

import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.image.lsb_stego import LSBSteganography
from src.steganalysis.detectors import ImageSteganalysis
from src.steganalysis.statistics import StatisticalAnalyzer
from PIL import Image
import numpy as np
import json


def create_test_images():
    """Create clean and stego test images"""
    # Clean image
    clean_path = "/tmp/clean_image.png"
    img_array = np.random.randint(0, 256, (400, 400, 3), dtype=np.uint8)
    img = Image.fromarray(img_array)
    img.save(clean_path, 'PNG')

    # Stego image (with hidden data)
    stego_path = "/tmp/stego_image.png"
    lsb = LSBSteganography()
    message = "Hidden message " * 50  # Larger message for easier detection
    lsb.encode(clean_path, message, stego_path, bits_per_channel=2)

    return clean_path, stego_path


def demo_chi_square_test():
    """Demonstrate Chi-Square test for LSB detection"""
    print("=" * 70)
    print("STEGANALYSIS DEMO - CHI-SQUARE TEST")
    print("=" * 70)

    analyzer = ImageSteganalysis()
    clean_path, stego_path = create_test_images()

    # Analyze clean image
    print("\nAnalyzing CLEAN image...")
    clean_results = analyzer.chi_square_test(clean_path)
    print(f"  P-value: {clean_results['p_value']:.6f}")
    print(f"  Suspicious: {clean_results['suspicious']}")
    print(f"  Interpretation: {clean_results['interpretation']}")

    # Analyze stego image
    print("\nAnalyzing STEGO image...")
    stego_results = analyzer.chi_square_test(stego_path)
    print(f"  P-value: {stego_results['p_value']:.6f}")
    print(f"  Suspicious: {stego_results['suspicious']}")
    print(f"  Interpretation: {stego_results['interpretation']}")

    print("\n" + "=" * 70)


def demo_lsb_histogram():
    """Demonstrate LSB histogram analysis"""
    print("\n" + "=" * 70)
    print("STEGANALYSIS DEMO - LSB HISTOGRAM ANALYSIS")
    print("=" * 70)

    analyzer = ImageSteganalysis()
    clean_path, stego_path = create_test_images()

    # Analyze clean image
    print("\nAnalyzing CLEAN image LSB distribution...")
    clean_results = analyzer.lsb_histogram_analysis(clean_path)
    print(f"  Ones ratio: {clean_results['ones_ratio']:.4f}")
    print(f"  Deviation: {clean_results['deviation_from_expected']:.4f}")
    print(f"  Suspicious: {clean_results['suspicious']}")

    # Analyze stego image
    print("\nAnalyzing STEGO image LSB distribution...")
    stego_results = analyzer.lsb_histogram_analysis(stego_path)
    print(f"  Ones ratio: {stego_results['ones_ratio']:.4f}")
    print(f"  Deviation: {stego_results['deviation_from_expected']:.4f}")
    print(f"  Suspicious: {stego_results['suspicious']}")

    print("\n" + "=" * 70)


def demo_rs_analysis():
    """Demonstrate RS analysis"""
    print("\n" + "=" * 70)
    print("STEGANALYSIS DEMO - RS ANALYSIS")
    print("=" * 70)

    analyzer = ImageSteganalysis()
    clean_path, stego_path = create_test_images()

    # Analyze clean image
    print("\nAnalyzing CLEAN image with RS analysis...")
    clean_results = analyzer.rs_analysis(clean_path)
    print(f"  RS ratio: {clean_results['rs_ratio']:.4f}")
    print(f"  Suspicious: {clean_results['suspicious']}")
    print(f"  Interpretation: {clean_results['interpretation']}")

    # Analyze stego image
    print("\nAnalyzing STEGO image with RS analysis...")
    stego_results = analyzer.rs_analysis(stego_path)
    print(f"  RS ratio: {stego_results['rs_ratio']:.4f}")
    print(f"  Suspicious: {stego_results['suspicious']}")
    print(f"  Interpretation: {stego_results['interpretation']}")

    print("\n" + "=" * 70)


def demo_comprehensive_analysis():
    """Demonstrate comprehensive image analysis"""
    print("\n" + "=" * 70)
    print("STEGANALYSIS DEMO - COMPREHENSIVE ANALYSIS")
    print("=" * 70)

    analyzer = ImageSteganalysis()
    clean_path, stego_path = create_test_images()

    # Analyze clean image
    print("\nRunning COMPREHENSIVE analysis on CLEAN image...")
    clean_results = analyzer.analyze_image(clean_path)
    print(f"\n  Overall verdict: {'SUSPICIOUS' if clean_results['overall_suspicious'] else 'CLEAN'}")
    print(f"  Suspicious tests: {clean_results['suspicious_tests']}/{clean_results['total_tests']}")

    # Analyze stego image
    print("\nRunning COMPREHENSIVE analysis on STEGO image...")
    stego_results = analyzer.analyze_image(stego_path)
    print(f"\n  Overall verdict: {'SUSPICIOUS' if stego_results['overall_suspicious'] else 'CLEAN'}")
    print(f"  Suspicious tests: {stego_results['suspicious_tests']}/{stego_results['total_tests']}")

    # Detailed results
    print("\n  Detailed test results:")
    for test in stego_results['tests']:
        if 'error' not in test:
            print(f"    {test['test']}: {'SUSPICIOUS' if test.get('suspicious') else 'CLEAN'}")

    print("\n" + "=" * 70)


def demo_visual_attack():
    """Demonstrate visual attack (LSB plane extraction)"""
    print("\n" + "=" * 70)
    print("STEGANALYSIS DEMO - VISUAL ATTACK")
    print("=" * 70)

    analyzer = ImageSteganalysis()
    _, stego_path = create_test_images()

    lsb_visual_path = "/tmp/lsb_visual.png"

    print("\nExtracting LSB plane from stego image...")
    analyzer.visual_attack(stego_path, lsb_visual_path)

    print(f"✓ LSB plane extracted and saved to: {lsb_visual_path}")
    print("  Open this image to visually inspect LSB patterns")
    print("  Hidden data may appear as visible patterns in the LSB plane")

    print("\n" + "=" * 70)


def demo_statistical_comparison():
    """Demonstrate statistical comparison"""
    print("\n" + "=" * 70)
    print("STEGANALYSIS DEMO - STATISTICAL COMPARISON")
    print("=" * 70)

    stat_analyzer = StatisticalAnalyzer()
    clean_path, stego_path = create_test_images()

    print("\nComparing original and stego images...")
    stats = stat_analyzer.analyze_image_statistics(clean_path, stego_path)

    print("\nOriginal image statistics:")
    print(f"  Mean: {stats['original']['mean']:.2f}")
    print(f"  Std Dev: {stats['original']['std_dev']:.2f}")
    print(f"  Entropy: {stats['original']['entropy']:.4f}")

    print("\nStego image statistics:")
    print(f"  Mean: {stats['stego']['mean']:.2f}")
    print(f"  Std Dev: {stats['stego']['std_dev']:.2f}")
    print(f"  Entropy: {stats['stego']['entropy']:.4f}")

    print("\nComparison:")
    print(f"  MSE: {stats['comparison']['mse']:.6f}")
    print(f"  PSNR: {stats['comparison']['psnr']:.2f} dB")
    print(f"  Changed pixels: {stats['comparison']['changed_pixels']}")
    print(f"  Change percentage: {stats['comparison']['change_percentage']:.4f}%")

    print("\n" + "=" * 70)


if __name__ == "__main__":
    demo_chi_square_test()
    demo_lsb_histogram()
    demo_rs_analysis()
    demo_comprehensive_analysis()
    demo_visual_attack()
    demo_statistical_comparison()
    print("\nAll detection demonstrations completed!")
    print("\nNote: Detection accuracy depends on:")
    print("  - Amount of data hidden")
    print("  - Embedding method used")
    print("  - Image characteristics")
    print("  - Bits per channel used")
