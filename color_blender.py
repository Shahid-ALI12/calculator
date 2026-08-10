"""
Color Blender & Palette Tool - A comprehensive color manipulation toolkit.
Converts between color formats, generates harmonious palettes,
creates gradients, checks accessibility/contrast, and more.
No external dependencies - pure Python!
"""

import math
import random
import colorsys


# ─── COLOR CONVERSION ─────────────────────────────────────────────────────────

def hex_to_rgb(hex_str):
    """Convert HEX color string to RGB tuple.

    Args:
        hex_str: Color hex like '#FF5733' or 'FF5733'

    Returns:
        Tuple (R, G, B) with values 0-255
    """
    hex_str = hex_str.lstrip('#')
    if len(hex_str) == 3:
        hex_str = ''.join(c * 2 for c in hex_str)
    return tuple(int(hex_str[i:i+2], 16) for i in (0, 2, 4))


def rgb_to_hex(r, g, b):
    """Convert RGB values to HEX string.

    Args:
        r, g, b: Values 0-255

    Returns:
        HEX string like '#FF5733'
    """
    r = max(0, min(255, int(r)))
    g = max(0, min(255, int(g)))
    b = max(0, min(255, int(b)))
    return f'#{r:02X}{g:02X}{b:02X}'


def rgb_to_hsl(r, g, b):
    """Convert RGB to HSL.

    Returns:
        Tuple (H: 0-360, S: 0-100, L: 0-100)
    """
    r, g, b = r / 255.0, g / 255.0, b / 255.0
    cmax = max(r, g, b)
    cmin = min(r, g, b)
    delta = cmax - cmin
    l = (cmax + cmin) / 2

    if delta == 0:
        h = 0
        s = 0
    else:
        s = delta / (1 - abs(2 * l - 1)) if (1 - abs(2 * l - 1)) != 0 else 0
        if cmax == r:
            h = 60 * (((g - b) / delta) % 6)
        elif cmax == g:
            h = 60 * (((b - r) / delta) + 2)
        else:
            h = 60 * (((r - g) / delta) + 4)

    return (round(h), round(s * 100, 1), round(l * 100, 1))


def hsl_to_rgb(h, s, l):
    """Convert HSL to RGB.

    Args:
        h: Hue 0-360, s: Saturation 0-100, l: Lightness 0-100

    Returns:
        Tuple (R, G, B) with values 0-255
    """
    h = h % 360
    s = s / 100.0
    l = l / 100.0
    c = (1 - abs(2 * l - 1)) * s
    x = c * (1 - abs((h / 60) % 2 - 1))
    m = l - c / 2

    if h < 60:
        r1, g1, b1 = c, x, 0
    elif h < 120:
        r1, g1, b1 = x, c, 0
    elif h < 180:
        r1, g1, b1 = 0, c, x
    elif h < 240:
        r1, g1, b1 = 0, x, c
    elif h < 300:
        r1, g1, b1 = x, 0, c
    else:
        r1, g1, b1 = c, 0, x

    return (round((r1 + m) * 255), round((g1 + m) * 255), round((b1 + m) * 255))


def rgb_to_cmyk(r, g, b):
    """Convert RGB to CMYK.

    Returns:
        Tuple (C, M, Y, K) all in range 0-100
    """
    r, g, b = r / 255.0, g / 255.0, b / 255.0
    k = 1 - max(r, g, b)
    if k == 1:
        return (0, 0, 0, 100)
    c = (1 - r - k) / (1 - k)
    m = (1 - g - k) / (1 - k)
    y = (1 - b - k) / (1 - k)
    return (round(c * 100, 1), round(m * 100, 1), round(y * 100, 1), round(k * 100, 1))


def cmyk_to_rgb(c, m, y, k):
    """Convert CMYK to RGB."""
    c, m, y, k = c / 100.0, m / 100.0, y / 100.0, k / 100.0
    r = 255 * (1 - c) * (1 - k)
    g = 255 * (1 - m) * (1 - k)
    b = 255 * (1 - y) * (1 - k)
    return (round(r), round(g), round(b))


