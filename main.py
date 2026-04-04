def caesar_cipher(text, shift, mode='encrypt'):
    """
    Perform Caesar cipher encryption or decryption.
    
    Args:
        text (str): The input text to encrypt or decrypt
        shift (int): The shift value for the cipher
        mode (str): 'encrypt' or 'decrypt'
    
    Returns:
        str: The transformed text
    """
    result = ""
    
    # For decryption, reverse the shift
    if mode == 'decrypt':
        shift = -shift
    
    # Process each character in the text
    for char in text:
        # Check if character is uppercase
        if char.isupper():
            result += chr((ord(char) - ord('A') + shift) % 26 + ord('A'))
        # Check if character is lowercase
        elif char.islower():
            result += chr((ord(char) - ord('a') + shift) % 26 + ord('a'))
        # Keep non-alphabetic characters unchanged
        else:
            result += char
    
    return result


def main():
    """
    Main function to handle user interaction
    """
    print("=" * 50)
    print("        CAESAR CIPHER PROGRAM")
    print("=" * 50)
    
    while True:
        print("\nOptions:")
        print("1. Encrypt a message")
        print("2. Decrypt a message")
        print("3. Exit")
        
        choice = input("\nEnter your choice (1/2/3): ").strip()
        
        if choice == '1':
            # Encryption mode
            message = input("Enter the message to encrypt: ")
            
            # Get shift value with validation
            while True:
                try:
                    shift = int(input("Enter the shift value (1-25): "))
                    if 1 <= shift <= 25:
                        break
                    else:
                        print("Please enter a number between 1 and 25.")
                except ValueError:
                    print("Invalid input. Please enter a valid integer.")
            
            encrypted = caesar_cipher(message, shift, 'encrypt')
            print(f"\nOriginal message: {message}")
            print(f"Encrypted message: {encrypted}")
            
        elif choice == '2':
            # Decryption mode
            message = input("Enter the message to decrypt: ")
            
            # Get shift value with validation
            while True:
                try:
                    shift = int(input("Enter the shift value (1-25): "))
                    if 1 <= shift <= 25:
                        break
                    else:
                        print("Please enter a number between 1 and 25.")
                except ValueError:
                    print("Invalid input. Please enter a valid integer.")
            
            decrypted = caesar_cipher(message, shift, 'decrypt')
            print(f"\nEncrypted message: {message}")
            print(f"Decrypted message: {decrypted}")
            
        elif choice == '3':
            print("\nThank you for using the Caesar Cipher program. Goodbye!")
            break
            
        else:
            print("Invalid choice. Please select 1, 2, or 3.")
        
        # Ask if user wants to continue
        if choice != '3':
            input("\nPress Enter to continue...")
1

if __name__ == "__main__":
    main()