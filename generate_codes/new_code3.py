import os
import cv2
import numpy as np
import random
from concurrent.futures import ThreadPoolExecutor
from itertools import count  # For thread-safe counter
from PIL import Image, ImageDraw, ImageFont
import time



character_colors = {
    'अ': '#19c234',
    'आ': '#00be98',
    'इ': '#4d54ac',
    'ई': '#0f9b4d',
    'उ': '#408be2',
    'ऊ': '#ebfe2d',
    'ऋ': '#1572b1',
    'ए': '#5b6f6a',
    'ऐ': '#c63850',
    'ओ': '#6cf957',
    'औ': '#44cf6d',
    'ा': '#8ced0f',
    'ि': '#239eb7',
    'ी': '#f596a6',
    'ु': '#182666',
    'ू': '#6a1ec8',
    'ृ': '#bcfc07',
    'े': '#dc3620',
    'ै': '#b89428',
    'ो': '#8120d4',
    'ौ': '#96ab7a',
    'क': '#3fa19a',
    'ख': '#6781fe',
    'ग': '#78c9ef',
    'घ': '#579834',
    'ङ': '#25a8b8',
    'च': '#f8c138',
    'छ': '#b53f98',
    'ज': '#d861b1',
    'झ': '#cfe731',
    'ञ': '#7c552e',
    'ट': '#439dce',
    'ठ': '#176732',
    'ड': '#f20d63',
    'ढ': '#dbfa22',
    'ण': '#a7f1be',
    'त': '#f20a85',
    'थ': '#233ec7',
    'द': '#73becb',
    'ध': '#ccb0e1',
    'न': '#22a9e9',
    'प': '#249163',
    'फ': '#481e46',
    'ब': '#812945',
    'भ': '#10a806',
    'म': '#31ec8d',
    'य': '#b06bc6',
    'र': '#afcc1d',
    'ल': '#fb5e9c',
    'व': '#a70f9c',
    'श': '#ecd625',
    'ष': '#bb8db2',
    'स': '#7b35d5',
    'ह': '#c65195',
    'ँ': '#523d6d',
    'ं': '#aaddc9',
    ':': '#2a2718',
    '़': '#90b5a7',
    '॒': '#750caf',
    '॑': '#22fbea',
    'ॐ': '#267f91',
    '।': '#d77ac1',
    '॥': '#f2e3df',
    '१': '#b594a6',
    '२': '#2f11d8',
    '३': '#5b285d',
    '४': '#5c62fe',
    '५': '#7e6dfc',
    '६': '#e5578a',
    '७': '#3e00be',
    '८': '#702567',
    '९': '#43fda0',
    'क्ष': '#22573a',
    'त्र': '#849431',
    'ज्ञ': '#8c2fc0',
    'श्र': '#6947b2',
    'र्‍फ': '#078fca',
    'श्व': '#c46983',
    'द्य': '#77535e',
    'ॉ': '#1e7620',
    'ॅ': '#18f635',
    'श्ल': '#21e853',
    '०': '#152dc4',
}

# Half-character color mappings
half_character_colors = {
    'क्': '#FF0000', 'ख्': '#00FF00', 'ग्': '#0000FF', 'घ्': '#FF00FF',
    'ङ्': '#00FFFF', 'च्': '#FFFF00', 'छ्': '#800000', 'ज्': '#808000',
    'झ्': '#008000', 'ञ्': '#800080', 'ट्': '#008080', 'ठ्': '#000080',
    'ड्': '#C0C0C0', 'ढ्': '#808080', 'ण्': '#FFA500', 'त्': '#A52A2A',
    'थ्': '#F5DEB3', 'द्': '#D2691E', 'ध्': '#FFC0CB', 'न्': '#DDA0DD',
    'प्': '#B0E0E6', 'फ्': '#FFD700', 'ब्': '#ADFF2F', 'भ्': '#F0E68C',
    'म्': '#E6E6FA', 'य्': '#7CFC00', 'र्': '#4682B4', 'ल्': '#D2B48C',
    'व्': '#00BFFF', 'श्': '#FF69B4', 'ष्': '#CD5C5C', 'स्': '#9ACD32',
    'ह्': '#6A5ACD',
    # Reph forms (र् when it appears above - रेफ)
    'र्_up': '#f5efe6',  # Upper reph (appears above consonant)
    'र्_down': '#0c9b09',  # Lower reph/rakar (appears below consonant)
}