def rgb_to_hsv(r, g, b):
    """Convert RGB to HSV.

    Returns:
        Tuple (H: 0-360, S: 0-100, V: 0-100)
    """
    r, g, b = r / 255.0, g / 255.0, b / 255.0
    cmax = max(r, g, b)
    cmin = min(r, g, b)
    delta = cmax - cmin

    if delta == 0:
        h = 0
    elif cmax == r:
        h = 60 * (((g - b) / delta) % 6)
    elif cmax == g:
        h = 60 * (((b - r) / delta) + 2)
    else:
        h = 60 * (((r - g) / delta) + 4)

    s = 0 if cmax == 0 else (delta / cmax) * 100
    v = cmax * 100
    return (round(h), round(s, 1), round(v, 1))


def rgb_to_xyz(r, g, b):
    """Convert RGB to CIE XYZ color space."""
    r, g, b = r / 255.0, g / 255.0, b / 255.0
    # Linearize (sRGB gamma correction)
    def linearize(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = linearize(r), linearize(g), linearize(b)
    # Matrix multiplication
    x = 0.4124564 * r + 0.3575761 * g + 0.1804375 * b
    y = 0.2126729 * r + 0.7151522 * g + 0.0721750 * b
    z = 0.0193339 * r + 0.1191920 * g + 0.9503041 * b
    return (round(x, 4), round(y, 4), round(z, 4))


def rgb_to_temperature(r, g, b):
    """Estimate correlated color temperature in Kelvin from RGB.

    Uses Tanner Helland's algorithm for approximation.

    Returns:
        Estimated temperature in Kelvin
    """
    r, g, b = r / 255.0, g / 255.0, b / 255.0

    # Assume illumination first
    if r <= b:
        temp = 6620 * math.log(0.9922 * b / max(r, 0.001) + 0.2)
    else:
        temp = 3300 * math.log(max(r, 0.001) / max(g, 0.001) + 0.2)
        if temp < 1000:
            temp = 1000

    return round(max(1000, min(40000, temp)))


def temperature_to_rgb(kelvin):
    """Convert color temperature (Kelvin) to approximate RGB.

    Based on Tanner Helland's algorithm.
    """
    temp = kelvin / 100.0

    # Red
    if temp <= 66:
        r = 255
    else:
        r = temp - 60
        r = 329.698727446 * (r ** -0.1332047592)
        r = max(0, min(255, r))

    # Green
    if temp <= 66:
        g = 99.4708025861 * math.log(temp) - 161.1195681661
        g = max(0, min(255, g))
    else:
        g = temp - 60
        g = 288.1221695283 * (g ** -0.0755148492)
        g = max(0, min(255, g))

    # Blue
    if temp >= 66:
        b = 255
    elif temp <= 19:
        b = 0
    else:
        b = temp - 10
        b = 138.5177312231 * math.log(b) - 305.0447927307
        b = max(0, min(255, b))

    return (int(r), int(g), int(b))


# ─── COLOR MANIPULATION ──────────────────────────────────────────────────────

def blend_colors(color1, color2, ratio=0.5):
    """Linearly blend two RGB colors.

    Args:
        color1, color2: RGB tuples
        ratio: 0.0 = color1, 1.0 = color2

    Returns:
        Blended RGB tuple
    """
    ratio = max(0, min(1, ratio))
    return tuple(round(c1 + (c2 - c1) * ratio) for c1, c2 in zip(color1, color2))


def lighten(color, amount=20):
    """Lighten an RGB color by increasing RGB values.

    Args:
        color: RGB tuple
        amount: Percentage to lighten (0-100)

    Returns:
        Lightened RGB tuple
    """
    h, s, l = rgb_to_hsl(*color)
    l = min(100, l + amount)
    return hsl_to_rgb(h, s, l)


def darken(color, amount=20):
    """Darken an RGB color by decreasing RGB values.

    Args:
        color: RGB tuple
        amount: Percentage to darken (0-100)

    Returns:
        Darkened RGB tuple
    """
    h, s, l = rgb_to_hsl(*color)
    l = max(0, l - amount)
    return hsl_to_rgb(h, s, l)


def saturate(color, amount=20):
    """Increase saturation of a color."""
    h, s, l = rgb_to_hsl(*color)
    s = min(100, s + amount)
    return hsl_to_rgb(h, s, l)


def desaturate(color, amount=20):
    """Decrease saturation of a color (move toward gray)."""
    h, s, l = rgb_to_hsl(*color)
    s = max(0, s - amount)
    return hsl_to_rgb(h, s, l)


def complement(color):
    """Get the complementary (opposite) color on the color wheel."""
    h, s, l = rgb_to_hsl(*color)
    return hsl_to_rgb((h + 180) % 360, s, l)


def invert(color):
    """Invert a color (negative)."""
    return (255 - color[0], 255 - color[1], 255 - color[2])


def grayscale(color):
    """Convert a color to grayscale using luminosity method."""
    gray = round(0.299 * color[0] + 0.587 * color[1] + 0.114 * color[2])
    return (gray, gray, gray)


# ─── PALETTE GENERATION ──────────────────────────────────────────────────────

def complementary_palette(base_color):
    """Generate a complementary color palette.

    Returns list of 5 colors: base, light, dark, complement, complement variant.
    """
    h, s, l = rgb_to_hsl(*base_color)
    comp = hsl_to_rgb((h + 180) % 360, s, l)
    comp_variant = hsl_to_rgb((h + 180) % 360, max(0, s - 20), min(100, l + 15))
    return [base_color, lighten(base_color, 20), darken(base_color, 20), comp, comp_variant]


def analogous_palette(base_color, angle=30):
    """Generate an analogous color palette.

    Args:
        base_color: RGB tuple
        angle: Degrees between colors on the color wheel (default 30)

    Returns:
        List of 5 colors
    """
    h, s, l = rgb_to_hsl(*base_color)
    colors = []
    for offset in [-2 * angle, -angle, 0, angle, 2 * angle]:
        colors.append(hsl_to_rgb((h + offset) % 360, s, l))
    return colors


def triadic_palette(base_color):
    """Generate a triadic color palette (3 equidistant colors + variations).

    Returns list of 6 colors.
    """
    h, s, l = rgb_to_hsl(*base_color)
    colors = []
    for offset in [0, 120, 240]:
        colors.append(hsl_to_rgb((h + offset) % 360, s, l))
        colors.append(hsl_to_rgb((h + offset) % 360, max(0, s - 15), min(100, l + 10)))
    return colors


def tetradic_palette(base_color):
    """Generate a tetradic (rectangle) color palette.

    Returns list of 4 colors.
    """
    h, s, l = rgb_to_hsl(*base_color)
    return [
        hsl_to_rgb(h % 360, s, l),
        hsl_to_rgb((h + 90) % 360, s, l),
        hsl_to_rgb((h + 180) % 360, s, l),
        hsl_to_rgb((h + 270) % 360, s, l),
    ]


def monochromatic_palette(base_color, steps=5):
    """Generate a monochromatic palette (same hue, different lightness).

    Returns list of `steps` colors from dark to light.
    """
    h, s, l = rgb_to_hsl(*base_color)
    colors = []
    for i in range(steps):
        new_l = 15 + (70 / (steps - 1)) * i if steps > 1 else 50
        colors.append(hsl_to_rgb(h, s, new_l))
    return colors


def random_palette(scheme=None, n=5):
    """Generate a random color palette.

    Args:
        scheme: One of None, 'warm', 'cool', 'pastel', 'vibrant', 'earthy'
        n: Number of colors

    Returns:
        List of RGB tuples
    """
    random.seed()
    palettes = []

    for _ in range(n):
        if scheme == 'warm':
            h = random.uniform(0, 60) if random.random() > 0.3 else random.uniform(330, 360)
            s = random.uniform(50, 90)
            l = random.uniform(40, 65)
        elif scheme == 'cool':
            h = random.uniform(180, 270)
            s = random.uniform(40, 80)
            l = random.uniform(35, 65)
        elif scheme == 'pastel':
            h = random.uniform(0, 360)
            s = random.uniform(40, 70)
            l = random.uniform(70, 88)
        elif scheme == 'vibrant':
            h = random.uniform(0, 360)
            s = random.uniform(70, 100)
            l = random.uniform(45, 55)
        elif scheme == 'earthy':
            h = random.uniform(20, 50)
            s = random.uniform(30, 60)
            l = random.uniform(25, 55)
        else:
            h = random.uniform(0, 360)
            s = random.uniform(40, 90)
            l = random.uniform(30, 70)

        palettes.append(hsl_to_rgb(h, s, l))

    return palettes


# ─── GRADIENT GENERATION ─────────────────────────────────────────────────────

def generate_gradient(color1, color2, steps=10):
    """Generate a linear gradient between two colors.

    Args:
        color1, color2: RGB tuples
        steps: Number of intermediate colors

    Returns:
        List of RGB tuples from color1 to color2
    """
    return [blend_colors(color1, color2, i / (steps - 1)) for i in range(steps)]


def multi_stop_gradient(colors, steps_per_segment=5):
    """Generate a gradient with multiple color stops.

    Args:
        colors: List of RGB tuples (color stops)
        steps_per_segment: Colors between each pair of stops

    Returns:
        List of RGB tuples
    """
    if len(colors) < 2:
        return colors[:]
    result = []
    for i in range(len(colors) - 1):
        segment = generate_gradient(colors[i], colors[i + 1], steps_per_segment)
        if i > 0:
            segment = segment[1:]  # avoid duplicate points
        result.extend(segment)
    return result


def rainbow_gradient(steps=12):
    """Generate a rainbow gradient across the full hue spectrum."""
    colors = []
    for i in range(steps):
        h = (360 / steps) * i
        colors.append(hsl_to_rgb(h, 80, 55))
    return colors


# ─── CONTRAST & ACCESSIBILITY ────────────────────────────────────────────────

def relative_luminance(r, g, b):
    """Calculate WCAG relative luminance of a color.

    Args:
        r, g, b: Values 0-255

    Returns:
        Luminance value between 0 and 1
    """
    def channel_lum(c):
        c = c / 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * channel_lum(r) + 0.7152 * channel_lum(g) + 0.0722 * channel_lum(b)


def contrast_ratio(color1, color2):
    """Calculate WCAG contrast ratio between two colors.

    Args:
        color1, color2: RGB tuples

    Returns:
        Contrast ratio (1:1 to 21:1)
    """
    l1 = relative_luminance(*color1)
    l2 = relative_luminance(*color2)
    lighter = max(l1, l2)
    darker = min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)


