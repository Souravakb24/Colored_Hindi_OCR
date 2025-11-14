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

    # Added common conjuncts for better conversion
    'द्य': '|',   'ट्र': 'Vª',   'ड्र': 'Mª',   'ढ्र': '<ª',
    'क्र': 'Ø',   'हृ': 'g`',  
    'ह्न': 'à',      # ह्न
        'ह्म': 'g~e',    # ह्म
        'ह्य': 'g~;',    # ह्य
        'ह्ल': 'g~y',    # ह्ल
        'ह्व': 'g~o',    # ह्व
        'द्ब': 'n~c',    # द्ब
        'द्द': 'í',      # द्द
        'द्ध': ')',      # द्ध
        'द्म': 'n~e',    # द्म
        'द्व': 'n~o',

    'ग्र': 'xz', 'द्र': 'æ', 'ब्र': 'cz', 'प्र': 'iz', 'श्ल': "'y",

    'ो': 'ks',    'ौ': 'kS',    'आ': 'vk',    'अ': 'v',
    'ई': 'bZ',    'ओ': 'vks',   'औ': 'vkS',   'ऑ': 'v‚',
    'घ': '?k',    'ण': '.k',    'थ': 'Fk',    'ध': '/k',
    'भ': 'Hk',    'श': "'k",    'ष': '"k',    'ख़': '[k',
    'ड़': 'M+',    'ढ़': '<+',    '॥': 'AA',    'इ': 'b',
    'उ': 'm',     'ऊ': 'Å',     'ऋ': '_',     'ॠ': 'ॠ',
    'ऌ': 'ऌ',     'ऍ': 'ऍ',     'ऎ': 'ऎ',     'ए': ',',
    'ऐ': 's',     'ऒ': 'ऒ',     'क': 'd',     'ख': '[k',
    'ग': 'x',     'ङ': '³',     'च': 'p',     'छ': 'N',
    'ज': 't',     'झ': '>',     'ञ': '¥',     'ट': 'V',
    'ठ': 'B',     'ड': 'M',     'ढ': '<',     'त': 'r',
    'द': 'n',     'न': 'u',     'ऩ': 'u',     'प': 'i',
    'फ': 'Q',     'ब': 'c',    'म': 'e',     'य': ';',
    'र': 'j',     'ऱ': 'j',     'ल': 'y',     'ळ': 'G',
    'ऴ': 'ऴ',     'व': 'o',     'स': 'l',     'ह': 'g',
    'ा': 'k',     'ि': 'f',     'ी': 'h',     'ु': 'q',
    'ू': 'w',     'ृ': '`',     'ॄ': 'ॄ',     'ॅ': 'W',
    'ॆ': 'ॆ',     'े': 's',     'ै': 'S',     'ॉ': '‚',
    'ॊ': 'ॊ',     'ँ': '¡',     'ं': 'a',     'ः': '%',
    '़': '़',     'ऽ': '·',     '्': '~',     '।': 'A',
    '०': 'å',     '१': 'ƒ',     '२': '„',     '३': '…',
    '४': '†',     '५': '‡',     '६': 'ˆ',     '७': '‰',
    '८': 'Š',     '९': '‹',     '॰': 'Œ',
    'क्': 'D',    'ख्': '[',     'ग्': 'X',     'घ्': '?',
    'ङ्': '³~',   'च्': 'P',     'ज्': 'T',     'ट्ठ': 'ê',  'द्' : 'n~',
    'ठ्': 'B~',   'ड्': 'M~',    'ण्': '.',     'त्': 'R', 
    'द्द': 'í',    'न्': 'U',     'प्': 'I',     'फ्': '¶',
    'ब्': 'C',    'म्': 'E',     'य्': '¸',     'र्': 'Z', 'ह्': 'º',
    'ल्': 'Y',    'व्': 'O',     'श्': '”k',   # Corrected from 'nan'
    'ष्': '"',     'स्': 'L',     'ह्न': 'à',    'क्ष': '{k',
    'त्र': '=',  'ज्ञ': 'K',    'श्र': 'J',
    
}

