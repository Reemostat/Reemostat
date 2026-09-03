"""Regenerate the README and portable animation preview from profile.json."""
from html import escape
from common import ROOT, config


def main():
    c = config()
    username = escape(c['username'])
    name = escape(c['name'])
    readme = f'''<div align="center">

<h3><code>{username.lower()}@github ~ $ ./contributions.sh</code></h3>
<img src="./contrib-heatmap.svg" width="860" alt="{username}'s contribution calendar and streaks" />

<br><br>

<h3><code>{username.lower()}@github ~ $ whoami</code></h3>
<table>
  <tr>
    <td valign="top"><img src="./rishit-ascii.svg" width="370" alt="ASCII identity artwork for {name}" /></td>
    <td valign="top"><img src="./info-card.svg" width="490" alt="{name} — MS Data Science at NYU; ML, reinforcement learning, and quantitative research" /></td>
  </tr>
</table>

<br>

<code>learning systems. building agents. exploring markets.</code>

<br><br>

<a href="https://github.com/{username}?tab=repositories">[ explore repositories ]</a>

<br><br>

<sub>Terminal profile inspired by <a href="https://github.com/AVIVASHISHTA29/AVIVASHISHTA29">Avi Vashishta</a>.</sub>

</div>
'''
    (ROOT / 'README.md').write_text(readme)
    preview = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{name} — profile preview</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;background:#080b10;color:#d2d9e3;font:14px ui-monospace,monospace;padding:44px 20px}}main{{max-width:884px;margin:auto}}header{{display:flex;justify-content:space-between;align-items:center;margin:0 12px 30px;color:#8490a0;font-size:11px;letter-spacing:.06em}}header b{{color:#7ee787}}h3{{font-size:14px;font-weight:400;margin:28px 0 22px;color:#b8c4d2}}img{{display:block;max-width:100%;height:auto}}table{{border-collapse:collapse;table-layout:fixed;width:100%;margin:0 auto}}td{{padding:0;border:0}}td:first-child{{width:43%}}td:last-child{{width:57%}}a{{color:#7ee787;text-decoration:none}}sub{{font-size:10px;color:#8490a0}}code{{font-family:inherit}}.note{{color:#6e7b8d;font-size:11px;text-align:center;margin:28px 0 0}}
</style></head><body><main><header><b>R / M</b><span>GITHUB PROFILE / ANIMATED SVG</span></header>
{readme}
<p class="note">Local preview · refresh to replay animations</p></main></body></html>'''
    (ROOT / 'preview.html').write_text(preview)


if __name__ == '__main__':
    main()
