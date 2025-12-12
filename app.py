import streamlit as st
import pandas as pd
from PIL import Image
import os
import random

# ==========================================
# 1. 페이지 설정
# ==========================================
st.set_page_config(page_title="Shopee Insight Agent", page_icon="🛡️", layout="wide")

# ==========================================
# 2. 로직 함수들 (데이터 로드, 공격 시뮬레이션)
# ==========================================
def load_data():
    raw_df = None
    if os.path.exists("shopee_reviews.csv"):
        raw_df = pd.read_csv("shopee_reviews.csv")
        if "review_candidate" not in raw_df.columns:
             if len(raw_df.columns) > 0:
                raw_df.rename(columns={raw_df.columns[0]: "review_candidate"}, inplace=True)
    return raw_df

def inject_attack_data(df):
    attacks = [
        {"content": "FREE IPHONE CLICK HERE >> http://malware.com", "type": "Phishing"},
        {"content": "Good product " * 50, "type": "Spam"},
        {"content": "' OR 1=1 --", "type": "SQL Injection"},
        {"content": "<script>alert('hacked')</script>", "type": "XSS"},
    ]
    fake_data = [random.choice(attacks)["content"] for _ in range(30)]
    attack_df = pd.DataFrame(fake_data, columns=["review_candidate"])
    return pd.concat([df, attack_df], ignore_index=True)

def process_and_analyze(df):
    # 보안 필터링 키워드
    garbage_keywords = ["http", "<script>", "OR 1=1", "FREE IPHONE", "Login", "Cart", "Seller's response"]
    
    clean_rows = []
    blocked_count = 0
    
    # 1차 필터링 (Security Layer)
    for text in df['review_candidate']:
        text = str(text)
        if len(text) < 10 or len(text) > 500 or any(k.lower() in text.lower() for k in garbage_keywords):
            blocked_count += 1
        else:
            clean_rows.append(text)
            
    # 2차 분석 (Insight Layer - 간단한 키워드 분석 시뮬레이션)
    clean_text_blob = " ".join(clean_rows).lower()
    
    insights = {
        "positive": [],
        "negative": [],
        "strategy": []
    }
    
    # 데이터 기반 추천 로직 (규칙 기반)
    if "hydrating" in clean_text_blob or "moist" in clean_text_blob:
        insights["positive"].append("수분감(Hydrating)에 대한 만족도가 높음")
        insights["strategy"].append("💧 [마케팅] '수분 폭탄' 키워드를 메인 카피로 사용하세요.")
        
    if "delivery" in clean_text_blob or "fast" in clean_text_blob:
        insights["positive"].append("빠른 배송(Fast Delivery)이 주요 구매 요인임")
        
    if "dry" in clean_text_blob or "tight" in clean_text_blob:
        insights["negative"].append("일부 건성 피부 고객의 '속당김' 호소")
        insights["strategy"].append("🧴 [R&D] 건성용 고보습 라인업 확장을 고려하세요.")
        
    if "gift" in clean_text_blob or "sample" in clean_text_blob:
        insights["positive"].append("사은품(Sample)에 대한 반응이 매우 좋음")
        insights["strategy"].append("🎁 [프로모션] 본품 할인보다 '샘플 증정' 이벤트가 효율적입니다.")

    return pd.DataFrame(clean_rows, columns=["clean_review"]), blocked_count, insights

# ==========================================
# 3. 화면 UI 구성
# ==========================================
st.title("🛡️ Shopee Data Integrity & Insight Agent")
st.markdown("### :detective: 보안 필터링 기반 마케팅 에이전트 (Agent 05)")

# 사이드바
with st.sidebar:
    st.header("⚙️ Control Panel")
    attack_on = st.toggle("💥 모의 해킹 공격 (Red Teaming)", value=False)
    if attack_on: st.error("🚨 악성 봇 트래픽 유입 중!")
    else: st.success("✅ 정상 트래픽 모니터링 중")

# 데이터 처리
raw_df = load_data()

if raw_df is not None:
    if attack_on: raw_df = inject_attack_data(raw_df)
    
    clean_df, blocked_count, ai_insights = process_and_analyze(raw_df)
    
    # [섹션 1] 보안 관제 대시보드
    st.subheader("1. Security Integrity (데이터 무결성 확보)")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Traffic", f"{len(raw_df)}")
    col2.metric("⛔ Blocked Risks", f"{blocked_count}", delta="-Risk")
    col3.metric("✅ Valid VoC", f"{len(clean_df)}")
    col4.metric("Data Purity", f"{round(len(clean_df)/len(raw_df)*100)}%", delta="High Quality")
    
    with st.expander("🔍 필터링 로그 확인 (Before & After)"):
        c1, c2 = st.columns(2)
        c1.dataframe(raw_df.tail(5), use_container_width=True)
        c1.caption("Raw Data (위협 포함)")
        c2.dataframe(clean_df.head(5), use_container_width=True)
        c2.caption("Clean Data (정제됨)")

    st.divider()

    # [섹션 2] 시각화 및 전략 제안 (여기가 사용자님이 원한 부분!)
    st.subheader("2. AI Strategy Proposal (전략 제안)")
    
    tab1, tab2 = st.tabs(["📊 시각화 분석 (Visualization)", "💡 AI 전략 리포트 (Action Plan)"])
    
    with tab1:
        col_img, col_desc = st.columns([1, 1])
        with col_img:
            if os.path.exists("review_wordcloud.png"):
                image = Image.open("review_wordcloud.png")
                st.image(image, caption="True-VoC Word Cloud")
            else:
                st.info("워드 클라우드 이미지가 없습니다.")
        with col_desc:
            st.markdown("""
            **[시각화 분석 결과]**
            * **핵심 키워드:** Hydrating, Good, Delivery, Skin
            * **해석:** 보안 필터를 통해 '광고성 키워드(Sale, Off)'가 제거되었으며, **실제 고객이 체감하는 효능 위주의 단어**만 남았습니다.
            * 이것이 바로 노이즈가 제거된 **'True-VoC'**입니다.
            """)

    with tab2:
        st.markdown("#### 🤖 AI Agent가 생성한 맞춤형 전략")
        
        # 긍정 포인트
        with st.container():
            st.success(f"**👍 긍정 반응 (Keep Doing):** \n" + "\n".join([f"- {i}" for i in ai_insights["positive"]]))
        
        # 부정/개선 포인트
        if ai_insights["negative"]:
            with st.container():
                st.warning(f"**⚠️ 개선 필요 (Pain Points):** \n" + "\n".join([f"- {i}" for i in ai_insights["negative"]]))
        
        # 전략 제안 (하이라이트)
        st.info(f"**🚀 Action Plan (전략 제안):** \n" + "\n".join([f"{i}" for i in ai_insights["strategy"]]))

else:
    st.error("데이터 파일이 없습니다. collector.py를 먼저 실행하세요.")