#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate italy.html (이탈리아 영화) from italy_films_part1/2/3. Not a deploy build step.
Template pieces come from the current whisky.html so layout, ads, tabs and sync stay identical."""
import html
import json
import re
from pathlib import Path

from italy_films_part1 import PART1
from italy_films_part2 import PART2
from italy_films_part3 import PART3

ROOT = Path(__file__).resolve().parent
FILMS = PART1 + PART2 + PART3
SITE = "https://movie-checklist-sigma.vercel.app"
TAG_ORDER = ["로마", "시칠리아", "토스카나", "베네치아", "북부", "남부", "로맨스", "이탈리아고전", "고대로마", "이탈리아계", "애니"]
KEY_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}:[a-z0-9][a-z0-9-]{0,127}$", re.I)
RATINGS = None


def site_movies():
    raw = (ROOT / "movies-data.js").read_text(encoding="utf-8")
    raw = raw.replace("window.MOVIE_CHECKLIST_DATA = ", "", 1).strip().rstrip(";")
    data = json.loads(raw)
    out = {}
    for g in ("actors", "directors", "themes"):
        for a in data.get(g, []):
            for m in a["movies"]:
                out.setdefault(f"{a['id']}:{m['id']}", m)
    return out


def imdb_rating(tid):
    global RATINGS
    if RATINGS is None:
        RATINGS = json.loads((ROOT / "italy_ratings.json").read_text(encoding="utf-8"))
    return RATINGS[tid]


def esc(v):
    return html.escape(str(v), quote=True)


SITE_MOVIES = None


def score_of(f):
    """Reuse the score already shown elsewhere on the site for linked films; otherwise IMDb weighted rating."""
    global SITE_MOVIES
    if SITE_MOVIES is None:
        SITE_MOVIES = site_movies()
    for k in f.get("links") or []:
        m = SITE_MOVIES.get(k)
        if m and "score" in m:
            return (m["score"], bool(m.get("scoreEstimated")), m.get("imdb"), m.get("imdbVotes"))
    r, v = imdb_rating(f["imdb"])
    wr = (v / (v + 10000)) * r + (10000 / (v + 10000)) * 6.9
    return (round(wr * 10, 1), True, r, v)


def known_keys():
    keys = set(site_movies())
    for page in ("true-stories.html", "space.html", "boxing.html", "whisky.html"):
        keys |= set(re.findall(r'data-keys="([^"]+)"', (ROOT / page).read_text(encoding="utf-8")))
    out = set()
    for k in keys:
        out |= set(k.split(","))
    return out


def validate():
    ids = [f["id"] for f in FILMS]
    assert len(ids) == len(set(ids)), "duplicate id"
    known = known_keys()
    for f in FILMS:
        for field in ("ko", "en", "kind", "director", "cast", "genre", "country", "place", "one", "plot", "point"):
            assert str(f.get(field, "")).strip(), (f["id"], field)
        assert f["tags"], f["id"]
        for t in f["tags"]:
            assert t in TAG_ORDER and " " not in t, (f["id"], t)
        for k in f.get("links") or []:
            assert KEY_RE.match(k) and k in known, (f["id"], k)
        if f["kind"] in ("실화", "실화 바탕"):
            assert f.get("real", "").strip(), (f["id"], "real")
        score_of(f)


def film_html(f):
    links = f.get("links") or []
    storage = links or [f"italy:{f['id']}"]
    score, est, imdb, votes = score_of(f)
    basis_class = "basis loose" if f["kind"] in ("실화 바탕", "가상") else "basis"
    tags = "".join(f'<span class="tagpill">#{esc(t)}</span>' for t in f["tags"])
    shared = '<p class="shared-note">이 작품은 다른 목록(배우별·감독별·역사 영화·웃음과 감동)과 같은 시청 체크로 연결되어 있습니다.</p>' if links else ""
    runtime = f"{f['runtime']}분 · " if f.get("runtime") else ""
    search = " ".join([f["ko"], f["en"], str(f["year"]), f["one"], f["director"], f["cast"], f["place"], " ".join(f["tags"]), f["kind"]]).lower()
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
      <b>정보</b> {esc(runtime + f['genre'])}<br />
      <b>배경</b> {esc(f['place'])}</p>
      {shared}
      <div><h3>줄거리</h3><p>{esc(f['plot'])}</p></div>
      {('<div><h3>실제 이야기</h3><p>' + esc(f['real']) + '</p></div>') if f.get('real') else ''}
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
        if f["cast"]:
            item["actor"] = [{"@type": "Person", "name": n.strip()} for n in f["cast"].split(",")]
        if f.get("runtime"):
            item["duration"] = f"PT{int(f['runtime'])}M"
        els.append({"@type": "ListItem", "position": i, "item": item})
    return json.dumps({"@context": "https://schema.org", "@type": "ItemList", "name": "이탈리아 영화 체크리스트",
                       "description": "이탈리아가 배경이거나 이탈리아 지역·문화가 중심인 영화 목록", "numberOfItems": len(FILMS),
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
    src = (ROOT / "whisky.html").read_text(encoding="utf-8")
    head_start = src.index("<head>")
    body_start = src.index("<body>")
    head = src[head_start:body_start]
    head = re.sub(r'<script type="application/ld\+json">.*?</script>', '<script type="application/ld+json">\n' + json_ld().replace("\\", "\\\\") + '\n</script>', head, flags=re.S)
    desc = (f"이탈리아가 배경이거나 이탈리아 지역·문화가 중심인 유명 영화 {n}편을 모았습니다. 로마의 휴일, 시네마 천국, 인생은 아름다워, 자전거 도둑, 달콤한 인생 같은 작품을 "
            "로마·시칠리아·토스카나·베네치아 등 지역별로 보고, 제목을 누르면 감독·주연·줄거리·배경·볼 포인트가 열리며, 본 영화를 체크해 다른 목록과 함께 동기화할 수 있습니다.")
    head = re.sub(r'<meta name="description" content="[^"]*" />', f'<meta name="description" content="{esc(desc)}" />', head)
    head = head.replace(f'{SITE}/whisky', f'{SITE}/italy')
    head = re.sub(r'<meta property="og:title" content="[^"]*" />', '<meta property="og:title" content="이탈리아 영화 체크리스트 · 영화봇" />', head)
    head = re.sub(r'<meta property="og:description" content="[^"]*" />', f'<meta property="og:description" content="이탈리아 배경·이탈리아 문화 영화 {n}편. 시청 체크는 다른 목록과 같은 기록으로 이어집니다." />', head)
    head = re.sub(r'<meta name="twitter:title" content="[^"]*" />', '<meta name="twitter:title" content="이탈리아 영화 체크리스트 · 영화봇" />', head)
    head = re.sub(r'<meta name="twitter:description" content="[^"]*" />', f'<meta name="twitter:description" content="이탈리아가 배경이거나 이탈리아 문화가 중심인 영화 {n}편을 모은 체크리스트." />', head)
    head = head.replace("<title>위스키 영화 체크리스트 · 영화봇</title>", "<title>이탈리아 영화 체크리스트 · 영화봇</title>")
    # drop whisky-only styles
    head = re.sub(r'<style>\s*\.whisky-badge.*?</style>\s*', '', head, flags=re.S)

    body = src[body_start:]
    body = body.replace('<p class="sidebar-title">위스키 영화</p>', '<p class="sidebar-title">이탈리아 영화</p>')
    body = re.sub(r'<p class="sub" id="sidebar-total">위스키 영화 \d+편</p>', f'<p class="sub" id="sidebar-total">이탈리아 영화 {n}편</p>', body)
    body = re.sub(r'(<nav class="actor-nav" id="tag-nav">\n).*?(\n    </nav>)', lambda m: m.group(1) + "      " + tag_buttons() + m.group(2), body, flags=re.S)
    dup = '\n      <a class="view-tab" href="/italy">이탈리아 영화</a>'
    assert body.count(dup) == 1
    body = body.replace(dup, '')
    body = body.replace('<a class="view-tab active" href="/whisky" aria-current="page">위스키 영화</a>',
                        '<a class="view-tab" href="/whisky">위스키 영화</a>\n      <a class="view-tab active" href="/italy" aria-current="page">이탈리아 영화</a>')
    body = re.sub(r'<header class="page-head">.*?</header>',
                  f'''<header class="page-head">
      <h1>이탈리아 영화</h1>
      <p class="intro">이탈리아가 주된 배경이거나 이탈리아의 지역·문화가 중심인 유명 영화 {n}편입니다. 로마의 휴일, 시네마 천국, 인생은 아름다워, 자전거 도둑, 달콤한 인생 같은 대표작과 이탈리아 고전 영화, 해외에서 이탈리아를 배경으로 만든 영화를 모았습니다. 로마(바티칸 포함), 시칠리아, 토스카나(피렌체 포함), 베네치아, 북부, 남부(나폴리·섬) 등 지역 태그와 로맨스, 이탈리아 고전 등의 태그로 골라 볼 수 있습니다. 기본은 평가가 높은 순이고, 원래 순서는 대표작을 앞에 둔 순서입니다. 검색창에 영화 제목이나 도시 이름(예: 로마, 베네치아, 시칠리아)을 넣으면 됩니다. 제목을 누르면 정보가 열리고, 체크는 시청 표시입니다.</p>
    </header>''', body, flags=re.S)
    body = re.sub(r'<strong id="progress-text">0/\d+ 봤어요</strong>', f'<strong id="progress-text">0/{n} 봤어요</strong>', body)
    body = body.replace('placeholder="영화 제목·위스키 이름 검색…"', 'placeholder="영화 제목·지역 검색…"')
    body = body.replace('title="위스키가 중심인 대표작을 앞에 둔 원래 순서"', 'title="대표작을 앞에 둔 원래 순서"')
    s0 = body.index('<div id="film-list" class="list">') + len('<div id="film-list" class="list">')
    e = body.index('<p class="empty" id="empty">')
    films_html = "\n".join(film_html(f) for f in FILMS)
    body = body[:s0] + "\n" + films_html + "\n    </div>\n    " + body[e:]
    fb = '<a href="/boxing">복싱 영화</a> · <a href="/italy">이탈리아 영화</a> · '
    assert body.count(fb) == 1
    body = body.replace(fb, '<a href="/boxing">복싱 영화</a> · <a href="/whisky">위스키 영화</a> · ')
    body = body.replace("위스키 영화 · 포스터 없이 텍스트만 정리했습니다", "이탈리아 영화 · 포스터 없이 텍스트만 정리했습니다")
    page = "<!DOCTYPE html>\n<html lang=\"ko\">\n" + head + body
    assert "위스키" not in page.replace('<a class="view-tab" href="/whisky">위스키 영화</a>', '').replace('<a href="/whisky">위스키 영화</a>', ''), "whisky leftover"
    assert "복싱 영화 체크리스트" not in page
    (ROOT / "italy.html").write_text(page, encoding="utf-8")
    print(f"wrote italy.html films={n}")


if __name__ == "__main__":
    render()
