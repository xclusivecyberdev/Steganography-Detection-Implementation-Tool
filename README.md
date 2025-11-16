# Steganography Toolkit

A comprehensive Python toolkit for hiding and detecting data in images, audio, and text files. This toolkit provides multiple steganography techniques, steganalysis tools, and a user-friendly GUI.

## Features

### Steganography Methods

#### Image Steganography
- **LSB (Least Significant Bit)** - Hide data in PNG/BMP images
  - Configurable bits per channel (1-4)
  - High capacity
  - Fast encoding/decoding

- **DCT (Discrete Cosine Transform)** - Hide data in JPEG images
  - More robust to compression
  - Frequency domain embedding
  - Better for JPEG files

#### Audio Steganography
- **WAV LSB** - Hide data in WAV audio files
  - Supports mono and stereo
  - Configurable bits per sample
  - Minimal audio quality impact

#### Text Steganography
- **Zero-Width Characters** - Hide data using invisible Unicode characters
  - Completely invisible in normal text
  - Works in any text format

- **Whitespace Encoding** - Hide data in trailing whitespace
  - Uses spaces and tabs
  - Line-based encoding

### Security Features
- **AES-256 Encryption** - Password-protected message encryption
- **PBKDF2 Key Derivation** - Secure password hashing
- **SHA-256 Integrity** - Message integrity verification

### Analysis Tools
- **Chi-Square Test** - Statistical detection of LSB embedding
- **RS Analysis** - Regular/Singular group analysis
- **LSB Histogram Analysis** - Distribution analysis
- **Visual Attack** - LSB plane extraction
- **Statistical Comparison** - PSNR, MSE calculations

### Additional Features
- **GUI Interface** - Easy-to-use graphical interface
- **Batch Processing** - Process multiple files
- **Capacity Calculation** - Determine maximum message size
- **Detection Resistance Analysis** - Compare method effectiveness

## Installation

```bash
# Clone the repository
git clone <repository-url>
cd Steganography-Detection-Implementation-Tool

# Install dependencies
pip install -r requirements.txt
```

### Requirements
- Python 3.7+
- NumPy
- Pillow (PIL)
- OpenCV
- PyCryptodome
- SciPy
- Matplotlib
- scikit-learn
- PyWavelets

## Quick Start

### Using the GUI

```bash
python gui.py
```

The GUI provides tabs for:
- Image encoding/decoding
- Audio steganography
- Text steganography
- File analysis
- Batch processing

### Command-Line Usage

#### Image Steganography (LSB)

```python
from src.image.lsb_stego import LSBSteganography

# Initialize
lsb = LSBSteganography()

# Encode message
lsb.encode(
    image_path='cover.png',
    message='Secret message',
    output_path='stego.png',
    password='mypassword',  # Optional
    bits_per_channel=1
)

# Decode message
message = lsb.decode(
    stego_path='stego.png',
    password='mypassword',  # If used during encoding
    bits_per_channel=1
)
print(message)
```

#### Image Steganography (DCT)

```python
from src.image.dct_stego import DCTSteganography

# Initialize
dct = DCTSteganography(quality=90)

# Encode
dct.encode('cover.jpg', 'Secret message', 'stego.jpg', password='pass123')

# Decode
message = dct.decode('stego.jpg', password='pass123')
```

#### Audio Steganography

```python
from src.audio.wav_stego import WAVSteganography

# Initialize
wav = WAVSteganography()

# Check capacity
capacity = wav.calculate_capacity('audio.wav')
print(f"Capacity: {capacity} bytes")

# Encode
wav.encode(
    audio_path='audio.wav',
    message='Hidden message',
    output_path='stego.wav',
    password='audiopass',
    bits_per_sample=1
)

# Decode
message = wav.decode('stego.wav', password='audiopass', bits_per_sample=1)
```

#### Text Steganography

