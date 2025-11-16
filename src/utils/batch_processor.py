"""
Batch processing utilities for steganography operations
"""

import os
from typing import List, Dict, Callable
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from src.utils.helpers import ProgressTracker, ensure_directory


class BatchProcessor:
    """Batch processing for steganography operations"""

    def __init__(self, max_workers: int = 4):
        self.max_workers = max_workers

    def batch_encode(self, files: List[Dict], operation_func: Callable,
                    output_dir: str) -> List[Dict]:
        """
        Batch encode operation

        Args:
            files: List of dictionaries with file info
                   Each dict should have 'cover', 'message', 'output_name'
            operation_func: Function to encode (should accept cover, message, output)
            output_dir: Output directory

        Returns:
            List of results
        """
        ensure_directory(output_dir)

        results = []
        progress = ProgressTracker(len(files), "Encoding files")

        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            future_to_file = {}

            for file_info in files:
                cover = file_info['cover']
                message = file_info.get('message', '')
                output_name = file_info.get('output_name', f"stego_{os.path.basename(cover)}")
                output_path = os.path.join(output_dir, output_name)
                password = file_info.get('password')

                future = executor.submit(
                    self._safe_encode,
                    operation_func,
                    cover,
                    message,
                    output_path,
                    password
                )
                future_to_file[future] = file_info

            for future in as_completed(future_to_file):
                file_info = future_to_file[future]
                result = future.result()
                result['input_file'] = file_info['cover']
                results.append(result)
                progress.update()

        progress.finish()
        return results

    def _safe_encode(self, operation_func: Callable, cover: str, message: str,
                    output: str, password: str = None) -> Dict:
        """Safe wrapper for encode operation"""
        try:
            stats = operation_func(cover, message, output, password)
            return {
                'status': 'success',
                'output': output,
                'stats': stats
            }
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e),
                'output': None
            }

    def batch_decode(self, files: List[str], operation_func: Callable,
                    password: str = None) -> List[Dict]:
        """
        Batch decode operation

        Args:
            files: List of stego file paths
            operation_func: Function to decode
            password: Optional password

        Returns:
            List of results
        """
        results = []
        progress = ProgressTracker(len(files), "Decoding files")

        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            future_to_file = {
                executor.submit(self._safe_decode, operation_func, file, password): file
                for file in files
            }

            for future in as_completed(future_to_file):
                file_path = future_to_file[future]
                result = future.result()
                result['file'] = file_path
                results.append(result)
                progress.update()

        progress.finish()
        return results

    def _safe_decode(self, operation_func: Callable, stego_path: str,
                    password: str = None) -> Dict:
        """Safe wrapper for decode operation"""
        try:
            message = operation_func(stego_path, password)
            return {
                'status': 'success',
                'message': message
            }
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e),
                'message': None
            }

    def batch_analyze(self, files: List[str], operation_func: Callable,
                     output_dir: str = None) -> List[Dict]:
        """
        Batch analysis operation

        Args:
            files: List of file paths to analyze
            operation_func: Analysis function
            output_dir: Optional directory to save reports

        Returns:
            List of analysis results
        """
        if output_dir:
            ensure_directory(output_dir)

        results = []
        progress = ProgressTracker(len(files), "Analyzing files")

        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            future_to_file = {
                executor.submit(self._safe_analyze, operation_func, file): file
                for file in files
            }

            for future in as_completed(future_to_file):
                file_path = future_to_file[future]
                result = future.result()
                results.append(result)

                # Save individual report if output_dir specified
                if output_dir and result['status'] == 'success':
                    report_name = os.path.basename(file_path) + '_analysis.json'
                    report_path = os.path.join(output_dir, report_name)
                    with open(report_path, 'w') as f:
                        json.dump(result['analysis'], f, indent=2)

                progress.update()

        progress.finish()
        return results

    def _safe_analyze(self, operation_func: Callable, file_path: str) -> Dict:
        """Safe wrapper for analysis operation"""
        try:
            analysis = operation_func(file_path)
            return {
                'status': 'success',
                'file': file_path,
                'analysis': analysis
            }
        except Exception as e:
            return {
                'status': 'error',
                'file': file_path,
                'error': str(e),
                'analysis': None
            }

    def save_batch_results(self, results: List[Dict], output_path: str):
        """Save batch processing results to JSON"""
        with open(output_path, 'w') as f:
            json.dump(results, f, indent=2)

    def generate_summary_report(self, results: List[Dict], output_path: str):
        """Generate summary report for batch processing"""
        total = len(results)
        successful = sum(1 for r in results if r['status'] == 'success')
        failed = total - successful

        with open(output_path, 'w') as f:
            f.write("=" * 70 + "\n")
            f.write("BATCH PROCESSING SUMMARY\n")
            f.write("=" * 70 + "\n\n")

            f.write(f"Total Files: {total}\n")
            f.write(f"Successful: {successful}\n")
            f.write(f"Failed: {failed}\n")
            f.write(f"Success Rate: {(successful/total)*100:.1f}%\n\n")

            if failed > 0:
                f.write("FAILED FILES:\n")
                f.write("-" * 70 + "\n")
                for result in results:
                    if result['status'] == 'error':
                        f.write(f"File: {result.get('file', result.get('input_file', 'Unknown'))}\n")
                        f.write(f"Error: {result['error']}\n\n")
