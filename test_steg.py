import cv2
import numpy as np
from simple_steg import SimpleSteg
import os

def test_steganography():
    """Test the steganography implementation"""
    
    # Create a test image
    test_img = np.random.randint(0, 256, (100, 100, 3), dtype=np.uint8)
    test_img_path = "test_image.png"
    cv2.imwrite(test_img_path, test_img)
    
    # Test messages
    test_messages = [
        "Hello World!",
        "This is a secret message.",
        "Testing 123 with numbers and symbols: @#$%",
        "A longer message to test the capacity of our steganography implementation. This should work fine."
    ]
    
    print("Testing Steganography Implementation")
    print("=" * 50)
    
    for i, message in enumerate(test_messages):
        print(f"\nTest {i+1}: '{message}'")
        
        # Test without password
        print("  Without password:")
        encoded_img, encode_result = SimpleSteg.encode_image_lsb(test_img_path, message)
        
        if encoded_img is not None:
            encoded_path = f"test_encoded_{i}.png"
            cv2.imwrite(encoded_path, encoded_img)
            
            decoded_message = SimpleSteg.decode_image_lsb(encoded_path)
            print(f"    Original: '{message}'")
            print(f"    Decoded:  '{decoded_message}'")
            print(f"    Match: {message == decoded_message}")
            
            # Clean up
            if os.path.exists(encoded_path):
                os.remove(encoded_path)
        else:
            print(f"    Encoding failed: {encode_result}")
        
        # Test with password
        print("  With password:")
        password = "test123"
        encoded_img, encode_result = SimpleSteg.encode_image_lsb(test_img_path, message, password)
        
        if encoded_img is not None:
            encoded_path = f"test_encoded_pwd_{i}.png"
            cv2.imwrite(encoded_path, encoded_img)
            
            decoded_message = SimpleSteg.decode_image_lsb(encoded_path, password)
            print(f"    Original: '{message}'")
            print(f"    Decoded:  '{decoded_message}'")
            print(f"    Match: {message == decoded_message}")
            
            # Test wrong password
            wrong_decoded = SimpleSteg.decode_image_lsb(encoded_path, "wrong_password")
            print(f"    Wrong password result: '{wrong_decoded}'")
            
            # Clean up
            if os.path.exists(encoded_path):
                os.remove(encoded_path)
        else:
            print(f"    Encoding failed: {encode_result}")
    
    # Clean up test image
    if os.path.exists(test_img_path):
        os.remove(test_img_path)
    
    print("\nTest completed!")

if __name__ == "__main__":
    test_steganography()