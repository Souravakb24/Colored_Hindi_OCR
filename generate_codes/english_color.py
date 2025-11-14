# import os
# import cv2
# import numpy as np
# import random
# from concurrent.futures import ThreadPoolExecutor
# from itertools import count
# from PIL import Image, ImageDraw, ImageFont
# import time
# import csv
# from threading import Lock

# # ==============================================================================
# # 1. IMAGE AUGMENTATION FUNCTIONS (Unchanged - Script Agnostic)
# # ==============================================================================

# def pad_image_pair(bw_imagename, color_imagename, padding_range=(0, 38)):
#     left_pad = random.randint(*padding_range)
#     right_pad = random.randint(*padding_range)
#     top_pad = random.randint(*padding_range)
#     bottom_pad = random.randint(*padding_range)
    
#     bw_image = Image.open(bw_imagename)
#     bw_padded = Image.new(bw_image.mode, (bw_image.width + left_pad + right_pad, bw_image.height + top_pad + bottom_pad), "white")
#     bw_padded.paste(bw_image, (left_pad, top_pad))
#     bw_padded.save(bw_imagename)
    
#     color_image = Image.open(color_imagename)
#     color_padded = Image.new(color_image.mode, (color_image.width + left_pad + right_pad, color_image.height + top_pad + bottom_pad), "white")
#     color_padded.paste(color_image, (left_pad, top_pad))
#     color_padded.save(color_imagename)

# def rotate_image_pair(bw_imagename, color_imagename, angle_range=(-15, 15)): # Reduced angle for better readability
#     angle = random.uniform(*angle_range)
    
#     bw_image = Image.open(bw_imagename)
#     bw_rotated = bw_image.rotate(angle, expand=True, fillcolor="white")
#     bw_rotated.save(bw_imagename)
    
#     color_image = Image.open(color_imagename)
#     color_rotated = color_image.rotate(angle, expand=True, fillcolor="white")
#     color_rotated.save(color_imagename)

# def perspective_transform_pair(bw_imagename, color_imagename):
#     bw_image = cv2.imread(bw_imagename)
#     h, w = bw_image.shape[:2]
    
#     src_pts = np.float32([[0, 0], [w-1, 0], [0, h-1], [w-1, h-1]])
#     dst_pts = np.float32([
#         [random.randint(0, w//20), random.randint(0, h//20)],
#         [w-1-random.randint(0, w//20), random.randint(0, h//20)],
#         [random.randint(0, w//20), h-1-random.randint(0, h//20)],
#         [w-1-random.randint(0, w//20), h-1-random.randint(0, h//20)]
#     ])
    
#     matrix = cv2.getPerspectiveTransform(src_pts, dst_pts)
    
#     bw_transformed = cv2.warpPerspective(bw_image, matrix, (w, h), borderMode=cv2.BORDER_CONSTANT, borderValue=(255, 255, 255))
#     cv2.imwrite(bw_imagename, bw_transformed)
    
#     color_image = cv2.imread(color_imagename)
#     color_transformed = cv2.warpPerspective(color_image, matrix, (w, h), borderMode=cv2.BORDER_CONSTANT, borderValue=(255, 255, 255))
#     cv2.imwrite(color_imagename, color_transformed)

# def blur_image_pair(bw_imagename, color_imagename):
#     kernel_size = (3, 3)
#     bw_image = cv2.imread(bw_imagename)
#     if bw_image is not None:
#         bw_blurred = cv2.GaussianBlur(bw_image, kernel_size, 0)
#         cv2.imwrite(bw_imagename, bw_blurred)

#     color_image = cv2.imread(color_imagename)
#     if color_image is not None:
#         color_blurred = cv2.GaussianBlur(color_image, kernel_size, 0)
#         cv2.imwrite(color_imagename, color_blurred)

# def degrade_image_pair(bw_imagename, color_imagename):
#     downsample_factor = random.uniform(1, 4)
    
#     bw_image = Image.open(bw_imagename)
#     original_size = bw_image.size
#     bw_degraded = bw_image.resize((int(original_size[0] / downsample_factor), int(original_size[1] / downsample_factor)), Image.Resampling.LANCZOS)
#     bw_degraded = bw_degraded.resize(original_size, Image.Resampling.LANCZOS)
#     bw_degraded.save(bw_imagename)
    
