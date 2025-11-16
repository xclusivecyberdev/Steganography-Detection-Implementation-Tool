"""
Steganalysis tools for detecting hidden data
Includes statistical analysis and pattern detection
"""

import numpy as np
from PIL import Image
import cv2
import wave
from typing import Dict, Tuple, List
from scipy import stats
from scipy.fftpack import dct, idct
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))


class ImageSteganalysis:
    """Steganalysis for images"""

    def __init__(self):
        self.suspicious_threshold = 0.7

    def chi_square_test(self, image_path: str) -> Dict:
        """
        Chi-square test for LSB steganography detection
        Tests if LSB distribution is random

        Args:
            image_path: Path to image

        Returns:
            Dictionary with test results
        """
        img = Image.open(image_path)
        img_array = np.array(img)

        # Flatten image
        flat = img_array.flatten()

        # Count pairs of values (2i, 2i+1) where i is even
        pair_counts = []
        for i in range(0, 256, 2):
            if i + 1 < 256:
                count_even = np.sum(flat == i)
                count_odd = np.sum(flat == i + 1)
                pair_counts.append((count_even, count_odd))

        # Chi-square statistic
        chi_square = 0
        for even_count, odd_count in pair_counts:
            expected = (even_count + odd_count) / 2
            if expected > 0:
                chi_square += ((even_count - expected) ** 2) / expected
                chi_square += ((odd_count - expected) ** 2) / expected

        # Degrees of freedom
        df = len(pair_counts) - 1

        # P-value
        p_value = 1 - stats.chi2.cdf(chi_square, df)

        # Interpretation (low p-value suggests steganography)
        is_suspicious = p_value < 0.05

        return {
            'test': 'Chi-Square',
            'chi_square_statistic': float(chi_square),
            'p_value': float(p_value),
            'degrees_of_freedom': df,
            'suspicious': is_suspicious,
            'interpretation': 'Likely contains hidden data' if is_suspicious else 'Appears clean'
        }

    def lsb_histogram_analysis(self, image_path: str) -> Dict:
        """
        Analyze LSB histogram for anomalies

        Args:
            image_path: Path to image

        Returns:
            Dictionary with analysis results
        """
        img = Image.open(image_path)
        img_array = np.array(img)

        # Extract LSBs
        lsbs = img_array.flatten() & 1

        # Calculate statistics
        ones_count = np.sum(lsbs)
        zeros_count = len(lsbs) - ones_count
        ratio = ones_count / len(lsbs) if len(lsbs) > 0 else 0

        # Expected ratio is around 0.5 for natural images
        # Deviation suggests steganography
        deviation = abs(0.5 - ratio)

        is_suspicious = deviation > 0.1  # 10% deviation threshold

        return {
            'test': 'LSB Histogram Analysis',
            'total_pixels': len(lsbs),
            'lsb_ones': int(ones_count),
            'lsb_zeros': int(zeros_count),
            'ones_ratio': float(ratio),
            'deviation_from_expected': float(deviation),
            'suspicious': is_suspicious,
            'interpretation': 'Suspicious LSB pattern' if is_suspicious else 'Normal LSB distribution'
        }

    def rs_analysis(self, image_path: str, block_size: int = 3) -> Dict:
        """
        RS (Regular/Singular) Steganalysis
        Detects LSB embedding by analyzing pixel group changes

        Args:
            image_path: Path to image
            block_size: Size of pixel groups

        Returns:
            Dictionary with analysis results
        """
        img = Image.open(image_path)
        img_array = np.array(img)

        if len(img_array.shape) == 3:
            # Use only one channel for analysis
            img_array = img_array[:, :, 0]

        height, width = img_array.shape
        flat = img_array.flatten()

        # Function to calculate discrimination function
        def discrimination_function(pixels):
            diffs = np.abs(np.diff(pixels.astype(np.int16)))
            return np.sum(diffs)

        # Count regular and singular groups
        regular_count = 0
        singular_count = 0
        total_groups = 0

        for i in range(0, len(flat) - block_size, block_size):
            group = flat[i:i+block_size]
            if len(group) != block_size:
                continue

            # Calculate f(group)
            f_original = discrimination_function(group)

            # Flip LSB
            group_flipped = group.copy()
            group_flipped = group_flipped ^ 1

            # Calculate f(flipped_group)
            f_flipped = discrimination_function(group_flipped)

            # Classify
            if f_flipped > f_original:
                regular_count += 1
            elif f_flipped < f_original:
                singular_count += 1

            total_groups += 1

        # Calculate ratio
        if total_groups > 0:
            rs_ratio = (regular_count - singular_count) / total_groups
        else:
            rs_ratio = 0

        # RS ratio close to 0 is suspicious
        is_suspicious = abs(rs_ratio) < 0.1

        return {
            'test': 'RS Analysis',
            'regular_groups': regular_count,
            'singular_groups': singular_count,
            'total_groups': total_groups,
            'rs_ratio': float(rs_ratio),
            'suspicious': is_suspicious,
            'interpretation': 'Possible LSB embedding detected' if is_suspicious else 'No LSB embedding detected'
        }

    def visual_attack(self, image_path: str, output_path: str) -> str:
        """
        Visual attack - extract and visualize LSB plane

        Args:
            image_path: Path to image
            output_path: Path to save LSB visualization

        Returns:
            Path to saved visualization
        """
        img = Image.open(image_path)
        img_array = np.array(img)

        # Extract LSB plane
        lsb_plane = (img_array & 1) * 255

        # Save visualization
        lsb_img = Image.fromarray(lsb_plane.astype(np.uint8))
        lsb_img.save(output_path)

        return output_path

    def analyze_image(self, image_path: str) -> Dict:
        """
        Comprehensive image analysis

        Args:
            image_path: Path to image

        Returns:
            Dictionary with all analysis results
        """
        results = {
            'file': image_path,
            'tests': []
        }

        # Run all tests
        try:
            results['tests'].append(self.chi_square_test(image_path))
        except Exception as e:
            results['tests'].append({'test': 'Chi-Square', 'error': str(e)})

        try:
            results['tests'].append(self.lsb_histogram_analysis(image_path))
        except Exception as e:
            results['tests'].append({'test': 'LSB Histogram', 'error': str(e)})

        try:
            results['tests'].append(self.rs_analysis(image_path))
        except Exception as e:
            results['tests'].append({'test': 'RS Analysis', 'error': str(e)})

        # Overall verdict
        suspicious_count = sum(1 for test in results['tests']
                             if test.get('suspicious', False))

        results['overall_suspicious'] = suspicious_count >= 2
        results['suspicious_tests'] = suspicious_count
        results['total_tests'] = len(results['tests'])

        return results


