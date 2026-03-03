import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import time
import requests
from io import BytesIO
from fpdf import FPDF

# ====================== إعداد الصفحة ======================
st.set_page_config(page_title="مؤشر التصعيد AEI v3.2", layout="wide", page_icon="📊")
st.title("📈 مؤشر التصعيد المتقدم")
st.subheader("AEI v3.2 | مع الحرب السيبرانية • متصل بالإنترنت")
st.caption("3 مارس 2026 | تحديث 18:00 (بتوقيت السعودية) — اليوم الـ5")

# ====================== Sidebar: API Key + تحديث ======================
with st.sidebar:
    st.header("⚙️ الإعدادات")
    api_key = st.text_input("NewsAPI Key (مجاني من newsapi.org)", type="password", value="")
    auto_update = st.checkbox("تحديث تلقائي كل 30 ثانية", value=False)
    
    if st.button("🔄 تحديث البيانات الآن"):
        st.rerun()

# ====================== البيانات الأساسية ======================
data = {
    "الطرف": ["أستراليا", "كندا", "الولايات المتحدة", "روسيا", "إسرائيل", "ألمانيا", "الصين", "تركيا", "السعودية", "الإمارات", "إيران", "العراق", "قطر", "سوريا", "لبنان", "مصر", "الهند"],
    "الرصيد الحالي": [93, 89, 82, 85, 76, 80, 75, 77, 68, 64, 65, 63, 55, 56, 50, 71, 73],
    "التأثير السيبراني": [0, 0, 3, 0, 4, -1, -1, 0, -2, -2, 2, -1, -4, -1, -1, -1, -1],
    "الرصيد طويل الأمد": [96, 92, 85, 88, 80, 77, 84, 79, 74, 71, 60, 59, 67, 54, 47, 74, 79],
    "عدم اليقين ±": [3, 2, 4, 4, 5, 3, 6, 4, 5, 5, 6, 6, 8, 7, 6, 4, 5]
}
df = pd.DataFrame(data)

# ====================== قسم الأخبار الحقيقية (API متصل) ======================
st.subheader("📰 آخر الأخبار الحقيقية (من NewsAPI)")
if api_key:
    try:
        url = f"https://newsapi.org/v2/everything?q=Qatar+LNG+OR+Iran+attack+OR+Middle+East+energy&sortBy=publishedAt&apiKey={api_key}"
        response = requests.get(url, timeout=10)
        articles = response.json().get("articles", [])[:5]
        
        for article in articles:
            with st.expander(f"🗞️ {article['title']}"):
                st.write(article['description'])
                st.caption(f"المصدر: {article['source']['name']} | {article['publishedAt']}")
                st.link_button("اقرأ المقال كاملاً", article['url'])
    except:
        st.error("خطأ في جلب الأخبار – تأكد من صحة الـ API Key")
else:
    st.info("أدخل NewsAPI Key في الشريط الجانبي لجلب أخبار حقيقية فورية")

# ====================== الجدول + التصدير ======================
st.subheader("📋 الرصيد الحالي للدول")

col_btn1, col_btn2 = st.columns(2)
with col_btn1:
    if st.button("📥 تصدير إلى Excel"):
        output = BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, index=False)
        st.download_button(
            label="تحميل ملف Excel الآن",
            data=output.getvalue(),
            file_name=f"مؤشر_التصعيد_AEI_{datetime.now().strftime('%Y%m%d')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

with col_btn2:
    if st.button("📥 تصدير إلى PDF"):
        pdf = FPDF()
        pdf.add_page()
        pdf.add_font('DejaVu', '', 'DejaVuSans.ttf', uni=True)  # لو عندك خط عربي
        pdf.set_font("Arial", size=12)
        pdf.cell(200, 10, txt="مؤشر التصعيد المتقدم AEI v3.2", ln=True, align='C')
        pdf.cell(200, 10, txt=f"التاريخ: {datetime.now().strftime('%Y-%m-%d %H:%M')}", ln=True, align='C')
        
        # جدول بسيط
        pdf.set_font("Arial", size=10)
        for i, row in df.iterrows():
            pdf.cell(40, 10, txt=str(row["الطرف"]), border=1)
            pdf.cell(30, 10, txt=str(row["الرصيد الحالي"]), border=1)
            pdf.cell(30, 10, txt=str(row["التأثير السيبراني"]), border=1)
            pdf.cell(30, 10, txt=str(row["الرصيد طويل الأمد"]), border=1)
            pdf.ln()
        
        pdf_output = BytesIO()
        pdf.output(pdf_output, 'S')
        st.download_button(
            label="تحميل ملف PDF الآن",
            data=pdf_output.getvalue(),
            file_name=f"مؤشر_التصعيد_AEI_{datetime.now().strftime('%Y%m%d')}.pdf",
            mime="application/pdf"
        )

st.dataframe(df.style.apply(lambda x: ['background-color: #10b981; color:white' if v>75 else 'background-color: #ef4444; color:white' for v in x], subset=['الرصيد الحالي']), use_container_width=True, height=600)

# ====================== المخططات ======================
col1, col2 = st.columns(2)
with col1:
    fig_bar = px.bar(df, x="الرصيد الحالي", y="الطرف", orientation='h', text="التأثير السيبراني", color="الرصيد الحالي")
    st.plotly_chart(fig_bar, use_container_width=True)

with col2:
    fig_long = px.bar(df, x="الرصيد طويل الأمد", y="الطرف", orientation='h', color="الرصيد طويل الأمد")
    st.plotly_chart(fig_long, use_container_width=True)

# ====================== التحديث التلقائي ======================
if auto_update:
    with st.spinner("جاري التحديث التلقائي..."):
        time.sleep(30)
        st.rerun()

st.caption(f"آخر تحديث: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | AEI v3.2 • متصل بالإنترنت")