#     color_image = Image.open(color_imagename)
#     color_degraded = color_image.resize((int(original_size[0] / downsample_factor), int(original_size[1] / downsample_factor)), Image.Resampling.LANCZOS)
#     color_degraded = color_degraded.resize(original_size, Image.Resampling.LANCZOS)
#     color_degraded.save(color_imagename)

# def cloudy_effect_pair(bw_imagename, color_imagename):
#     bw_image = Image.open(bw_imagename)
#     bw_np = np.array(bw_image).astype(np.float32)
#     h, w = bw_np.shape[:2]
    
#     down_factor = random.randint(4, 10)
#     noise_h, noise_w = h // down_factor, w // down_factor
#     grain_noise = np.random.uniform(-255, 255, (noise_h, noise_w)).astype(np.float32)
#     grain_noise_resized = np.array(Image.fromarray(grain_noise).resize((w, h), Image.Resampling.BILINEAR))
#     intensity = random.uniform(0, 0.4)
    
#     if bw_np.ndim == 3:
#         grain_noise_resized = np.expand_dims(grain_noise_resized, axis=-1)
    
#     bw_noisy = np.clip(bw_np + intensity * grain_noise_resized, 0, 255).astype(np.uint8)
#     Image.fromarray(bw_noisy).save(bw_imagename)

#     color_image = Image.open(color_imagename)
#     color_np = np.array(color_image).astype(np.float32)
#     color_noisy = np.clip(color_np + intensity * np.expand_dims(grain_noise_resized, axis=-1), 0, 255).astype(np.uint8)
#     Image.fromarray(color_noisy).save(color_imagename)


# # ==============================================================================
# # 2. ENGLISH CHARACTER DEFINITIONS & HELPERS
# # ==============================================================================

# def generate_random_hex_color():
#     """Generates a random hex color string."""
#     return f"#{random.randint(0, 0xFFFFFF):06x}"

# # Define the character set for English
# LOWERCASE = 'abcdefghijklmnopqrstuvwxyz'
# UPPERCASE = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
# DIGITS = '0123456789'
# PUNCTUATION = '.,!?;:\'"-()[]{}@#$%^&*_+=<>|/~`'

# # Combine all characters
# ENGLISH_CHAR_SET = LOWERCASE + UPPERCASE + DIGITS + PUNCTUATION

# # Create a color mapping for each character
# character_colors = {char: generate_random_hex_color() for char in ENGLISH_CHAR_SET}

# def hex_to_rgb(hex_color):
#     """Convert hex color to BGR tuple for OpenCV."""
#     hex_color = hex_color.lstrip('#')
#     rgb = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
#     return (rgb[2], rgb[1], rgb[0]) # Convert RGB to BGR for OpenCV


# # ==============================================================================
# # 3. CORE IMAGE GENERATION LOGIC
# # ==============================================================================

# def render_text_to_image(
#     text,
#     font_path,
#     output_path,
#     font_size=48,
#     text_color=(0, 0, 0),
#     bg_color=(255, 255, 255),
#     padding_factor=0.7
# ):
#     """
#     Renders text to an image file using Pillow, centered with padding.
#     """
#     try:
#         font = ImageFont.truetype(font_path, size=font_size)
#         dummy_img = Image.new('RGB', (1, 1))
#         draw = ImageDraw.Draw(dummy_img)
        
#         text_bbox = draw.textbbox((0, 0), text, font=font)
#         text_width = text_bbox[2] - text_bbox[0]
#         text_height = text_bbox[3] - text_bbox[1]
        
#         padding = int(font_size * padding_factor)
#         width = text_width + (padding * 2)
#         height = text_height + (padding * 2)
        
#         image = Image.new('RGB', (width, height), color=bg_color)
#         draw = ImageDraw.Draw(image)
        
#         draw.text((padding, padding), text, font=font, fill=text_color)
#         image.save(output_path)
#         return True
#     except Exception as e:
#         print(f"❌ Error rendering text '{text}' with font '{os.path.basename(font_path)}': {e}")
#         return False

# def image_former(word, cnt, selected_font):
#     """
#     Generates a sequence of images for a given word, one for each character prefix.
#     This is simplified for linear scripts like English.
#     """
#     lst = []
#     font_path = os.path.join(path_font, selected_font)

