"""Generate the neofetch card from profile.json."""
from common import ROOT, GREEN, MUTED, FG, frame, text, static, save_svg, config, reveal


def main():
    cfg = config()
    parts = frame(490, 420, "neofetch --profile", cfg["name"] + ". " + ". ".join(" ".join(r) for r in cfg["rows"]))
    parts += [text(24, 82, cfg["name"], 22), text(24, 106, cfg["tagline"], 11, MUTED),
              text(24, 133, f'{cfg["username"]}@github', 13, GREEN),
              text(24, 150, "--------------------------------------", 12, MUTED)]
    for i, (key, value) in enumerate(cfg["rows"]):
        if len(key) > 10 or len(value) > 37:
            raise ValueError("Card row too long; split the value into a continuation row.")
        y = 179 + i * 21
        parts.append(f'<g opacity="{1 if static() else 0}">')
        parts += [reveal(.25 + i * .13), text(24, y, key, 12, GREEN), text(112, y, value, 12)]
        if not static():
            parts.append(f'<animateTransform attributeName="transform" type="translate" from="0 5" to="0 0" dur=".32s" begin="{.25+i*.13:.2f}s" fill="freeze"/>')
        parts.append('</g>')
    for i, color in enumerate(["#161b22", "#24342a", "#0e4429", "#006d32", "#26a641", "#39d353", "#7ee787", "#d2d9e3"]):
        parts.append(f'<rect x="{24+i*24}" y="386" width="24" height="10" fill="{color}"/>')
    parts.append(text(466, 396, "~ $", 12, MUTED, 'text-anchor="end"'))
    save_svg(ROOT / "info-card.svg", parts)


if __name__ == "__main__":
    main()