```python
from src.text.text_stego import ZeroWidthSteganography, WhitespaceSteganography

# Zero-Width Method
zw = ZeroWidthSteganography()
cover_text = "This is a normal looking sentence with hidden data."
stego_text = zw.encode(cover_text, "secret", password="pass")
decoded = zw.decode(stego_text, password="pass")

# Whitespace Method
ws = WhitespaceSteganography()
cover_text = "Line 1\nLine 2\nLine 3"
stego_text = ws.encode(cover_text, "secret")
decoded = ws.decode(stego_text)
```

#### Steganalysis

```python
from src.steganalysis.detectors import ImageSteganalysis

# Initialize analyzer
analyzer = ImageSteganalysis()

# Comprehensive analysis
results = analyzer.analyze_image('suspicious.png')

print(f"Overall suspicious: {results['overall_suspicious']}")
print(f"Suspicious tests: {results['suspicious_tests']}/{results['total_tests']}")

# Individual tests
chi_square = analyzer.chi_square_test('image.png')
lsb_hist = analyzer.lsb_histogram_analysis('image.png')
rs = analyzer.rs_analysis('image.png')

# Visual attack
analyzer.visual_attack('image.png', 'lsb_plane.png')
```

#### Statistical Analysis

```python
from src.steganalysis.statistics import StatisticalAnalyzer

analyzer = StatisticalAnalyzer()

# Compare images
stats = analyzer.analyze_image_statistics('original.png', 'stego.png')
print(f"PSNR: {stats['comparison']['psnr']:.2f} dB")
print(f"MSE: {stats['comparison']['mse']:.6f}")

# Generate visualizations
analyzer.plot_histogram('image.png', 'histogram.png')
analyzer.plot_lsb_distribution('image.png', 'lsb_dist.png')
```

## Examples and Demonstrations

### Running Demonstrations

```bash
# LSB demonstrations
python examples/demo_lsb.py

# DCT demonstrations
python examples/demo_dct.py

# Audio demonstrations
python examples/demo_audio.py

# Detection demonstrations
python examples/demo_detection.py

# Resistance analysis
python examples/resistance_analysis.py
```

### Batch Processing

```python
from src.utils.batch_processor import BatchProcessor

# Initialize
batch = BatchProcessor(max_workers=4)

# Batch encode
files = [
    {'cover': 'img1.png', 'message': 'msg1', 'output_name': 'stego1.png'},
    {'cover': 'img2.png', 'message': 'msg2', 'output_name': 'stego2.png'},
]

results = batch.batch_encode(files, encode_function, 'output/')

# Save results
batch.save_batch_results(results, 'results.json')
batch.generate_summary_report(results, 'summary.txt')
```

## Capacity Guidelines

### Image Capacity (LSB)
- **1 bit/channel**: ~12.5% of file size
- **2 bits/channel**: ~25% of file size
- **3 bits/channel**: ~37.5% of file size (more detectable)
- **4 bits/channel**: ~50% of file size (easily detectable)

### Audio Capacity
- **WAV files**: ~12.5% of file size (1 bit/sample)
- Longer audio = more capacity

### Text Capacity
- **Zero-width**: Limited by number of word boundaries
- **Whitespace**: Limited by number of lines

## Detection Resistance

### Best Practices
1. **Use 1 bit per channel** for LSB methods
2. **Keep utilization below 50%** of capacity
3. **Use encryption** for additional security
4. **Choose appropriate method** for file type:
   - PNG/BMP → LSB
   - JPEG → DCT
   - WAV → Audio LSB
5. **Test with steganalysis tools** before deployment

### Resistance Comparison
Based on detection resistance analysis:

1. **LSB (1 bit)**: Best resistance, lower capacity
2. **DCT**: Good for JPEG, compression-resistant
3. **LSB (2 bits)**: Moderate resistance, higher capacity
4. **Audio LSB**: Good resistance in audio domain

## Project Structure