# unicode_to_krutidev = {
#     # Vowels (Swar)
#     'अ': 'v',     'आ': 'vk',    'इ': 'b',     'ई': 'bZ',
#     'उ': 'm',     'ऊ': 'Å',     'ऋ': '_',     'ए': ',',
#     'ऐ': 's',     'ओ': 'vks',   'औ': 'vkS',   'अं': 'va', # using 'a' for anusvara
#     'अः': 'v%',    'ऑ': 'v‚',

#     # Matras
#     'ा': 'k',     'ि': 'f',     'ी': 'h',     'ु': 'q',
#     'ू': 'w',     'ृ': '`',     'े': 's',     'ै': 'S',
#     'ो': 'ks',    'ौ': 'kS',    'ं': 'a',     'ः': '%',
#     'ँ': '¡',     'ॅ': 'W',     'ॉ': '‚',     '्': '~', # Halant (Virama)

#     # Consonants (Vyanjan) - Full Forms
#     'क': 'd',     'ख': '[k',    'ग': 'x',     'घ': '?k',    'ङ': '³',
#     'च': 'p',     'छ': 'N',     'ज': 't',     'झ': '>',     'ञ': '¥',
#     'ट': 'V',     'ठ': 'B',     'ड': 'M',     'ढ': '<',     'ण': '.k',
#     'त': 'r',     'थ': 'Fk',    'द': 'n',     'ध': '/k',    'न': 'u',
#     'प': 'i',     'फ': 'Q',     'ब': 'c',     'भ': 'Hk',    'म': 'e',
#     'य': ';',     'र': 'j',     'ल': 'y',     'व': 'o',
#     'श': "'k",    'ष': '"k',    'स': 'l',     'ह': 'g',
#     'ळ': 'G',

#     # Half-Forms (Consonant + Halant) - More accurate than generic tilde '~'
#     'क्': 'D',    'ख्': '[',     'ग्': 'X',     'घ्': '?',     'ङ्': '³~',
#     'च्': 'P',    'छ्': 'N~',    'ज्': 'T',     'झ्': '>~',    'ञ्': '¥~',
#     'ट्': 'V~',   'ठ्': 'B~',    'ड्': 'M~',    'ढ्': '<~',    'ण्': '.',
#     'त्': 'R',    'थ्': 'F',     'द्': 'n~',     'ध्': '/',     'न्': 'U',
#     'प्': 'I',    'फ्': '¶',     'ब्': 'C',     'भ्': 'H',     'म्': 'E',
#     'य्': '¸',    'र्': 'Z',     'ल्': 'Y',     'व्': 'O',
#     'श्': '”',    'ष्': '"',     'स्': 'L',     'ह्': 'g~',

#     # Conjuncts (Sanyuktakshar)
#     'क्ष': '{k',   'त्र': '=',     'ज्ञ': 'K',     'श्र': 'J',
#     'द्य': '|',    'त्त': 'R',     'द्द्य': 'í~',  'ह्न': 'à',
#     'ट्र': 'Vª',   'ड्र': 'Mª',    'ढ्र': '<ª',   'क्र': 'Ø',
#     'हृ': 'g`',    'ड़': 'M+',    'ढ़': '<+',    'ख़': '[k+', # Nukta characters
#     'फ़': 'Q+',

#     # Punctuation and Symbols
#     '।': 'A',     '॥': 'AA',    'ऽ': '·',     'ॐ': '¡',

#     # Numerals
#     '०': 'å',     '१': 'ƒ',     '२': '„',     '३': '…',
#     '४': '†',     '५': '‡',     '६': 'ˆ',     '७': '‰',
#     '८': 'Š',     '९': '‹',