char_to_id = {char: idx + 1 for idx, char in enumerate(character_colors.keys())}  # 0 reserved for background
id_to_color = {idx + 1: character_colors[char] for idx, char in enumerate(character_colors.keys())}

vowels = {
    'अ': 'vowel',
    'आ': 'vowel',
    'इ': 'vowel',
    'ई': 'vowel',
    'उ': 'vowel',
    'ऊ': 'vowel',
    'ऋ': 'vowel',
    'ए': 'vowel',
    'ऐ': 'vowel',
    'ओ': 'vowel',
    'औ': 'vowel',
    'अं': 'vowel',
    'अः': 'vowel',
    'ा': 'matra of आ',
    'ि': 'matra of इ',
    'ी': 'matra of ई',
    'ु': 'matra of उ',
    'ू': 'matra of ऊ',
    'ृ': 'matra of ऋ',
    'े': 'matra of ए',
    'ै': 'matra of ऐ',
    'ो': 'matra of ओ',
    'ौ': 'matra of औ',
    'ं': 'matra of अं',
}


consonants = {
    'क': 'consonant',
    'ख': 'consonant',
    'ग': 'consonant',
    'घ': 'consonant',
    'ङ': 'consonant',
    'च': 'consonant',
    'छ': 'consonant',
    'ज': 'consonant',
    'झ': 'consonant',
    'ञ': 'consonant',
    'ट': 'consonant',
    'ठ': 'consonant',
    'ड': 'consonant',
    'ढ': 'consonant',
    'ण': 'consonant',
    'त': 'consonant',
    'थ': 'consonant',
    'द': 'consonant',
    'ध': 'consonant',
    'न': 'consonant',
    'प': 'consonant',
    'फ': 'consonant',
    'ब': 'consonant',
    'भ': 'consonant',
    'म': 'consonant',
    'य': 'consonant',
    'र': 'consonant',
    'ल': 'consonant',
    'व': 'consonant',
    'श': 'consonant',
    'ष': 'consonant',
    'स': 'consonant',
    'ह': 'consonant'
}

def render_devanagari_text(
    text,
    font_path,
    output_path,
    font_size=48,
    text_color=(0, 0, 0),
    bg_color=(255, 255, 255),
    padding_factor=0.7
):
    """
    Renders Devanagari text with proper conjunct support using Pillow with libraqm.
    Text is centered in the output image with equal padding on all sides.
    
    Args:
        text (str): The Devanagari text to render
        font_path (str): Path to the font file (.ttf or .otf)
        output_path (str): Path where the output image will be saved
        font_size (int): Size of the font in pixels
        text_color (tuple): RGB color tuple for the text
        bg_color (tuple): RGB color tuple for the background
        padding_factor (float): Padding as a factor of font size
        
    Returns:
        bool: True if rendering was successful, False otherwise
    """
    try:
        # Load the font
        font = ImageFont.truetype(font_path, size=font_size)
        
        # Create a dummy image to measure text size
        dummy = Image.new('RGB', (1, 1), color=bg_color)
        draw = ImageDraw.Draw(dummy)
        
        # Measure text dimensions
        text_bbox = draw.textbbox((0, 0), text, font=font)
        text_width = text_bbox[2] - text_bbox[0]
        text_height = text_bbox[3] - text_bbox[1]
        
        # Calculate padding based on font size
        padding = int(font_size * padding_factor)
        
        # Create the actual image with the measured dimensions plus padding
        width = text_width + (padding * 2)
        height = text_height + (padding * 2)
        
        # Calculate position to center text perfectly
        image = Image.new('RGB', (width, height), color=bg_color)
        draw = ImageDraw.Draw(image)
        
        # Calculate the position to center the text precisely
        x_position = padding
        y_position = padding
        
        # Draw the text centered in the image
        draw.text((x_position, y_position), text, font=font, fill=text_color)
        
        # Save the image
        image.save(output_path)
        return True
    except Exception as e:
        print(f"❌ Error rendering text: {str(e)}")
        return False


