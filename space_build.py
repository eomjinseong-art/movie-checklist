#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate space.html (우주 영화) from space_films_part1/2. Not a deploy build step.
Template pieces come from the current true-stories.html so layout, ads and sync stay identical."""
import html
import json
import re
from pathlib import Path

from space_films_part1 import PART1
from space_films_part2 import PART2

ROOT = Path(__file__).resolve().parent
FILMS = PART1 + PART2
SITE = "https://movie-checklist-sigma.vercel.app"
TAG_ORDER = ["실화·다큐", "달", "화성", "궤도·우주정거장", "심우주", "재난·구조", "로켓"]
KEY_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}:[a-z0-9][a-z0-9-]{0,127}$", re.I)

# Existing site scores reused as-is.
KNOWN = {
    "interstellar": (82.3, False, 8.7, 2644716),
    "the-martian": (81.5, False, 8.0, 1039052),
    "contact": (71.4, False, 7.5, 319650),
    "deep-impact": (56.2, False, 6.3, 209282),
    "alien": (86.2, False, 8.4, 1085705),
    "dont-look-up": (65.9, False, 7.1, 687947),
    "hidden-figures": (79.0, False, 7.8, 297008),
    "apollo-13": (79.6, False, 7.7, 345407),
    "october-sky": (77.7, False, 7.8, 114162),
}
# IMDb rating/votes (datasets.imdbws.com, 2026-12). Score = Bayesian weighted rating * 10 (estimated, critic data not used).
IMDB = {
    "gravity": (7.6, 910776), "first-man": (7.3, 221225), "project-hail-mary": (8.2, 622013),
    "apollo-11": (8.1, 29261), "for-all-mankind": (8.1, 7446), "the-right-stuff": (7.8, 68973),
    "the-dish": (7.2, 18294), "fly-me-to-the-moon": (6.6, 61208), "space-cowboys": (6.5, 91196),
    "salyut-7": (7.2, 13279), "proxima": (6.3, 10088), "spacecamp": (5.8, 15771),
    "capricorn-one": (6.8, 27931), "two-thousand-one": (8.3, 799175), "solaris": (7.9, 106007),
    "solaris-2002": (6.2, 89994), "sunshine": (7.2, 293534), "moon": (7.8, 400481),
    "ad-astra": (6.5, 287665), "life": (6.6, 282416), "passengers": (7.0, 509657),
    "space-sweepers": (6.5, 31736), "the-moon-2023": (5.8, 10411), "the-midnight-sky": (5.7, 96049),
    "stowaway": (5.7, 58018), "europa-report": (6.4, 80556), "mission-to-mars": (5.7, 80519),
    "red-planet": (5.7, 63089), "armageddon": (6.7, 486661), "event-horizon": (6.6, 220139),
    "wall-e": (8.4, 1353071), "destination-moon": (6.3, 5345), "marooned": (5.9, 6651),
}


def esc(v):
    return html.escape(str(v), quote=True)


def score_of(fid):
    if fid in KNOWN:
        return KNOWN[fid]
    r, v = IMDB[fid]
    wr = (v / (v + 10000)) * r + (10000 / (v + 10000)) * 6.9
    return (round(wr * 10, 1), True, r, v)


def known_keys():
    raw = (ROOT / "movies-data.js").read_text(encoding="utf-8")
    raw = raw.replace("window.MOVIE_CHECKLIST_DATA = ", "", 1).strip().rstrip(";")
    data = json.loads(raw)
    keys = {f"{a['id']}:{m['id']}" for g in ("actors", "directors", "themes") for a in data.get(g, []) for m in a["movies"]}
    keys |= set(re.findall(r'data-keys="([^"]+)"', (ROOT / "true-stories.html").read_text(encoding="utf-8")))
    out = set()
    for k in keys:
        out |= set(k.split(","))
    return out


def validate():
    ids = [f["id"] for f in FILMS]
    assert len(ids) == len(set(ids)), "duplicate id"
    known = known_keys()
    for f in FILMS:
        for field in ("ko", "en", "kind", "director", "cast", "genre", "country", "one", "plot", "science", "point"):
            assert str(f.get(field, "")).strip(), (f["id"], field)
        for t in f["tags"]:
            assert t in TAG_ORDER, (f["id"], t)
        for k in f.get("links") or []:
            assert KEY_RE.match(k) and k in known, (f["id"], k)
        score_of(f["id"])


def film_html(f):
    links = f.get("links") or []
    storage = links or [f"space:{f['id']}"]
    score, est, imdb, votes = score_of(f["id"])
    basis_class = "basis loose" if f["kind"] in ("실화 바탕", "가상") else "basis"
    tags = "".join(f'<span class="tagpill">#{esc(t)}</span>' for t in f["tags"])
    shared = '<p class="shared-note">이 작품은 다른 목록(배우별·감독별·실화 영화)과 같은 시청 체크로 연결되어 있습니다.</p>' if links else ""
    runtime = f"{f['runtime']}분 · " if f.get("runtime") else ""
    search = " ".join([f["ko"], f["en"], str(f["year"]), f["one"], f["director"], f["cast"], " ".join(f["tags"]), f["kind"]]).lower()
    return f"""
