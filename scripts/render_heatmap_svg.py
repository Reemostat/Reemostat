"""Render exact public contribution counts into a self-contained animated SVG."""
import calendar
import json
from datetime import date, timedelta
from common import ROOT, GREEN, MUTED, frame, text, static, save_svg, config

PALETTE = ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"]


def main():
    data = json.loads((ROOT / "data/contributions.json").read_text())
    if data["username"].lower() != config()["username"].lower():
        raise ValueError("Contribution data belongs to a different username; fetch again.")
    end = date.fromisoformat(data["as_of"])
    start = date.fromisoformat(data["period_start"])
    origin = start - timedelta(days=(start.weekday() + 1) % 7)
    parts = frame(860, 270, "activity.log", f"Public GitHub contributions for {data['username']}. Snapshot {end}.")
    if not static():
        parts.append('<style>@keyframes enter{from{opacity:0;transform:translateY(-5px)}to{opacity:1;transform:translateY(0)}}.day{animation:enter .3s ease-out both}@media(prefers-reduced-motion:reduce){.day{animation:none}}</style>')
    parts += [text(24, 72, f"{data['stats']['total']:,}", 23, GREEN),
              text(128, 72, "contributions / last 365 days", 11),
              text(836, 70, f"updated {end}", 10, MUTED, 'text-anchor="end"')]
    x0, y0, pitch, size = 49, 106, 14.6, 11.2
    months = set()
    for d in data["days"]:
        day = date.fromisoformat(d["date"])
        delta = (day - origin).days
        col, row = divmod(delta, 7)
        x, y = x0 + col * pitch, y0 + row * pitch
        key = (day.year, day.month)
        if key not in months:
            months.add(key)
            # Omit short partial first month to prevent adjacent labels colliding.
            if day.day <= 7:
                parts.append(text(round(x, 2), 96, calendar.month_abbr[day.month], 9, MUTED))
        delay = .15 + col * .017 + row * .035
        anim = '' if static() else f' class="day" style="animation-delay:{delay:.3f}s"'
        parts.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{size}" height="{size}" rx="2.6" fill="{PALETTE[d["level"]]}"{anim}><title>{d["count"]:,} contributions on {day}</title></rect>')
    for row, name in [(1, "Mon"), (3, "Wed"), (5, "Fri")]:
        parts.append(text(17, y0 + row * pitch + 9, name, 8, MUTED))
    stats = data["stats"]
    parts += [text(24, 238, f"streak {stats['current_streak']}d", 11, GREEN),
              text(158, 238, f"longest {stats['longest_streak']}d", 11),
              text(305, 238, f"active {stats['active_days']}d", 11),
              text(670, 237, "Less", 9, MUTED)]
    for i, color in enumerate(PALETTE):
        parts.append(f'<rect x="{704+i*17}" y="228" width="11" height="11" rx="2" fill="{color}"/>')
    parts.append(text(793, 237, "More", 9, MUTED))
    save_svg(ROOT / "contrib-heatmap.svg", parts)


if __name__ == "__main__":
    main()
