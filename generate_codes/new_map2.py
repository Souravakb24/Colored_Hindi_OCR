import os
import cv2
import numpy as np
import random
from concurrent.futures import ThreadPoolExecutor
from itertools import count  # For thread-safe counter
from PIL import Image, ImageDraw, ImageFont
import time
import re


# --- START: NEW CODE ADDED FOR KRUTIDEV CONVERSION ---

unicode_to_krutidev = {
    # Vowels (Swar)
    'अ': 'v',     'आ': 'vk',    'इ': 'b',     'ई': 'bZ',
    'उ': 'm',     'ऊ': 'Å',     'ऋ': '_',     'ए': ',',
    'ऐ': 's',     'ओ': 'vks',   'औ': 'vkS',   'अं': 'va', # using 'a' for anusvara
    'अः': 'v%',    'ऑ': 'v‚',

    # Matras
    'ा': 'k',     'ि': 'f',     'ी': 'h',     'ु': 'q',
    'ू': 'w',     'ृ': '`',     'े': 's',     'ै': 'S',
    'ो': 'ks',    'ौ': 'kS',    'ं': 'a',     'ः': '%',
    'ँ': '¡',     'ॅ': 'W',     'ॉ': '‚',     '्': '~', # Halant (Virama)

    # Consonants (Vyanjan) - Full Forms
    'क': 'd',     'ख': '[k',    'ग': 'x',     'घ': '?k',    'ङ': '³',
    'च': 'p',     'छ': 'N',     'ज': 't',     'झ': '>',     'ञ': '¥',
    'ट': 'V',     'ठ': 'B',     'ड': 'M',     'ढ': '<',     'ण': '.k',
    'त': 'r',     'थ': 'Fk',    'द': 'n',     'ध': '/k',    'न': 'u',
    'प': 'i',     'फ': 'Q',     'ब': 'c',     'भ': 'Hk',    'म': 'e',
    'य': ';',     'र': 'j',     'ल': 'y',     'व': 'o',
    'श': "'k",    'ष': '"k',    'स': 'l',     'ह': 'g',
    'ळ': 'G',

    # Half-Forms (Consonant + Halant) - More accurate than generic tilde '~'
    'क्': 'D',    'ख्': '[',     'ग्': 'X',     'घ्': '?',     'ङ्': '³~',
    'च्': 'P',    'छ्': 'N~',    'ज्': 'T',     'झ्': '>~',    'ञ्': '¥~',
    'ट्': 'V~',   'ठ्': 'B~',    'ड्': 'M~',    'ढ्': '<~',    'ण्': '.',
    'त्': 'R',    'थ्': 'F',     'द्': 'n~',     'ध्': '/',     'न्': 'U',
    'प्': 'I',    'फ्': '¶',     'ब्': 'C',     'भ्': 'H',     'म्': 'E',
    'य्': '¸',    'र्': 'Z',     'ल्': 'Y',     'व्': 'O',
    'श्': '"',    'ष्': '"',     'स्': 'L',     'ह्': 'g~',

    # Conjuncts (Sanyuktakshar)
    'क्ष': '{k',   'त्र': '=',     'ज्ञ': 'K',     'श्र': 'J',
    'द्य': '|',    'त्त': 'R',     'द्द्य': 'í~',  'ह्न': 'à',
    'ट्र': 'Vª',   'ड्र': 'Mª',    'ढ्र': '<ª',   'क्र': 'Ø',
    'हृ': 'g`',    'ड़': 'M+',    'ढ़': '<+',    'ख़': '[k+', # Nukta characters
    'फ़': 'Q+',

    # Punctuation and Symbols
    '।': 'A',     '॥': 'AA',    'ऽ': '·',     'ॐ': '¡',

    # Numerals
    '०': 'å',     '१': 'ƒ',     '२': '„',     '३': '…',
    '४': '†',     '५': '‡',     '६': 'ˆ',     '७': '‰',
    '८': 'Š',     '९': '‹',

    # Miscellaneous/Rare - Included for completeness
    'ॠ': 'ॠ',     'ऌ': 'ऌ',     'ऍ': 'ऍ',     'ऎ': 'ऎ',
    'ऒ': 'ऒ',     'ऩ': 'u',     'ऱ': 'j',     'ऴ': 'ऴ',
    '़': '़',      '॰': 'Œ'
}


