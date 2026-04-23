import streamlit as st
import requests
import pandas as pd
import re
import math
from datetime import datetime
import plotly.express as px
import plotly.graph_objects as go

# --- Streamlit 페이지 기본 설정 ---
st.set_page_config(page_title="국민연금 모니터링", layout="wide")

# --- 정규식(Regex) 사전 세팅 ---
POS_REGEX = r"(찬성|화이팅|하이팅|♡|현명|똑똑|존경|옳은|스마트|참여|신박|♥|재미|대단|잘할|맛있|흥미|재밋|재밌|훌륭|응원|좋|좋은|감사|유익|최고|안심|다행|도움|명쾌|정확|기대|수고|파이팅|발전|칭찬|최상|만족|든든|친절|완벽|지지|혜택|보장|이익|긍정|희망|상승|알차|신뢰|투명|믿음|안전|확실|체계적|전문성|공정|합리적|안정적|국가보장|버팀목|안전망|안도|지킴이|수익|흑자|배당|방어|선방|우수|달성|회복|성공|자산증가|성장|수익률|대박|이득|쏠쏠|기여|불리기|선순환|보탬|효자|필수|편안|노후대비|노후준비|노후보장|연금부자|수령|지급|혜자|꿀|장점|유용|개선|극복|환영|동의|합의|소통|공감|상생|지속가능|혁신|올바른|해결|타당|노력|고맙|나이스|굿)"
NEG_REGEX = r"(개판|아쉽|철밥통|세금루팡|돈잔치|성과급 잔치|성과급|수수료|장난하냐|장난치나|정치|멋대로|한심|떨어|비리|비전문가|ㅄ|ㅅㅂ|꺼져|나가|욕|ㅈㄹ|지랄|병신|쓰레기|ㅡㅡ|헛소리|구라|믿거|이상|아부|무식|미흡|나쁜|고갈|최악|불안|문제|어렵|화|짜증|사기|세금|도둑|손해|불만|실망|낭비|의심|폐지|강제|부족|엉망|폭망|적자|분노|꼼수|착취|장난|거지|빚|삭감|하락|폭락|호구|우롱|손실|마이너스|파탄|파산|탕진|휴지조각|바닥|공중분해|혈세|위기|텅텅|폰지|다단계|삥뜯|강탈|갈취|불신|기만|조작|은폐|거짓|변명|핑계|무능|태만|방관|적폐|탁상행정|해지|탈퇴|거부|반대|억지|불공정|차별|역차별|개악|땜질|폭탄|부담|인상|연장|늦춤|박탈|갈등|의무|내돈|모욕|비하|나락|고집|강도|수탈|답답|심각|절망|암담|한숨|어처구니|기가막|분통|눈먼돈|피해|불확실)"
STRONG_POS_REGEX = r"(엄지척|왕~*멋|멋찜|멋짐|멋지|진취적|깨어있|완전 안심|신뢰하며|믿고 갑|최고의|응원합|든든합|갓|짱|대박|안심됩니다)"
STRONG_NEG_REGEX = r"(씨발|c발|C발|ㅅㅂ|개새|병신|ㅈㄹ|지랄|건드리지|손대지|망하|망했|사달|건들지|도둑놈|쓰레기|개판|장난치나|장난하냐|꺼져|마세요|어림없)"
SARCASM_REGEX = r"(뭘 잘|뭐가 잘|뭘 했다고|초등학생도|개나소나|원숭이도|나도 하겠|누가 못해|날로 먹|거저 먹|참도|참 잘도|대~*단|퍽이나|자~*알|어련하|자랑이다|쇼하네|고오맙|눈물나네|웃기고|가관|개콘|코미디|잘 돌아간다|박수|얼씨구|역대급이다|어이가|기가 차|기가차|어이없|어이 없|ㅋㅋ+.*?(잘|좋|훌륭|대단)|(잘|좋|훌륭|대단).*?ㅋㅋ+)"
NEGATION_REGEX = r"(보장\s*합니까|보장\s*하냐|만족\s*합시더|만족\s*해라|그게 다|끝인데|도움 안|도움안|기대 안|기대안|필요 없|필요없|소용 없|소용없|믿을 수 없|믿지 못|좋지 않|훌륭하지 않|안심 못|안심못|해결 안|의미 없|의미없|안 믿|못 믿|말은 그럴싸|똑바로|않다|안된다|안되네)"
CANCEL_NEG_REGEX = r"(걱정[^\s]*\s*없|사기[^\s]*\s*없|문제[^\s]*\s*없|이상[^\s]*\s*없|차라리|나을수도|나을 수도|낫다|낫지|나은 듯|나은듯|다행)"