def func(img1_p, img2_p):
    """
    Most robust version with proper error handling and bounds checking.
    Subtracts img2 pixels from img1 where they overlap.
    """
    # Read images
    img1 = cv2.imread(img1_p, cv2.IMREAD_GRAYSCALE)
    img2 = cv2.imread(img2_p, cv2.IMREAD_GRAYSCALE)
    
    # Validate images
    if img1 is None:
        print(f"❌ Error: Cannot read {img1_p}")
        return
    if img2 is None:
        print(f"❌ Error: Cannot read {img2_p}")
        return
    
    # Check if img2 is larger than img1
    if img2.shape[0] > img1.shape[0] or img2.shape[1] > img1.shape[1]:
        print(f"⚠️ Warning: img2 is larger than img1. Skipping subtraction.")
        return

    # Binarize both images
    _, binary_img1 = cv2.threshold(img1, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    _, binary_img2 = cv2.threshold(img2, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    
    try:
        # Template matching
        result = cv2.matchTemplate(binary_img1, binary_img2, cv2.TM_CCOEFF_NORMED)
        min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
        
        # Get match position
        top_left = max_loc
        h2, w2 = binary_img2.shape
        
        # Calculate bounds with safety checks
        y_start = max(0, top_left[1])
        x_start = max(0, top_left[0])
        y_end = min(binary_img1.shape[0], top_left[1] + h2)
        x_end = min(binary_img1.shape[1], top_left[0] + w2)
        
        # Calculate corresponding region in img2
        img2_y_end = y_end - top_left[1]
        img2_x_end = x_end - top_left[0]
        
        # Extract regions
        region_img1 = binary_img1[y_start:y_end, x_start:x_end]
        region_img2 = binary_img2[:img2_y_end, :img2_x_end]
        
        # Subtract: where img2 is black (0), make img1 white (255)
        mask = (region_img2 == 0)
        region_img1[mask] = 255
        
        # Put back the modified region
        binary_img1[y_start:y_end, x_start:x_end] = region_img1
        
        # Save result
        cv2.imwrite(img1_p, binary_img1)
        
    except Exception as e:
        print(f"❌ Error in func(): {str(e)}")
        return
    
    # Clean up temporary file
    try:
        if os.path.exists(img2_p):
            os.remove(img2_p)
    except Exception as e:
        print(f"⚠️ Warning: Could not remove {img2_p}: {str(e)}")

def clear_image(img_path):
    image = cv2.imread(img_path, cv2.IMREAD_UNCHANGED)
    
    _, thresh = cv2.threshold(image, 128, 255, cv2.THRESH_BINARY)

    kernel = np.ones((3, 3), np.uint8)
    cleaned = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)  # Closing to fill gaps
    cleaned = cv2.morphologyEx(cleaned, cv2.MORPH_OPEN, kernel)  # Opening to remove noise

    smoothed = cv2.GaussianBlur(cleaned, (5, 5), 0)

    cv2.imwrite(img_path, smoothed)

def hex_to_rgb(hex_color):
    """Convert hex color to RGB tuple."""
    hex_color = hex_color.lstrip('#')  # Remove '#' if present
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))



# Define all the character dictionaries from the original code
char_to_id = {char: idx + 1 for idx, char in enumerate(character_colors.keys())}
id_to_color = {idx + 1: character_colors[char] for idx, char in enumerate(character_colors.keys())}

# Non-half glyph characters
non_half_glyph = 'टडठङढद'

