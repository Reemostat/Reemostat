# Animated GitHub profile

Prepared for **Reemostat / Rishit Maheshwari**. The three SVGs contain their own
animations and load directly from your repository. Open `preview.html` in your
browser and refresh to replay them.

## What is ready

- `README.md`: contribution calendar above a two-column terminal layout.
- `contrib-heatmap.svg`: actual public contribution counts, refreshed daily.
- `info-card.svg`: NYU, prior Veta internship, stack, and selected projects.
- `rishit-ascii.svg`: an animated ASCII portrait made from your current public GitHub avatar.
- `profile.json`: one place to edit your username and info-card content.
- `.github/workflows/update-profile-art.yml`: scheduled update at 06:17 UTC.

The included contribution snapshot is dated in the graph and JSON. It shows what
the public calendar exposes, not all activity across private or other accounts.
No contribution counts were invented. The 365-day window and streaks are computed
using UTC; a zero-count current day does not break yesterday's ongoing streak.
The longest streak is limited to this window. GitHub's contribution level controls
each cell's color; exact counts are retained in the JSON and SVG titles.

## Publish

Your profile repository must be public and named **Reemostat/Reemostat**.
If it already exists, use it and preserve any files you want to keep. Clone it,
copy this folder's contents into its root, review the diff, then commit and push.
Be sure to copy `.github` too; Finder hides dot folders by default.

For an existing repository, after copying the files:

```bash
git status
git diff
git add README.md SETUP.md profile.json preview.html rishit-ascii.svg info-card.svg contrib-heatmap.svg scripts data .github .gitignore
git commit -m "Add animated terminal profile"
git push
```

For a new repository with GitHub CLI installed and authenticated as Reemostat,
run these from the extracted folder after reviewing the files:

```bash
gh auth status
git init -b main
git add .
git commit -m "Add animated terminal profile"
gh repo create Reemostat/Reemostat --public --source=. --remote=origin --push
```

`gh repo create` is only for a repository that does not already exist. Nothing
in this package force-pushes, deletes remote files, or changes your GitHub login.

In the repository, open **Actions → Update profile art → Run workflow**.
If GitHub has disabled Actions, enable it first. The workflow requires repository
contents write permission; organization policy or protected branches can prevent
direct bot pushes. It targets `main`; update the workflow if your default branch
has another name. Scheduled runs use the default branch, can be delayed, and may
be disabled by GitHub after prolonged repository inactivity.

**No personal access token is needed.** Reading the public calendar is anonymous.
Committing the generated SVG uses the short-lived `GITHUB_TOKEN` that Actions
automatically provides; this is distinct from anonymous contribution fetching.
The daily job needs only Python's standard library and never installs portrait tools.

## Change your portrait

The included portrait uses the public avatar at
`https://avatars.githubusercontent.com/u/151069093?v=4`, retrieved September 3,
2026. Its background was removed with a manually traced contour and the image
was enhanced with CLAHE. The cutout is in `assets/github-avatar-cutout.png`.
To reproduce this portrait exactly, install Pillow and OpenCV and run:

```bash
pip install -r scripts/requirements-portrait.txt opencv-python-headless
python3 scripts/prep_photo.py assets/github-avatar-cutout.png --clahe
python3 scripts/make_ascii_svg.py
```

Use a clear, closely cropped head-and-shoulders photo, ideally with a light plain
background or transparency. These commands run locally, not in the daily job:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r scripts/requirements-portrait.txt
python scripts/prep_photo.py /absolute/path/to/your-photo.jpg
python scripts/make_ascii_svg.py
```

For a busy background or flat lighting, enable the blog's optional preparation:

```bash
pip install 'rembg[cpu]' opencv-python-headless
python scripts/prep_photo.py /absolute/path/to/your-photo.jpg --remove-bg --clahe
python scripts/make_ascii_svg.py
```

Background removal downloads its model on the first run. Review `preview.html`
and adjust the input crop if needed. Only the generated SVG needs to be committed;
the default source/prepped photo names are ignored by Git. The conversion uses
88 columns, a density ramp, and monochrome text; each row wipes once and freezes.

## Update the info card or username

Edit `profile.json`, then run:

```bash
python3 scripts/make_info_card.py
python3 scripts/make_readme.py
python3 scripts/fetch_contributions.py
python3 scripts/render_heatmap_svg.py
```

Keep card values short enough to fit (37 characters maximum). A blank key creates
a continuation row. The title/name fields should also stay short. Edit the generator
if you add more rows; the current card is sized for nine.

## Preview and validate

Open `preview.html` in a web browser. It is a local preview, with no JavaScript or
external services. GitHub adds its own table spacing, so the layout is approximate.
Browser preferences and image caching can affect animation playback and freshness.

To produce final static frames for image viewers that cannot animate SVG:

```bash
STATIC=1 python3 scripts/make_info_card.py
STATIC=1 python3 scripts/make_ascii_svg.py
STATIC=1 python3 scripts/render_heatmap_svg.py
```

Run the preparation step first if `source-prepped.png` is missing. Regenerate without `STATIC=1`
before committing if you want animation. The heatmap honors reduced-motion CSS.
For a completely static profile, commit all three static versions and set
`STATIC: "1"` in the workflow job's `env` too.

Run the focused data checks with:

```bash
python3 -m unittest discover -s tests -v
```

If GitHub changes its HTML or a network request fails, the fetcher fails without
overwriting the last successful JSON. The workflow then stops before committing.
It never fills missing data with invented zeroes.

## Attribution

Design concept inspired by [Avi Vashishta's profile](https://github.com/AVIVASHISHTA29/AVIVASHISHTA29)
and the article supplied with this request. These generators are a fresh
implementation, with personalized content and no reused portrait or contribution data.
