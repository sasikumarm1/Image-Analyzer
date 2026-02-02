from PIL import Image
import os

# Create a test image with 300 DPI
img = Image.new('RGB', (1200, 1200), color='white')

# Save with DPI metadata
output_path = r"C:\Office DTLP\iamge\test_300dpi.jpg"
img.save(output_path, dpi=(300, 300), quality=95)

print(f"Created test image: {output_path}")

# Test extraction
from analyze_product import extract_technical_metadata
result = extract_technical_metadata(output_path)
print(f"\nExtracted DPI: {result['dpi']}")
print(f"Should be: 300 DPI")