def form_image(arg1, arg2, index, cnt, selected_font):
    """Render Devanagari text using Pillow instead of ImageMagick convert"""
    output_path = f"{arg2}_{index}_{cnt}.png"
    font_path = os.path.join(path_font, selected_font)
    render_devanagari_text(
        text=arg1,
        font_path=font_path,
        output_path=output_path,
        font_size=48,
        text_color=(0, 0, 0),
        bg_color=(255, 255, 255)
    )
    return output_path

# To check if there is U matra in the word 
def umatracheker(word):
    for i in word:
        if(i == 'ू'):
            return True
    return False

# To give the word without U matra
def word_without_umatra(word):
    string = ""
    for i in word:
        if(i == 'ू'):
            continue
        else:
            string += i
    return string

def image_former(word, cnt, selected_font):
    """
    Decomposes a Unicode word into a sequence of images for colorization.
    FIXED: Now properly separates half-characters and full characters in conjuncts.
    """
    lst = []
    i = 0
    nn = len(word)
    
    while i < nn:
        char = word[i]

        # --- PRIORITY 1: Handle REPH (र्) pattern ---
        if i + 2 < nn and char == 'र' and word[i+1] == '्':
            consonant_char = word[i+2]
            
            # Step 1: Render the consonant alone first
            prefix_for_consonant = word[:i] + consonant_char
            path_consonant_image = form_image(prefix_for_consonant, consonant_char, i+2, cnt, selected_font)
            lst.append(path_consonant_image)
            
            # Step 2: Render with the reph - USE @REPH@ MARKER
            prefix_with_reph = word[:i+3]
            output_path = f"@REPH@_{i}_{cnt}.png"
            font_path = os.path.join(path_font, selected_font)
            render_devanagari_text(
                text=prefix_with_reph,
                font_path=font_path,
                output_path=output_path,
                font_size=48,
                text_color=(0, 0, 0),
                bg_color=(255, 255, 255)
            )
            lst.append(output_path)
            
            i += 3
            continue
        
        # --- PRIORITY 2: Handle 'RAKAR' conjuncts (C + ् + र) ---
        if i + 2 < nn and char in consonants and word[i+1] == '्' and word[i+2] == 'र':
            base_consonant = char
            
            # Step 1: Render the base consonant in full form
            prefix_base = word[:i+1]
            form_image(prefix_base, base_consonant, i, cnt, selected_font)
            lst.append(f"{base_consonant}_{i}_{cnt}.png")
            
            # Step 2: Render the full conjunct - USE @RAKAR@ MARKER
            prefix_conjunct = word[:i+3]
            output_path = f"@RAKAR@_{i+2}_{cnt}.png"
            font_path = os.path.join(path_font, selected_font)
            render_devanagari_text(
                text=prefix_conjunct,
                font_path=font_path,
                output_path=output_path,
                font_size=48,
                text_color=(0, 0, 0),
                bg_color=(255, 255, 255)
            )
            lst.append(output_path)
            
            i += 3
            continue

        # --- PRIORITY 3: Handle special 3-character conjuncts ---
        # क्ष, त्र, ज्ञ, श्र, द्य, श्ल, श्व
        if i + 2 < nn and word[i+1] == '्':
            conjunct_char = ""
            if word[i:i+3] == 'क्ष': conjunct_char = 'क्ष'
            elif word[i:i+3] == 'त्र': conjunct_char = 'त्र'
            elif word[i:i+3] == 'ज्ञ': conjunct_char = 'ज्ञ'
            elif word[i:i+3] == 'श्र': conjunct_char = 'श्र'
            elif word[i:i+3] == 'द्य': conjunct_char = 'द्य'
            elif word[i:i+3] == 'श्ल': conjunct_char = 'श्ल'
            elif word[i:i+3] == 'श्व': conjunct_char = 'श्व'
            
            if conjunct_char:
                prefix = word[:i+3]
                form_image(prefix, conjunct_char, i, cnt, selected_font)
                lst.append(f"{conjunct_char}_{i}_{cnt}.png")
                i += 3
                continue

        # --- PRIORITY 4: Handle 'ि' matra (i-matra) ---
        if i + 1 < nn and word[i+1] == 'ि':
            consonant_for_i_matra = char
            
            # Create image for the consonant alone
            prefix_consonant = word[:i+1]
            img_path_consonant = form_image(prefix_consonant, consonant_for_i_matra, i, cnt, selected_font)
            lst.append(img_path_consonant)

            # Create image for the consonant with matra
            prefix_with_matra = word[:i+2]
            img_path_matra = form_image(prefix_with_matra, 'ि', i+1, cnt, selected_font)
            
            # Use func to isolate the matra pixels from the consonant
            func(img_path_matra, img_path_consonant)
            lst.append(img_path_matra)
            
            i += 2
            continue

        # --- PRIORITY 5: Handle regular halant (half-forms) ---
        # 🔧 FIXED: Now properly separates half-character and full character colors
        if i + 1 < nn and word[i+1] == '्':
            # Check if this is a word-ending halant
            if i+2 == nn:
                # Word ends with halant - create half character
                half_char = char + '्'
                half_prefix = word[:i+2]
                form_image(half_prefix, half_char, i, cnt, selected_font)
                lst.append(f"{half_char}_{i}_{cnt}.png")
                i += 2
                break
            
            # Check for non_half_glyph characters (special handling)
            elif char in non_half_glyph and i+2 < nn:
                next_char = word[i+2]
                
                # Render the full conjunct first
                prefix_full = word[:i+3]
                form_image(prefix_full, next_char, i+2, cnt, selected_font)
                lst.append(f"{next_char}_{i+2}_{cnt}.png")
                
                # Render just the first character and subtract
                font_path = os.path.join(path_font, selected_font)
                temp_path = f"temp_{i}_{cnt}.png"
                render_devanagari_text(
                    text=char,
                    font_path=font_path,
                    output_path=temp_path,
                    font_size=48
                )
                
                func(f"{next_char}_{i+2}_{cnt}.png", temp_path)
                
                # Now create the base character image
                form_image(prefix_full, char, i, cnt, selected_font)
                lst.append(f"{char}_{i}_{cnt}.png")
                
                i += 3
                continue
            
            else:
                # 🔧 CRITICAL FIX: Regular conjunct (e.g., त्म, ध्य, etc.)
                # Need to separate half-character from full character
                half_char = char + '्'
                next_char = word[i+2] if i+2 < nn else ''
                
                if next_char and next_char not in vowels:
                    # This is a conjunct like त्म - need TWO separate colored parts
                    
                    # Step 1: Render the base consonant in full form (without halant)
                    # This gives us the full character shape for the first consonant
                    prefix_base = word[:i+1]
                    base_output = f"{char}_{i}_{cnt}.png"
                    font_path = os.path.join(path_font, selected_font)
                    render_devanagari_text(
                        text=prefix_base,
                        font_path=font_path,
                        output_path=base_output,
                        font_size=48,
                        text_color=(0, 0, 0),
                        bg_color=(255, 255, 255)
                    )
                    lst.append(base_output)
                    
                    # Step 2: Render with the half-character marker
                    # This will show the half-form in the conjunct
                    prefix_half = word[:i+2]
                    half_output = f"@HALF@{half_char}_{i+1}_{cnt}.png"
                    render_devanagari_text(
                        text=prefix_half,
                        font_path=font_path,
                        output_path=half_output,
                        font_size=48,
                        text_color=(0, 0, 0),
                        bg_color=(255, 255, 255)
                    )
                    lst.append(half_output)
                    
                    # Step 3: Render the full conjunct
                    # This shows the complete conjunct with proper shaping
                    full_conjunct_prefix = word[:i+3]
                    conjunct_output = f"@FULLCHAR@{next_char}_{i+2}_{cnt}.png"
                    render_devanagari_text(
                        text=full_conjunct_prefix,
                        font_path=font_path,
                        output_path=conjunct_output,
                        font_size=48,
                        text_color=(0, 0, 0),
                        bg_color=(255, 255, 255)
                    )
                    lst.append(conjunct_output)
                    
                    i += 3
                    continue
                else:
                    # Just a half-character without following consonant
                    half_prefix = word[:i+2]
                    form_image(half_prefix, half_char, i, cnt, selected_font)
                    lst.append(f"{half_char}_{i}_{cnt}.png")
                    i += 2
                    continue
            
        # --- DEFAULT: Handle single regular character ---
        prefix = word[:i+1]
        output_file = f"{char}_{i}_{cnt}.png"
        form_image(prefix, char, i, cnt, selected_font)
        lst.append(output_file)
        i += 1
        
    # Render the complete final word (used as reference for dimensions)
    font_path = os.path.join(path_font, selected_font)
    render_devanagari_text(
        text=word,
        font_path=font_path,
        output_path=f"{word}.png",
        font_size=48
    )
    lst.append(f"{word}.png")
    
    return lst