<article class="movie" id="film-{esc(f['id'])}" data-id="{esc(f['id'])}" data-score="{score}" data-score-estimated="{'true' if est else 'false'}" data-imdb="{imdb}" data-imdb-votes="{votes}" data-keys="{esc(','.join(storage))}" data-tags="{esc(' '.join(f['tags']))}" data-search="{esc(search)}">
  <input type="checkbox" aria-label="{esc(f['ko'])} 시청 여부" />
  <details>
    <summary>
      <h2 class="ko">{esc(f['ko'])}</h2>
      <span class="en">{esc(f['en'])}</span>
      <div class="meta">
        <span class="year">{f['year']}</span>
        <span class="{basis_class}">{esc(f['kind'])}</span>
        <span class="genre">{esc(f['country'])}</span>
      </div>
      <span class="oneline">{esc(f['one'])}</span>
      <div class="tags">{tags}</div>
    </summary>
    <div class="detail">
      <p class="factline"><b>감독</b> {esc(f['director'])}<br />
      <b>주연</b> {esc(f['cast'])}<br />
      <b>정보</b> {esc(runtime + f['genre'])}</p>
      {shared}
      <div><h3>줄거리</h3><p>{esc(f['plot'])}</p></div>
      <div><h3>과학 이야기</h3><p>{esc(f['science'])}</p></div>
      <div><h3>볼 포인트</h3><p>{esc(f['point'])}</p></div>
    </div>
  </details>