#     for i in range(1, len(word) + 1):
#         prefix = word[:i]
#         char_being_added = word[i-1]
        
#         # Use a sanitized character for the filename
#         char_filename = char_being_added if char_being_added.isalnum() else f"char{ord(char_being_added)}"
#         output_file = f"{char_filename}_{i-1}_{cnt}.png"
        
#         if render_text_to_image(prefix, font_path, output_file, font_size=48):
#             lst.append(output_file)
#         else:
#             # If rendering fails, clean up and stop processing this word
#             for f in lst:
#                 if os.path.exists(f): os.remove(f)
#             return None # Indicate failure

#     # Render the complete word image as the final reference
#     final_word_image = f"full_word_{cnt}.png"
#     if render_text_to_image(word, font_path, final_word_image, font_size=48):
#         lst.append(final_word_image)
#     else:
#         for f in lst:
#             if os.path.exists(f): os.remove(f)
#         return None

#     return lst


# def color_images(lst, ind):
#     """
#     Creates a single colored image from a sequence of prefix images.
#     This function is script-agnostic and works by finding the 'new' pixels
#     between successive images.
#     """
#     if not lst or len(lst) < 2:
#         return

#     imgs = lst[:-1]
#     final_bw_path = lst[-1]

#     if not os.path.exists(final_bw_path):
#         print(f"Error: Final B&W image not found at {final_bw_path}")
#         return

#     # Create the base for the final colored image from the full word B&W version
#     imgf = cv2.imread(final_bw_path, cv2.IMREAD_GRAYSCALE)
#     _, imgf = cv2.threshold(imgf, 128, 255, cv2.THRESH_BINARY_INV) # Invert: text is white (255)
#     final_color_img = np.zeros((imgf.shape[0], imgf.shape[1], 3), dtype=np.uint8)

#     # Process images sequentially to "paint" the characters
#     last_img_mask = np.zeros_like(imgf, dtype=np.uint8)
#     for i, img_path in enumerate(imgs):
#         if not os.path.exists(img_path): continue

#         current_img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
#         _, current_img_mask = cv2.threshold(current_img, 128, 255, cv2.THRESH_BINARY_INV)

#         # Pad current mask to match final image size
#         padded_mask = np.zeros_like(imgf, dtype=np.uint8)
#         h, w = current_img_mask.shape
#         padded_mask[:h, :w] = current_img_mask

#         # Find the pixels that are new in this step
#         new_pixels_mask = cv2.subtract(padded_mask, last_img_mask)

#         # Get color for the current character
#         char_part = os.path.basename(img_path).split('_')[0]
#         # Reverse the sanitization for lookup
#         if char_part.startswith('char'):
#             character = chr(int(char_part[4:]))
#         else:
#             character = char_part

#         if character in character_colors:
#             color = hex_to_rgb(character_colors[character])
#         else:
#             color = (0, 0, 0) # Default to black if not found

#         # Apply color to the new pixels
#         final_color_img[new_pixels_mask == 255] = color
#         last_img_mask = padded_mask

#     # Invert background to white
#     final_color_img[np.all(final_color_img == [0, 0, 0], axis=-1)] = [255, 255, 255]
    
#     # Save the final colored image
#     final_image_path = os.path.join(output_folder, f"{ind}.png")
#     cv2.imwrite(final_image_path, final_color_img)
    
#     # Clean up intermediate images
#     for img in lst:
#         if os.path.exists(img):
#             os.remove(img)


# # ==============================================================================
# # 4. MAIN EXECUTION & WORKFLOW
# # ==============================================================================

# def choose_appropriate_font(word, all_font_names):
#     """
#     Selects a random font from the available list.
#     This is simplified as English rendering is generally consistent across fonts.
#     """
#     return random.choice(all_font_names)

# # --- CSV Logging Setup ---
# csv_lock = Lock()
# csv_path = "./output/log.csv" # Adjusted path

# def write_to_csv(word, image_path, font):
#     """Thread-safe function to write data to CSV."""
#     with csv_lock:
#         file_exists = os.path.isfile(csv_path)
#         with open(csv_path, 'a', newline='', encoding='utf-8') as csvfile:
#             writer = csv.writer(csvfile)
#             if not file_exists:
#                 writer.writerow(['word', 'image_path', 'font'])
#             writer.writerow([word, image_path, font])