def color_images(lst, ind):
    """
    Creates colored images with proper separation of half-characters and full characters.
    Handles @REPH@, @RAKAR@, @HALF@, and @FULLCHAR@ markers.
    """
    imgs = lst[:-1]
    finl = lst[-1]
    
    if not os.path.exists(finl) or not imgs:
        print(f"Skipping colorization for {ind}.png as source images are missing.")
        for img in lst:
            if os.path.exists(img):
                os.remove(img)
        return
    
    imgf = cv2.imread(finl, cv2.IMREAD_GRAYSCALE)
    if imgf is None:
        print(f"Failed to read final image: {finl}")
        return
        
    _, imgf = cv2.threshold(imgf, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    
    height, width = imgf.shape
    colored_image = np.ones((height, width, 3), dtype=np.uint8) * 255
    colored_mask = np.zeros((height, width), dtype=bool)
    
    # Process first image
    if len(imgs) > 0:
        img1 = cv2.imread(imgs[0], cv2.IMREAD_GRAYSCALE)
        if img1 is None:
            print(f"Failed to read image: {imgs[0]}")
            return
            
        _, img1 = cv2.threshold(img1, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        char_mask = (img1 == 0)
        
        # Extract filename and check for markers
        filename = os.path.basename(imgs[0])
        
        if filename.startswith('@REPH@'):
            color = hex_to_rgb(half_character_colors.get('र्_up', '#000000'))
        elif filename.startswith('@RAKAR@'):
            color = hex_to_rgb(half_character_colors.get('र्_down', '#000000'))
        elif filename.startswith('@HALF@'):
            # Extract the half-character (e.g., त्)
            parts = filename.replace('@HALF@', '').split('_')
            character = parts[0]
            color = hex_to_rgb(half_character_colors.get(character, '#000000'))
        elif filename.startswith('@FULLCHAR@'):
            # Extract the full character (e.g., म)
            parts = filename.replace('@FULLCHAR@', '').split('_')
            character = parts[0]
            color = hex_to_rgb(character_colors.get(character, '#000000'))
        else:
            character = filename.split("_")[0]
            if character.endswith('्'):
                color = hex_to_rgb(half_character_colors.get(character, '#000000'))
            else:
                color = hex_to_rgb(character_colors.get(character, '#000000'))
        
        char_h, char_w = img1.shape
        colored_image[:char_h, :char_w][char_mask] = color
        colored_mask[:char_h, :char_w] = char_mask
    
    # Process remaining images
    for i in range(1, len(imgs)):
        curr_img = cv2.imread(imgs[i], cv2.IMREAD_GRAYSCALE)
        if curr_img is None:
            print(f"Failed to read image: {imgs[i]}")
            continue
            
        _, curr_img = cv2.threshold(curr_img, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        prev_img = cv2.imread(imgs[i-1], cv2.IMREAD_GRAYSCALE)
        if prev_img is None:
            print(f"Failed to read image: {imgs[i-1]}")
            continue
            
        _, prev_img = cv2.threshold(prev_img, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        # Get masks for current and previous images
        curr_h, curr_w = curr_img.shape
        prev_h, prev_w = prev_img.shape
        
        # Create full-sized masks
        curr_mask_full = np.zeros((height, width), dtype=bool)
        prev_mask_full = np.zeros((height, width), dtype=bool)
        
        curr_mask_full[:curr_h, :curr_w] = (curr_img == 0)
        prev_mask_full[:prev_h, :prev_w] = (prev_img == 0)
        
        # Find new pixels (present in current but not in previous)
        new_pixels = curr_mask_full & ~prev_mask_full
        
        # Extract filename and check for markers
        filename = os.path.basename(imgs[i])
        
        if filename.startswith('@REPH@'):
            color = hex_to_rgb(half_character_colors.get('र्_up', '#000000'))
        elif filename.startswith('@RAKAR@'):
            color = hex_to_rgb(half_character_colors.get('र्_down', '#000000'))
        elif filename.startswith('@HALF@'):
            # Extract the half-character (e.g., त्)
            parts = filename.replace('@HALF@', '').split('_')
            character = parts[0]
            color = hex_to_rgb(half_character_colors.get(character, '#000000'))
        elif filename.startswith('@FULLCHAR@'):
            # Extract the full character (e.g., म)
            parts = filename.replace('@FULLCHAR@', '').split('_')
            character = parts[0]
            color = hex_to_rgb(character_colors.get(character, '#000000'))
        else:
            character = filename.split("_")[0]
            if character.endswith('्'):
                color = hex_to_rgb(half_character_colors.get(character, '#000000'))
            else:
                color = hex_to_rgb(character_colors.get(character, '#000000'))
        
        # Color the new pixels
        colored_image[new_pixels] = color
        colored_mask |= new_pixels
    
    final_image_path = os.path.join(output_folder, os.path.basename(f"{ind}.png"))
    cv2.imwrite(final_image_path, colored_image)
    
    # Cleanup
    for img in lst:
        if os.path.exists(img):
            os.remove(img)

# Define font categories
fonts_for_kt_pt = ['NotoSerifDevanagari_SemiCondensed', 'NotoSans','NotoSerifDevanagari','NotoSans_Condensed', 'NotoSans_SemiCondensed', 'Asar', 'NotoSans_ExtraCondensed', 'NotoSansDevanagari', 'TiroDevanagariHindi', 'Tillana', 'Eczar', 'RhodiumLibre']
fonts_for_st_sth = ['Baloo2', 'Eczar', 'Kalam', 'TiroDevanagariHindi', 'YatraOne', 'Tillana', 'IBMPlexSansDevanagari', 'AnekDevanagari', 'Biryani']

def choose_appropriate_font(word, all_font_names):
    """Choose appropriate font based on the characters in the word"""
    has_kt_pt = 'क्त' in word or 'प्त' in word or 'क्क' in word
    has_st_sth = 'ष्ट' in word or 'ष्ठ' in word
    
    # Filter fonts that start with the required prefixes
    matching_fonts = []
    
    if has_kt_pt:
        # Find fonts that start with any of the required prefixes for क्त/प्त
        for prefix in fonts_for_kt_pt:
            matching_fonts.extend([font for font in all_font_names if font.startswith(prefix)])
    
    if has_st_sth:
        # Find fonts that start with any of the required prefixes for ष्ट/ष्ठ
        for prefix in fonts_for_st_sth:
            matching_fonts.extend([font for font in all_font_names if font.startswith(prefix)])
    
    # If no matching fonts found, use all available fonts
    if not matching_fonts:
        matching_fonts = all_font_names
    
    # Select a random font from matching fonts
    return random.choice(matching_fonts)


import csv
import os
from threading import Lock

# Add at the top with other imports
csv_lock = Lock()  # Thread-safe writing to CSV
csv_path = "/DATA/rohit/sourava/font_data_creation/test_font/result/log.csv"

def write_to_csv(word, image_path, font):
    """Thread-safe function to write data to CSV"""
    with csv_lock:
        file_exists = os.path.exists(csv_path)
        with open(csv_path, 'a', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            # Write header if file doesn't exist
            if not file_exists:
                writer.writerow(['word', 'image_path', 'font'])
            writer.writerow([word, image_path, font])

def main(word):
    cnt = next(counter)
    # Print progress every 1000 images
    if(cnt % 1000 == 0):
        print(f"Progress: {cnt} words processed")
    
    # Keep track of tried fonts to avoid endless loops
    tried_fonts = set()
    max_attempts = 10  # Limit the number of attempts to prevent infinite loops
    attempts = 0
    
    while attempts < max_attempts:
        attempts += 1
        try:
            # Select font that hasn't been tried yet
            available_fonts = [f for f in font_names if f not in tried_fonts]
            if not available_fonts:
                print(f"No more fonts available for word '{word}'. Skipping.")
                return
                
            selected_font = choose_appropriate_font(word, available_fonts)
            tried_fonts.add(selected_font)
            
            lst = image_former(word, cnt, selected_font)
            
            # Create image path for CSV logging
            image_path = f"{cnt}.png"
            
            print(f"{cnt}.png : {word} : {selected_font}")
            
            # Write to CSV
            write_to_csv(word, image_path, selected_font)
            
            try:
                # Create the color image
                color_images(lst, cnt)
                # Create the black and white image using Pillow
                font_path = os.path.join(path_font, selected_font)
                render_devanagari_text(
                    text=word,
                    font_path=font_path,
                    output_path=os.path.join(destination_folder, f"{cnt}.png"),
                    font_size=48
                )

                # Define image paths
                bw_image_path = os.path.join(destination_folder, f"{cnt}.png")
                color_image_path = os.path.join(output_folder, f"{cnt}.png")
            

                # If we reach here, everything worked, so break out of the loop
                return
            except Exception as e:
                # Clean up on error
                for img in lst:
                    if os.path.exists(img):
                        os.remove(img)
                print(f"Inner exception for word '{word}' with font '{selected_font}': {str(e)}")
                # Continue to try another font
        except Exception as e:
            print(f"Outer exception for word '{word}' with font '{selected_font}': {str(e)}")
    
    print(f"Failed to process word '{word}' after {max_attempts} attempts with different fonts.")

# Main execution
if __name__ == "__main__":
    # Set up paths
    path_font = '/storage/sourava/coloured_font/create_data/fonts/extracted_fonts'
    output_folder = '/storage/sourava/coloured_font/create_data/cut_images/conjuct1/color'
    destination_folder = '/storage/sourava/coloured_font/create_data/cut_images/conjuct1/black'
    csv_path = "/storage/sourava/coloured_font/create_data/cut_images/conjuct1/log.csv"

    # Create directories if they don't exist
    if not os.path.exists(destination_folder):
        os.makedirs(destination_folder)

    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
    
    # Create CSV directory if it doesn't exist
    csv_dir = os.path.dirname(csv_path)
    if not os.path.exists(csv_dir):
        os.makedirs(csv_dir)

    # Get font names
    font_names = []
    font_files = []
    for item in os.listdir(path_font):
        if item.endswith('.ttf') or item.endswith('.otf'):
            font_names.append(item)
            font_files.append(item)

    # Read words from file
    with open('/storage/sourava/coloured_font/create_data/filtered_ra.txt', 'r', encoding='utf-8') as file:
        words = file.read().splitlines()

    # Set up counter and log entries
    counter = count(1)
    log_entries = []

    # Process words
    start_time = time.time()
    
    with ThreadPoolExecutor(max_workers=8) as executor:  # Reduced from 1000 for better stability
        for word in words:
            executor.submit(main, word)
    
    end_time = time.time()
    execution_time = end_time - start_time
    print(f"Total execution time: {execution_time} seconds")

    # Write log entries if any
    if log_entries:
        with open("output_log.txt", "a") as log_file:
            log_file.writelines(log_entries)
    
    print(f"CSV log saved to: {csv_path}")