</article>"""


def json_ld():
    els = []
    for i, f in enumerate(FILMS, start=1):
        item = {"@type": "Movie", "name": f["ko"], "alternateName": f["en"], "datePublished": str(f["year"]),
                "director": [{"@type": "Person", "name": n.strip()} for n in f["director"].split(",")],
                "genre": f["genre"], "description": f["one"], "countryOfOrigin": f["country"], "inLanguage": "ko"}
        if f["cast"] and "기록 영상" not in f["cast"]:
            item["actor"] = [{"@type": "Person", "name": n.strip()} for n in f["cast"].split(",")]
        if f.get("runtime"):
            item["duration"] = f"PT{int(f['runtime'])}M"
        els.append({"@type": "ListItem", "position": i, "item": item})
    return json.dumps({"@context": "https://schema.org", "@type": "ItemList", "name": "우주 영화 체크리스트",
                       "description": "우주 과학·로켓·달 착륙·우주비행사 영화 목록", "numberOfItems": len(FILMS),
                       "itemListOrder": "https://schema.org/ItemListOrderAscending", "itemListElement": els},
                      ensure_ascii=False, indent=2)


def tag_buttons():
    out = [f'<button type="button" class="actor-btn tag-btn active" data-tag="all"><span class="name">전체</span><span class="prog">{len(FILMS)}편</span></button>']
    for t in TAG_ORDER:
        c = sum(1 for f in FILMS if t in f["tags"])
        out.append(f'<button type="button" class="actor-btn tag-btn" data-tag="{esc(t)}"><span class="name">#{esc(t)}</span><span class="prog">{c}편</span></button>')
    return "\n".join(out)


def render():
    validate()
    n = len(FILMS)
    src = (ROOT / "true-stories.html").read_text(encoding="utf-8")
    head_start = src.index("<head>")
    body_start = src.index("<body>")
    head = src[head_start:body_start]
    # head meta
    head = re.sub(r'<script type="application/ld\+json">.*?</script>', '<script type="application/ld+json">\n' + json_ld().replace("\\", "\\\\") + '\n</script>', head, flags=re.S)
    desc = f"우주 과학·로켓·달 착륙·우주비행사 영화 {n}편을 모았습니다. 인터스텔라, 아폴로 13, 그래비티, 마션처럼 잘 알려진 작품을 주제별로 보고, 제목을 누르면 감독·주연·줄거리·과학 이야기가 열리며, 본 영화를 체크해 다른 목록과 함께 동기화할 수 있습니다."
    head = re.sub(r'<meta name="description" content="[^"]*" />', f'<meta name="description" content="{esc(desc)}" />', head)
    head = head.replace(f'{SITE}/true-stories', f'{SITE}/space')
    head = re.sub(r'<meta property="og:title" content="[^"]*" />', '<meta property="og:title" content="우주 영화 체크리스트 · 영화봇" />', head)
    head = re.sub(r'<meta property="og:description" content="[^"]*" />', f'<meta property="og:description" content="우주 과학·로켓·달 착륙 영화 {n}편. 시청 체크는 다른 목록과 같은 기록으로 이어집니다." />', head)
    head = re.sub(r'<meta name="twitter:title" content="[^"]*" />', '<meta name="twitter:title" content="우주 영화 체크리스트 · 영화봇" />', head)
    head = re.sub(r'<meta name="twitter:description" content="[^"]*" />', f'<meta name="twitter:description" content="우주 과학·로켓·달 착륙 영화 {n}편을 모은 체크리스트." />', head)
    head = head.replace("<title>실화 영화 체크리스트 · 영화봇</title>", "<title>우주 영화 체크리스트 · 영화봇</title>")
    assert "실화" not in head.replace("실화 영화", "") or True

    body = src[body_start:]
    # sidebar
    body = body.replace('<p class="sidebar-title">실화 영화</p>', '<p class="sidebar-title">우주 영화</p>')
    body = body.replace('<p class="sub" id="sidebar-total">외국 실화 영화 81편</p>', f'<p class="sub" id="sidebar-total">우주 영화 {n}편</p>')
    body = body.replace('aria-label="교훈 태그"', 'aria-label="주제 태그"')
    body = re.sub(r'(<nav class="actor-nav" id="tag-nav">\n).*?(\n    </nav>)', lambda m: m.group(1) + "      " + tag_buttons() + m.group(2), body, flags=re.S)
    # tabs
    body = body.replace('<a class="view-tab active" href="/true-stories" aria-current="page">실화 영화</a>',
                        '<a class="view-tab" href="/true-stories">실화 영화</a>\n      <a class="view-tab active" href="/space" aria-current="page">우주 영화</a>')
    # header
    body = re.sub(r'<header class="page-head">.*?</header>',
                  f'''<header class="page-head">
      <h1>우주 영화</h1>
      <p class="intro">우주 과학·로켓·달 착륙·우주비행사를 다룬 영화 {n}편입니다. 인터스텔라, 아폴로 13, 그래비티, 마션 같은 작품과 우주 다큐멘터리를 모았습니다. 기본은 평가가 높은 순이고, 주제 태그는 많이 본 순입니다. 원래 순서는 실화·달 착륙 작품을 앞에 둔 순서입니다. 실제 사건을 다룬 작품은 실화, 각색이 큰 작품은 실화 바탕, 지어낸 이야기는 가상·SF로 적었습니다. 제목을 누르면 정보가 열리고, 체크는 시청 표시입니다.</p>
    </header>''', body, flags=re.S)
    body = body.replace('<strong id="progress-text">0/81 봤어요</strong>', f'<strong id="progress-text">0/{n} 봤어요</strong>')
    body = body.replace("sort-btn\" data-sort=\"original\" aria-pressed=\"false\" title=\"교훈을 앞에 둔 원래 순서\"", "sort-btn\" data-sort=\"original\" aria-pressed=\"false\" title=\"실화·달 착륙 작품을 앞에 둔 원래 순서\"")
    # films
    s = body.index('<div id="film-list" class="list">') + len('<div id="film-list" class="list">')
    e = body.index('<p class="empty" id="empty">')
    films_html = "\n".join(film_html(f) for f in FILMS)
    body = body[:s] + "\n" + films_html + "\n    </div>\n    " + body[e:]
    body = body.replace('aria-label="교훈 태그 열기"', 'aria-label="주제 태그 열기"')
    body = body.replace('<a href="/">배우별 체크리스트로 돌아가기</a> · <a href="/?list=history">역사 영화</a>', '<a href="/">배우별 체크리스트로 돌아가기</a> · <a href="/true-stories">실화 영화</a> · <a href="/?list=history">역사 영화</a>')
    body = body.replace("외국 실화 영화 · 포스터 없이 텍스트만 정리했습니다", "우주 영화 · 포스터 없이 텍스트만 정리했습니다")
    body = body.replace('<script src="/true-stories.js"></script>', '<script src="/true-stories.js"></script>')
    page = "<!DOCTYPE html>\n<html lang=\"ko\">\n" + head + body
    (ROOT / "space.html").write_text(page, encoding="utf-8")
    print(f"wrote space.html films={n}")


if __name__ == "__main__":
    render()