CATEGORY_RULES = [
    {'cat': 'CEO', 'keywords': ['김성주', '이사장', 'CEO', '국회의원', '이런분', '위치', '누구', '대표', '수장', '인물', '리더', '대통령']},
    {'cat': '기초연금', 'keywords': ['기초연금', '노령수당', '어르신연금']},
    {'cat': '퇴직연금', 'keywords': ['퇴직연금', 'IRP', '퇴직금', '개인연금']},
    {'cat': '기금운용', 'keywords': ['부동산', '집값', '월세', '집주인', 'ETF', 'etf', '엔비디아', '애플', '주식', '투자', '수익', '코스닥', '코스피', '해외주식', '국내주식', '시장', '운용', '운영', '기금', '대체투자', '채권', '포트폴리오', '분산', '배당']},
    {'cat': '연금제도', 'keywords': ['가입', '수령', '수급', '나이', '금액', '제도', '의무', '연금액', '국민연금', '노령연금', '분할연금', '추납', '추후납부', '연기', '조기', '임의', '감액']},
    {'cat': '조직운영', 'keywords': ['성과급', '보너스', '공단', '본부', '개혁', '정부', '신뢰', '국가', '지원', '세금', '혈세', '국민']}
]

# --- 기능 함수 ---
def get_video_id(url):
    pattern = r"(?:https?:\/\/)?(?:www\.|m\.)?(?:youtube\.com\/(?:[^\/\n\s]+\/\S+\/|(?:v|e(?:mbed)?|shorts|live)\/|.*[?&]v=)|youtu\.be\/)([a-zA-Z0-9_-]{11})"
    match = re.search(pattern, url)
    return match.group(1) if match else None

def generate_trend_curve(published_at, total_views):
    start_date = datetime.strptime(published_at[:10], "%Y-%m-%d")
    end_date = datetime.now()
    duration_days = (end_date - start_date).days
    
    labels, data = [], []
    for i in range(6):
        point_date = start_date + pd.Timedelta(days=int(duration_days * (i / 5)))
        labels.append(point_date.strftime("%y.%m.%d"))
        
        view_point = 0 if i == 0 else int(total_views * math.log10((i * 1.8) + 1))
        if i == 5 or view_point > total_views:
            view_point = total_views
        data.append(view_point)
    return labels, data

def clean_word(word):
    return re.sub(r'(은|는|이|가|을|를|에|에서|로|으로|도|과|와|입니다|습니다|하네요|해요|네요|다)$', '', word)

