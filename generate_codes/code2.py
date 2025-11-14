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
    'ड': "#f20d63",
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
    # 'प्त': '#dcec7b',
    # 'c': '#dcec7b',
    # 'D': '#4dfd3e',
    # 'd': '#4dfd3e',
    # 'E': '#7fbc64',
    # 'e': '#7fbc64',
    # 'F': '#18f635',
    # 'f': '#18f635',
    # 'G': '#d375ad',
    # 'g': '#d375ad',
    # 'H': '#b7ae0c',
    # 'h': '#b7ae0c',
    # 'I': '#7fd2da',
    # 'i': '#7fd2da',
    # 'J': '#152dc4',
    # 'j': '#152dc4',
    # 'K': '#b90321',
    # 'k': '#b90321',
    # 'L': '#a29592',
    # 'l': '#a29592',
    # 'M': '#de1f88',
    # 'm': '#de1f88',
    # 'N': '#db8604',
    # 'n': '#db8604',
    # 'O': '#ca50a4',
    # 'o': '#ca50a4',
    # 'P': '#e3e628',
    # 'p': '#e3e628',
    # 'Q': '#ed4eda',
    # 'q': '#ed4eda',
    # 'R': '#f62154',
    # 'r': '#f62154',
    # 'S': '#19172d',
    # 's': '#19172d',
    # 'T': '#f5efe6',
    # 't': '#f5efe6',
    # 'U': '#0c9b09',
    # 'u': '#0c9b09',
    # 'V': '#48e1ce',
    # 'v': '#48e1ce',
    # 'W': '#5c9a0f',
    # 'w': '#5c9a0f',
    # 'X': '#eab9ff',
    # 'x': '#eab9ff',
    # 'Y': '#21e853',
    # 'y': '#21e853',
    # 'Z': '#7b35d5',
    # 'z': '#7b35d5'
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
    img1 = cv2.imread(img1_p, cv2.IMREAD_GRAYSCALE)
    img2 = cv2.imread(img2_p, cv2.IMREAD_GRAYSCALE)

    _, binary_img1 = cv2.threshold(img1, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    _, binary_img2 = cv2.threshold(img2, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    cv2.imwrite(img2_p, binary_img2)
    img2 = cv2.imread(img2_p, cv2.IMREAD_GRAYSCALE)

    binary_img1 = cv2.imread(img1_p, cv2.IMREAD_GRAYSCALE)

    x_length = img2.shape[1]  # Width of img2

    start_x = max(0, binary_img1.shape[1] - x_length) 
    roi = binary_img1[:, start_x:]  
    result = cv2.matchTemplate(roi, img2, cv2.TM_CCOEFF_NORMED)
    min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)

    top_left = (start_x + max_loc[0], max_loc[1])
    bottom_right = (top_left[0] + img2.shape[1], top_left[1] + img2.shape[0])

    binary_img1_colored = cv2.cvtColor(binary_img1, cv2.COLOR_GRAY2BGR)

    for y in range(binary_img2.shape[0]):
        for x in range(binary_img2.shape[1]):
            if binary_img2[y, x] == 0:  # Only consider black pixels in img2
                binary_img1_colored[top_left[1] + y, top_left[0] + x] = [255, 255, 255]  # Color them white in img1

    cv2.imwrite(img1_p, binary_img1_colored)
    cv2.imwrite(img2_p, img1)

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
    lst = []
    i = 1
    prev_word = -1
    if(umatracheker(word)):
        prev_word = word
        word = word_without_umatra(word)

    nn = len(word)
    
    while(i <= nn):
        # Get the prefix substring up to the ith character
        output_file = f"{word[i-1]}_{i-1}_{cnt}.png"
        lst.append(output_file)
        prefix = word[:i]
        
        # Handle special conjuncts
        if(i != len(word) and i+1 != len(word)):
            if(word[i-1] == 'त' and word[i] == '्' and word[i+1] == 'र'):
                prefix = prefix + word[i] + word[i+1]
                form_image(prefix, word[i-1]+word[i]+word[i+1], i, cnt, selected_font)
                lst.pop()
                lst.append(f"{word[i-1]+word[i]+word[i+1]}_{i}_{cnt}.png")
                i = i+3
                continue
            if(word[i-1] == 'ज' and word[i] == '्' and word[i+1] == 'ञ'):
                prefix = prefix + word[i] + word[i+1]
                form_image(prefix, word[i-1]+word[i]+word[i+1], i, cnt, selected_font)
                lst.pop()
                lst.append(f"{word[i-1]+word[i]+word[i+1]}_{i}_{cnt}.png")
                i = i+3
                continue
            if(word[i-1] == 'क' and word[i] == '्' and word[i+1] == 'ष'):
                prefix = prefix + word[i] + word[i+1]
                form_image(prefix, word[i-1]+word[i]+word[i+1], i, cnt, selected_font)
                lst.pop()
                lst.append(f"{word[i-1]+word[i]+word[i+1]}_{i}_{cnt}.png")
                i = i+3
                continue
            if(word[i-1] == 'द' and word[i] == '्' and word[i+1] == 'य'):
                prefix = prefix + word[i] + word[i+1]
                form_image(prefix, word[i-1]+word[i]+word[i+1], i, cnt, selected_font)
                lst.pop()
                lst.append(f"{word[i-1]+word[i]+word[i+1]}_{i}_{cnt}.png")
                i = i+3
                continue
            if(word[i-1] == 'श' and word[i] == '्' and word[i+1] == 'ल'):
                prefix = prefix + word[i] + word[i+1]
                form_image(prefix, word[i-1]+word[i]+word[i+1], i, cnt, selected_font)
                lst.pop()
                lst.append(f"{word[i-1]+word[i]+word[i+1]}_{i}_{cnt}.png")
                i = i+3
                continue
            if(word[i-1] == 'श' and word[i] == '्' and word[i+1] == 'व'):
                prefix = prefix + word[i] + word[i+1]
                form_image(prefix, word[i-1]+word[i]+word[i+1], i, cnt, selected_font)
                lst.pop()
                lst.append(f"{word[i-1]+word[i]+word[i+1]}_{i}_{cnt}.png")
                i = i+3
                continue
            if(word[i-1] == 'श' and word[i] == '्' and word[i+1] == 'र'):
                prefix = prefix + word[i] + word[i+1]
                form_image(prefix, word[i-1]+word[i]+word[i+1], i, cnt, selected_font)
                lst.pop()
                lst.append(f"{word[i-1]+word[i]+word[i+1]}_{i}_{cnt}.png")
                i = i+3
                continue
                
        # Handle 'र' with halant
        if(i != len(word)):
            if(word[i-1] == 'र' and word[i] == '्'):
                lst.pop()
                output_file1 = f"{word[i+1]}_{i+1}_{cnt}.png"
                prefix = word[:i-1] + word[i+1:i+2]
                form_image(prefix, word[i+1], i+1, cnt, selected_font)
                lst.append(output_file1)

                if(i+2 < len(word)):
                    if(word[i+2] in vowels.keys()):
                        output_file2 = f"{word[i+2]}_{i+2}_{cnt}.png"
                        prefix = word[:i-1] + word[i+1:i+3]
                        form_image(prefix, word[i+2], i+2, cnt, selected_font)
                        lst.append(output_file2)
                
                        prefix = word[:i+3]
                        form_image(prefix, word[i-1], i-1, cnt, selected_font)
                        lst.append(output_file)

                        i = i+4
                        continue
                prefix = word[:i+2]
                form_image(prefix, word[i-1], i-1, cnt, selected_font)
                lst.append(output_file)
                i = i+3
                continue

            # Handle halant (virama)
            elif(word[i] == '्'):
                if(word[i-1] in non_half_glyph and i+1 < len(word)):  # not halantha in end of word
                    # print("prefix : ", prefix)
                    # print("lst : ", lst)
                    prefix += word[i]
                    prefix += word[i+1] 
                    lst.pop()
                    
                    # Use Pillow for rendering the text
                    font_path = os.path.join(path_font, selected_font)
                    form_image(prefix, word[i+1], i+1, cnt, selected_font)
                    lst.append(f"{word[i+1]}_{i+1}_{cnt}.png")
                    
                    # Render a temporary image for text
                    render_devanagari_text(
                        text=word[i-1],
                        font_path=font_path,
                        output_path=f"temp_{i-1}_{cnt}.png",
                        font_size=48
                    )
                    
                    func(f"{word[i+1]}_{i+1}_{cnt}.png", f"temp_{i-1}_{cnt}.png")
                    form_image(prefix, word[i-1], i-1, cnt, selected_font)
                    lst.append(f"{word[i-1]}_{i-1}_{cnt}.png")
                    i += 3
                    continue

                if(i+1 == len(word)):
                    half_prefix = word[:i]  # Include halant for half-glyph
                    form_image(half_prefix, word[i-1], i-1, cnt, selected_font)  
                    lst.append(f"{word[i-1]}_{i-1}_{cnt}.png")
                    print("Generated Half-Glyph:", half_prefix)
                    break
                    
                if word[i+1] == 'र':  # Special case for 'र' conjuncts (क्र, ब्र, त्र, etc.)
                    half_prefix = word[:i]  # Capture half-glyph
                    form_image(half_prefix, word[i-1], i-1, cnt, selected_font)
                    lst.append(f"{word[i-1]}_{i-1}_{cnt}.png")
                    print("Generated Half-Glyph:", half_prefix)
                    i += 1
                    
                else:
                    # print("prefix : ", prefix)
                    prefix += word[i]
                    # print("prefix : ", prefix)
                    prefix += "\u200D"  # Zero-width joiner
                    i += 1
                    
        # Handle 'ि' matra (i-matra)
        if(i != len(word)):
            if(word[i] == 'ि'):
                prefix += word[i]
                form_image(prefix, word[i], i, cnt, selected_font)
                lst.pop()
                lst.append(f"{word[i]}_{i}_{cnt}.png")
                lst.append(output_file)
                form_image(word[i-1], word[i-1], i-1, cnt, selected_font)
                func(f"{word[i]}_{i}_{cnt}.png", output_file)
                i += 2
                continue

        # Generate an image for the current prefix
        i += 1
        
        # Use Pillow to render the text
        font_path = os.path.join(path_font, selected_font)
        render_devanagari_text(
            text=prefix,
            font_path=font_path,
            output_path=output_file,
            font_size=48
        )

    # Render the complete word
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
    Creates separate colored images instead of overlapping black images.
    
    Args:
        lst (list): List of image paths
        ind (int): Index number for the output image
    """
    imgs = lst[:-1]  # List of images except the last one
    finl = lst[-1]   # Final image (black and white complete word)
    
    # Read the final image
    imgf = cv2.imread(finl, cv2.IMREAD_GRAYSCALE)
    _, thresholded_img = cv2.threshold(imgf, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    cv2.imwrite(finl, thresholded_img)
    imgf = cv2.imread(finl, cv2.IMREAD_GRAYSCALE)
    
    # Create a new RGB image for the colored output
    imgfnl_rgb = cv2.cvtColor(imgf.copy(), cv2.COLOR_GRAY2RGB)
    
    # Handle the first image separately
    img1 = cv2.imread(imgs[0], cv2.IMREAD_GRAYSCALE)
    _, thresholded_img = cv2.threshold(img1, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    cv2.imwrite(imgs[0], thresholded_img)
    img1 = cv2.imread(imgs[0], cv2.IMREAD_GRAYSCALE)
    
    # Color non-overlapping regions in the first image
    non_overlap_mask = (img1 <= 254)  # Adjust threshold as needed
    character = imgs[0].split("_")[0]
    if character in character_colors:
        color = hex_to_rgb(character_colors[character])  # Get the color for the first image
    else:
        color = (0, 0, 0)  # Default to black if character not found
    
    # Apply color to regions in the final image
    imgfnl_rgb[:img1.shape[0], :img1.shape[1]][non_overlap_mask] = color
    
    # Process the remaining images
    for i in range(1, len(imgs)):
        img1 = cv2.imread(imgs[i], cv2.IMREAD_GRAYSCALE)
        _, thresholded_img = cv2.threshold(img1, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        cv2.imwrite(imgs[i], thresholded_img)
        img1 = cv2.imread(imgs[i], cv2.IMREAD_GRAYSCALE)
        
        img2 = cv2.imread(imgs[i - 1], cv2.IMREAD_GRAYSCALE)
        _, thresholded_img = cv2.threshold(img2, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        cv2.imwrite(imgs[i - 1], thresholded_img)
        img2 = cv2.imread(imgs[i - 1], cv2.IMREAD_GRAYSCALE)
        
        # Perform template matching to find where the previous image aligns
        result = cv2.matchTemplate(img1, img2, cv2.TM_CCOEFF_NORMED)
        min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
        top_left = max_loc
        overlap_width, overlap_height = img2.shape[1], img2.shape[0]
        bottom_right = (top_left[0] + overlap_width, top_left[1] + overlap_height)
        
        # Define the overlap region in img1
        overlap_region_img1 = img1[top_left[1]:bottom_right[1], top_left[0]:bottom_right[0]]
        overlap_region_img2 = img2
        
        # Find text pixels in both images (black pixels)
        black_mask_img1 = (overlap_region_img1 <= 50)  # Adjust threshold if needed
        black_mask_img2 = (overlap_region_img2 <= 50)
        
        # Find pixels that are black in img1 but not in img2 (new text)
        extra_black_text_mask = black_mask_img1 & ~black_mask_img2
        
        # Get color for current character
        character = imgs[i].split("_")[0]
        if character in character_colors:
            color = hex_to_rgb(character_colors[character])
        else:
            color = (0, 0, 0)  # Default to black if character not found
        
        # Apply the color to the final image (for new text only)
        for y in range(overlap_height):
            for x in range(overlap_width):
                if extra_black_text_mask[y, x]:
                    imgfnl_rgb[top_left[1] + y, top_left[0] + x] = color
        
        # Create a mask for non-overlapping regions
        overlap_mask = np.zeros_like(img1, dtype=bool)
        overlap_mask[top_left[1]:top_left[1] + overlap_height, top_left[0]:top_left[0] + overlap_width] = True
        non_overlap_mask = (overlap_mask == 0) & (img1 <= 250)
        
        # Apply color to non-overlapping regions
        non_overlap_mask_big = np.zeros_like(imgf, dtype=bool)
        non_overlap_mask_big[:img1.shape[0], :img1.shape[1]] = non_overlap_mask
        imgfnl_rgb[non_overlap_mask_big] = color
    
    # Save the colored final image separately
    final_image_path = os.path.join(output_folder, os.path.basename(f"{ind}.png"))
    cv2.imwrite(final_image_path, imgfnl_rgb)
    
    # Remove all intermediate images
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
    output_folder = '/storage/sourava/coloured_font/create_data/generate_codes/ahista/normal/color'
    destination_folder = '/storage/sourava/coloured_font/create_data/generate_codes/ahista/normal/black'
    csv_path = "/storage/sourava/coloured_font/create_data/generate_codes/ahista/normal/log.csv"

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
    with open('/storage/sourava/coloured_font/create_data/generate_codes/ahista/x.txt', 'r', encoding='utf-8') as file:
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
