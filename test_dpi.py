from PIL import Image
import sys

if len(sys.argv) > 1:
    image_path = sys.argv[1]
else:
    # Test with the provided test 300dpi image
    image_path = "test_300dpi.jpg"

print(f"Testing: {image_path}")
print("="*60)

try:
    with Image.open(image_path) as img:
        print(f"Format: {img.format}")
        print(f"Mode: {img.mode}")
        print(f"Size: {img.size}")
        print()
        
        # Method 1: img.info
        print("KEYS_START")
        for k in img.info.keys():
            print(f"KEY: {k}")
        print("KEYS_END")
        
        if 'exif' in img.info:
            print(f"Found raw EXIF data: {len(img.info['exif'])} bytes")
        if 'photoshop' in img.info:
            print(f"Found Photoshop data: {len(img.info['photoshop'])} bytes")
        if 'icc_profile' in img.info:
            print(f"Found ICC profile: {len(img.info['icc_profile'])} bytes")
            
        dpi_info = img.info.get('dpi')
        print(f"  DPI from info: {dpi_info}")
        print()
        
        # Method 2: _getexif (deprecated)
        print("Method 2 - _getexif:")
        try:
            exif = img._getexif() if hasattr(img, '_getexif') else None
            if exif:
                print(f"  XResolution (282): {exif.get(282)}")
                print(f"  YResolution (283): {exif.get(283)}")
            else:
                print("  No EXIF data")
        except:
            print("  _getexif failed")
        print()
        
        # Method 3: getexif (newer API)
        print("Method 3 - getexif (newer API):")
        try:
            exif = img.getexif()
            if exif:
                print(f"  XResolution (282): {exif.get(282)}")
                print(f"  YResolution (283): {exif.get(283)}")
                print(f"  ResolutionUnit (296): {exif.get(296)}")
            else:
                print("  No EXIF data")
        except Exception as e:
            print(f"  getexif failed: {e}")
        print()
        
        # Method 4: Check for jfif_density (JPEG specific)
        print("Method 4 - JFIF density:")
        jfif_density = img.info.get('jfif_density')
        jfif_unit = img.info.get('jfif_unit')
        print(f"  jfif_density: {jfif_density}")
        print(f"  jfif_unit: {jfif_unit}")
        
except Exception as e:
    print(f"Error: {e}")