def wcag_rating(ratio):
    """Get WCAG accessibility rating for a contrast ratio.

    Args:
        ratio: Contrast ratio

    Returns:
        Dict with AA and AAA pass/fail for normal and large text
    """
    return {
        "ratio": round(ratio, 2),
        "AA_normal": "PASS" if ratio >= 4.5 else "FAIL",
        "AA_large": "PASS" if ratio >= 3.0 else "FAIL",
        "AAA_normal": "PASS" if ratio >= 7.0 else "FAIL",
        "AAA_large": "PASS" if ratio >= 4.5 else "FAIL",
    }


# ─── ASCII RENDERING ──────────────────────────────────────────────────────────

def render_color_block(color, width=20):
    """Render a color as an ASCII block with shade representation.

    Uses characters of different 'density' to simulate brightness.
    """
    r, g, b = color
    gray = 0.299 * r + 0.587 * g + 0.114 * b
    normalized = gray / 255.0

    shade_chars = "@%#*+=-:. "
    char_idx = int((1 - normalized) * (len(shade_chars) - 1))
    char_idx = max(0, min(len(shade_chars) - 1, char_idx))
    fill_char = shade_chars[char_idx]

    hex_color = rgb_to_hex(r, g, b)
    label = f"{hex_color} {color}"

    top = "+" + "-" * (width + 2) + "+"
    fill = "|" + " " + fill_char * width + " " + "|"
    bottom = "+" + "-" * (width + 2) + "+"

    return [top, fill, bottom, f"  {label}"]


