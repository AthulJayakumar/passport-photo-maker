from PIL import Image


def make_4x6_sheet(photo_rgb: Image.Image, copies: int, dpi: int) -> Image.Image:
    sheet_w = int(round(6 * dpi))
    sheet_h = int(round(4 * dpi))
    sheet = Image.new("RGB", (sheet_w, sheet_h), (255, 255, 255))

    pw, ph = photo_rgb.size
    margin = int(round(0.1 * dpi))
    gap = int(round(0.1 * dpi))

    usable_w = sheet_w - 2 * margin
    usable_h = sheet_h - 2 * margin

    cols = max(1, usable_w // (pw + gap))
    rows = max(1, usable_h // (ph + gap))
    max_slots = cols * rows
    copies = min(copies, max_slots)

    x0 = margin
    y0 = margin
    placed = 0
    for r in range(rows):
        for c in range(cols):
            if placed >= copies:
                break
            x = x0 + c * (pw + gap)
            y = y0 + r * (ph + gap)
            if x + pw <= sheet_w - margin and y + ph <= sheet_h - margin:
                sheet.paste(photo_rgb, (x, y))
                placed += 1
        if placed >= copies:
            break

    return sheet