# def main(word):
#     """Main processing function for a single word."""
#     cnt = next(counter)
#     if cnt % 100 == 0:
#         print(f"Progress: {cnt} words processed")

#     try:
#         if not font_names:
#             print("Error: No fonts found. Aborting.")
#             return

#         selected_font = choose_appropriate_font(word, font_names)
        
#         # 1. Generate sequence of B&W prefix images
#         lst = image_former(word, cnt, selected_font)
#         if lst is None: # Handle rendering failure
#              print(f"Skipping word '{word}' due to rendering error with font '{selected_font}'.")
#              return

#         # 2. Create the final colored image from the sequence
#         color_images(lst, cnt)
        
#         # 3. Create the final single B&W image
#         font_path = os.path.join(path_font, selected_font)
#         bw_image_path = os.path.join(destination_folder, f"{cnt}.png")
#         render_text_to_image(word, font_path, bw_image_path, font_size=48)
        
#         # Log to CSV
#         image_path_for_log = f"{cnt}.png"
#         write_to_csv(word, image_path_for_log, selected_font)
#         print(f"✔️  {image_path_for_log} : '{word}' : {selected_font}")

#         # 4. Apply augmentations to the final B&W and color image pair
#         color_image_path = os.path.join(output_folder, f"{cnt}.png")

#         # Ensure files exist before augmenting
#         if not os.path.exists(bw_image_path) or not os.path.exists(color_image_path):
#              print(f"Warning: Missing output file for word '{word}' (ID: {cnt}). Skipping augmentation.")
#              return

#         # Define augmentation lists
#         # geometric_augmentations = [pad_image_pair, rotate_image_pair, perspective_transform_pair]
#         # filter_augmentations = [blur_image_pair, degrade_image_pair, cloudy_effect_pair]
        
#         # # Apply one of each type
#         # random.choice(geometric_augmentations)(bw_image_path, color_image_path)
#         # random.choice(filter_augmentations)(bw_image_path, color_image_path)
    
#     except Exception as e:
#         print(f"❌ Unhandled exception for word '{word}': {e}")


# if __name__ == "__main__":
#     # --- Configuration ---
#     path_font = '/storage/sourava/coloured_font/create_data/fonts/extracted_fonts' # <-- IMPORTANT: Path to your .ttf/.otf font files
#     output_folder = '/storage/sourava/coloured_font/create_data/generate_codes/english/color'
#     destination_folder = '/storage/sourava/coloured_font/create_data/generate_codes/english/black'
#     word_list_file = '/storage/sourava/coloured_font/create_data/generate_codes/english/words.txt' # <-- IMPORTANT: Create this file with one word/phrase per line

#     # --- Setup ---
#     os.makedirs(output_folder, exist_ok=True)
#     os.makedirs(destination_folder, exist_ok=True)
#     os.makedirs(os.path.dirname(csv_path), exist_ok=True)

#     # Load font names
#     font_names = [f for f in os.listdir(path_font) if f.lower().endswith(('.ttf', '.otf'))]
#     if not font_names:
#         print(f"FATAL: No font files (.ttf, .otf) found in '{path_font}'. Please add fonts and run again.")
#         exit()

#     # Load words
#     try:
#         with open(word_list_file, 'r', encoding='utf-8') as file:
#             words = [line.strip() for line in file if line.strip()]
#     except FileNotFoundError:
#         print(f"FATAL: Word list file not found at '{word_list_file}'.")
#         print("Please create this file and add words or phrases, one per line.")
#         exit()

#     counter = count(1)
    
#     # --- Execution ---
#     start_time = time.time()
    
#     with ThreadPoolExecutor(max_workers=os.cpu_count() or 4) as executor:
#         executor.map(main, words)
    
#     end_time = time.time()
#     print("-" * 50)
#     print(f"Total execution time: {end_time - start_time:.2f} seconds")
#     print(f"Generated images and log saved in the './output' directory.")







import os
import subprocess
import cv2
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from itertools import count
import time