@st.cache_data(show_spinner=False)
def fetch_and_analyze(video_id, api_key):
    # 1. 비디오 통계 수집
    stats_url = f"https://www.googleapis.com/youtube/v3/videos?part=statistics,snippet&id={video_id}&key={api_key}"
    res = requests.get(stats_url).json()
    
    if "items" not in res or len(res["items"]) == 0:
        return None, "영상 정보를 불러올 수 없습니다."
    
    stats = res["items"][0]["statistics"]
    snippet = res["items"][0]["snippet"]
    
    view_count = int(stats.get("viewCount", 0))
    like_count = int(stats.get("likeCount", 0))
    pub_date = snippet["publishedAt"]
    
    trend_labels, trend_data = generate_trend_curve(pub_date, view_count)
    
    # 2. 댓글 수집
    comments = []
    next_token = ""
    for _ in range(20): # 최대 2000개
        cmt_url = f"https://www.googleapis.com/youtube/v3/commentThreads?part=snippet&videoId={video_id}&maxResults=100&key={api_key}"
        if next_token:
            cmt_url += f"&pageToken={next_token}"
            
        cmt_res = requests.get(cmt_url)
        if cmt_res.status_code != 200:
            break
            
        cmt_data = cmt_res.json()
        for item in cmt_data.get("items", []):
            comments.append(item["snippet"]["topLevelComment"]["snippet"]["textOriginal"])
            
        next_token = cmt_data.get("nextPageToken", "")
        if not next_token:
            break
            
    # 3. 감성 및 문맥 분석
    analyzed_data = []
    for idx, text in enumerate(comments):
        # 감성 분석
        pos_count = len(re.findall(POS_REGEX, text))
        neg_count = len(re.findall(NEG_REGEX, text))
        
        strong_pos = len(re.findall(STRONG_POS_REGEX, text))
        strong_neg = len(re.findall(STRONG_NEG_REGEX, text, re.IGNORECASE))
        sarcasm = len(re.findall(SARCASM_REGEX, text))
        negation = len(re.findall(NEGATION_REGEX, text))
        cancel_neg = len(re.findall(CANCEL_NEG_REGEX, text))
        
        # 가중치 엎어치기 로직
        if strong_pos: pos_count += (strong_pos * 5)
        if strong_neg: neg_count += (strong_neg * 5)
        
        if cancel_neg:
            pos_count += (cancel_neg * 3)
            neg_count = max(0, neg_count - cancel_neg)
            
        if sarcasm:
            neg_count += (sarcasm * 4)
            
        if negation:
            pos_count = max(0, pos_count - negation)
            neg_count += (negation * 3)
            
        sent = '중립'
        if pos_count > neg_count: sent = '긍정'
        elif neg_count > pos_count: sent = '부정'
        
        # 카테고리 및 키워드 추출
        cat, key = '기타', '-'
        found_cat = False
        
        for rule in CATEGORY_RULES:
            matched_kws = [kw for kw in rule['keywords'] if kw.lower() in text.lower()]
            if matched_kws:
                cat = rule['cat']
                matched = matched_kws[0]
                
                # 스마트 단어 치환
                if matched in ['이런분', '위치', '누구', '김성주', '리더']: key = '이사장(CEO)'
                elif matched in ['엔비디아', '애플']: key = '해외투자(수익)'
                elif matched in ['부동산', '집값', '월세', '집주인']: key = '부동산투자'
                elif matched in ['수령', '수급', '금액']: key = '연금수령액'
                elif matched in ['세금', '혈세']: key = '국민세금'
                elif matched.lower() in ['etf']: key = 'ETF(투자)'
                elif matched in ['성과급', '보너스']: key = '성과급(보상)'
                else: key = matched
                
                found_cat = True
                break
                
        if not found_cat:
            words = re.sub(r'[^가-힣a-zA-Z0-9\s]', '', text).split()
            max_len = 0
            for w in words:
                clean = clean_word(w)
                if len(clean) >= 2 and len(clean) > max_len:
                    max_len = len(clean)
                    key = clean[:7]
            if key == '-': key = '의견'
            
        analyzed_data.append({
            "번호": idx + 1,
            "감성": sent,
            "분류": cat,
            "주요 키워드": key,
            "댓글 내용": text
        })
        
    df = pd.DataFrame(analyzed_data)
    
    return {
        "view_count": view_count,
        "like_count": like_count,
        "comment_count": len(comments),
        "pub_date": pub_date[:10],
        "trend_labels": trend_labels,
        "trend_data": trend_data,
        "df": df
    }, None


# --- UI 구성 ---
st.title("📊 국민연금X지식인사이드 모니터링")
st.markdown("유튜브 영상의 데이터를 분석하고 보고용 감성 분석 결과를 제공합니다.")

col_url, col_key = st.columns([3, 1])
with col_url:
    video_url = st.text_input("유튜브 영상 URL", "https://youtu.be/fNHLffyXnQM?si=USnJ1ZClUD3t5B1o")
with col_key:
    api_key = st.text_input("YouTube API Key", "AIzaSyATRxtdb3zvf5MePNh6yfwS5Xb-ZGqeIG8", type="password")