def convert_unicode_to_krutidev(unicode_text):
    """
    Converts a Unicode Devanagari string to a Kruti Dev encoded string.
    Handles complex conjuncts and character reordering.
    """
    # 1. Handle "reph" (र्) character reordering
    reph_pattern = re.compile(r"र" + "्" + "([^" + "्" + "\s])")
    unicode_text = reph_pattern.sub(r'\1' + "Z", unicode_text)

    # 2. Handle short 'i' matra (ि) reordering
    matra_pattern = re.compile("([^" + "्" + "\s])" + "ि")
    unicode_text = matra_pattern.sub("f" + r'\1', unicode_text)

    # 3. Perform character substitution using the map
    krutidev_text = ""
    i = 0
    text_len = len(unicode_text)
    
    sorted_keys = sorted(unicode_to_krutidev.keys(), key=len, reverse=True)

    while i < text_len:
        matched = False
        for key in sorted_keys:
            if unicode_text[i:i+len(key)] == key:
                krutidev_text += unicode_to_krutidev[key]
                i += len(key)
                matched = True
                break
        
        if not matched:
            krutidev_text += unicode_text[i]
            i += 1
            
    return krutidev_text

# --- END: NEW CODE ADDED FOR KRUTIDEV CONVERSION ---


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

char_to_id = {char: idx + 1 for idx, char in enumerate(character_colors.keys())}
id_to_color = {idx + 1: character_colors[char] for idx, char in enumerate(character_colors.keys())}

vowels = {
    'अ': 'vowel', 'आ': 'vowel', 'इ': 'vowel', 'ई': 'vowel', 'उ': 'vowel', 'ऊ': 'vowel',
    'ऋ': 'vowel', 'ए': 'vowel', 'ऐ': 'vowel', 'ओ': 'vowel', 'औ': 'vowel', 'अं': 'vowel',
    'अः': 'vowel', 'ा': 'matra of आ', 'ि': 'matra of इ', 'ी': 'matra of ई', 'ु': 'matra of उ',
    'ू': 'matra of ऊ', 'ृ': 'matra of ऋ', 'े': 'matra of ए', 'ै': 'matra of ऐ', 'ो': 'matra of ओ',
    'ौ': 'matra of औ', 'ं': 'matra of अं',
}