# --- Configuration ---
OUTPUT_FOLDER_COLOR = '/storage/sourava/coloured_font/create_data/generate_codes/english/color'
OUTPUT_FOLDER_BLACK = '/storage/sourava/coloured_font/create_data/generate_codes/english/black'
INPUT_FILE = '/storage/sourava/coloured_font/create_data/generate_codes/english/words.txt'  # Create this file and add words/sentences to it
FONT = "Arial"  # You can change this to any font ImageMagick can find
POINT_SIZE = "48"

# --- Helper Function ---

def hex_to_rgb(hex_color):
    """Converts a hex color string (e.g., '#ff0000') to an RGB tuple."""
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i + 2], 16) for i in (0, 2, 4))

# --- Fixed Color Dictionary ---
character_colors = {
    # Lowercase - Using a consistent, visually distinct palette
    'a': '#e57373', 'b': '#f06292', 'c': '#ba68c8', 'd': '#9575cd', 'e': '#7986cb',
    'f': '#64b5f6', 'g': '#4fc3f7', 'h': '#4dd0e1', 'i': '#4db6ac', 'j': '#81c784',
    'k': '#aed581', 'l': '#dce775', 'm': '#fff176', 'n': '#ffd54f', 'o': '#ffb74d',
    'p': '#ff8a65', 'q': '#a1887f', 'r': '#90a4ae', 's': '#78909c', 't': '#f44336',
    'u': '#e91e63', 'v': '#9c27b0', 'w': '#673ab7', 'x': '#3f51b5', 'y': '#2196f3',
    'z': '#03a9f4',
    # Uppercase - Mapped to the same colors as lowercase
    'A': '#e57373', 'B': '#f06292', 'C': '#ba68c8', 'D': '#9575cd', 'E': '#7986cb',
    'F': '#64b5f6', 'G': '#4fc3f7', 'H': '#4dd0e1', 'I': '#4db6ac', 'J': '#81c784',
    'K': '#aed581', 'L': '#dce775', 'M': '#fff176', 'N': '#ffd54f', 'O': '#ffb74d',
    'P': '#ff8a65', 'Q': '#a1887f', 'R': '#90a4ae', 'S': '#78909c', 'T': '#f44336',
    'U': '#e91e63', 'V': '#9c27b0', 'W': '#673ab7', 'X': '#3f51b5', 'Y': '#2196f3',
    'Z': '#03a9f4',
    # Numbers
    '0': '#4caf50', '1': '#8bc34a', '2': '#cddc39', '3': '#ffeb3b', '4': '#ffc107',
    '5': '#ff9800', '6': '#ff5722', '7': '#795548', '8': '#9e9e9e', '9': '#607d8b',
    # Special Characters
    '.': '#bdbdbd', ',': '#bdbdbd', '!': '#f44336', '?': '#2196f3',
    "'": '#9e9e9e', '"': '#9e9e9e', '-': '#757575', '_': '#757575', '@': '#009688',
    '#': '#00bcd4', '$': '#8bc34a', '%': '#ffc107', '&': '#9c27b0', '(': '#607d8b',
    ')': '#607d8b', ':': '#757575', ';': '#757575', ' ': '#ffffff', # Space is white
}


# --- Core Logic ---

def image_former(text, cnt):
    """Generates a sequence of images for a given text, each with one additional character."""
    image_data = []
    def make_safe_char_for_filename(char):
        if char.isalnum(): return char
        symbol_map = {' ': 'space', '.': 'dot', '/': 'slash', '\\': 'bslash', ':': 'colon'}
        return symbol_map.get(char, f'char_{ord(char)}')

    for i, char in enumerate(text):
        prefix = text[:i + 1]
        char_for_filename = make_safe_char_for_filename(char)
        output_file = f"{char_for_filename}_{i}_{cnt}.png"
        image_data.append((output_file, char))
        subprocess.run([
            "convert", "-background", "white", "-fill", "black",
            "-pointsize", POINT_SIZE, "-font", FONT,
            f"pango:{prefix}", output_file
        ], check=True, capture_output=True)

    safe_text_name = "".join(c if c.isalnum() else '_' for c in text)
    if not safe_text_name: safe_text_name = "special_chars"
    full_text_image_path = f"{safe_text_name}_{cnt}_full.png"
    subprocess.run([
        "convert", "-background", "white", "-fill", "black",
        "-pointsize", POINT_SIZE, "-font", FONT,
        f"pango:{text}", full_text_image_path
    ], check=True, capture_output=True)
    image_data.append((full_text_image_path, text))
    return image_data


