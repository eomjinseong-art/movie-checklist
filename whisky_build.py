#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate whisky.html (위스키 영화) from whisky_films_part1/2/3. Not a deploy build step.
Template pieces come from the current true-stories.html so layout, ads and sync stay identical."""
import html
import json
import re
from pathlib import Path

from whisky_films_part1 import PART1
from whisky_films_part2 import PART2
from whisky_films_part3 import PART3

ROOT = Path(__file__).resolve().parent
FILMS = PART1 + PART2 + PART3
SITE = "https://movie-checklist-sigma.vercel.app"
TAG_ORDER = ["스카치", "버번·테네시", "재패니즈", "위스키주인공", "명장면", "한국영화", "다큐"]
KEY_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}:[a-z0-9][a-z0-9-]{0,127}$", re.I)

# Existing site scores reused as-is: id -> (score, estimated, imdb, votes)
KNOWN = {
    "skyfall": (80.5, False, 7.8, 782244),
    "spectre": (65.7, False, 6.8, 503031),
    "gentlemen": (71.9, False, 7.8, 470738),
    "lawless": (68.4, False, 7.2, 264690),
    "constantine": (62.6, False, 7.0, 414760),
    "john-wick": (75.0, False, 7.5, 843576),
    "wrath-of-man": (68.9, True, 7.1, 244916),
    "man-from-uncle": (68.1, False, 7.2, 362404),
    "blade-runner": (82.6, False, 8.1, 894347),
    "groundhog-day": (80.0, False, 8.0, 742340),
    "green-book": (78.5, False, 8.2, 708254),
    "holdovers": (81.8, False, 7.9, 275248),
    "tazza": (69.0, True, 7.1, 3240),
}
RATINGS = None


def imdb_rating(tid):
    global RATINGS
    if RATINGS is None:
        RATINGS = json.loads((ROOT / "whisky_ratings.json").read_text(encoding="utf-8"))
    return RATINGS[tid]


def esc(v):
    return html.escape(str(v), quote=True)


def score_of(fid):
    if fid in KNOWN:
        return KNOWN[fid]
    film = next(f for f in FILMS if f["id"] == fid)
    r, v = imdb_rating(film["imdb"])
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
        for field in ("ko", "en", "kind", "director", "genre", "country", "one", "plot", "point", "wname", "weng", "wtype", "wtaste", "wscene"):
            assert str(f.get(field, "")).strip(), (f["id"], field)
        for t in f["tags"]:
            assert t in TAG_ORDER, (f["id"], t)
        for k in f.get("links") or []:
            assert KEY_RE.match(k) and k in known, (f["id"], k)
        if f["kind"] in ("실화", "실화 바탕"):
            assert f.get("real", "").strip(), (f["id"], "real")
        score_of(f["id"])


def film_html(f):
    links = f.get("links") or []
    storage = links or [f"whisky:{f['id']}"]
    score, est, imdb, votes = score_of(f["id"])
    basis_class = "basis loose" if f["kind"] in ("실화 바탕", "가상") else "basis"
    tags = "".join(f'<span class="tagpill">#{esc(t)}</span>' for t in f["tags"])
    shared = '<p class="shared-note">이 작품은 다른 목록(배우별·감독별·실화 영화·웃음과 감동·카드 게임)과 같은 시청 체크로 연결되어 있습니다.</p>' if links else ""
    runtime = f"{f['runtime']}분 · " if f.get("runtime") else ""
    search = " ".join([f["ko"], f["en"], str(f["year"]), f["one"], f["director"], f["cast"], " ".join(f["tags"]), f["kind"],
                       f["wname"], f["weng"], f["wtype"], f["wtaste"]]).lower()
    cast_line = f"<b>주연</b> {esc(f['cast'])}<br />\n      " if f.get("cast") else ""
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
      <span class="whisky-badge" title="{esc(f['weng'])}">🥃 메인 위스키 · {esc(f['wname'])}</span>
      <span class="oneline">{esc(f['one'])}</span>
      <div class="tags">{tags}</div>
    </summary>
    <div class="detail">
      <p class="factline"><b>감독</b> {esc(f['director'])}<br />
      {cast_line}<b>정보</b> {esc(runtime + f['genre'])}</p>
      {shared}
      <div><h3>줄거리</h3><p>{esc(f['plot'])}</p></div>
      <div class="whisky-info">
        <h3>🥃 메인 위스키 정보</h3>
        <p class="whisky-name"><b>{esc(f['wname'])}</b> <span class="whisky-en">{esc(f['weng'])}</span></p>
        <p class="whisky-type"><b>종류·산지</b> {esc(f['wtype'])}</p>
        <p><b>특징·배경</b> {esc(f['wtaste'])}</p>
        <p><b>영화 속 장면과 의미</b> {esc(f['wscene'])}</p>
      </div>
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
        if f["cast"] and f["kind"] != "다큐":
            item["actor"] = [{"@type": "Person", "name": n.strip()} for n in f["cast"].split(",")]
        if f.get("runtime"):
            item["duration"] = f"PT{int(f['runtime'])}M"
        els.append({"@type": "ListItem", "position": i, "item": item})
    return json.dumps({"@context": "https://schema.org", "@type": "ItemList", "name": "위스키 영화 체크리스트",
                       "description": "위스키가 중심이 되거나 인상적으로 나오는 영화 목록", "numberOfItems": len(FILMS),
                       "itemListOrder": "https://schema.org/ItemListOrderAscending", "itemListElement": els},
                      ensure_ascii=False, indent=2)


def tag_buttons():
    out = [f'<button type="button" class="actor-btn tag-btn active" data-tag="all"><span class="name">전체</span><span class="prog">{len(FILMS)}편</span></button>']
    for t in TAG_ORDER:
        c = sum(1 for f in FILMS if t in f["tags"])
        out.append(f'<button type="button" class="actor-btn tag-btn" data-tag="{esc(t)}"><span class="name">#{esc(t)}</span><span class="prog">{c}편</span></button>')
    return "\n".join(out)


STYLE = """<style>
.whisky-badge { display: inline-block; margin: 6px 0 4px; padding: 3px 10px; border-radius: 999px; font-size: 0.82rem; font-weight: 700; color: #f6c96b; background: linear-gradient(135deg, rgba(212,140,40,0.22), rgba(212,175,55,0.10)); border: 1px solid rgba(230,170,70,0.55); line-height: 1.45; }
.whisky-badge.inline { margin: 0 2px; font-size: 0.85em; }
.movie.watched .whisky-badge { opacity: 0.75; }
.whisky-info { border: 1px solid rgba(230,170,70,0.45); border-left: 4px solid #d99a3a; border-radius: 10px; padding: 12px 14px; background: rgba(212,140,40,0.08); }
.whisky-info h3 { color: #f0b955; margin-top: 0; }
.whisky-info p { margin: 6px 0; }
.whisky-name { font-size: 1.05rem; }
.whisky-en { color: var(--text-muted); font-size: 0.9rem; margin-left: 4px; }
.drink-note { font-size: 0.8rem; color: var(--text-muted); margin-top: 6px; }
</style>
"""


def render():
    validate()
    n = len(FILMS)
    src = (ROOT / "boxing.html").read_text(encoding="utf-8")
    head_start = src.index("<head>")
    body_start = src.index("<body>")
    head = src[head_start:body_start]
    # head meta
    head = re.sub(r'<script type="application/ld\+json">.*?</script>', '<script type="application/ld+json">\n' + json_ld().replace("\\", "\\\\") + '\n</script>', head, flags=re.S)
    desc = (f"위스키가 중심이 되거나 인상적으로 나오는 영화 {n}편을 모았습니다. 영화마다 메인 위스키를 함께 적었고, "
            "제목을 누르면 감독·주연·줄거리와 메인 위스키 정보(종류·산지, 특징, 영화 속 장면과 의미)가 열리며, "
            "영화 제목과 위스키 이름으로 검색하고 본 영화를 체크해 다른 목록과 함께 동기화할 수 있습니다.")
    head = re.sub(r'<meta name="description" content="[^"]*" />', f'<meta name="description" content="{esc(desc)}" />', head)
    head = head.replace(f'{SITE}/boxing', f'{SITE}/whisky')
    head = re.sub(r'<meta property="og:title" content="[^"]*" />', '<meta property="og:title" content="위스키 영화 체크리스트 · 영화봇" />', head)
    head = re.sub(r'<meta property="og:description" content="[^"]*" />', f'<meta property="og:description" content="위스키 영화 {n}편과 영화별 메인 위스키 정보. 시청 체크는 다른 목록과 같은 기록으로 이어집니다." />', head)
    head = re.sub(r'<meta name="twitter:title" content="[^"]*" />', '<meta name="twitter:title" content="위스키 영화 체크리스트 · 영화봇" />', head)
    head = re.sub(r'<meta name="twitter:description" content="[^"]*" />', f'<meta name="twitter:description" content="위스키 영화 {n}편과 영화별 메인 위스키 정보를 모은 체크리스트." />', head)
    head = head.replace("<title>복싱 영화 체크리스트 · 영화봇</title>", "<title>위스키 영화 체크리스트 · 영화봇</title>")
    head = head.replace("</head>", STYLE + "</head>")

    body = src[body_start:]
    body = body.replace('<p class="sidebar-title">복싱 영화</p>', '<p class="sidebar-title">위스키 영화</p>')
    body = body.replace('<p class="sub" id="sidebar-total">복싱 영화 61편</p>', f'<p class="sub" id="sidebar-total">위스키 영화 {n}편</p>')
    body = re.sub(r'(<nav class="actor-nav" id="tag-nav">\n).*?(\n    </nav>)', lambda m: m.group(1) + "      " + tag_buttons() + m.group(2), body, flags=re.S)
    body = body.replace('<a class="view-tab active" href="/boxing" aria-current="page">복싱 영화</a>',
                        '<a class="view-tab" href="/boxing">복싱 영화</a>\n      <a class="view-tab active" href="/whisky" aria-current="page">위스키 영화</a>')
    body = re.sub(r'<header class="page-head">.*?</header>',
                  f'''<header class="page-head">
      <h1>위스키 영화</h1>
      <p class="intro">위스키가 이야기의 중심이거나 인상적인 장면에 나오는 영화 {n}편입니다. 영화마다 <span class="whisky-badge inline">🥃 메인 위스키</span>를 제목 아래에 함께 적어, 어떤 위스키가 나오는지 한눈에 볼 수 있습니다. 스카치, 버번·테네시, 일본 위스키, 문샤인(밀주)을 다룬 영화와 위스키 다큐멘터리, 한국 영화를 모았습니다. 기본은 평가가 높은 순이고, 원래 순서는 위스키가 중심인 대표작을 앞에 둔 순서입니다. 검색창에 영화 제목이나 위스키 이름(예: 히비키, 버번, Blanton's)을 넣으면 됩니다. 제목을 누르면 메인 위스키 정보가 열리고, 체크는 시청 표시입니다.</p>
      <p class="drink-note">지나친 음주는 건강에 해롭습니다. 위스키 정보는 성인을 위한 영화 감상 자료입니다.</p>
    </header>''', body, flags=re.S)
    body = body.replace('<strong id="progress-text">0/42 봤어요</strong>', f'<strong id="progress-text">0/{n} 봤어요</strong>')
    body = body.replace('placeholder="제목 검색 (한글/영문)…"', 'placeholder="영화 제목·위스키 이름 검색…"')
    body = body.replace("title=\"록키·크리드 시리즈와 대표작을 앞에 둔 원래 순서\"", "title=\"위스키가 중심인 대표작을 앞에 둔 원래 순서\"")
    s0 = body.index('<div id="film-list" class="list">') + len('<div id="film-list" class="list">')
    e = body.index('<p class="empty" id="empty">')
    films_html = "\n".join(film_html(f) for f in FILMS)
    body = body[:s0] + "\n" + films_html + "\n    </div>\n    " + body[e:]
    body = body.replace('<a href="/true-stories">실화 영화</a> · <a href="/space">우주 영화</a> · <a href="/?list=history">역사 영화</a>',
                        '<a href="/true-stories">실화 영화</a> · <a href="/space">우주 영화</a> · <a href="/boxing">복싱 영화</a> · <a href="/?list=history">역사 영화</a>')
    body = body.replace("복싱 영화 · 포스터 없이 텍스트만 정리했습니다", "위스키 영화 · 포스터 없이 텍스트만 정리했습니다")
    page = "<!DOCTYPE html>\n<html lang=\"ko\">\n" + head + body
    assert "복싱 영화 체크리스트" not in page
    (ROOT / "whisky.html").write_text(page, encoding="utf-8")
    print(f"wrote whisky.html films={n}")


if __name__ == "__main__":
    render()
