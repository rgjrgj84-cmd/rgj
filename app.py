"""
초등 모의투자 앱 — 활동(4) 관심 종목 뉴스 검색
배포용 단일 파일 (Streamlit Community Cloud)
"""

import streamlit as st
import feedparser
import requests
from bs4 import BeautifulSoup
from datetime import datetime, timezone
import hashlib
import re
from urllib.parse import quote

# ──────────────────────────────────────────────
# 페이지 설정
# ──────────────────────────────────────────────
st.set_page_config(
    page_title="📰 종목 뉴스 검색 | 모의투자 활동(4)",
    page_icon="📰",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ──────────────────────────────────────────────
# 전역 CSS
# ──────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap');
html, body, [class*="css"] { font-family: 'Noto Sans KR', sans-serif !important; }

[data-testid="stAppViewContainer"] {
    background: linear-gradient(135deg, #f0f4ff 0%, #fafbff 100%);
}
[data-testid="stHeader"] { background: transparent; }

.hero {
    background: linear-gradient(135deg, #1a237e 0%, #1565c0 60%, #0288d1 100%);
    border-radius: 24px; padding: 32px 28px 28px;
    margin-bottom: 24px; position: relative; overflow: hidden;
}
.hero::before {
    content:''; position:absolute; top:-40px; right:-40px;
    width:180px; height:180px; background:rgba(255,255,255,0.06); border-radius:50%;
}
.hero-title { font-size:26px; font-weight:900; color:white; margin:0 0 6px; position:relative; z-index:1; }
.hero-sub   { font-size:15px; color:rgba(255,255,255,0.75); position:relative; z-index:1; }

[data-testid="stTextInput"] > div > div {
    border-radius:16px !important; border:2px solid #c5cae9 !important;
    background:white !important; font-size:18px !important;
    transition: border-color 0.2s;
}
[data-testid="stTextInput"] > div > div:focus-within {
    border-color:#3949ab !important;
    box-shadow: 0 0 0 4px rgba(57,73,171,0.12) !important;
}
[data-testid="stTextInput"] input {
    font-size:18px !important; font-family:'Noto Sans KR',sans-serif !important; color:#1a237e !important;
}

[data-testid="stButton"] > button {
    background: linear-gradient(135deg, #3949ab, #1565c0) !important;
    color:white !important; border:none !important; border-radius:14px !important;
    font-size:17px !important; font-weight:700 !important; height:56px !important;
    width:100% !important; font-family:'Noto Sans KR',sans-serif !important;
    box-shadow:0 4px 16px rgba(57,73,171,0.35) !important; transition:all 0.2s !important;
}
[data-testid="stButton"] > button:hover { transform:translateY(-2px) !important; }

.news-card {
    background:white; border-radius:20px; padding:20px 22px; margin-bottom:14px;
    border:1.5px solid #e8ecff; box-shadow:0 2px 12px rgba(26,35,126,0.06);
    transition:all 0.2s; position:relative; overflow:hidden;
}
.news-card:hover { box-shadow:0 6px 24px rgba(26,35,126,0.12); transform:translateY(-2px); border-color:#9fa8da; }
.news-card::before {
    content:''; position:absolute; left:0; top:0; bottom:0;
    width:5px; border-radius:20px 0 0 20px;
}
.news-card.good::before    { background: linear-gradient(180deg,#ef5350,#e53935); }
.news-card.bad::before     { background: linear-gradient(180deg,#42a5f5,#1e88e5); }
.news-card.neutral::before { background: linear-gradient(180deg,#bdbdbd,#9e9e9e); }

.news-header { display:flex; align-items:flex-start; gap:12px; margin-bottom:10px; }
.news-title  { font-size:17px; font-weight:700; color:#1a237e; line-height:1.45; flex:1; }
.news-meta   { display:flex; align-items:center; gap:12px; flex-wrap:wrap; }

.signal-badge {
    display:inline-flex; align-items:center; gap:4px;
    padding:4px 10px; border-radius:20px; font-size:12px;
    font-weight:700; white-space:nowrap; flex-shrink:0;
}
.badge-good    { background:#ffebee; color:#c62828; }
.badge-bad     { background:#e3f2fd; color:#1565c0; }
.badge-neutral { background:#f5f5f5; color:#616161; }

.news-source {
    display:inline-flex; align-items:center; gap:5px;
    background:#f0f4ff; color:#3949ab; font-size:13px;
    font-weight:600; padding:4px 10px; border-radius:8px;
}
.news-time { font-size:13px; color:#9e9e9e; }
.news-link {
    display:inline-flex; align-items:center; gap:6px; margin-left:auto;
    background:linear-gradient(135deg,#3949ab,#1565c0); color:white !important;
    font-size:13px; font-weight:700; padding:7px 16px; border-radius:10px;
    text-decoration:none !important; box-shadow:0 2px 8px rgba(57,73,171,0.3);
    transition:all 0.15s;
}
.news-link:hover { transform:translateY(-1px); box-shadow:0 4px 14px rgba(57,73,171,0.45); }

.stats-row { display:flex; gap:12px; margin:16px 0 20px; flex-wrap:wrap; }
.stat-card {
    flex:1; min-width:90px; background:white; border-radius:16px;
    padding:14px 18px; text-align:center; border:1.5px solid #e8ecff;
    box-shadow:0 2px 8px rgba(26,35,126,0.05);
}
.stat-num   { font-size:26px; font-weight:900; }
.stat-label { font-size:13px; color:#888; margin-top:2px; }
.stat-total { color:#1a237e; } .stat-good { color:#c62828; }
.stat-bad   { color:#1565c0; } .stat-neutral { color:#757575; }

.mood-box {
    border-radius:14px; padding:14px 18px; margin-bottom:20px;
    font-size:15px; font-weight:600; border:1.5px solid transparent;
}
.section-title {
    font-size:16px; font-weight:700; color:#1a237e;
    margin:20px 0 12px; display:flex; align-items:center; gap:8px;
}
.info-banner {
    background:#fff8e1; border:1.5px solid #ffe082; border-radius:14px;
    padding:14px 18px; font-size:14px; color:#5d4037; margin-bottom:20px; line-height:1.6;
}
.empty-state { text-align:center; padding:60px 20px; color:#9e9e9e; }
.empty-icon  { font-size:56px; margin-bottom:12px; }
.empty-text  { font-size:18px; font-weight:600; color:#555; }
.empty-sub   { font-size:14px; margin-top:6px; line-height:1.7; }

@media (max-width:768px) {
    .hero-title { font-size:20px; }
    .news-title { font-size:15px; }
    .stat-num   { font-size:20px; }
}
</style>
""", unsafe_allow_html=True)

# ──────────────────────────────────────────────
# 호재 / 악재 키워드
# ──────────────────────────────────────────────
GOOD_KW = [
    "상승","급등","호재","수주","신고가","흑자","성장","개선","상향","돌파",
    "매수","추천","호실적","신제품","계약","수익","배당","신사업","확장",
    "어닝서프라이즈","깜짝 실적","강세","반등","회복","긍정","수출 증가",
    "매출 증가","기대","투자 유치","협약","목표가 상향",
]
BAD_KW = [
    "하락","급락","악재","적자","손실","위기","불확실","하향","매도","조정",
    "경고","실적 부진","영업이익 감소","리콜","소송","제재","파업","감원",
    "구조조정","부도","불매","약세","폭락","우려","위험","분쟁","적자 전환",
    "매출 감소","철수","중단","취소","규제","처벌","집단 소송",
]

def classify(title: str) -> str:
    t = title.lower()
    g = sum(1 for kw in GOOD_KW if kw in t)
    b = sum(1 for kw in BAD_KW  if kw in t)
    if g > b:   return "good"
    if b > g:   return "bad"
    return "neutral"

# ──────────────────────────────────────────────
# 시간 유틸
# ──────────────────────────────────────────────
def parse_time(entry) -> datetime:
    for attr in ("published_parsed", "updated_parsed"):
        t = getattr(entry, attr, None)
        if t:
            try: return datetime(*t[:6], tzinfo=timezone.utc)
            except: pass
    return datetime(2000, 1, 1, tzinfo=timezone.utc)

def time_ago(dt: datetime) -> str:
    s = int((datetime.now(timezone.utc) - dt).total_seconds())
    if s < 60:     return "방금 전"
    if s < 3600:   return f"{s//60}분 전"
    if s < 86400:  return f"{s//3600}시간 전"
    if s < 604800: return f"{s//86400}일 전"
    return dt.strftime("%m월 %d일")

# ──────────────────────────────────────────────
# 중복 제거
# ──────────────────────────────────────────────
def dedup(items: list) -> list:
    seen, out = set(), []
    for it in items:
        k = hashlib.md5(re.sub(r"\s+","",it["title"]).encode()).hexdigest()
        if k not in seen:
            seen.add(k); out.append(it)
    return out

# ──────────────────────────────────────────────
# 뉴스 소스 3종
# ──────────────────────────────────────────────
HDR = {"User-Agent": "Mozilla/5.0 (compatible; SchoolNewsBot/1.0)"}

def from_google(q: str) -> list:
    url = f"https://news.google.com/rss/search?q={quote(q)}&hl=ko&gl=KR&ceid=KR:ko"
    try:
        feed = feedparser.parse(url)
        out  = []
        for e in feed.entries:
            src   = getattr(getattr(e,"source",None),"title","")
            title = re.sub(r"\s*-\s*[\w가-힣·\s]+$","",e.title).strip()
            out.append({"title":title or e.title,"source":src,
                        "link":e.link,"time":parse_time(e)})
        return out
    except: return []

def from_naver(q: str) -> list:
    url = f"https://search.naver.com/search.naver?where=rss&query={quote(q)}&sm=tab_jum"
    try:
        r    = requests.get(url, headers=HDR, timeout=6)
        feed = feedparser.parse(r.text)
        return [{"title": BeautifulSoup(e.get("title",""),"html.parser").get_text(),
                 "source": e.get("source",{}).get("title","네이버뉴스"),
                 "link": e.link, "time": parse_time(e)} for e in feed.entries]
    except: return []

def from_bing(q: str) -> list:
    url = f"https://www.bing.com/news/search?q={quote(q)}&format=rss&mkt=ko-KR"
    try:
        r    = requests.get(url, headers=HDR, timeout=6)
        feed = feedparser.parse(r.text)
        return [{"title": e.get("title","").strip(),
                 "source": e.get("source",{}).get("title","Bing뉴스"),
                 "link": e.link, "time": parse_time(e)} for e in feed.entries]
    except: return []

@st.cache_data(ttl=300, show_spinner=False)
def fetch_news(company: str) -> list:
    q    = f"{company} 주식 주가"
    all_ = from_google(q) + from_naver(q) + from_bing(q)
    for it in all_: it["signal"] = classify(it["title"])
    uniq = dedup(all_)
    uniq.sort(key=lambda x: x["time"], reverse=True)
    return uniq

# ──────────────────────────────────────────────
# 뉴스 카드 렌더
# ──────────────────────────────────────────────
SIG = {
    "good":    ("🔴 호재",  "good",    "badge-good"),
    "bad":     ("🔵 악재",  "bad",     "badge-bad"),
    "neutral": ("⚪ 중립",  "neutral", "badge-neutral"),
}
def card(it: dict):
    lbl, cls, bcls = SIG[it["signal"]]
    st.markdown(f"""
    <div class="news-card {cls}">
      <div class="news-header">
        <div class="news-title">{it['title']}</div>
        <span class="signal-badge {bcls}">{lbl}</span>
      </div>
      <div class="news-meta">
        <span class="news-source">📰 {it['source'] or '알 수 없음'}</span>
        <span class="news-time">🕐 {time_ago(it['time'])}</span>
        <a class="news-link" href="{it['link']}" target="_blank">읽기 →</a>
      </div>
    </div>""", unsafe_allow_html=True)

# ──────────────────────────────────────────────
# 빠른 검색 태그 (사이드바)
# ──────────────────────────────────────────────
QUICK = ["삼성전자","현대차","카카오","네이버","LG에너지솔루션",
         "하나투어","셀트리온","SK하이닉스","POSCO홀딩스","기아"]

# ──────────────────────────────────────────────
# 메인
# ──────────────────────────────────────────────
def main():
    # 히어로
    st.markdown("""
    <div class="hero">
      <div class="hero-title">📰 관심 종목 뉴스 검색</div>
      <div class="hero-sub">활동(4) 정보 찾기 — 회사 이름을 검색하면 최신 호재·악재 뉴스를 보여줘요!</div>
    </div>""", unsafe_allow_html=True)

    # 검색창
    c1, c2 = st.columns([5,1])
    with c1:
        company = st.text_input("회사 이름", placeholder="예: 삼성전자, 하나투어, 카카오...",
                                label_visibility="collapsed", key="q")
    with c2:
        clicked = st.button("🔍 검색")

    # 빠른 검색 태그
    st.markdown('<div class="section-title">🏷️ 빠른 검색</div>', unsafe_allow_html=True)
    tag = st.radio("", QUICK, horizontal=True, label_visibility="collapsed",
                   key="tag", index=None)

    # 검색 대상 결정
    target = ""
    if tag:
        target = tag
    elif clicked:
        if company.strip(): target = company.strip()
        else: st.warning("🔍 회사 이름을 먼저 입력해 주세요!")

    if not target:
        st.markdown("""
        <div class="empty-state">
          <div class="empty-icon">🔍</div>
          <div class="empty-text">궁금한 회사 이름을 검색해 보세요!</div>
          <div class="empty-sub">삼성전자, 카카오, 하나투어… 어떤 회사든 OK!<br>
          🔴 호재·🔵 악재 뉴스를 보고 투자 판단에 활용해요 📰</div>
        </div>""", unsafe_allow_html=True)
        return

    # 안내
    st.markdown(f"""
    <div class="info-banner">
      📌 <b>'{target}'</b> 관련 최신 뉴스를 검색 중이에요.<br>
      🔴 빨간색은 <b>호재(좋은 소식)</b>, 🔵 파란색은 <b>악재(나쁜 소식)</b>, ⚪ 회색은 <b>중립 뉴스</b>예요.<br>
      뉴스를 읽고 이 회사에 투자할지 생각해 보세요! 💡
    </div>""", unsafe_allow_html=True)

    # 뉴스 로드
    with st.spinner(f"'{target}' 뉴스 불러오는 중..."):
        news = fetch_news(target)

    if not news:
        st.markdown("""
        <div class="empty-state">
          <div class="empty-icon">😕</div>
          <div class="empty-text">뉴스를 찾을 수 없어요</div>
          <div class="empty-sub">회사 이름을 정확하게 입력해 보세요.<br>잠시 후 다시 시도해도 돼요!</div>
        </div>""", unsafe_allow_html=True)
        return

    # 통계
    total = len(news)
    ng = sum(1 for n in news if n["signal"]=="good")
    nb = sum(1 for n in news if n["signal"]=="bad")
    nn = total - ng - nb

    st.markdown(f"""
    <div class="stats-row">
      <div class="stat-card"><div class="stat-num stat-total">{total}</div><div class="stat-label">전체</div></div>
      <div class="stat-card"><div class="stat-num stat-good">{ng}</div><div class="stat-label">🔴 호재</div></div>
      <div class="stat-card"><div class="stat-num stat-bad">{nb}</div><div class="stat-label">🔵 악재</div></div>
      <div class="stat-card"><div class="stat-num stat-neutral">{nn}</div><div class="stat-label">⚪ 중립</div></div>
    </div>""", unsafe_allow_html=True)

    # 종합 의견
    if ng > nb * 1.5:
        msg,bg,col = f"😊 '{target}'에 대한 뉴스가 전반적으로 긍정적이에요! 투자 가능성을 검토해 볼 만해요.", "#e8f5e9", "#2e7d32"
    elif nb > ng * 1.5:
        msg,bg,col = f"😟 '{target}'에 대한 부정적인 뉴스가 많아요. 투자 전 더 신중하게 살펴보세요.", "#ffebee", "#c62828"
    else:
        msg,bg,col = f"🤔 '{target}'에 대한 뉴스가 혼재해 있어요. 여러 뉴스를 꼼꼼히 읽어봐요!", "#fff8e1", "#f57f17"
    st.markdown(f"""
    <div class="mood-box" style="background:{bg};color:{col};border-color:{col}33;">{msg}</div>
    """, unsafe_allow_html=True)

    # 필터 + 뉴스 목록
    st.markdown('<div class="section-title">📋 뉴스 목록 (최신순)</div>', unsafe_allow_html=True)
    fopt = st.radio("필터", ["전체","🔴 호재만","🔵 악재만","⚪ 중립만"],
                    horizontal=True, label_visibility="collapsed", key="f")
    fmap = {"전체":None,"🔴 호재만":"good","🔵 악재만":"bad","⚪ 중립만":"neutral"}
    sig  = fmap[fopt]
    shown = [n for n in news if sig is None or n["signal"]==sig]

    if not shown:
        st.info("해당 조건의 뉴스가 없어요. 다른 필터를 선택해 보세요!")
    else:
        for it in shown: card(it)

    # 활동지 연계 메모
    st.markdown("---")
    st.markdown('<div class="section-title">📝 활동지 메모</div>', unsafe_allow_html=True)
    st.markdown(f"""
    <div style='background:#f0f4ff;border-radius:14px;padding:16px 18px;
         font-size:14px;color:#1a237e;line-height:1.8;margin-bottom:12px;'>
      위 뉴스를 읽고 활동지(4)번을 채워보세요!<br>
      ✅ <b>이 회사는 어떤 사업을 하나요?</b><br>
      ✅ <b>최근 뉴스·소식은?</b> — 호재·악재 뉴스 1개씩 골라 적어보세요.<br>
      ✅ <b>투자 근거</b> — "<i>~이기 때문에 투자하겠다(않겠다)</i>" 문장으로 써보세요.
    </div>""", unsafe_allow_html=True)
    st.text_area("뉴스를 보고 느낀 점을 메모해 두세요 ✏️", height=120,
                 placeholder=f"'{target}'는 최근 ~라는 뉴스가 있었다. 이것은 호재/악재인 것 같다. 왜냐하면...",
                 key=f"memo_{target}")

if __name__ == "__main__":
    main()