```
Steganography-Detection-Implementation-Tool/
├── src/
│   ├── image/
│   │   ├── lsb_stego.py      # LSB steganography
│   │   └── dct_stego.py      # DCT steganography
│   ├── audio/
│   │   └── wav_stego.py      # Audio steganography
│   ├── text/
│   │   └── text_stego.py     # Text steganography
│   ├── steganalysis/
│   │   ├── detectors.py      # Detection algorithms
│   │   └── statistics.py     # Statistical analysis
│   └── utils/
│       ├── crypto.py         # Encryption utilities
│       ├── helpers.py        # Helper functions
│       └── batch_processor.py # Batch processing
├── examples/
│   ├── demo_lsb.py           # LSB demonstrations
│   ├── demo_dct.py           # DCT demonstrations
│   ├── demo_audio.py         # Audio demonstrations
│   ├── demo_detection.py     # Detection demonstrations
│   └── resistance_analysis.py # Resistance analysis
├── gui.py                     # Graphical interface
├── requirements.txt           # Dependencies
└── README.md                  # This file
```

## Security Considerations

### Encryption
- All methods support optional AES-256 encryption
- Uses PBKDF2 for key derivation (100,000 iterations)
- Adds ~48 bytes overhead (salt, nonce, tag)

### Detection Risk
- Higher capacity usage = higher detection risk
- Visual changes may be noticeable at high bit rates
- Statistical tests can detect LSB embedding
- DCT method more robust to compression

### Recommendations
- Always use encryption for sensitive data
- Test with steganalysis tools
- Keep payload size minimal
- Use appropriate method for file type
- Avoid using same cover files multiple times

## Advanced Features

### Custom Encoding Parameters

```python
# LSB with custom bits
lsb.encode(cover, message, output, bits_per_channel=2)

# DCT with custom quality
dct = DCTSteganography(quality=95)

# Audio with custom bits per sample
wav.encode(audio, message, output, bits_per_sample=2)
```

### File Embedding

```python
# Embed entire files in images
lsb.encode_file('cover.png', 'secret.pdf', 'stego.png', password='pass')
lsb.decode_file('stego.png', 'extracted.pdf', password='pass')
```

### Analysis and Reporting

```python
from src.steganalysis.statistics import StatisticalAnalyzer

analyzer = StatisticalAnalyzer()

# Generate comprehensive report
results = image_analyzer.analyze_image('suspicious.png')
analyzer.generate_detection_report(results, 'report.txt')
```

## Troubleshooting

### Common Issues

**Message too large error**
- Check capacity with `calculate_capacity()`
- Reduce message size or use larger cover file
- Try higher bits_per_channel (reduces resistance)

**Decryption failed**
- Verify password is correct
- Ensure same password used for encode/decode
- Check if file contains hidden data

**Detection showing suspicious**
- Reduce payload size
- Use fewer bits per channel
- Try different cover file

## Performance

### Speed
- LSB: Very fast (~0.1s for 1MB image)
- DCT: Moderate (~1s for 1MB image)
- Audio: Fast (~0.2s for 1MB audio)

### Memory
- Processes files in memory
- Memory usage ≈ 3× file size
- Batch processing parallelized

## Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Add tests for new features
4. Submit a pull request

## License

This project is for educational purposes. Use responsibly and legally.

## Disclaimer

This toolkit is provided for educational and research purposes only. Users are responsible for ensuring their use complies with applicable laws and regulations. The authors are not responsible for any misuse of this software.

## References

- LSB Steganography: Classic spatial domain technique
- DCT Steganography: Frequency domain embedding
- Chi-Square Attack: Statistical steganalysis
- RS Analysis: Advanced detection method

## Support

For issues, questions, or suggestions:
- Open an issue on GitHub
- Check existing documentation
- Review example scripts

## Version

Version 1.0.0 - Initial Release

## Authors

Steganography Toolkit Team
