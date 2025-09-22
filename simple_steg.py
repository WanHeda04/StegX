import cv2
import numpy as np
from crypto_utils import CryptoUtils
import base64
import random

class SimpleSteg:
    @staticmethod
    def encode_image_lsb(image_path, message, password=None, use_randomization=False):
        """Simple LSB steganography for images"""
        try:
            img = cv2.imread(image_path)
            if img is None:
                return None, "Could not load image"
            
            # Make a copy to avoid modifying original
            img = img.copy()
            
            # Prepare message
            if password:
                encrypted_data, salt = CryptoUtils.encrypt_message(message, password)
                # Encode salt + encrypted data
                data_to_hide = base64.b64encode(salt + encrypted_data).decode()
                data_to_hide = "ENCRYPTED:" + data_to_hide
            else:
                data_to_hide = message
            
            # Add delimiter
            data_to_hide += "<<<END>>>"
            
            # Convert to binary
            binary_data = ''.join(format(ord(char), '08b') for char in data_to_hide)
            
            # Check capacity
            total_pixels = img.shape[0] * img.shape[1] * 3
            if len(binary_data) > total_pixels:
                return None, f"Message too large for image. Max capacity: {total_pixels//8} characters, Message length: {len(data_to_hide)} characters"
            
            # Hide data sequentially (simpler and more reliable)
            data_index = 0
            for i in range(img.shape[0]):
                for j in range(img.shape[1]):
                    for k in range(3):  # BGR channels
                        if data_index < len(binary_data):
                            # Clear LSB and set new bit
                            img[i][j][k] = (img[i][j][k] & 0xFE) | int(binary_data[data_index])
                            data_index += 1
                        else:
                            # We're done encoding
                            return img, "Success"
            
            return img, "Success"
        except Exception as e:
            return None, f"Encoding error: {str(e)}"
    
    @staticmethod
    def decode_image_lsb(image_path, password=None, use_randomization=False):
        """Simple LSB steganography decoder for images"""
        try:
            img = cv2.imread(image_path)
            if img is None:
                return "Could not load image"
            
            binary_data = ""
            
            # Extract binary data from LSB
            for i in range(img.shape[0]):
                for j in range(img.shape[1]):
                    for k in range(3):  # BGR channels
                        binary_data += str(img[i][j][k] & 1)
            
            # Convert binary to text with proper error handling
            message = ""
            delimiter_found = False
            
            for i in range(0, len(binary_data) - 7, 8):
                try:
                    byte = binary_data[i:i+8]
                    if len(byte) == 8:
                        char_code = int(byte, 2)
                        
                        # Skip non-printable characters except common ones
                        if 32 <= char_code <= 126 or char_code in [9, 10, 13]:  # Printable ASCII + tab, newline, carriage return
                            char = chr(char_code)
                            message += char
                            
                            # Check for end delimiter
                            if message.endswith("<<<END>>>"):
                                message = message[:-9]  # Remove delimiter
                                delimiter_found = True
                                break
                        elif char_code == 0 and len(message) > 0:
                            # Null character might indicate end of message
                            break
                        elif char_code > 126:
                            # Non-ASCII character, might be noise
                            continue
                except ValueError:
                    continue
            
            if not message or len(message.strip()) == 0:
                return "No hidden message found or message is corrupted"
            
            # Clean up the message
            message = message.strip()
            
            # Decrypt if needed
            if message.startswith("ENCRYPTED:"):
                if not password:
                    return "Password required to decrypt message"
                
                try:
                    encrypted_b64 = message[10:]  # Remove "ENCRYPTED:" prefix
                    encrypted_data = base64.b64decode(encrypted_b64)
                    salt = encrypted_data[:16]  # First 16 bytes are salt
                    encrypted_message = encrypted_data[16:]  # Rest is encrypted message
                    
                    decrypted_message = CryptoUtils.decrypt_message(encrypted_message, password, salt)
                    return decrypted_message
                except Exception as decrypt_error:
                    return f"Invalid password or corrupted encrypted data: {str(decrypt_error)}"
            
            return message
            
        except Exception as e:
            return f"Decoding error: {str(e)}"
    
    @staticmethod
    def generate_random_positions(data_length, total_positions):
        """Generate random positions for LSB randomization"""
        random.seed(42)  # Fixed seed for reproducibility
        positions = set()
        while len(positions) < data_length:
            positions.add(random.randint(0, total_positions - 1))
        return sorted(list(positions))