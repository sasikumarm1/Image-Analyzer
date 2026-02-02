from analyze_product import extract_technical_metadata

test_image = r"C:\Office DTLP\Image test 1\NDB117PBCR_3.jpg"
result = extract_technical_metadata(test_image)
print(f"Testing: {test_image}")
print(f"Background: {result['background']}")
print(f"Color Mode: {result['color_mode']}")
print(f"Watermark: {result['watermark']}")