#     # Miscellaneous/Rare - Included for completeness
#     'ॠ': 'ॠ',     'ऌ': 'ऌ',     'ऍ': 'ऍ',     'ऎ': 'ऎ',
#     'ऒ': 'ऒ',     'ऩ': 'u',     'ऱ': 'j',     'ऴ': 'ऴ',
#     '़': '़',      '॰': 'Œ'
# }


def convert_unicode_to_krutidev(unicode_text):
    """
    Converts a Unicode Devanagari string to a Kruti Dev encoded string.
    Handles complex conjuncts and character reordering.
    """
    # 1. Handle "reph" (र्) character reordering
    # Example: कर्म (k a r m a) -> k m a Z (deZ)
    # The half 'r' (reph) moves to the end of the consonant cluster
    reph_pattern = re.compile(r"र" + "्" + "([^" + "्" + "\s])")
    unicode_text = reph_pattern.sub(r'\1' + "Z", unicode_text)

    # 2. Handle short 'i' matra (ि) reordering
    # It moves to the left of the consonant/conjunct it's applied to
    matra_pattern = re.compile("([^" + "्" + "\s])" + "ि")
    unicode_text = matra_pattern.sub("f" + r'\1', unicode_text)

    # 3. Perform character substitution using the map
    krutidev_text = ""
    i = 0
    text_len = len(unicode_text)
    
    # Sort keys by length, longest first, to match conjuncts before single chars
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
            # If no match found in our dict, append the character as is
            # (though it will likely not render correctly with a Kruti Dev font)
            krutidev_text += unicode_text[i]
            i += 1
            
    return krutidev_text

# --- END: NEW CODE ADDED FOR KRUTIDEV CONVERSION ---


def pad_image_pair(bw_imagename, color_imagename, padding_range=(0, 38)):
    # Generate random padding values once - using the exact same range as original
    left_pad = random.randint(*padding_range)
    right_pad = random.randint(*padding_range)
    top_pad = random.randint(*padding_range)
    bottom_pad = random.randint(*padding_range)
    
    # Apply to black and white image
    bw_image = Image.open(bw_imagename)
    bw_padded = Image.new(bw_image.mode,
                         (bw_image.width + left_pad + right_pad,
                          bw_image.height + top_pad + bottom_pad),
                         "white")
    bw_padded.paste(bw_image, (left_pad, top_pad))
    bw_padded.save(bw_imagename)
    
    # Apply to color image
    color_image = Image.open(color_imagename)
    color_padded = Image.new(color_image.mode,
                            (color_image.width + left_pad + right_pad,
                             color_image.height + top_pad + bottom_pad),
                            "white")
    color_padded.paste(color_image, (left_pad, top_pad))
    color_padded.save(color_imagename)


def squeeze_image_pair(bw_imagename, color_imagename, ratio_range=(0.9, 1.3)):
    # Generate random ratio values once - using the exact same range as original
    ratio_x = random.uniform(*ratio_range)
    ratio_y = random.uniform(*ratio_range)
    
    # Apply to black and white image
    bw_image = Image.open(bw_imagename)
    new_width = int(bw_image.width * ratio_x)
    new_height = int(bw_image.height * ratio_y)
    bw_squeezed = bw_image.resize((new_width, new_height))
    bw_squeezed.save(bw_imagename)
    
    # Apply to color image
    color_image = Image.open(color_imagename)
    new_width = int(color_image.width * ratio_x)
    new_height = int(color_image.height * ratio_y)
    color_squeezed = color_image.resize((new_width, new_height))
    color_squeezed.save(color_imagename)


def rotate_image_pair(bw_imagename, color_imagename, angle_range=(-32, 32)):
    # Generate random angle once - using the exact same range as original
    angle = random.uniform(*angle_range)
    
    # Apply to black and white image
    bw_image = Image.open(bw_imagename)
    bw_rotated = bw_image.rotate(angle, expand=True, fillcolor="white")
    bw_rotated.save(bw_imagename)
    
    # Apply to color image  
    color_image = Image.open(color_imagename)
    color_rotated = color_image.rotate(angle, expand=True, fillcolor="white")
    color_rotated.save(color_imagename)


