"""Ocean-night icon for Clicker Heroes Editor."""

from PIL import Image, ImageDraw


def draw_icon(size: int) -> Image.Image:
    image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    margin = max(1, round(size * 0.06))
    radius = max(4, round(size * 0.22))
    draw.rounded_rectangle(
        (margin, margin, size - margin - 1, size - margin - 1),
        radius=radius,
        fill=(7, 22, 28, 255),
    )
    inset = max(2, round(size * 0.11))
    draw.rounded_rectangle(
        (inset, inset, size - inset - 1, size - inset - 1),
        radius=max(3, radius - 4),
        outline=(34, 184, 207, 255),
        width=max(1, size // 28),
    )
    scale = size / 256
    gem = [(128, 48), (188, 108), (128, 208), (68, 108)]
    draw.polygon([(x * scale, y * scale) for x, y in gem], fill=(94, 234, 212, 255))
    draw.line([(128 * scale, 48 * scale), (128 * scale, 208 * scale)], fill=(7, 22, 28, 255), width=max(2, size // 32))
    draw.line([(68 * scale, 108 * scale), (188 * scale, 108 * scale)], fill=(7, 22, 28, 255), width=max(2, size // 40))
    return image


def main() -> None:
    base = draw_icon(256)
    base.save("icon.png")
    base.save(
        "icon.ico",
        sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (256, 256)],
    )


if __name__ == "__main__":
    main()
