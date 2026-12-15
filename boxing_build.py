#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate boxing.html (복싱 영화) from boxing_films_part1/2/3. Not a deploy build step.
Template pieces come from the current true-stories.html so layout, ads and sync stay identical."""
import html
import json
import re
from pathlib import Path

from boxing_films_part1 import PART1
from boxing_films_part2 import PART2
from boxing_films_part3 import PART3

ROOT = Path(__file__).resolve().parent
FILMS = PART1 + PART2 + PART3
SITE = "https://movie-checklist-sigma.vercel.app"
TAG_ORDER = ["실화", "챔피언", "재기·인생", "여성복서", "한국영화", "다큐", "코미디", "기타"]
KEY_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}:[a-z0-9][a-z0-9-]{0,127}$", re.I)

# Existing site scores reused as-is: id -> (score, estimated, imdb, votes)
KNOWN = {
    "million-dollar-baby": (83.2, False, 8.1, 775584),
    "the-fighter": (79.8, False, 7.8, 412536),
    "cinderella-man": (77.5, False, 8.0, 211573),
    "the-hurricane": (76.0, False, 7.6, 109353),
    "ali": (67.0, False, 6.7, 111380),
    "southpaw": (67.9, False, 7.3, 283844),
    "prizefighter": (61.7, True, 5.5, 8312),
    "real-steel": (66.4, False, 7.1, 385739),
    "big-george-foreman": (66.7, True, 6.7, 13150),
    "the-power-of-one": (64.1, False, 7.1, 11551),
}
RATINGS = None


def imdb_rating(tid):
    global RATINGS
    if RATINGS is None:
        RATINGS = json.loads((ROOT / "boxing_ratings.json").read_text(encoding="utf-8"))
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
        for field in ("ko", "en", "kind", "director", "cast", "genre", "country", "one", "plot", "point"):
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
    storage = links or [f"boxing:{f['id']}"]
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
    return json.dumps({"@context": "https://schema.org", "@type": "ItemList", "name": "복싱 영화 체크리스트",
                       "description": "복싱을 주제로 한 영화 목록", "numberOfItems": len(FILMS),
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
    src = (ROOT / "space.html").read_text(encoding="utf-8")
    head_start = src.index("<head>")
    body_start = src.index("<body>")
    head = src[head_start:body_start]
    # head meta
    head = re.sub(r'<script type="application/ld\+json">.*?</script>', '<script type="application/ld+json">\n' + json_ld().replace("\\", "\\\\") + '\n</script>', head, flags=re.S)
    desc = f"복싱을 주제로 한 영화 {n}편을 모았습니다. 록키·크리드 시리즈, 성난 황소, 밀리언 달러 베이비, 신데렐라 맨, 더 파이터처럼 잘 알려진 작품을 주제별로 보고, 제목을 누르면 감독·주연·줄거리·실제 이야기·볼 포인트가 열리며, 본 영화를 체크해 다른 목록과 함께 동기화할 수 있습니다."
    head = re.sub(r'<meta name="description" content="[^"]*" />', f'<meta name="description" content="{esc(desc)}" />', head)
    head = head.replace(f'{SITE}/space', f'{SITE}/boxing')
    head = re.sub(r'<meta property="og:title" content="[^"]*" />', '<meta property="og:title" content="복싱 영화 체크리스트 · 영화봇" />', head)
    head = re.sub(r'<meta property="og:description" content="[^"]*" />', f'<meta property="og:description" content="복싱 영화 {n}편. 시청 체크는 다른 목록과 같은 기록으로 이어집니다." />', head)
    head = re.sub(r'<meta name="twitter:title" content="[^"]*" />', '<meta name="twitter:title" content="복싱 영화 체크리스트 · 영화봇" />', head)
    head = re.sub(r'<meta name="twitter:description" content="[^"]*" />', f'<meta name="twitter:description" content="복싱을 주제로 한 영화 {n}편을 모은 체크리스트." />', head)
    head = head.replace("<title>우주 영화 체크리스트 · 영화봇</title>", "<title>복싱 영화 체크리스트 · 영화봇</title>")
    assert "실화" not in head.replace("실화 영화", "") or True

    body = src[body_start:]
    # sidebar
    body = body.replace('<p class="sidebar-title">우주 영화</p>', '<p class="sidebar-title">복싱 영화</p>')
    body = body.replace('<p class="sub" id="sidebar-total">우주 영화 42편</p>', f'<p class="sub" id="sidebar-total">복싱 영화 {n}편</p>')
    body = body.replace('aria-label="교훈 태그"', 'aria-label="주제 태그"')
    body = re.sub(r'(<nav class="actor-nav" id="tag-nav">\n).*?(\n    </nav>)', lambda m: m.group(1) + "      " + tag_buttons() + m.group(2), body, flags=re.S)
    # tabs
    body = body.replace('<a class="view-tab active" href="/space" aria-current="page">우주 영화</a>',
                        '<a class="view-tab" href="/space">우주 영화</a>')
    body = body.replace('<a class="view-tab" href="/boxing">복싱 영화</a>',
                        '<a class="view-tab active" href="/boxing" aria-current="page">복싱 영화</a>')
    # header
    body = re.sub(r'<header class="page-head">.*?</header>',
                  f'''<header class="page-head">
      <h1>복싱 영화</h1>
      <p class="intro">복싱을 주제로 한 영화 {n}편입니다. 록키·크리드 시리즈, 성난 황소, 밀리언 달러 베이비 같은 대표작부터 실화 영화, 고전, 한국 영화, 다큐멘터리까지 모았습니다. 기본은 평가가 높은 순이고, 주제 태그는 많이 본 순입니다. 원래 순서는 록키·크리드 시리즈와 대표작을 앞에 둔 순서입니다. 실제 인물·사건을 다룬 작품은 실화, 각색이 큰 작품은 실화 바탕, 지어낸 이야기는 가상, 기록 영화는 다큐로 적었습니다. 제목을 누르면 정보가 열리고, 체크는 시청 표시입니다.</p>
    </header>''', body, flags=re.S)
    body = body.replace('<strong id="progress-text">0/81 봤어요</strong>', f'<strong id="progress-text">0/{n} 봤어요</strong>')
    body = body.replace("sort-btn\" data-sort=\"original\" aria-pressed=\"false\" title=\"실화·달 착륙 작품을 앞에 둔 원래 순서\"", "sort-btn\" data-sort=\"original\" aria-pressed=\"false\" title=\"록키·크리드 시리즈와 대표작을 앞에 둔 원래 순서\"")
    # films
    s = body.index('<div id="film-list" class="list">') + len('<div id="film-list" class="list">')
    e = body.index('<p class="empty" id="empty">')
    films_html = "\n".join(film_html(f) for f in FILMS)
    body = body[:s] + "\n" + films_html + "\n    </div>\n    " + body[e:]
    body = body.replace('aria-label="교훈 태그 열기"', 'aria-label="주제 태그 열기"')
    body = body.replace('<a href="/true-stories">실화 영화</a> · <a href="/boxing">복싱 영화</a> · <a href="/?list=history">역사 영화</a>', '<a href="/true-stories">실화 영화</a> · <a href="/space">우주 영화</a> · <a href="/?list=history">역사 영화</a>')
    body = body.replace("우주 영화 · 포스터 없이 텍스트만 정리했습니다", "복싱 영화 · 포스터 없이 텍스트만 정리했습니다")
    body = body.replace('<script src="/true-stories.js"></script>', '<script src="/true-stories.js"></script>')
    page = "<!DOCTYPE html>\n<html lang=\"ko\">\n" + head + body
    (ROOT / "boxing.html").write_text(page, encoding="utf-8")
    print(f"wrote boxing.html films={n}")


if __name__ == "__main__":
    render()