def perspective_transform_pair(bw_imagename, color_imagename):
    # Read black and white image to get dimensions
    bw_image = cv2.imread(bw_imagename)
    h, w = bw_image.shape[:2]
    
    # Generate random perspective points once - using the exact same logic as original
    src_pts = np.float32([
        [0, 0], [w-1, 0], [0, h-1], [w-1, h-1]
    ])
    dst_pts = np.float32([
        [random.randint(0, w//10), random.randint(0, h//10)],
        [w-1-random.randint(0, w//10), random.randint(0, h//10)],
        [random.randint(0, w//10), h-1-random.randint(0, h//10)],
        [w-1-random.randint(0, w//10), h-1-random.randint(0, h//10)]
    ])
    
    # Calculate transformation matrix once
    matrix = cv2.getPerspectiveTransform(src_pts, dst_pts)
    
    # Apply to black and white image
    bw_transformed = cv2.warpPerspective(bw_image, matrix, (w, h),
                                       borderMode=cv2.BORDER_CONSTANT,
                                       borderValue=(255, 255, 255))
    cv2.imwrite(bw_imagename, bw_transformed)
    
    # Apply to color image
    color_image = cv2.imread(color_imagename)
    color_transformed = cv2.warpPerspective(color_image, matrix, (w, h),
                                          borderMode=cv2.BORDER_CONSTANT,
                                          borderValue=(255, 255, 255))
    cv2.imwrite(color_imagename, color_transformed)


def blur_image_pair(bw_imagename, color_imagename):
    # Generate random kernel sizes once - using the exact same range as original
    kernel_size1 = random.randint(1, 4)
    kernel_size2 = random.randint(1, 4)
    
    # Apply to black and white image
    bw_image = cv2.imread(bw_imagename)
    bw_blurred = cv2.blur(bw_image, (kernel_size1, kernel_size2))
    cv2.imwrite(bw_imagename, bw_blurred)
    
    # Apply to color image
    # color_image = cv2.imread(color_imagename)
    # color_blurred = cv2.blur(color_image, (kernel_size1, kernel_size2))
    # cv2.imwrite(color_imagename, color_blurred)


def degrade_image_pair(bw_imagename, color_imagename):
    # Generate random downsample factor once - using the exact same range as original
    downsample_factor = random.uniform(1, 10)
    
    # Apply to black and white image
    bw_image = Image.open(bw_imagename)
    bw_degraded = bw_image.resize((int(bw_image.width / downsample_factor),
                                 int(bw_image.height / downsample_factor)),
                                Image.Resampling.LANCZOS)
    bw_degraded = bw_degraded.resize((bw_image.width, bw_image.height),
                                   Image.Resampling.LANCZOS)
    bw_degraded.save(bw_imagename)
    
    # Apply to color image
    # color_image = Image.open(color_imagename)
    # color_degraded = color_image.resize((int(color_image.width / downsample_factor),
    #                                   int(color_image.height / downsample_factor)),
    #                                  Image.Resampling.LANCZOS)
    # color_degraded = color_degraded.resize((color_image.width, color_image.height),
    #                                     Image.Resampling.LANCZOS)
    # color_degraded.save(color_imagename)


def invert_colors_pair(bw_imagename, color_imagename):
    # Decide once whether to invert - using the exact same probability as original
    do_invert = random.random() < 0.5  # 50% chance to invert colors
    
    # Apply to black and white image
    bw_image = Image.open(bw_imagename)
    if do_invert:
        Image.eval(bw_image, lambda x: 255 - x).save(bw_imagename)
    else:
        bw_image.save(bw_imagename)
    
    # Apply to color image
    # color_image = Image.open(color_imagename)
    # if do_invert:
    #     Image.eval(color_image, lambda x: 255 - x).save(color_imagename)
    # else:
    #     color_image.save(color_imagename)


def cloudy_effect_pair(bw_imagename, color_imagename):
    # Load black and white image to get dimensions
    bw_image = Image.open(bw_imagename)
    bw_np = np.array(bw_image).astype(np.float32)
    h, w = bw_np.shape[:2]
    
    # Generate random parameters once - using the exact same ranges as original
    down_factor = random.randint(4, 10)
    noise_h, noise_w = h // down_factor, w // down_factor
    grain_noise = np.random.uniform(-255, 255, (noise_h, noise_w)).astype(np.float32)
    grain_noise_resized = np.array(Image.fromarray(grain_noise).resize((w, h), Image.BILINEAR))
    intensity = random.uniform(0, 0.5)
    
    # Apply to black and white image
    if bw_np.ndim == 3 and grain_noise_resized.ndim == 2:
        grain_noise_resized_bw = np.expand_dims(grain_noise_resized, axis=-1)
    else:
        grain_noise_resized_bw = grain_noise_resized
    
    bw_noisy = bw_np + intensity * grain_noise_resized_bw
    bw_noisy = np.clip(bw_noisy, 0, 255).astype(np.uint8)
    Image.fromarray(bw_noisy).save(bw_imagename)
    
    # Apply to color image
    # color_image = Image.open(color_imagename)
    # color_np = np.array(color_image).astype(np.float32)
    
    # if color_np.ndim == 3 and grain_noise_resized.ndim == 2:
    #     grain_noise_resized_color = np.expand_dims(grain_noise_resized, axis=-1)
    # else:
    #     grain_noise_resized_color = grain_noise_resized
    
    # color_noisy = color_np + intensity * grain_noise_resized_color
    # color_noisy = np.clip(color_noisy, 0, 255).astype(np.uint8)
    # Image.fromarray(color_noisy).save(color_imagename)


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
    'ॅ': '#1e7620',
    'श्ल': '#21e853',
}


char_to_id = {char: idx + 1 for idx, char in enumerate(character_colors.keys())}  # 0 reserved for background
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
        
        # For Kruti Dev fonts, Pillow's default renderer is sufficient.
        # For Unicode fonts, text shaping with libraqm is preferred.
        # Check if font name suggests it's a Unicode font needing complex shaping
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
    img1 = cv2.imread(img1_p, cv2.IMREAD_GRAYSCALE)
    img2 = cv2.imread(img2_p, cv2.IMREAD_GRAYSCALE)

    _, binary_img1 = cv2.threshold(img1, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    _, binary_img2 = cv2.threshold(img2, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    cv2.imwrite(img2_p, binary_img2)
    img2 = cv2.imread(img2_p, cv2.IMREAD_GRAYSCALE)

    binary_img1 = cv2.imread(img1_p, cv2.IMREAD_GRAYSCALE)

    x_length = img2.shape[1]

    start_x = max(0, binary_img1.shape[1] - x_length)
    roi = binary_img1[:, start_x:]
    result = cv2.matchTemplate(roi, img2, cv2.TM_CCOEFF_NORMED)
    min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)

    top_left = (start_x + max_loc[0], max_loc[1])
    bottom_right = (top_left[0] + img2.shape[1], top_left[1] + img2.shape[0])

    binary_img1_colored = cv2.cvtColor(binary_img1, cv2.COLOR_GRAY2BGR)

    for y in range(binary_img2.shape[0]):
        for x in range(binary_img2.shape[1]):
            if binary_img2[y, x] == 0:
                binary_img1_colored[top_left[1] + y, top_left[0] + x] = [255, 255, 255]

    cv2.imwrite(img1_p, binary_img1_colored)
    cv2.imwrite(img2_p, img1)

def clear_image(img_path):
    image = cv2.imread(img_path, cv2.IMREAD_UNCHANGED)
    
    _, thresh = cv2.threshold(image, 128, 255, cv2.THRESH_BINARY)

    kernel = np.ones((3, 3), np.uint8)
    cleaned = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
    cleaned = cv2.morphologyEx(cleaned, cv2.MORPH_OPEN, kernel)

    smoothed = cv2.GaussianBlur(cleaned, (5, 5), 0)

    cv2.imwrite(img_path, smoothed)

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
    
    # --- MODIFICATION: Convert to Kruti Dev before rendering ---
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

        # --- START: MOVED TO BEGINNING: Handle special 3-char conjuncts ( ज्ञ, क्ष, त्र, श्र etc.) ---
        # This block checks for a consonant followed by a halant and another character
        # that together form a known conjunct.
        if i + 2 < nn and word[i+1] == '्':
            conjunct_char_key = "" # This will be the key used for coloring
            
            # Check for the specific combinations that form the conjuncts
            if char == 'क' and word[i+2] == 'ष':
                conjunct_char_key = 'क्ष'
            elif char == 'त' and word[i+2] == 'र':
                conjunct_char_key = 'त्र'
            elif char == 'ज' and word[i+2] == 'ञ':
                conjunct_char_key = 'ज्ञ'
            elif char == 'श' and word[i+2] == 'र':
                conjunct_char_key = 'श्र'
            elif char == 'श' and word[i+2] == 'ल':
                conjunct_char_key = 'श्ल'
            elif char == 'द' and word[i+2] == 'य':
                conjunct_char_key = 'द्य'
            # Add more 3-character decomposed conjuncts here if needed
            # e.g., 'द्ध' (द + ् + ध), 'ट्ट' (ट + ् + ट) if your input handles them decomposed.

            if conjunct_char_key: # If a specific conjunct combination was found
                # Render the current prefix of the word including this 3-char sequence
                prefix = word[:i+3]
                # Name the image file using the identified conjunct_char_key for coloring logic
                form_image(prefix, conjunct_char_key, i, cnt, selected_font)
                lst.append(f"{conjunct_char_key}_{i}_{cnt}.png")
                i += 3 # Advance the index by 3 characters (consonant + halant + next consonant)
                continue
        # --- END: MOVED BLOCK ---


        # --- START: REPH (र्) LOGIC ---
        # This block handles the 'reph' pattern (e.g., र्क, र्त)
        # Pattern: 'र' + Halant '्' + Consonant
        if i + 2 < nn and char == 'र' and word[i+1] == '्':
            reph_color_key = 'र'  # The 'र' character is what needs coloring for reph
            consonant_char = word[i+2] # The consonant after the reph

            # Step 1: Create an image of the word *up to the point of the reph's base consonant*.
            # This image will contain the base consonant (e.g., 'थ' for "समर्थन").
            # The file is named after the consonant so it gets colored correctly first.
            prefix_for_consonant = word[:i] + consonant_char
            path_consonant_image = form_image(prefix_for_consonant, consonant_char, i, cnt, selected_font)

            # Step 2: Create an image that INCLUDES the reph mark.
            # e.g., for "समर्थन", we now render "समर्थ".
            # The file is named with the reph's special key ('र') so the reph itself gets colored in the next step.
            prefix_with_reph = word[:i+3]
            path_reph_image = form_image(prefix_with_reph, reph_color_key, i + 1, cnt, selected_font)

            # Add the image components to the list in the correct processing order.
            # The main colorization loop will first process the consonant, then the reph.
            lst.append(path_consonant_image)
            lst.append(path_reph_image)

            # Advance the index past the three processed characters ('र', '्', consonant).
            i += 3
            continue
        # --- END: REPH LOGIC ---

        # --- START: RAKAR CONJUNCTS (e.g., क्र, प्र, ग्र) ---
        # Checks for Consonant + Halant + 'र'
        if i + 2 < nn and char in consonants and word[i+1] == '्' and word[i+2] == 'र':
            base_consonant = char
            rakar_r = word[i+2] # This is 'र'

            # Step 1: Render the base consonant in its full form.
            prefix_base = word[:i+1] # Only the base consonant
            form_image(prefix_base, base_consonant, i, cnt, selected_font)
            lst.append(f"{base_consonant}_{i}_{cnt}.png")

            # Step 2: Render the full conjunct (C + ् + र), but name the file after the 'र'.
            # This allows color_images to isolate and color the 'र' part.
            prefix_conjunct = word[:i+3] # The full conjunct sequence
            form_image(prefix_conjunct, rakar_r, i + 2, cnt, selected_font)
            lst.append(f"{rakar_r}_{i+2}_{cnt}.png")

            i += 3  # Advance the index past the 3 characters (C + ् + र)
            continue
        # --- END: RAKAR CONJUNCTS ---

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
            # This is a half-form that is not a special conjunct already handled
            half_char_prefix = word[:i+2]
            # Name the image after the base character to ensure it gets its color
            form_image(half_char_prefix, char, i, cnt, selected_font)
            lst.append(f"{char}_{i}_{cnt}.png")
            i += 2
            continue

        # Default case for a single, regular character (vowel, consonant without diacritic, punctuation, etc.)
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
    
    img1 = cv2.imread(imgs[0], cv2.IMREAD_GRAYSCALE)
    _, thresholded_img = cv2.threshold(img1, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    cv2.imwrite(imgs[0], thresholded_img)
    img1 = cv2.imread(imgs[0], cv2.IMREAD_GRAYSCALE)
    
    non_overlap_mask = (img1 <= 254)
    character = imgs[0].split("_")[0]
    
    # Use reph-aware color key
    if 'र्‍' in character and 'र्‍' in character_colors:
        color_key = 'र्‍'
    else:
        color_key = character
        
    if color_key in character_colors:
        color = hex_to_rgb(character_colors[color_key])
    else:
        color = (0, 0, 0)
    
    imgfnl_rgb[:img1.shape[0], :img1.shape[1]][non_overlap_mask] = color
    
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
        
        character = imgs[i].split("_")[0]
        # Use reph-aware color key
        if 'र्‍' in character and 'र्‍' in character_colors:
            color_key = 'र्‍'
        else:
            color_key = character

        if color_key in character_colors:
            color = hex_to_rgb(character_colors[color_key])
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

def choose_random_font(all_font_names):
    """Choose a random font. Returns a font name or None if the list is empty."""
    if not all_font_names:
        return None
    return random.choice(all_font_names)




import csv
import os
import random
from threading import Lock

# Add at the top with other imports
csv_lock = Lock()  # Thread-safe writing to CSV
csv_path = "/storage/sourava/coloured_font/create_data/conjuct/log.csv"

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
    if(cnt % 1000 == 0):
        print(f"Progress: {cnt} words processed")
    
    if not font_names:
        print(f"❌ Cannot process '{word}'. No fonts found in the font directory.")
        return
        
    try:
        # MODIFICATION: Randomly select a font from all available fonts
        selected_font = random.choice(font_names)
        
        # image_former still works with UNICODE to preserve colorization logic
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
            
            # Check if both files were created before augmenting
            if not os.path.exists(bw_image_path) or not os.path.exists(color_image_path):
                 print(f"Skipping augmentation for {cnt}.png as source/color pair is incomplete.")
                 return

            paired_augmentation1 = [
                pad_image_pair,
                rotate_image_pair
            ]
            
            paired_augmentation2 = [
                blur_image_pair,
                degrade_image_pair,
                cloudy_effect_pair
            ]
            
            selected_aug1 = random.choice(paired_augmentation1)
            selected_aug2 = random.choice(paired_augmentation2)
            
            selected_aug1(bw_image_path, color_image_path)
            selected_aug2(bw_image_path, color_image_path)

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
    output_folder = '/storage/sourava/coloured_font/create_data/seg/conjuct/color'
    destination_folder = '/storage/sourava/coloured_font/create_data/seg/conjuct/black'
    csv_path = "/storage/sourava/coloured_font/create_data/seg/conjuct/conjuct_log.csv"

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

    with open('/storage/sourava/coloured_font/create_data/txt_files/conjuct_filtered_by_length.txt', 'r', encoding='utf-8') as file:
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