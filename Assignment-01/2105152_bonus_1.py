import os
import sys
import importlib
from PIL import Image
import matplotlib.pyplot as plt

script_path = os.path.abspath(__file__)
script_folder = os.path.dirname(script_path)

sys.path.append(script_folder)

module_name = "2105152_aes"
aes = importlib.import_module(module_name)

def encrypt_bmp_image(input_file, output_file, mode, key):
    with open(input_file, "rb") as file:    
        data = file.read()
    offset = int.from_bytes(data[10:14], "little")  #finding the pixel data
    header = data[:offset]
    pixels = data[offset:]

    if mode == "ECB":
        encrypted = aes.ecb_encrypt(pixels, key)
        new_offset = offset
    else:
        encrypted = aes.cbc_encrypt(pixels, key)
        new_offset = offset + 16

    header = bytearray(header)
    header[10:14] = new_offset.to_bytes(4, "little") #updating pixel data offset
    output_data = header + encrypted
    size = len(output_data)
    output_data[2:6] = size.to_bytes(4, "little") 
    with open(output_file, "wb") as file:
        file.write(output_data)

def bonus_task_1(path=None):
    # print("BONUS TASK 1")
    if not path:
        path = "image.png"
        
    input_image = "image.bmp"
    try:
        img = Image.open(path).convert("RGB").resize((64, 64))
        img.save(input_image)
    except Exception as e:
        print(f"Error processing image: {e}")
        return
    
    key = b"BUET CSE20 Batch"
    ecb_file = "image_ecb.bmp"
    cbc_file = "image_cbc.bmp"
    
    encrypt_bmp_image(input_image, ecb_file, "ECB", key)
    encrypt_bmp_image(input_image, cbc_file, "CBC", key)
    
    # # Save the side-by-side comparison plot
    # fig, axes = plt.subplots(1, 3, figsize=(12, 4))
    # axes[0].imshow(img)
    # axes[0].set_title("Original (64x64)")
    # axes[0].axis("off")
    
    # axes[1].imshow(Image.open(ecb_file))
    # axes[1].set_title("ECB Encrypted")
    # axes[1].axis("off")
    
    # axes[2].imshow(Image.open(cbc_file))
    # axes[2].set_title("CBC Encrypted")
    # axes[2].axis("off") # 
    
    # plt.tight_layout()
    # plt.savefig("image_comparison.png")
    
    # # Clean up temporary BMP
    # if os.path.exists(input_image):
    #     os.remove(input_image)

if __name__ == "__main__":
    path = sys.argv[1] 
    bonus_task_1(path)