class AudioSteganalysis:
    """Steganalysis for audio files"""

    def lsb_audio_test(self, audio_path: str) -> Dict:
        """
        Test audio file for LSB steganography

        Args:
            audio_path: Path to WAV file

        Returns:
            Dictionary with test results
        """
        with wave.open(audio_path, 'rb') as wav:
            params = wav.getparams()
            sampwidth = params.sampwidth
            n_frames = params.nframes
            audio_data = wav.readframes(n_frames)

        # Convert to numpy array
        if sampwidth == 1:
            dtype = np.uint8
        elif sampwidth == 2:
            dtype = np.int16
        else:
            return {'test': 'LSB Audio Test', 'error': 'Unsupported sample width'}

        audio_array = np.frombuffer(audio_data, dtype=dtype)

        # Extract LSBs
        lsbs = audio_array & 1

        # Calculate statistics
        ones_count = np.sum(lsbs)
        zeros_count = len(lsbs) - ones_count
        ratio = ones_count / len(lsbs) if len(lsbs) > 0 else 0

        # Check for randomness using runs test
        runs = 1
        for i in range(1, len(lsbs)):
            if lsbs[i] != lsbs[i-1]:
                runs += 1

        expected_runs = (2 * ones_count * zeros_count) / len(lsbs) + 1
        runs_deviation = abs(runs - expected_runs) / expected_runs if expected_runs > 0 else 0

        # High deviation suggests embedded data
        is_suspicious = runs_deviation > 0.2

        return {
            'test': 'LSB Audio Test',
            'total_samples': len(lsbs),
            'lsb_ones': int(ones_count),
            'lsb_zeros': int(zeros_count),
            'ones_ratio': float(ratio),
            'runs': runs,
            'expected_runs': float(expected_runs),
            'runs_deviation': float(runs_deviation),
            'suspicious': is_suspicious,
            'interpretation': 'Possible LSB embedding' if is_suspicious else 'Normal LSB pattern'
        }

    def analyze_audio(self, audio_path: str) -> Dict:
        """
        Comprehensive audio analysis

        Args:
            audio_path: Path to audio file

        Returns:
            Dictionary with analysis results
        """
        results = {
            'file': audio_path,
            'tests': []
        }

        try:
            results['tests'].append(self.lsb_audio_test(audio_path))
        except Exception as e:
            results['tests'].append({'test': 'LSB Audio Test', 'error': str(e)})

        # Overall verdict
        suspicious_count = sum(1 for test in results['tests']
                             if test.get('suspicious', False))

        results['overall_suspicious'] = suspicious_count >= 1
        results['suspicious_tests'] = suspicious_count
        results['total_tests'] = len(results['tests'])

        return results


