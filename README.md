# Lulu's website

Plain HTML and CSS. No build step, no framework. Open `index.html` in a browser to see it.

```
index.html            the whole site, one page
assets/style.css      all the styling
assets/img/           pictures (painted photo, research sketches, JACS cover)
assets/fonts/         the two fonts used on the page
tools/oil_paint.py    turns a photo into the painted photo
tools/make_sketches.py  redraws the four research sketches
```

## Change the photo

```bash
python3 tools/oil_paint.py /path/to/photo.jpg assets/img/me.jpg --size 1400 --radius 4
```

## Put it online (GitHub Pages, free)

1. On github.com, create a new **public** repository named exactly `lll0606.github.io`.
2. In this folder, run:

   ```bash
   git init
   git add .
   git commit -m "First version of my website"
   git branch -M main
   git remote add origin https://github.com/lll0606/lll0606.github.io.git
   git push -u origin main
   ```

3. Wait a minute, then open https://lll0606.github.io

To update later, edit the HTML, then `git add . && git commit -m "update" && git push`.

## Things to update by hand

- **News**: add a new `<li>` at the top of the news list.
- **Papers**: add a new `<li>` under the right year in `index.html`, 
- **Last updated** date in the footer.
