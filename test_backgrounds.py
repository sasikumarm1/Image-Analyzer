from analyze_product import extract_technical_metadata

# Test with multiple images
test_images = [
    r"C:\Office DTLP\Image test 1\MMM3570GN_1.jpg",  # White background product
    r"C:\Office DTLP\Image test 1\NDB117PBCR_3.jpg",  # Colored background
]

print("Testing Background Detection:")
print("=" * 60)
for img_path in test_images:
    result = extract_technical_metadata(img_path)
    print(f"\nImage: {result['image_name']}")
    print(f"Background: {result['background']}")
    print(f"Color Mode: {result['color_mode']}")