class TextSteganalysis:
    """Steganalysis for text"""

    def zero_width_detection(self, text: str) -> Dict:
        """
        Detect zero-width characters in text

        Args:
            text: Text to analyze

        Returns:
            Dictionary with detection results
        """
        zero_width_chars = ['\u200C', '\u200D', '\u200B', '\uFEFF']

        counts = {}
        positions = []

        for i, char in enumerate(text):
            if char in zero_width_chars:
                char_name = {
                    '\u200C': 'ZWNJ',
                    '\u200D': 'ZWJ',
                    '\u200B': 'ZWSP',
                    '\uFEFF': 'BOM'
                }.get(char, 'UNKNOWN')

                counts[char_name] = counts.get(char_name, 0) + 1
                positions.append((i, char_name))

        total_zw = sum(counts.values())
        is_suspicious = total_zw > 5  # More than 5 zero-width chars is suspicious

        return {
            'test': 'Zero-Width Character Detection',
            'total_zero_width_chars': total_zw,
            'character_counts': counts,
            'positions': positions[:20],  # First 20 positions
            'suspicious': is_suspicious,
            'interpretation': 'Possible zero-width steganography' if is_suspicious else 'No suspicious patterns'
        }

    def whitespace_analysis(self, text: str) -> Dict:
        """
        Analyze trailing whitespace patterns

        Args:
            text: Text to analyze

        Returns:
            Dictionary with analysis results
        """
        lines = text.split('\n')

        trailing_ws_count = 0
        suspicious_lines = []

        for i, line in enumerate(lines):
            stripped = line.rstrip(' \t')
            trailing = line[len(stripped):]

            if trailing:
                trailing_ws_count += 1
                if len(trailing) > 2:  # More than 2 trailing spaces is suspicious
                    suspicious_lines.append(i)

        is_suspicious = len(suspicious_lines) > len(lines) * 0.2  # More than 20% of lines

        return {
            'test': 'Whitespace Analysis',
            'total_lines': len(lines),
            'lines_with_trailing_whitespace': trailing_ws_count,
            'suspicious_lines': len(suspicious_lines),
            'suspicious': is_suspicious,
            'interpretation': 'Possible whitespace steganography' if is_suspicious else 'Normal whitespace usage'
        }

    def analyze_text(self, text: str) -> Dict:
        """
        Comprehensive text analysis

        Args:
            text: Text to analyze

        Returns:
            Dictionary with analysis results
        """
        results = {
            'tests': []
        }

        try:
            results['tests'].append(self.zero_width_detection(text))
        except Exception as e:
            results['tests'].append({'test': 'Zero-Width Detection', 'error': str(e)})

        try:
            results['tests'].append(self.whitespace_analysis(text))
        except Exception as e:
            results['tests'].append({'test': 'Whitespace Analysis', 'error': str(e)})

        # Overall verdict
        suspicious_count = sum(1 for test in results['tests']
                             if test.get('suspicious', False))

        results['overall_suspicious'] = suspicious_count >= 1
        results['suspicious_tests'] = suspicious_count
        results['total_tests'] = len(results['tests'])

        return results
