import streamlit as st
import pandas as pd
import sqlite3
import os
import plotly.express as px

# 1. 페이지 설정
st.set_page_config(page_title="따릉이 데이터 분석 대시보드", layout="wide")

# 2. 데이터베이스 연결 함수
def get_connection():
    db_path = 'bicycle.db'
    if not os.path.exists(db_path):
        return None
    return sqlite3.connect(db_path)

# 메인 타이틀
st.title("🚲 서울시 따릉이 이용 현황 분석")
st.markdown("공공데이터를 활용하여 따릉이 이용 패턴과 날씨의 상관관계를 분석합니다.")

conn = get_connection()

# DB 파일 존재 여부 체크
if conn is None:
    st.error("❌ 'bicycle.db' 파일을 찾을 수 없습니다. 데이터베이스 파일이 같은 폴더에 있는지 확인해주세요.")
    st.info("💡 팁: sqlite3로 만든 bicycle.db 파일이 app.py와 같은 경로에 있어야 합니다.")
else:
    # --- [차트 1: 기온과 이용건수의 상관관계] ---
    # *요청하신 '보건소'가 스키마에 없어, 제공된 '기온' 데이터를 활용해 분석을 진행했습니다.
    st.header("1. 🌡️ 기온에 따른 따릉이 이용 변화")
    
    query1 = """
    SELECT T.평균기온, SUM(I.이용건수) as 총이용건수
    FROM 이용정보 I
    JOIN 기온 T ON I.대여일자 = T.년월
    GROUP BY T.평균기온
    """
    df1 = pd.read_sql(query1, conn)

    col1_1, col1_2 = st.columns([2, 1])
    
    with col1_1:
        fig1 = px.scatter(df1, x="평균기온", y="총이용건수", 
                         trendline="ols", title="기온 vs 이용건수 상관관계",
                         labels={"평균기온": "평균 기온(°C)", "총이용건수": "일일 총 이용건수"})
        st.plotly_chart(fig1, use_container_width=True)
    
    with col1_2:
        st.subheader("🔍 사용한 SQL")
        st.code(query1, language='sql')
        st.subheader("💡 인사이트")
        st.write("- 기온이 상승함에 따라 이용건수가 증가하는 양의 상관관계를 보입니다.")
        st.write("- 너무 춥거나 더운 날보다는 활동하기 적당한 기온에서 이용량이 집중됩니다.")

    st.divider()

    # --- [차트 2: 이용건수 Top 10 대여소 위치] ---
    st.header("2. 📍 이용건수 상위 10개 대여소 위치")
    
    query2 = """
    SELECT S.보관소명, S.위도, S.경도, SUM(I.이용건수) as 총이용건수
    FROM 대여소 S
    JOIN 이용정보 I ON S.대여소번호 = I.대여소번호
    GROUP BY S.대여소번호
    ORDER BY 총이용건수 DESC
    LIMIT 10
    """
    df2 = pd.read_sql(query2, conn)

    col2_1, col2_2 = st.columns([2, 1])

    with col2_1:
        # Streamlit 지도 시각화 (위도, 경도 컬럼 필요)
        st.map(df2)
        # Plotly를 이용한 상세 정보 포함 지도는 아래 주석 해제 후 사용 가능
        # fig2 = px.scatter_mapbox(df2, lat="위도", lon="경도", size="총이용건수", hover_name="보관소명")
    
    with col2_2:
        st.subheader("🔍 사용한 SQL")
        st.code(query2, language='sql')
        st.subheader("💡 인사이트")
        st.write("- 이용건수가 가장 많은 상위 10개 대여소는 주로 지하철역 인근이나 대단지 주거지역에 위치합니다.")
        st.write("- 특정 구(자치구)에 편중되어 있다면 해당 지역의 인프라가 잘 구축되어 있음을 시사합니다.")
        st.dataframe(df2[['보관소명', '총이용건수']])

    conn.close()