def render_palette_ascii(colors, label="Palette"):
    """Render a color palette as ASCII blocks.

    Args:
        colors: List of RGB tuples
        label: Title for the palette

    Returns:
        List of strings forming the ASCII palette display
    """
    block_width = 12
    blocks = [render_color_block(c, block_width) for c in colors]

    if not blocks:
        return [f"  {label}: (empty)"]

    lines = []
    lines.append(f"\n  {label} ({len(colors)} colors):")
    lines.append("")

    num_blocks = len(blocks)
    for row_idx in range(4):  # 4 lines per block (top, fill, bottom, label)
        line_parts = []
        for block in blocks:
            if row_idx < len(block):
                line_parts.append(block[row_idx])
        lines.append("  " + "  ".join(line_parts))

    return lines


def render_gradient_ascii(colors, width=60, height=5):
    """Render a gradient as an ASCII art strip.

    Uses different character densities to represent color brightness.
    """
    shade_chars = "@%#*+=-:. "
    if not colors:
        return ["  (empty gradient)"]

    # Map colors to shade characters
    strips = []
    for color in colors:
        r, g, b = color
        gray = 0.299 * r + 0.587 * g + 0.114 * b
        normalized = gray / 255.0
        idx = int((1 - normalized) * (len(shade_chars) - 1))
        idx = max(0, min(len(shade_chars) - 1, idx))
        strips.append(shade_chars[idx])

    # Create the gradient strip by repeating characters to fill width
    chars_per_color = max(1, width // len(colors))
    full_strip = ""
    for ch in strips:
        full_strip += ch * chars_per_color
    full_strip = full_strip[:width].ljust(width)

    lines = [f"  +{'-' * (width + 2)}+"]
    for _ in range(height):
        lines.append(f"  | {full_strip} |")
    lines.append(f"  +{'-' * (width + 2)}+")

    return lines


def full_color_info(color):
    """Get comprehensive color information in all formats.

    Args:
        color: RGB tuple

    Returns:
        Dict with all color representations and properties
    """
    r, g, b = color
    hsl = rgb_to_hsl(r, g, b)
    hsv = rgb_to_hsv(r, g, b)
    cmyk = rgb_to_cmyk(r, g, b)
    xyz = rgb_to_xyz(r, g, b)
    kelvin = rgb_to_temperature(r, g, b)
    lum = relative_luminance(r, g, b)

    return {
        "HEX": rgb_to_hex(r, g, b),
        "RGB": color,
        "HSL": hsl,
        "HSV": hsv,
        "CMYK": cmyk,
        "XYZ": xyz,
        "Temperature_K": kelvin,
        "Luminance": round(lum, 4),
        "Complement": complement(color),
        "Inverse": invert(color),
        "Grayscale": grayscale(color),
    }


def get_color_name(r, g, b):
    """Attempt to give a human-readable name to an RGB color.

    Uses a simplified nearest-match approach with 30+ named colors.

    Returns:
        Best matching color name string
    """
    named_colors = {
        "Red": (255, 0, 0), "Crimson": (220, 20, 60), "Fire Brick": (178, 34, 34),
        "Dark Red": (139, 0, 0), "Tomato": (255, 99, 71), "Coral": (255, 127, 80),
        "Orange": (255, 165, 0), "Gold": (255, 215, 0), "Yellow": (255, 255, 0),
        "Lemon": (255, 247, 0), "Lime": (0, 255, 0), "Green": (0, 128, 0),
        "Dark Green": (0, 100, 0), "Spring Green": (0, 255, 127),
        "Teal": (0, 128, 128), "Cyan": (0, 255, 255), "Sky Blue": (135, 206, 235),
        "Blue": (0, 0, 255), "Navy": (0, 0, 128), "Royal Blue": (65, 105, 225),
        "Indigo": (75, 0, 130), "Purple": (128, 0, 128), "Violet": (238, 130, 238),
        "Magenta": (255, 0, 255), "Pink": (255, 192, 203), "Hot Pink": (255, 105, 180),
        "Deep Pink": (255, 20, 147), "White": (255, 255, 255), "Silver": (192, 192, 192),
        "Gray": (128, 128, 128), "Dim Gray": (105, 105, 105),
        "Dark Gray": (64, 64, 64), "Black": (0, 0, 0),
        "Brown": (139, 69, 19), "Saddle Brown": (139, 69, 19),
        "Chocolate": (210, 105, 30), "Maroon": (128, 0, 0),
        "Olive": (128, 128, 0), "Khaki": (240, 230, 140),
        "Beige": (245, 245, 220), "Ivory": (255, 255, 240),
        "Lavender": (230, 230, 250), "Mint": (189, 252, 201),
        "Peach": (255, 218, 185), "Salmon": (250, 128, 114),
    }

    best_name = "Unknown"
    best_dist = float('inf')

    for name, (nr, ng, nb) in named_colors.items():
        dist = (r - nr) ** 2 + (g - ng) ** 2 + (b - nb) ** 2
        if dist < best_dist:
            best_dist = dist
            best_name = name

    return best_name


def demo():
    """Run comprehensive color tool demonstrations."""
    print("=" * 65)
    print("  COLOR BLENDER & PALETTE TOOL")
    print("  Convert, blend, generate palettes, check contrast & more!")
    print("=" * 65)

    # 1. Full Color Info
    print("\n[1] COMPREHENSIVE COLOR ANALYSIS")
    test_colors = [(255, 87, 51), (46, 139, 87), (65, 105, 225), (255, 215, 0)]
    for color in test_colors:
        info = full_color_info(color)
        name = get_color_name(*color)
        print(f"\n  Color: {name} {info['HEX']}")
        for k, v in info.items():
            print(f"    {k:>15}: {v}")

    # 2. Palette Generation
    print("\n\n[2] PALETTE GENERATION")
    base = (220, 50, 50)
    name = get_color_name(*base)
    print(f"  Base color: {name} {rgb_to_hex(*base)}")

    for func, label in [
        (complementary_palette, "Complementary"),
        (analogous_palette, "Analogous"),
        (triadic_palette, "Triadic"),
        (tetradic_palette, "Tetradic"),
        (monochromatic_palette, "Monochromatic"),
    ]:
        colors = func(base)
        lines = render_palette_ascii(colors, f"{label} Palette")
        print("\n" + "\n".join(lines))

    # 3. Random Palettes
    print("\n\n[3] RANDOM PALETTES")
    for scheme in ['warm', 'cool', 'pastel', 'vibrant', 'earthy']:
        colors = random_palette(scheme=scheme, n=5)
        lines = render_palette_ascii(colors, f"Random {scheme.title()}")
        print("\n" + "\n".join(lines))

    # 4. Gradients
    print("\n\n[4] GRADIENTS")
    grad = generate_gradient((255, 0, 0), (0, 0, 255), steps=15)
    lines = render_gradient_ascii(grad, width=60, height=3)
    print("\n  Red to Blue gradient:")
    print("\n".join(lines))

    rainbow = rainbow_gradient(12)
    lines = render_gradient_ascii(rainbow, width=60, height=3)
    print("\n  Rainbow gradient:")
    print("\n".join(lines))

    multi = multi_stop_gradient([(255, 0, 0), (255, 255, 0), (0, 255, 0), (0, 0, 255), (128, 0, 128)], 6)
    lines = render_gradient_ascii(multi, width=60, height=3)
    print("\n  Multi-stop gradient:")
    print("\n".join(lines))

    # 5. Contrast & Accessibility
    print("\n\n[5] CONTRAST & ACCESSIBILITY (WCAG)")
    fg_bg_pairs = [
        ((0, 0, 0), (255, 255, 255), "Black on White"),
        ((255, 255, 255), (0, 0, 139), "White on Navy"),
        ((255, 255, 255), (139, 69, 19), "White on Brown"),
        ((128, 128, 128), (192, 192, 192), "Gray on Silver"),
        ((255, 0, 0), (0, 255, 0), "Red on Green"),
        ((0, 0, 0), (255, 215, 0), "Black on Gold"),
    ]
    print(f"\n  {'Pair':>20} | {'Ratio':>7} | {'AA Norm':>8} | {'AA Large':>8} | {'AAA Norm':>9} | {'AAA Large':>9}")
    print(f"  {'-'*20} | {'-'*7} | {'-'*8} | {'-'*8} | {'-'*9} | {'-'*9}")
    for fg, bg, name in fg_bg_pairs:
        ratio = contrast_ratio(fg, bg)
        rating = wcag_rating(ratio)
        print(f"  {name:>20} | {rating['ratio']:>7.2f} | {rating['AA_normal']:>8} | {rating['AA_large']:>8} | {rating['AAA_normal']:>9} | {rating['AAA_large']:>9}")

    # 6. Color Temperature
    print("\n\n[6] COLOR TEMPERATURE (Kelvin)")
    print(f"  {'Kelvin':>8} | {'HEX':>9} | {'RGB':>18} | {'Description'}")
    print(f"  {'-'*8} | {'-'*9} | {'-'*18} | {'-'*20}")
    temps = [(1000, "Candlelight"), (2700, "Incandescent"), (4000, "Warm White"),
             (5000, "Horizon/Daylight"), (6500, "Noon Daylight"),
             (10000, "Overcast Sky"), (20000, "Blue Sky")]
    for k, desc in temps:
        rgb = temperature_to_rgb(k)
        hex_c = rgb_to_hex(*rgb)
        print(f"  {k:>8} | {hex_c:>9} | {str(rgb):>18} | {desc}")

    print("\n" + "=" * 65)
    print("  All color operations completed successfully!")
    print("=" * 65)


if __name__ == "__main__":
    demo()