def color_images(image_data, index):
    """Takes the list of generated images and colors each character in the final image."""
    if not image_data: return

    full_image_info = image_data[-1]
    char_images_info = image_data[:-1]
    final_img_path = full_image_info[0]

    # **THE FIX IS HERE:** Changed cv.imread to cv2.imread
    img_final_gray = cv2.imread(final_img_path, cv2.IMREAD_GRAYSCALE)
    if img_final_gray is None:
        print(f"Error: Could not read final image {final_img_path}")
        return

    _, img_final_bin = cv2.threshold(img_final_gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    img_final_rgb = cv2.cvtColor(img_final_bin, cv2.COLOR_GRAY2RGB)
    img_final_rgb[np.where((img_final_rgb == [255, 255, 255]).all(axis=2))] = [0, 0, 0]
    img_final_rgb[np.where((img_final_rgb == [0, 0, 0]).all(axis=2))] = [255, 255, 255]

    for i in range(len(char_images_info)):
        current_img_path, char = char_images_info[i]
        img_current_gray = cv2.imread(current_img_path, cv2.IMREAD_GRAYSCALE)
        if img_current_gray is None: continue
        _, img_current_bin = cv2.threshold(img_current_gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

        color_hex = character_colors.get(char, '#000000')
        color_rgb = hex_to_rgb(color_hex)
        
        h_curr, w_curr = img_current_bin.shape
        mask_to_apply = np.zeros_like(img_current_bin, dtype=bool)

        if i == 0:
            mask_to_apply = img_current_bin > 0
        else:
            prev_img_path, _ = char_images_info[i - 1]
            img_prev_gray = cv2.imread(prev_img_path, cv2.IMREAD_GRAYSCALE)
            if img_prev_gray is None: continue
            _, img_prev_bin = cv2.threshold(img_prev_gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
            
            h_prev, w_prev = img_prev_bin.shape
            padded_prev = np.zeros_like(img_current_bin)
            padded_prev[:h_prev, :w_prev] = img_prev_bin
            mask_to_apply = (img_current_bin > 0) & (padded_prev == 0)

        full_size_mask = np.zeros(img_final_gray.shape, dtype=bool)
        full_size_mask[:h_curr, :w_curr] = mask_to_apply
        img_final_rgb[full_size_mask] = color_rgb

    final_output_path = os.path.join(OUTPUT_FOLDER_COLOR, f"{index}.png")
    cv2.imwrite(final_output_path, img_final_rgb)

    for path, _ in image_data:
        if os.path.exists(path):
            os.remove(path)

def process_line(line):
    """Wrapper function to process a single line from the input file."""
    cnt = next(counter)
    line = line.strip()
    if not line: return

    print(f"Processing ({cnt}): {line}")
    image_data = []
    try:
        image_data = image_former(line, cnt)
        color_images(image_data, cnt)
        black_image_path = os.path.join(OUTPUT_FOLDER_BLACK, f"{cnt}.png")
        subprocess.run([
            "convert", "-background", "white", "-fill", "black",
            "-pointsize", POINT_SIZE, "-font", FONT,
            f"pango:{line}", black_image_path
        ], check=True, capture_output=True)
    except Exception as e:
        print(f"!!-- Failed to process line '{line}' --!! Error: {e}")
        for path, _ in image_data:
            if os.path.exists(path):
                os.remove(path)

# --- Main Execution ---
if __name__ == "__main__":
    os.makedirs(OUTPUT_FOLDER_COLOR, exist_ok=True)
    os.makedirs(OUTPUT_FOLDER_BLACK, exist_ok=True)

    try:
        with open(INPUT_FILE, 'r', encoding='utf-8') as file:
            lines = file.read().splitlines()
    except FileNotFoundError:
        print(f"Error: Input file not found at '{INPUT_FILE}'")
        exit()

    counter = count(1)
    start_time = time.time()

    with ThreadPoolExecutor(max_workers=os.cpu_count()) as executor:
        executor.map(process_line, lines)

    end_time = time.time()
    print(f"\nProcessing completed for {len(lines)} lines in {end_time - start_time:.2f} seconds.")