# BrioStave Manual · BrioStave 使用手册

The user manual for BrioStave, in Chinese and English.

BrioStave 的使用手册，中英文两种语言。

## Editing · 修改

Pages are HTML fragments in `src/zh` and `src/en`; the first line of each is a comment
holding its title and summary. `tools/build.py` wraps them in the shared layout and
writes the site to `docs/`, which GitHub Pages serves.

```sh
python3 tools/build.py      # needs only Python 3
open docs/index.html        # preview
```

The list of pages and their order is `NAV` in `tools/build.py`. A page that exists in
only one language shows as "being written" in the other. Every screenshot is taken on an
iPhone and on an iPad (`docs/img/<lang>/iphone` and `…/ipad`, same file name) and placed with
`<!-- shot: NAME | caption -->`; the switch in the header shows one or the other.