if st.button("데이터 수집 및 분석 시작", type="primary"):
    video_id = get_video_id(video_url)
    if not video_id:
        st.error("유효하지 않은 유튜브 URL입니다.")
    else:
        with st.spinner("유튜브 데이터를 수집하고 정밀 분석 중입니다..."):
            result, error = fetch_and_analyze(video_id, api_key)
            
        if error:
            st.error(error)
        else:
            st.success("분석이 완료되었습니다!")
            
            # 1. 상단 메트릭
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("총 조회수", f"{result['view_count']:,}회")
            m2.metric("좋아요 수", f"{result['like_count']:,}개")
            m3.metric("수집된 댓글 수", f"{result['comment_count']:,}개")
            m4.metric("영상 게시일", result['pub_date'])
            
            st.markdown("---")
            
            # 2. 차트 영역
            c1, c2, c3 = st.columns(3)
            
            # 누적 조회수 추이
            with c1:
                st.subheader("📈 누적 조회수 추이 (시뮬레이션)")
                fig_trend = px.line(x=result['trend_labels'], y=result['trend_data'], markers=True)
                fig_trend.update_traces(line_color='#004792', fill='tozeroy')
                fig_trend.update_layout(xaxis_title="", yaxis_title="조회수", margin=dict(l=0, r=0, t=30, b=0))
                st.plotly_chart(fig_trend, use_container_width=True)
                
            df = result['df']
            
            # 댓글 감성 분포
            with c2:
                st.subheader("😊 댓글 감성 분포")
                if not df.empty:
                    sent_counts = df['감성'].value_counts().reset_index()
                    fig_pie = px.pie(sent_counts, names='감성', values='count', 
                                     color='감성', color_discrete_map={'긍정':'#4caf50', '부정':'#f44336', '중립':'#9e9e9e'}, hole=0.4)
                    fig_pie.update_traces(textinfo='percent+label', textfont_size=14, textfont_color='white')
                    fig_pie.update_layout(margin=dict(l=0, r=0, t=30, b=0), showlegend=False)
                    st.plotly_chart(fig_pie, use_container_width=True)
                else:
                    st.info("댓글 데이터가 없습니다.")

            # 주제별 감성 현황
            with c3:
                st.subheader("📊 주제별 감성 현황")
                if not df.empty:
                    cat_sent = df.groupby(['분류', '감성']).size().reset_index(name='count')
                    # 비율 계산
                    cat_total = cat_sent.groupby('분류')['count'].transform('sum')
                    cat_sent['percent'] = (cat_sent['count'] / cat_total * 100).round(1)
                    
                    fig_bar = px.bar(cat_sent, x='분류', y='percent', color='감성',
                                     color_discrete_map={'긍정':'#4caf50', '부정':'#f44336', '중립':'#9e9e9e'}, text='percent')
                    fig_bar.update_traces(texttemplate='%{text}%', textposition='inside', textfont_color='white')
                    fig_bar.update_layout(barmode='stack', xaxis_title="", yaxis_title="비율(%)", margin=dict(l=0, r=0, t=30, b=0), showlegend=False)
                    st.plotly_chart(fig_bar, use_container_width=True)
                else:
                    st.info("댓글 데이터가 없습니다.")
                    
            st.markdown("---")
            
            # 3. 데이터 테이블
            st.subheader("📝 전체 댓글 분석 데이터 (정밀 분석)")
            
            # 감성별 색상 스타일링 함수
            def color_sentiment(val):
                color = '#e3f2fd' if val == '긍정' else '#ffebee' if val == '부정' else '#f5f5f5'
                text_color = '#1976d2' if val == '긍정' else '#d32f2f' if val == '부정' else '#616161'
                return f'background-color: {color}; color: {text_color}; font-weight: bold;'
            
            if not df.empty:
                st.dataframe(
                    df.style.map(color_sentiment, subset=['감성']),
                    use_container_width=True,
                    height=500
                )
                
                # 엑셀 다운로드 버튼
                excel_data = df.to_csv(index=False).encode('utf-8-sig')
                st.download_button(
                    label="📥 엑셀(CSV) 파일로 다운로드",
                    data=excel_data,
                    file_name=f"국민연금_댓글분석_{datetime.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv",
                )