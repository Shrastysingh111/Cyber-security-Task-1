import os
from PIL import Image
import numpy as np

def encrypt_xor(image_path, output_path, key=128):
    """
    Simple XOR encryption for images
    """
    try:
        # Load image
        img = Image.open(image_path)
        print(f"✓ Image loaded: {image_path}")
        print(f"  Size: {img.size}, Mode: {img.mode}")
        
        # Convert to RGB if needed
        if img.mode != 'RGB':
            img = img.convert('RGB')
        
        # Convert to numpy array
        img_array = np.array(img)
        
        # Apply XOR
        encrypted_array = img_array ^ key
        
        # Save result
        result_img = Image.fromarray(encrypted_array.astype('uint8'))
        result_img.save(output_path)
        print(f"✓ Encrypted image saved: {output_path}")
        return True
        
    except FileNotFoundError:
        print(f"✗ Error: File not found - {image_path}")
        return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def decrypt_xor(image_path, output_path, key=128):
    """
    Simple XOR decryption (same as encryption)
    """
    return encrypt_xor(image_path, output_path, key)

def encrypt_swap_channels(image_path, output_path):
    """
    Swap Red and Blue channels
    """
    try:
        # Load image
        img = Image.open(image_path)
        print(f"✓ Image loaded: {image_path}")
        
        # Convert to RGB if needed
        if img.mode != 'RGB':
            img = img.convert('RGB')
        
        # Convert to numpy array
        img_array = np.array(img)
        
        # Swap R and B channels
        img_array_swapped = img_array.copy()
        img_array_swapped[:, :, 0] = img_array[:, :, 2]  # R gets B
        img_array_swapped[:, :, 2] = img_array[:, :, 0]  # B gets R
        
        # Save result
        result_img = Image.fromarray(img_array_swapped.astype('uint8'))
        result_img.save(output_path)
        print(f"✓ Image saved: {output_path}")
        return True
        
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def main():
    print("=" * 50)
    print("SIMPLE IMAGE ENCRYPTION TOOL")
    print("=" * 50)
    
    while True:
        print("\nOptions:")
        print("1. XOR Encryption/Decryption")
        print("2. Channel Swapping (Red/Blue swap)")
        print("3. Exit")
        
        choice = input("\nChoose option (1-3): ").strip()
        
        if choice == '3':
            print("Goodbye!")
            break
            
        if choice not in ['1', '2']:
            print("Invalid choice! Please enter 1, 2, or 3.")
            continue
        
        # Get input file path
        input_file = input("Enter image path (e.g., image.jpg or C:/path/to/image.png): ").strip()
        
        # Remove quotes if present
        input_file = input_file.strip('"').strip("'")
        
        # Check if file exists
        if not os.path.exists(input_file):
            print(f"✗ File not found: {input_file}")
            print(f"\nCurrent directory: {os.getcwd()}")
            print("Files in current directory:")
            for file in os.listdir('.'):
                if file.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.gif')):
                    print(f"  - {file}")
            continue
        
        # Get operation
        print("\nOperation:")
        print("1. Encrypt")
        print("2. Decrypt")
        op = input("Choose (1/2): ").strip()
        
        if op not in ['1', '2']:
            print("Invalid operation!")
            continue
        
        # Generate output filename
        name, ext = os.path.splitext(input_file)
        if op == '1':
            output_file = f"{name}_encrypted.png"
        else:
            output_file = f"{name}_decrypted.png"
        
        # Process based on choice
        if choice == '1':
            try:
                key_input = input("Enter key (0-255, press Enter for default 128): ").strip()
                if key_input == "":
                    key = 128
                else:
                    key = int(key_input)
                    key = max(0, min(255, key))
            except ValueError:
                print("Invalid key, using default 128")
                key = 128
            
            if op == '1':
                encrypt_xor(input_file, output_file, key)
            else:
                decrypt_xor(input_file, output_file, key)
                
        elif choice == '2':
            encrypt_swap_channels(input_file, output_file)
            if op == '2':
                print("Note: For channel swapping, encrypt and decrypt are the same operation")
        
        input("\nPress Enter to continue...")

if __name__ == "__main__":
    # Check if PIL and numpy are installed
    try:
        from PIL import Image
        import numpy as np
        print("✓ Required libraries found (Pillow and NumPy)")
    except ImportError as e:
        print(f"✗ Missing library: {e}")
        print("\nPlease install required libraries:")
        print("pip install pillow numpy")
        exit(1)
    
    main()