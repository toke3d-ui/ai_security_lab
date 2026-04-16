import os
import re

import pandas as pd
import streamlit as st

# إعدادات الصفحة
st.set_page_config(
    page_title="AI Guard - Monitoring Center", page_icon="🛡️", layout="wide"
)

st.title("🛡️ مركز مراقبة الحارس الذكي")
st.markdown("---")

# مسار ملف السجل
LOG_FILE = "/home/toke3d/ai_security_lab/security.log"


def load_logs():
    logs = []
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, "r") as f:
            for line in f:
                # نمط استخراج البيانات: [التاريخ] ALERT: السبب | Input: النص
                match = re.search(r"\[(.*?)\] ALERT: (.*?) \| Input: (.*)", line)
                if match:
                    logs.append(
                        {
                            "التوقيت": match.group(1),
                            "نوع التنبيه": match.group(2),
                            "المحتوى المكتشف": match.group(3),
                        }
                    )
    return pd.DataFrame(logs)


df = load_logs()

if not df.empty:
    # --- قسم الإحصائيات (Metrics) ---
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("إجمالي التهديدات", len(df), delta_color="inverse")
    with col2:
        st.metric("آخر نشاط مشبوه", df["التوقيت"].iloc[-1].split()[-1])
    with col3:
        top_threat = df["نوع التنبيه"].mode()[0] if not df.empty else "N/A"
        st.metric("التهديد الأكثر تكراراً", top_threat)

    st.markdown("---")

    # --- قسم السجل التفاعلي ---
    st.subheader("📝 سجل الأحداث التفصيلي")

    # إضافة مربع بحث لتصفية السجلات
    search_query = st.text_input(
        "🔍 ابحث عن نص معين في السجلات (مثلاً: hack, sql, passwords):"
    )
    if search_query:
        df = df[df["المحتوى المكتشف"].str.contains(search_query, case=False)]

    # عرض الجدول بتنسيق أنيق
    st.dataframe(
        df.sort_values(by="التوقيت", ascending=False), use_container_width=True
    )

    # --- قسم الرسوم البيانية ---
    st.markdown("---")
    st.subheader("📊 تحليل بياني للتهديدات")
    chart_data = df["نوع التنبيه"].value_counts()
    st.bar_chart(chart_data)

else:
    st.warning(
        "⚠️ لم يتم العثور على سجلات حتى الآن. قم بتشغيل 'guard' وتنفيذ بعض المحاولات لتظهر البيانات هنا."
    )

# زر لتحديث البيانات يدوياً
if st.button("🔄 تحديث البيانات الآن"):
    st.rerun()
