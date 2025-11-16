"""
Steganography Toolkit GUI
Comprehensive graphical interface for all steganography operations
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import os
import sys
import json

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from src.image.lsb_stego import LSBSteganography
from src.image.dct_stego import DCTSteganography
from src.audio.wav_stego import WAVSteganography
from src.text.text_stego import ZeroWidthSteganography, WhitespaceSteganography
from src.steganalysis.detectors import ImageSteganalysis, AudioSteganalysis, TextSteganalysis
from src.steganalysis.statistics import StatisticalAnalyzer


class SteganographyGUI:
    """Main GUI class for steganography toolkit"""

    def __init__(self, root):
        self.root = root
        self.root.title("Steganography Toolkit")
        self.root.geometry("900x700")

        # Initialize steganography handlers
        self.lsb_stego = LSBSteganography()
        self.dct_stego = DCTSteganography()
        self.wav_stego = WAVSteganography()
        self.zw_stego = ZeroWidthSteganography()
        self.ws_stego = WhitespaceSteganography()

        # Initialize analysis tools
        self.img_analysis = ImageSteganalysis()
        self.audio_analysis = AudioSteganalysis()
        self.text_analysis = TextSteganalysis()
        self.stat_analyzer = StatisticalAnalyzer()

        self.setup_ui()

    def setup_ui(self):
        """Setup the user interface"""
        # Create notebook (tabs)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=5, pady=5)

        # Create tabs
        self.create_image_encode_tab()
        self.create_image_decode_tab()
        self.create_audio_tab()
        self.create_text_tab()
        self.create_analysis_tab()
        self.create_batch_tab()

        # Status bar
        self.status_bar = ttk.Label(self.root, text="Ready", relief=tk.SUNKEN)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)

    def create_image_encode_tab(self):
        """Create image encoding tab"""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Image Encode")

        # Method selection
        ttk.Label(frame, text="Method:", font=('Arial', 10, 'bold')).grid(row=0, column=0, sticky='w', padx=5, pady=5)
        self.img_encode_method = ttk.Combobox(frame, values=["LSB", "DCT"], state='readonly', width=30)
        self.img_encode_method.set("LSB")
        self.img_encode_method.grid(row=0, column=1, padx=5, pady=5)

        # Cover image
        ttk.Label(frame, text="Cover Image:").grid(row=1, column=0, sticky='w', padx=5, pady=5)
        self.img_cover_path = tk.StringVar()
        ttk.Entry(frame, textvariable=self.img_cover_path, width=40).grid(row=1, column=1, padx=5, pady=5)
        ttk.Button(frame, text="Browse", command=lambda: self.browse_file(self.img_cover_path, "image")).grid(row=1, column=2, padx=5, pady=5)

        # Message
        ttk.Label(frame, text="Message:").grid(row=2, column=0, sticky='nw', padx=5, pady=5)
        self.img_message = scrolledtext.ScrolledText(frame, width=40, height=8)
        self.img_message.grid(row=2, column=1, columnspan=2, padx=5, pady=5)

        # Password
        ttk.Label(frame, text="Password (optional):").grid(row=3, column=0, sticky='w', padx=5, pady=5)
        self.img_password = tk.StringVar()
        ttk.Entry(frame, textvariable=self.img_password, show='*', width=40).grid(row=3, column=1, padx=5, pady=5)

        # Bits per channel (for LSB)
        ttk.Label(frame, text="Bits per channel:").grid(row=4, column=0, sticky='w', padx=5, pady=5)
        self.img_bits_per_channel = ttk.Spinbox(frame, from_=1, to=4, width=38)
        self.img_bits_per_channel.set(1)
        self.img_bits_per_channel.grid(row=4, column=1, padx=5, pady=5)

        # Output
        ttk.Label(frame, text="Output:").grid(row=5, column=0, sticky='w', padx=5, pady=5)
        self.img_output_path = tk.StringVar()
        ttk.Entry(frame, textvariable=self.img_output_path, width=40).grid(row=5, column=1, padx=5, pady=5)
        ttk.Button(frame, text="Browse", command=lambda: self.browse_save_file(self.img_output_path, "PNG files", "*.png")).grid(row=5, column=2, padx=5, pady=5)

        # Encode button
        ttk.Button(frame, text="Encode Message", command=self.encode_image, style='Accent.TButton').grid(row=6, column=1, pady=20)

        # Results
        ttk.Label(frame, text="Results:", font=('Arial', 10, 'bold')).grid(row=7, column=0, sticky='nw', padx=5, pady=5)
        self.img_encode_results = scrolledtext.ScrolledText(frame, width=60, height=8, state='disabled')
        self.img_encode_results.grid(row=7, column=1, columnspan=2, padx=5, pady=5)

    def create_image_decode_tab(self):
        """Create image decoding tab"""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Image Decode")

        # Method selection
        ttk.Label(frame, text="Method:", font=('Arial', 10, 'bold')).grid(row=0, column=0, sticky='w', padx=5, pady=5)
        self.img_decode_method = ttk.Combobox(frame, values=["LSB", "DCT"], state='readonly', width=30)
        self.img_decode_method.set("LSB")
        self.img_decode_method.grid(row=0, column=1, padx=5, pady=5)

        # Stego image
        ttk.Label(frame, text="Stego Image:").grid(row=1, column=0, sticky='w', padx=5, pady=5)
        self.img_stego_path = tk.StringVar()
        ttk.Entry(frame, textvariable=self.img_stego_path, width=40).grid(row=1, column=1, padx=5, pady=5)
        ttk.Button(frame, text="Browse", command=lambda: self.browse_file(self.img_stego_path, "image")).grid(row=1, column=2, padx=5, pady=5)

        # Password
        ttk.Label(frame, text="Password (if used):").grid(row=2, column=0, sticky='w', padx=5, pady=5)
        self.img_decode_password = tk.StringVar()
        ttk.Entry(frame, textvariable=self.img_decode_password, show='*', width=40).grid(row=2, column=1, padx=5, pady=5)

        # Bits per channel
        ttk.Label(frame, text="Bits per channel:").grid(row=3, column=0, sticky='w', padx=5, pady=5)
        self.img_decode_bits = ttk.Spinbox(frame, from_=1, to=4, width=38)
        self.img_decode_bits.set(1)
        self.img_decode_bits.grid(row=3, column=1, padx=5, pady=5)

        # Decode button
        ttk.Button(frame, text="Decode Message", command=self.decode_image, style='Accent.TButton').grid(row=4, column=1, pady=20)

        # Decoded message
        ttk.Label(frame, text="Decoded Message:", font=('Arial', 10, 'bold')).grid(row=5, column=0, sticky='nw', padx=5, pady=5)
        self.img_decoded_message = scrolledtext.ScrolledText(frame, width=60, height=15, state='disabled')
        self.img_decoded_message.grid(row=5, column=1, columnspan=2, padx=5, pady=5)

    def create_audio_tab(self):
        """Create audio steganography tab"""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Audio")

        # Operation type
        ttk.Label(frame, text="Operation:", font=('Arial', 10, 'bold')).grid(row=0, column=0, sticky='w', padx=5, pady=5)
        self.audio_operation = ttk.Combobox(frame, values=["Encode", "Decode"], state='readonly', width=30)
        self.audio_operation.set("Encode")
        self.audio_operation.grid(row=0, column=1, padx=5, pady=5)

        # Audio file
        ttk.Label(frame, text="Audio File (WAV):").grid(row=1, column=0, sticky='w', padx=5, pady=5)
        self.audio_file_path = tk.StringVar()
        ttk.Entry(frame, textvariable=self.audio_file_path, width=40).grid(row=1, column=1, padx=5, pady=5)
        ttk.Button(frame, text="Browse", command=lambda: self.browse_file(self.audio_file_path, "audio")).grid(row=1, column=2, padx=5, pady=5)

        # Message (for encode)
        ttk.Label(frame, text="Message:").grid(row=2, column=0, sticky='nw', padx=5, pady=5)
        self.audio_message = scrolledtext.ScrolledText(frame, width=40, height=8)
        self.audio_message.grid(row=2, column=1, columnspan=2, padx=5, pady=5)

        # Password
        ttk.Label(frame, text="Password (optional):").grid(row=3, column=0, sticky='w', padx=5, pady=5)
        self.audio_password = tk.StringVar()
        ttk.Entry(frame, textvariable=self.audio_password, show='*', width=40).grid(row=3, column=1, padx=5, pady=5)

        # Output file (for encode)
        ttk.Label(frame, text="Output File:").grid(row=4, column=0, sticky='w', padx=5, pady=5)
        self.audio_output_path = tk.StringVar()
        ttk.Entry(frame, textvariable=self.audio_output_path, width=40).grid(row=4, column=1, padx=5, pady=5)
        ttk.Button(frame, text="Browse", command=lambda: self.browse_save_file(self.audio_output_path, "WAV files", "*.wav")).grid(row=4, column=2, padx=5, pady=5)

        # Execute button
        ttk.Button(frame, text="Execute", command=self.execute_audio, style='Accent.TButton').grid(row=5, column=1, pady=20)

        # Results
        ttk.Label(frame, text="Results:", font=('Arial', 10, 'bold')).grid(row=6, column=0, sticky='nw', padx=5, pady=5)
        self.audio_results = scrolledtext.ScrolledText(frame, width=60, height=10, state='disabled')
        self.audio_results.grid(row=6, column=1, columnspan=2, padx=5, pady=5)

    def create_text_tab(self):
        """Create text steganography tab"""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Text")

        # Method
        ttk.Label(frame, text="Method:", font=('Arial', 10, 'bold')).grid(row=0, column=0, sticky='w', padx=5, pady=5)
        self.text_method = ttk.Combobox(frame, values=["Zero-Width", "Whitespace"], state='readonly', width=30)
        self.text_method.set("Zero-Width")
        self.text_method.grid(row=0, column=1, padx=5, pady=5)

        # Operation
        ttk.Label(frame, text="Operation:").grid(row=1, column=0, sticky='w', padx=5, pady=5)
        self.text_operation = ttk.Combobox(frame, values=["Encode", "Decode"], state='readonly', width=30)
        self.text_operation.set("Encode")
        self.text_operation.grid(row=1, column=1, padx=5, pady=5)

        # Cover text
        ttk.Label(frame, text="Cover Text:").grid(row=2, column=0, sticky='nw', padx=5, pady=5)
        self.text_cover = scrolledtext.ScrolledText(frame, width=60, height=8)
        self.text_cover.grid(row=2, column=1, columnspan=2, padx=5, pady=5)

        # Secret message
        ttk.Label(frame, text="Secret Message:").grid(row=3, column=0, sticky='nw', padx=5, pady=5)
        self.text_secret = scrolledtext.ScrolledText(frame, width=60, height=6)
        self.text_secret.grid(row=3, column=1, columnspan=2, padx=5, pady=5)

        # Execute button
        ttk.Button(frame, text="Execute", command=self.execute_text, style='Accent.TButton').grid(row=4, column=1, pady=20)

        # Results
        ttk.Label(frame, text="Results:", font=('Arial', 10, 'bold')).grid(row=5, column=0, sticky='nw', padx=5, pady=5)
        self.text_results = scrolledtext.ScrolledText(frame, width=60, height=8, state='disabled')
        self.text_results.grid(row=5, column=1, columnspan=2, padx=5, pady=5)

    def create_analysis_tab(self):
        """Create steganalysis tab"""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Analysis")

        # File type
        ttk.Label(frame, text="File Type:", font=('Arial', 10, 'bold')).grid(row=0, column=0, sticky='w', padx=5, pady=5)
        self.analysis_type = ttk.Combobox(frame, values=["Image", "Audio", "Text"], state='readonly', width=30)
        self.analysis_type.set("Image")
        self.analysis_type.grid(row=0, column=1, padx=5, pady=5)

        # File to analyze
        ttk.Label(frame, text="File to Analyze:").grid(row=1, column=0, sticky='w', padx=5, pady=5)
        self.analysis_file_path = tk.StringVar()
        ttk.Entry(frame, textvariable=self.analysis_file_path, width=40).grid(row=1, column=1, padx=5, pady=5)
        ttk.Button(frame, text="Browse", command=lambda: self.browse_file(self.analysis_file_path, "any")).grid(row=1, column=2, padx=5, pady=5)

        # Analyze button
        ttk.Button(frame, text="Analyze File", command=self.analyze_file, style='Accent.TButton').grid(row=2, column=1, pady=20)

        # Results
        ttk.Label(frame, text="Analysis Results:", font=('Arial', 10, 'bold')).grid(row=3, column=0, sticky='nw', padx=5, pady=5)
        self.analysis_results = scrolledtext.ScrolledText(frame, width=70, height=20, state='disabled')
        self.analysis_results.grid(row=3, column=1, columnspan=2, padx=5, pady=5)

    def create_batch_tab(self):
        """Create batch processing tab"""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Batch")

        ttk.Label(frame, text="Batch processing features coming soon...", font=('Arial', 12)).pack(pady=50)
        ttk.Label(frame, text="Use command-line tools for batch operations").pack()

    # Helper methods
    def browse_file(self, var, file_type):
        """Browse for a file"""
        filetypes = {
            "image": [("Image files", "*.png *.jpg *.jpeg *.bmp")],
            "audio": [("WAV files", "*.wav")],
            "any": [("All files", "*.*")]
        }

        filename = filedialog.askopenfilename(filetypes=filetypes.get(file_type, [("All files", "*.*")]))
        if filename:
            var.set(filename)

    def browse_save_file(self, var, description, pattern):
        """Browse for save location"""
        filename = filedialog.asksaveasfilename(defaultextension=pattern, filetypes=[(description, pattern)])
        if filename:
            var.set(filename)

    def update_status(self, message):
        """Update status bar"""
        self.status_bar.config(text=message)
        self.root.update_idletasks()

    def display_results(self, widget, text):
        """Display results in a text widget"""
        widget.config(state='normal')
        widget.delete(1.0, tk.END)
        widget.insert(1.0, text)
        widget.config(state='disabled')

    # Operation methods
    def encode_image(self):
        """Encode message into image"""
        try:
            cover_path = self.img_cover_path.get()
            message = self.img_message.get(1.0, tk.END).strip()
            output_path = self.img_output_path.get()
            password = self.img_password.get() if self.img_password.get() else None
            method = self.img_encode_method.get()

            if not cover_path or not message or not output_path:
                messagebox.showerror("Error", "Please fill in all required fields")
                return

            self.update_status("Encoding...")

            if method == "LSB":
                bits = int(self.img_bits_per_channel.get())
                stats = self.lsb_stego.encode(cover_path, message, output_path, password, bits)
            else:  # DCT
                stats = self.dct_stego.encode(cover_path, message, output_path, password)

            result_text = "Encoding successful!\n\n"
            result_text += f"Message size: {stats['message_size']} bytes\n"
            result_text += f"Capacity: {stats['capacity']} bytes\n"
            result_text += f"Utilization: {stats['utilization']:.2f}%\n"
            result_text += f"Encrypted: {stats['encrypted']}\n"
            result_text += f"Output: {output_path}\n"

            self.display_results(self.img_encode_results, result_text)
            self.update_status("Ready")
            messagebox.showinfo("Success", "Message encoded successfully!")

        except Exception as e:
            self.update_status("Ready")
            messagebox.showerror("Error", f"Encoding failed: {str(e)}")

    def decode_image(self):
        """Decode message from image"""
        try:
            stego_path = self.img_stego_path.get()
            password = self.img_decode_password.get() if self.img_decode_password.get() else None
            method = self.img_decode_method.get()

            if not stego_path:
                messagebox.showerror("Error", "Please select a stego image")
                return

            self.update_status("Decoding...")

            if method == "LSB":
                bits = int(self.img_decode_bits.get())
                message = self.lsb_stego.decode(stego_path, password, bits)
            else:  # DCT
                message = self.dct_stego.decode(stego_path, password)

            self.display_results(self.img_decoded_message, message)
            self.update_status("Ready")
            messagebox.showinfo("Success", "Message decoded successfully!")

        except Exception as e:
            self.update_status("Ready")
            messagebox.showerror("Error", f"Decoding failed: {str(e)}")

    def execute_audio(self):
        """Execute audio steganography operation"""
        try:
            operation = self.audio_operation.get()
            audio_path = self.audio_file_path.get()
            password = self.audio_password.get() if self.audio_password.get() else None

            if not audio_path:
                messagebox.showerror("Error", "Please select an audio file")
                return

            self.update_status(f"{operation}ing...")

            if operation == "Encode":
                message = self.audio_message.get(1.0, tk.END).strip()
                output_path = self.audio_output_path.get()

                if not message or not output_path:
                    messagebox.showerror("Error", "Please fill in all required fields")
                    return

                stats = self.wav_stego.encode(audio_path, message, output_path, password)

                result_text = "Encoding successful!\n\n"
                result_text += f"Message size: {stats['message_size']} bytes\n"
                result_text += f"Capacity: {stats['capacity']} bytes\n"
                result_text += f"Utilization: {stats['utilization']:.2f}%\n"
                result_text += f"Output: {output_path}\n"

                self.display_results(self.audio_results, result_text)
            else:  # Decode
                message = self.wav_stego.decode(audio_path, password)
                self.display_results(self.audio_results, f"Decoded message:\n\n{message}")

            self.update_status("Ready")
            messagebox.showinfo("Success", f"{operation} completed successfully!")

        except Exception as e:
            self.update_status("Ready")
            messagebox.showerror("Error", f"Operation failed: {str(e)}")

    def execute_text(self):
        """Execute text steganography operation"""
        try:
            method = self.text_method.get()
            operation = self.text_operation.get()
            cover_text = self.text_cover.get(1.0, tk.END).strip()

            if not cover_text:
                messagebox.showerror("Error", "Please enter cover text")
                return

            self.update_status(f"{operation}ing...")

            stego_handler = self.zw_stego if method == "Zero-Width" else self.ws_stego

            if operation == "Encode":
                secret = self.text_secret.get(1.0, tk.END).strip()
                if not secret:
                    messagebox.showerror("Error", "Please enter secret message")
                    return

                result = stego_handler.encode(cover_text, secret)
                self.display_results(self.text_results, f"Stego text:\n\n{result}")
            else:  # Decode
                message = stego_handler.decode(cover_text)
                self.display_results(self.text_results, f"Decoded message:\n\n{message}")

            self.update_status("Ready")
            messagebox.showinfo("Success", f"{operation} completed successfully!")

        except Exception as e:
            self.update_status("Ready")
            messagebox.showerror("Error", f"Operation failed: {str(e)}")

    def analyze_file(self):
        """Analyze file for steganography"""
        try:
            file_type = self.analysis_type.get()
            file_path = self.analysis_file_path.get()

            if not file_path:
                messagebox.showerror("Error", "Please select a file to analyze")
                return

            self.update_status("Analyzing...")

            if file_type == "Image":
                results = self.img_analysis.analyze_image(file_path)
            elif file_type == "Audio":
                results = self.audio_analysis.analyze_audio(file_path)
            else:  # Text
                with open(file_path, 'r', encoding='utf-8') as f:
                    text = f.read()
                results = self.text_analysis.analyze_text(text)

            # Format results
            result_text = json.dumps(results, indent=2)
            self.display_results(self.analysis_results, result_text)

            self.update_status("Ready")

            # Show verdict
            verdict = "SUSPICIOUS" if results.get('overall_suspicious') else "CLEAN"
            messagebox.showinfo("Analysis Complete", f"File appears to be: {verdict}")

        except Exception as e:
            self.update_status("Ready")
            messagebox.showerror("Error", f"Analysis failed: {str(e)}")


def main():
    """Main function to run the GUI"""
    root = tk.Tk()
    app = SteganographyGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
