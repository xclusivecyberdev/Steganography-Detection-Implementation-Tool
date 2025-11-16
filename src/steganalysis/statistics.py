"""
Statistical analysis tools for steganography
"""

import numpy as np
from PIL import Image
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt
from typing import Dict, List, Tuple
import os


class StatisticalAnalyzer:
    """Statistical analysis for steganography"""

    def analyze_image_statistics(self, original_path: str, stego_path: str = None) -> Dict:
        """
        Analyze image statistics

        Args:
            original_path: Path to original image
            stego_path: Optional path to stego image for comparison

        Returns:
            Dictionary with statistical measures
        """
        original = np.array(Image.open(original_path))

        stats = {
            'original': self._calculate_image_stats(original)
        }

        if stego_path:
            stego = np.array(Image.open(stego_path))
            stats['stego'] = self._calculate_image_stats(stego)
            stats['comparison'] = self._compare_images(original, stego)

        return stats

    def _calculate_image_stats(self, img_array: np.ndarray) -> Dict:
        """Calculate statistical measures for image"""
        flat = img_array.flatten()

        return {
            'mean': float(np.mean(flat)),
            'median': float(np.median(flat)),
            'std_dev': float(np.std(flat)),
            'variance': float(np.var(flat)),
            'min': int(np.min(flat)),
            'max': int(np.max(flat)),
            'entropy': float(self._calculate_entropy(flat)),
            'unique_values': int(len(np.unique(flat)))
        }

    def _calculate_entropy(self, data: np.ndarray) -> float:
        """Calculate Shannon entropy"""
        values, counts = np.unique(data, return_counts=True)
        probabilities = counts / len(data)
        entropy = -np.sum(probabilities * np.log2(probabilities + 1e-10))
        return entropy

    def _compare_images(self, img1: np.ndarray, img2: np.ndarray) -> Dict:
        """Compare two images statistically"""
        # MSE
        mse = float(np.mean((img1.astype(float) - img2.astype(float)) ** 2))

        # PSNR
        if mse > 0:
            max_pixel = 255.0
            psnr = 20 * np.log10(max_pixel / np.sqrt(mse))
        else:
            psnr = float('inf')

        # Difference statistics
        diff = img1.astype(float) - img2.astype(float)

        return {
            'mse': mse,
            'psnr': float(psnr),
            'max_diff': float(np.max(np.abs(diff))),
            'mean_diff': float(np.mean(diff)),
            'changed_pixels': int(np.sum(diff != 0)),
            'total_pixels': int(diff.size),
            'change_percentage': float((np.sum(diff != 0) / diff.size) * 100)
        }

    def plot_histogram(self, image_path: str, output_path: str, channel: int = None):
        """
        Plot histogram of image values

        Args:
            image_path: Path to image
            output_path: Path to save histogram
            channel: Specific channel to analyze (None for all)
        """
        img = np.array(Image.open(image_path))

        plt.figure(figsize=(12, 6))

        if len(img.shape) == 3 and channel is None:
            # RGB image - plot all channels
            colors = ['red', 'green', 'blue']
            for i in range(3):
                plt.hist(img[:, :, i].flatten(), bins=256, alpha=0.5,
                        label=colors[i], color=colors[i])
            plt.legend()
        else:
            # Grayscale or specific channel
            if channel is not None and len(img.shape) == 3:
                data = img[:, :, channel].flatten()
            else:
                data = img.flatten()

            plt.hist(data, bins=256, color='blue', alpha=0.7)

        plt.xlabel('Pixel Value')
        plt.ylabel('Frequency')
        plt.title('Image Histogram')
        plt.grid(alpha=0.3)
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        plt.close()

    def plot_lsb_distribution(self, image_path: str, output_path: str):
        """
        Plot distribution of LSBs

        Args:
            image_path: Path to image
            output_path: Path to save plot
        """
        img = np.array(Image.open(image_path))
        lsbs = img.flatten() & 1

        plt.figure(figsize=(10, 6))

        # Bar chart of 0s and 1s
        unique, counts = np.unique(lsbs, return_counts=True)
        plt.bar(['0', '1'], [counts[0] if 0 in unique else 0,
                            counts[1] if 1 in unique else 0],
               color=['blue', 'red'], alpha=0.7)

        plt.xlabel('LSB Value')
        plt.ylabel('Count')
        plt.title('LSB Distribution')
        plt.grid(alpha=0.3)

        # Add percentage labels
        total = len(lsbs)
        for i, (label, count) in enumerate(zip(['0', '1'],
                                               [counts[0] if 0 in unique else 0,
                                                counts[1] if 1 in unique else 0])):
            percentage = (count / total) * 100
            plt.text(i, count, f'{percentage:.1f}%', ha='center', va='bottom')

        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        plt.close()

    def generate_detection_report(self, analysis_results: Dict, output_path: str):
        """
        Generate a comprehensive detection report

        Args:
            analysis_results: Results from steganalysis
            output_path: Path to save report
        """
        with open(output_path, 'w') as f:
            f.write("=" * 70 + "\n")
            f.write("STEGANOGRAPHY DETECTION REPORT\n")
            f.write("=" * 70 + "\n\n")

            f.write(f"File: {analysis_results.get('file', 'N/A')}\n\n")

            # Overall verdict
            f.write("OVERALL VERDICT\n")
            f.write("-" * 70 + "\n")
            verdict = "SUSPICIOUS" if analysis_results.get('overall_suspicious') else "CLEAN"
            f.write(f"Status: {verdict}\n")
            f.write(f"Suspicious Tests: {analysis_results.get('suspicious_tests', 0)}/{analysis_results.get('total_tests', 0)}\n\n")

            # Individual tests
            f.write("DETAILED TEST RESULTS\n")
            f.write("-" * 70 + "\n\n")

            for test in analysis_results.get('tests', []):
                f.write(f"Test: {test.get('test', 'Unknown')}\n")

                if 'error' in test:
                    f.write(f"  Error: {test['error']}\n\n")
                    continue

                f.write(f"  Suspicious: {test.get('suspicious', False)}\n")
                f.write(f"  Interpretation: {test.get('interpretation', 'N/A')}\n")

                # Print other metrics
                for key, value in test.items():
                    if key not in ['test', 'suspicious', 'interpretation', 'positions']:
                        f.write(f"  {key}: {value}\n")

                f.write("\n")

            f.write("=" * 70 + "\n")
