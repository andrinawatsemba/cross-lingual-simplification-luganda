# Prepared pictures

These files are generated from `web/art-originals/` by:

```
python -m src.prepare_visuals
```

The originals folder is not in git (they are large). To change a picture:

1. Put the new picture in `web/art-originals/` with the same file name, e.g.
   `module-1-cover.png`.
2. Run the command above.
3. The prepared copy here is replaced. Keep the file name; the site points at it.

Details for each picture (role, size, alt text) live in `web/src/visuals.js`.
Do not edit files in this folder by hand: the next run overwrites them.