consonants = {
    'क': 'consonant', 'ख': 'consonant', 'ग': 'consonant', 'घ': 'consonant', 'ङ': 'consonant',
    'च': 'consonant', 'छ': 'consonant', 'ज': 'consonant', 'झ': 'consonant', 'ञ': 'consonant',
    'ट': 'consonant', 'ठ': 'consonant', 'ड': 'consonant', 'ढ': 'consonant', 'ण': 'consonant',
    'त': 'consonant', 'थ': 'consonant', 'द': 'consonant', 'ध': 'consonant', 'न': 'consonant',
    'प': 'consonant', 'फ': 'consonant', 'ब': 'consonant', 'भ': 'consonant', 'म': 'consonant',
    'य': 'consonant', 'र': 'consonant', 'ल': 'consonant', 'व': 'consonant', 'श': 'consonant',
    'ष': 'consonant', 'स': 'consonant', 'ह': 'consonant'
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
    Renders Devanagari text. For Kruti Dev, it expects a pre-converted string.
    For Unicode fonts, it uses libraqm for proper conjunct support if available.
    """
    try:
        font = ImageFont.truetype(font_path, size=font_size)
        
        font_name = os.path.basename(font_path).lower()
        use_raqm = not ("kruti" in font_name or "chankya" in font_name)

        dummy = Image.new('RGB', (1, 1), color=bg_color)
        draw = ImageDraw.Draw(dummy)
        
        text_bbox = draw.textbbox((0, 0), text, font=font, features=["-liga", "-kern"] if use_raqm else None)
        text_width = text_bbox[2] - text_bbox[0]
        text_height = text_bbox[3] - text_bbox[1]
        
        padding = int(font_size * padding_factor)
        width = text_width + (padding * 2)
        height = text_height + (padding * 2)
        
        image = Image.new('RGB', (width, height), color=bg_color)
        draw = ImageDraw.Draw(image)
        
        x_position = padding
        y_position = padding
        
        draw.text((x_position, y_position), text, font=font, fill=text_color, features=["-liga", "-kern"] if use_raqm else None)
        
        image.save(output_path)
        return True
    except Exception as e:
        print(f"❌ Error rendering text '{text}' with font {font_path}: {str(e)}")
        return False


def func(img1_p, img2_p):
    """Improved function for left-positioned elements like 'ि' matra"""
    img1 = cv2.imread(img1_p, cv2.IMREAD_GRAYSCALE)
    img2 = cv2.imread(img2_p, cv2.IMREAD_GRAYSCALE)

    _, binary_img1 = cv2.threshold(img1, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    _, binary_img2 = cv2.threshold(img2, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    
    result = cv2.matchTemplate(binary_img1, binary_img2, cv2.TM_CCOEFF_NORMED)
    min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
    
    top_left = max_loc
    
    mask = np.ones_like(binary_img1, dtype=bool)
    h2, w2 = binary_img2.shape
    
    mask[top_left[1]:top_left[1]+h2, top_left[0]:top_left[0]+w2] &= (binary_img2 == 255)
    
    result_img = np.where(mask, binary_img1, 255)
    
    cv2.imwrite(img1_p, result_img)

def hex_to_rgb(hex_color):
    """Convert hex color to RGB tuple."""
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

non_half_glyph = 'टडठङढद'

def form_image(unicode_text_to_render, arg2, index, cnt, selected_font):
    """
    Renders text using Pillow. Converts Unicode to Kruti Dev before rendering.
    """
    output_path = f"{arg2}_{index}_{cnt}.png"
    font_path = os.path.join(path_font, selected_font)
    
    krutidev_text = convert_unicode_to_krutidev(unicode_text_to_render)
    
    render_devanagari_text(
        text=krutidev_text,
        font_path=font_path,
        output_path=output_path,
        font_size=48,
        text_color=(0, 0, 0),
        bg_color=(255, 255, 255)
    )
    return output_path

def image_former(word, cnt, selected_font):
    """
    Decomposes a Unicode word into a sequence of images for colorization.
    This version correctly handles 'rakar' conjuncts (like क्र, प्र) by
    processing the base consonant as a full character first.
    """
    lst = []
    i = 0
    nn = len(word)
    
    # This entire function's logic operates on the UNICODE `word` string.
    # The conversion to Kruti Dev happens only inside form_image() before rendering.
    
    while i < nn:
        char = word[i]

        # --- START: NEW, ROBUST REPH (र्) LOGIC (Corrected) ---
        # This block handles the 'reph' pattern (e.g., र्क, र्त) and must
        # have priority to ensure correct processing.
        # Pattern: 'र' + Halant '्' + Consonant
        if i + 2 < nn and char == 'र' and word[i+1] == '्':
            reph_color_key = 'र्_up'  # Use upper reph key for the reph's unique color
            consonant_char = word[i+2]
            
            # Step 1: Create an image of the word *up to the point of the reph*.
            # This image will contain the base consonant. e.g., for "समर्थन", render "समथ".
            # The file is named after the consonant ('थ') so it gets colored correctly first.
            prefix_for_consonant = word[:i] + consonant_char
            path_consonant_image = form_image(prefix_for_consonant, consonant_char, i, cnt, selected_font)

            # Step 2: Create an image that INCLUDES the reph mark.
            # e.g., for "समर्थन", we now render "समर्थ".
            # The file is named with the reph's special key (र्_up) so the reph itself gets colored in the next step.
            prefix_with_reph = word[:i+3]
            path_reph_image = form_image(prefix_with_reph, reph_color_key, i + 1, cnt, selected_font)
            
            # Step 4: Add the image components to the list in the correct processing order.
            # The main colorization loop will first process the consonant, then the reph.
            lst.append(path_consonant_image)
            lst.append(path_reph_image)
            
            # Step 5: Advance the index past the three processed characters ('र', '्', consonant).
            i += 3
            continue
        # --- END: REPH LOGIC ---
        
        # --- NEW LOGIC for 'Rakar' conjuncts (e.g., क्र, प्र, ग्र) ---
        # Checks for Consonant + Halant + 'र'
        if i + 2 < nn and char in consonants and word[i+1] == '्' and word[i+2] == 'र':
            base_consonant = char
            rakar_r = 'र्_down'  # Use lower rakar key for rakar color
            
            # Step 1: Render the base consonant in its full form.
            prefix_base = word[:i+1]
            form_image(prefix_base, base_consonant, i, cnt, selected_font)
            lst.append(f"{base_consonant}_{i}_{cnt}.png")
            
            # Step 2: Render the full conjunct, but name the file after the 'र्_down' (rakar).
            # This allows color_images to isolate and color the 'र्' part with rakar color.
            prefix_conjunct = word[:i+3]
            form_image(prefix_conjunct, rakar_r, i + 2, cnt, selected_font)
            lst.append(f"{rakar_r}_{i+2}_{cnt}.png")
            
            i += 3  # Advance the index past the 3 characters (C + ् + र)
            continue

        # --- Existing logic for other conjuncts and characters ---

        # Handle special 3-char conjuncts ( ज्ञ, क्ष, त्र, श्र etc.)
        if i + 2 < nn and word[i+1] == '्':
            conjunct_char = ""
            if word[i:i+3] == 'क्ष': conjunct_char = 'क्ष'
            elif word[i:i+3] == 'त्र': conjunct_char = 'त्र'
            elif word[i:i+3] == 'ज्ञ': conjunct_char = 'ज्ञ'
            elif word[i:i+3] == 'श्र': conjunct_char = 'श्र'
            
            if conjunct_char:
                prefix = word[:i+3]
                form_image(prefix, conjunct_char, i, cnt, selected_font)
                lst.append(f"{conjunct_char}_{i}_{cnt}.png")
                i += 3
                continue

        # Handle 'ि' matra (i-matra) which appears before the consonant visually
        if i + 1 < nn and word[i+1] == 'ि':
            consonant_for_i_matra = char
            i_matra = word[i+1]
            
            # Create image for the consonant
            prefix_consonant = word[:i+1]
            img_path_consonant = form_image(prefix_consonant, consonant_for_i_matra, i, cnt, selected_font)

            # Create image for the consonant with matra
            prefix_with_matra = word[:i+2]
            img_path_matra = form_image(prefix_with_matra, 'ि', i + 1, cnt, selected_font)
            
            # Use func to isolate the matra pixels from the consonant
            func(img_path_matra, img_path_consonant)
            
            lst.append(img_path_consonant)
            lst.append(img_path_matra)
            
            i += 2
            continue

        # Handle regular halant (half-forms)
        if i + 1 < nn and word[i+1] == '्':
            # This is a half-form that is not a special conjunct handled above
            half_char = char + '्'  # Create half-character key (e.g., 'क्')
            half_char_prefix = word[:i+2]
            # Name the image after the half-character (e.g., 'क्')
            form_image(half_char_prefix, half_char, i, cnt, selected_font)
            lst.append(f"{half_char}_{i}_{cnt}.png")
            i += 2
            continue
            
        # Default case for a single, regular character
        prefix = word[:i+1]
        output_file = f"{char}_{i}_{cnt}.png"
        form_image(prefix, char, i, cnt, selected_font)
        lst.append(output_file)
        i += 1
        
    # Render the complete final word (used for layout reference in color_images)
    font_path = os.path.join(path_font, selected_font)
    final_krutidev_word = convert_unicode_to_krutidev(word)
    render_devanagari_text(
        text=final_krutidev_word,
        font_path=font_path,
        output_path=f"{word}.png",
        font_size=48
    )
    lst.append(f"{word}.png")
    
    return lst


def color_images(lst, ind):
    imgs = lst[:-1]
    finl = lst[-1]
    
    if not os.path.exists(finl) or not imgs:
        print(f"Skipping colorization for {ind}.png as source images are missing.")
        # Cleanup partial files
        for img in lst:
            if os.path.exists(img):
                os.remove(img)
        return
        
    imgf = cv2.imread(finl, cv2.IMREAD_GRAYSCALE)
    _, thresholded_img = cv2.threshold(imgf, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    cv2.imwrite(finl, thresholded_img)
    imgf = cv2.imread(finl, cv2.IMREAD_GRAYSCALE)
    
    imgfnl_rgb = cv2.cvtColor(imgf.copy(), cv2.COLOR_GRAY2BGR)
    
    # Process first image
    img1 = cv2.imread(imgs[0], cv2.IMREAD_GRAYSCALE)
    _, thresholded_img = cv2.threshold(img1, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    cv2.imwrite(imgs[0], thresholded_img)
    img1 = cv2.imread(imgs[0], cv2.IMREAD_GRAYSCALE)
    
    non_overlap_mask = (img1 <= 254)
    
    # Extract character from filename
    # Handle filenames like "र्_up_1_1.png" or "क्_0_1.png" or "क_0_1.png"
    filename_parts = imgs[0].split("_")
    
    # Check if this is a special reph/rakar case (has _up or _down)
    if len(filename_parts) >= 4 and (filename_parts[1] == 'up' or filename_parts[1] == 'down'):
        # This is र्_up or र्_down
        character = filename_parts[0] + '_' + filename_parts[1]  # e.g., "र्_up"
    else:
        # Regular character or half-character
        character = filename_parts[0]  # e.g., "क्" or "क"
    
    # Get the appropriate color
    if character in half_character_colors:
        color = hex_to_rgb(half_character_colors[character])
    elif character in character_colors:
        color = hex_to_rgb(character_colors[character])
    else:
        color = (0, 0, 0)
    
    imgfnl_rgb[:img1.shape[0], :img1.shape[1]][non_overlap_mask] = color
    
    # Process remaining images
    for i in range(1, len(imgs)):
        img1 = cv2.imread(imgs[i], cv2.IMREAD_GRAYSCALE)
        _, thresholded_img = cv2.threshold(img1, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        cv2.imwrite(imgs[i], thresholded_img)
        img1 = cv2.imread(imgs[i], cv2.IMREAD_GRAYSCALE)
        
        img2 = cv2.imread(imgs[i - 1], cv2.IMREAD_GRAYSCALE)
        _, thresholded_img = cv2.threshold(img2, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        cv2.imwrite(imgs[i - 1], thresholded_img)
        img2 = cv2.imread(imgs[i - 1], cv2.IMREAD_GRAYSCALE)
        
        result = cv2.matchTemplate(img1, img2, cv2.TM_CCOEFF_NORMED)
        min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
        top_left = max_loc
        overlap_width, overlap_height = img2.shape[1], img2.shape[0]
        bottom_right = (top_left[0] + overlap_width, top_left[1] + overlap_height)
        
        overlap_region_img1 = img1[top_left[1]:bottom_right[1], top_left[0]:bottom_right[0]]
        overlap_region_img2 = img2
        
        black_mask_img1 = (overlap_region_img1 <= 50)
        black_mask_img2 = (overlap_region_img2 <= 50)
        
        extra_black_text_mask = black_mask_img1 & ~black_mask_img2
        
        # Extract character from filename
        # Handle filenames like "र्_up_1_1.png" or "क्_0_1.png" or "क_0_1.png"
        filename_parts = imgs[i].split("_")
        
        # Check if this is a special reph/rakar case (has _up or _down)
        if len(filename_parts) >= 4 and (filename_parts[1] == 'up' or filename_parts[1] == 'down'):
            # This is र्_up or र्_down
            character = filename_parts[0] + '_' + filename_parts[1]  # e.g., "र्_up"
        else:
            # Regular character or half-character
            character = filename_parts[0]  # e.g., "क्" or "क"
        
        # Get the appropriate color
        if character in half_character_colors:
            color = hex_to_rgb(half_character_colors[character])
        elif character in character_colors:
            color = hex_to_rgb(character_colors[character])
        else:
            color = (0, 0, 0)
        
        for y in range(overlap_height):
            for x in range(overlap_width):
                if extra_black_text_mask[y, x]:
                    imgfnl_rgb[top_left[1] + y, top_left[0] + x] = color
        
        overlap_mask = np.zeros_like(img1, dtype=bool)
        overlap_mask[top_left[1]:top_left[1] + overlap_height, top_left[0]:top_left[0] + overlap_width] = True
        non_overlap_mask = (overlap_mask == 0) & (img1 <= 250)
        
        non_overlap_mask_big = np.zeros_like(imgf, dtype=bool)
        non_overlap_mask_big[:img1.shape[0], :img1.shape[1]] = non_overlap_mask
        imgfnl_rgb[non_overlap_mask_big] = color
    
    final_image_path = os.path.join(output_folder, os.path.basename(f"{ind}.png"))
    cv2.imwrite(final_image_path, imgfnl_rgb)
    
    for img in lst:
        if os.path.exists(img):
            os.remove(img)

import csv
import os
import random
from threading import Lock

csv_lock = Lock()
csv_path = "/storage/sourava/coloured_font/create_data/conjuct/log.csv"

def write_to_csv(word, image_path, font):
    """Thread-safe function to write data to CSV"""
    with csv_lock:
        file_exists = os.path.exists(csv_path)
        with open(csv_path, 'a', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            if not file_exists:
                writer.writerow(['word', 'image_path', 'font'])
            writer.writerow([word, image_path, font])

def main(word):
    cnt = next(counter)
    if(cnt % 1000 == 0):
        print(f"Progress: {cnt} words processed")
    
    if not font_names:
        print(f"❌ Cannot process '{word}'. No fonts found in the font directory.")
        return
        
    try:
        selected_font = random.choice(font_names)
        
        lst = image_former(word, cnt, selected_font)
        
        # Create image path for CSV logging
        image_path = f"{cnt}.png"
        
        print(f"{cnt}.png : {word} -> {convert_unicode_to_krutidev(word)} : {selected_font}")
        
        # Write to CSV
        write_to_csv(word, image_path, selected_font)
        
        try:
            color_images(lst, cnt)
            
            # --- Create the final black and white image using the selected font ---
            font_path = os.path.join(path_font, selected_font)
            
            # Check if the selected font is a Kruti Dev font
            if 'kruti' in selected_font.lower():
                # Use Kruti Dev conversion
                converted_word = convert_unicode_to_krutidev(word)
            else:
                # For non-Kruti fonts, use the original Unicode word
                converted_word = word
            
            bw_image_path = os.path.join(destination_folder, f"{cnt}.png")
            
            render_devanagari_text(
                text=converted_word,
                font_path=font_path,
                output_path=bw_image_path,
                font_size=48
            )

            color_image_path = os.path.join(output_folder, f"{cnt}.png")
            
            # Check if both files were created before proceeding
            if not os.path.exists(bw_image_path) or not os.path.exists(color_image_path):
                 print(f"Skipping for {cnt}.png as source/color pair is incomplete.")
                 return

        except Exception as e:
            # Clean up on inner error
            for img in lst:
                if os.path.exists(img):
                    os.remove(img)
            print(f"Inner exception for word '{word}' with font '{selected_font}': {str(e)}")

    except Exception as e:
        print(f"Outer exception for word '{word}': {str(e)}")


# Main execution
if __name__ == "__main__":
    path_font = '/storage/sourava/coloured_font/create_data/fonts/kruti-dev'
    output_folder = '/storage/sourava/coloured_font/create_data/generate_codes/ahista/conjuct/color'
    destination_folder = '/storage/sourava/coloured_font/create_data/generate_codes/ahista/conjuct/black'
    csv_path = "/storage/sourava/coloured_font/create_data/generate_codes/ahista/conjuct/log.csv"

    if not os.path.exists(destination_folder):
        os.makedirs(destination_folder)

    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
    
    # Create CSV directory if it doesn't exist
    csv_dir = os.path.dirname(csv_path)
    if not os.path.exists(csv_dir):
        os.makedirs(csv_dir)

    # Get all available fonts
    font_names = []
    for item in os.listdir(path_font):
        if item.endswith('.ttf') or item.endswith('.otf'):
            font_names.append(item)
    
    if not font_names:
        print("!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!")
        print("!!! ERROR: No fonts found in the provided path.              !!!")
        print("!!! Please add .ttf or .otf fonts to the font directory.     !!!")
        print("!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!")
        exit(1)
    else:
        print(f"✅ Found {len(font_names)} fonts: {', '.join(font_names)}")
        
        # Count Kruti Dev fonts for information
        kruti_fonts = [font for font in font_names if 'kruti' in font.lower()]
        if kruti_fonts:
            print(f"📝 Kruti Dev fonts found: {', '.join(kruti_fonts)}")
        else:
            print("⚠️  No Kruti Dev fonts found. Unicode text will be used for all fonts.")

    with open('/storage/sourava/coloured_font/create_data/generate_codes/ahista/x.txt', 'r', encoding='utf-8') as file:
        words = file.read().splitlines()

    counter = count(1)
    log_entries = []

    start_time = time.time()
    
    with ThreadPoolExecutor(max_workers=8) as executor:
        for word in words:
            executor.submit(main, word)
    
    end_time = time.time()
    execution_time = end_time - start_time
    print(f"Total execution time: {execution_time} seconds")

    if log_entries:
        with open("/storage/sourava/coloured_font/create_data/seg/conjuct/output_log.txt", "a") as log_file:
            log_file.writelines(log_entries)
    
    print(f"CSV log saved to: {csv_path}")
