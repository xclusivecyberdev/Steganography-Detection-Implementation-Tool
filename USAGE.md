# Usage Guide

## Getting Started

### 1. Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Or install the package
pip install -e .
```

### 2. Quick Start

Run the interactive quick start guide:

```bash
python examples/quick_start.py
```

### 3. Launch GUI

```bash
python gui.py
```

## Command Line Interface

### Basic Commands

#### Hide a message in an image:
```bash
python stego_cli.py encode-image -c cover.png -m "Secret message" -o stego.png
```

#### Extract a message:
```bash
python stego_cli.py decode-image -s stego.png
```

#### With password protection:
```bash
# Encode
python stego_cli.py encode-image -c cover.png -m "Secret" -o stego.png -p mypassword

# Decode
python stego_cli.py decode-image -s stego.png -p mypassword
```

#### Check capacity:
```bash
python stego_cli.py capacity -f cover.png
```

#### Analyze a file:
```bash
python stego_cli.py analyze -f suspicious.png -o results.json
```

### Audio Steganography

```bash
# Encode
python stego_cli.py encode-audio -c audio.wav -m "Secret" -o stego.wav

# Decode
python stego_cli.py decode-audio -s stego.wav
```

## Python API

### Image Steganography

```python
from src.image.lsb_stego import LSBSteganography

# Create instance
lsb = LSBSteganography()

# Check capacity
capacity = lsb.calculate_capacity('cover.png')
print(f"Can hide up to {capacity} bytes")

# Hide message
stats = lsb.encode(
    image_path='cover.png',
    message='My secret message',
    output_path='stego.png',
    password='optional_password',
    bits_per_channel=1  # 1-4, lower is stealthier
)

# Extract message
message = lsb.decode(
    stego_path='stego.png',
    password='optional_password',
    bits_per_channel=1
)
```

### Audio Steganography

```python
from src.audio.wav_stego import WAVSteganography

wav = WAVSteganography()

# Hide in audio
wav.encode('audio.wav', 'Secret message', 'stego.wav', password='pass')

# Extract from audio
message = wav.decode('stego.wav', password='pass')
```

### Text Steganography

```python
from src.text.text_stego import ZeroWidthSteganography

zw = ZeroWidthSteganography()

# Hide in text using invisible characters
cover = "This is a normal sentence with spaces."
stego = zw.encode(cover, "secret", password="pass")

# Extract
message = zw.decode(stego, password="pass")
```

### Steganalysis

```python
from src.steganalysis.detectors import ImageSteganalysis

analyzer = ImageSteganalysis()

# Comprehensive analysis
results = analyzer.analyze_image('suspicious.png')

if results['overall_suspicious']:
    print(f"Warning! {results['suspicious_tests']} tests flagged this image")
else:
    print("Image appears clean")

# Individual tests
chi_square = analyzer.chi_square_test('image.png')
lsb_hist = analyzer.lsb_histogram_analysis('image.png')
```

## Running Demonstrations

### All demonstrations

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

## Best Practices

### For Hiding Data

1. **Use password protection** for sensitive data
2. **Keep payload small** - use < 50% of capacity
3. **Use 1 bit per channel** for LSB (stealthier)
4. **Choose appropriate format**:
   - PNG/BMP → LSB
   - JPEG → DCT
   - WAV → Audio LSB

### For Security

1. Always encrypt sensitive messages
2. Use strong passwords (12+ characters)
3. Test with steganalysis tools before deployment
4. Don't reuse cover files
5. Use natural-looking cover files

### For Detection Resistance

1. Lower capacity utilization = harder to detect
2. 1 bit per channel is stealthiest
3. Avoid patterns in hidden data
4. Use cover files with natural noise/texture

## Troubleshooting

### "Message too large" error
- Check capacity first: `stego_cli.py capacity -f file.png`
- Use larger cover file
- Reduce message size
- Use more bits per channel (less stealthy)

### "Decryption failed" error
- Verify password is correct
- Ensure file contains hidden data
- Check you're using same method (LSB/DCT)

### GUI not starting
- Check tkinter is installed: `python -m tkinter`
- Install tk: `pip install tk`

### Import errors
- Ensure all dependencies installed: `pip install -r requirements.txt`
- Check you're in correct directory
- Try: `pip install -e .`

## Performance Tips

- **LSB**: Fastest method, use for large files
- **DCT**: Slower but more robust
- **Batch processing**: Use for multiple files
- **Memory**: Process large files may need 3× file size in RAM

## Advanced Usage

### Batch Processing

```python
from src.utils.batch_processor import BatchProcessor

batch = BatchProcessor(max_workers=4)

files = [
    {'cover': 'img1.png', 'message': 'msg1', 'output_name': 'stego1.png'},
    {'cover': 'img2.png', 'message': 'msg2', 'output_name': 'stego2.png'},
]

results = batch.batch_encode(files, encode_function, 'output/')
```

### Statistical Analysis

```python
from src.steganalysis.statistics import StatisticalAnalyzer

analyzer = StatisticalAnalyzer()

# Compare images
stats = analyzer.analyze_image_statistics('original.png', 'stego.png')
print(f"PSNR: {stats['comparison']['psnr']} dB")

# Generate plots
analyzer.plot_histogram('image.png', 'histogram.png')
analyzer.plot_lsb_distribution('image.png', 'lsb_dist.png')
```

## Support

For more help:
- Check README.md for detailed documentation
- Run examples in `examples/` directory
- Review source code in `src/`
- Open an issue on GitHub
