import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from database.db_manager import DatabaseManager
from ml.intent_predictor import IntentPredictor
import os

# Page Config
st.set_page_config(page_title="Shopper Intent AI", layout="wide")

# Theme / CSS
st.markdown("""
    <style>
    .main { background-color: #0B0F19; color: white; }
    .stApp { background-color: #0B0F19; }
    [data-testid="stSidebar"] { background-color: #111827; }
    h1, h2, h3 { color: #3B82F6 !important; }
    .stTabs [data-baseweb="tab-list"] { background-color: #111827; }
    .stTabs [data-baseweb="tab"] { color: #9CA3AF; }
    .stTabs [aria-selected="true"] { color: #10B981 !important; border-bottom-color: #10B981 !important; }
    </style>
""", unsafe_allow_html=True)

db = DatabaseManager()
predictor = IntentPredictor()

st.title("🛒 Online Shoppers Purchasing Intention Platform")
st.markdown("---")

tab1, tab2, tab3, tab4 = st.tabs(["📊 Yönetici Özeti", "🧠 Niyet Simülatörü", "🧪 SQL Lab", "⚙️ Veri Yönetimi"])

# --- TAB 1: EXECUTIVE SUMMARY ---
with tab1:
    st.header("İş Zekası ve Dönüşüm Analitiği")
    col1, col2, col3 = st.columns(3)
    
    conn = db.get_connection()
    
    total_sessions = pd.read_sql_query("SELECT COUNT(*) FROM Sessions", conn).iloc[0, 0]
    total_revenue = pd.read_sql_query("SELECT SUM(transaction_amount) FROM Transactions", conn).iloc[0, 0]
    conv_rate = pd.read_sql_query("SELECT conversion_rate FROM vw_ConversionFunnel ORDER BY total_sessions DESC LIMIT 1", conn).iloc[0, 0]
    
    col1.metric("Toplam Oturum", f"{total_sessions:,}")
    col2.metric("Toplam Gelir", f"${total_revenue:,.2f}")
    col3.metric("Ort. Dönüşüm Oranı", f"%{conv_rate}")
    
    # Graphs
    st.subheader("Aylık Dönüşüm Hunisi")
    df_funnel = pd.read_sql_query("SELECT * FROM vw_ConversionFunnel", conn)
    fig_funnel = px.bar(df_funnel, x='month', y='total_sessions', color='conversion_rate', 
                        title="Aylara Göre Oturum ve Dönüşüm Oranları",
                        color_continuous_scale='Viridis')
    st.plotly_chart(fig_funnel, use_container_width=True)
    
    st.subheader("Ziyaretçi Tipine Göre Gelir Dağılımı")
    df_visitor_rev = pd.read_sql_query("""
        SELECT v.visitor_type, SUM(t.transaction_amount) as total_rev
        FROM Visitors v
        JOIN Sessions s ON v.visitor_id = s.visitor_id
        JOIN Transactions t ON s.session_id = t.session_id
        GROUP BY v.visitor_type
    """, conn)
    fig_pie = px.pie(df_visitor_rev, values='total_rev', names='visitor_type', hole=0.4,
                     color_discrete_sequence=['#3B82F6', '#10B981', '#F59E0B'])
    st.plotly_chart(fig_pie, use_container_width=True)
    conn.close()

# --- TAB 2: INTENT SIMULATOR ---
with tab2:
    st.header("Canlı Satın Alma Niyeti Simülatörü (AI)")
    
    with st.form("prediction_form"):
        c1, c2, c3 = st.columns(3)
        v_type = c1.selectbox("Ziyaretçi Tipi", ["Returning_Visitor", "New_Visitor", "Other"])
        month = c2.selectbox("Ay", ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'June', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'])
        weekend = c3.checkbox("Hafta Sonu mu?")
        
        c4, c5, c6 = st.columns(3)
        admin_p = c4.number_input("Yönetimsel Sayfa Sayısı", 0, 50, 2)
        admin_d = c5.number_input("Yönetimsel Süre (sn)", 0.0, 5000.0, 50.0)
        info_p = c6.number_input("Bilgilendirme Sayfa Sayısı", 0, 50, 1)
        
        c7, c8, c9 = st.columns(3)
        info_d = c7.number_input("Bilgilendirme Süresi (sn)", 0.0, 5000.0, 20.0)
        prod_p = c8.number_input("Ürün Sayfa Sayısı", 0, 200, 10)
        prod_d = c9.number_input("Ürün Süresi (sn)", 0.0, 10000.0, 300.0)
        
        c10, c11, c12 = st.columns(3)
        bounce = c10.slider("Hemen Çıkma Oranı (Bounce)", 0.0, 0.2, 0.01)
        exit_r = c11.slider("Çıkış Oranı (Exit)", 0.0, 0.2, 0.02)
        page_v = c12.number_input("Sayfa Değeri (Page Value)", 0.0, 500.0, 0.0)
        
        special_day = st.slider("Özel Gün Yakınlığı", 0.0, 1.0, 0.0)
        
        submit = st.form_submit_button("Niyeti Hesapla ve Kaydet")
        
    if submit:
        input_data = {
            "visitor_type": v_type, "is_weekend": int(weekend),
            "month": month, "special_day_proximity": special_day,
            "administrative_pages": admin_p, "administrative_duration": admin_d,
            "informational_pages": info_p, "informational_duration": info_d,
            "product_related_pages": prod_p, "product_related_duration": prod_d,
            "bounce_rates": bounce, "exit_rates": exit_r, "page_values": page_v
        }
        
        pred, prob = predictor.predict(input_data)
        
        # Save to DB
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO Visitors (visitor_type, is_weekend) VALUES (?, ?)", (v_type, weekend))
        v_id = cursor.lastrowid
        cursor.execute("INSERT INTO Sessions (visitor_id, month, special_day_proximity) VALUES (?, ?, ?)", (v_id, month, special_day))
        s_id = cursor.lastrowid
        cursor.execute("""
            INSERT INTO PageMetrics (session_id, administrative_pages, administrative_duration, 
                                    informational_pages, informational_duration, 
                                    product_related_pages, product_related_duration, 
                                    bounce_rates, exit_rates, page_values)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (s_id, admin_p, admin_d, info_p, info_d, prod_p, prod_d, bounce, exit_r, page_v))
        conn.commit()
        conn.close()
        
        db.log_prediction(s_id, pred, prob)
        
        if pred == 1:
            st.success(f"🚀 YÜKSEK SATIN ALMA NİYETİ! Olasılık: %{prob*100:.2f}")
        else:
            st.warning(f"📉 Düşük Satın Alma Niyeti. Olasılık: %{prob*100:.2f}")

# --- TAB 3: SQL LAB ---
with tab3:
    st.header("SQL Laboratuvarı & Şema Gezgini")
    
    col_sql, col_schema = st.columns([2, 1])
    
    with col_sql:
        st.subheader("Hazır Analitik Sorgular")
        presets = {
            "Trafik Kaynağına Göre Dönüşüm": "SELECT ts.source_name, COUNT(s.session_id) as total, SUM(t.revenue_generated) as sales FROM TrafficSources ts JOIN Sessions s ON ts.source_id = s.source_id JOIN Transactions t ON s.session_id = t.session_id GROUP BY 1 ORDER BY 3 DESC",
            "Aylık Gelir Hunisi (VIEW)": "SELECT * FROM vw_ConversionFunnel",
            "En Yüksek Niyetli Ziyaretçiler (VIEW)": "SELECT * FROM vw_HighIntentVisitors LIMIT 20",
            "Trigger İstatistik Tablosu (VisitorStats)": "SELECT * FROM VisitorStats",
            "Hafta Sonu vs Hafta İçi Analizi": "SELECT v.is_weekend, COUNT(*) as count, AVG(t.revenue_generated)*100 as conv_rate FROM Visitors v JOIN Sessions s ON v.visitor_id = s.visitor_id JOIN Transactions t ON s.session_id = t.session_id GROUP BY 1",
            "Son AI Tahmin Logları": "SELECT * FROM PredictionLogs ORDER BY logged_at DESC LIMIT 10"
        }
        selected_preset = st.selectbox("Sorgu Şablonu Seçin", list(presets.keys()))
        query_input = st.text_area("SQL Sorgusu Düzenle/Yaz", presets[selected_preset], height=150)
        
        if st.button("Sorguyu Çalıştır"):
            try:
                conn = db.get_connection()
                df_res = pd.read_sql_query(query_input, conn)
                st.dataframe(df_res, use_container_width=True)
                conn.close()
            except Exception as e:
                st.error(f"Hata: {e}")

    with col_schema:
        st.subheader("ER Diyagramı (İlişkisel Şema)")
        # Simple Visual representation using Plotly or Text
        st.code("""
        Visitors (1) <--- Sessions (N)
        TrafficSources (1) <--- Sessions (N)
        Sessions (1) <--- PageMetrics (1)
        Sessions (1) <--- Transactions (1)
        Sessions (1) <--- PredictionLogs (N)
        """, language="text")
        
        st.info("İlişkiler: ON DELETE CASCADE")
        
        st.subheader("Tablo Yapıları")
        conn = db.get_connection()
        tables = pd.read_sql_query("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite%'", conn)
        selected_table = st.selectbox("Tablo Detayı", tables['name'].tolist())
        if selected_table:
            details = pd.read_sql_query(f"PRAGMA table_info({selected_table})", conn)
            st.write(details[['name', 'type']])
        conn.close()

# --- TAB 4: CRUD ---
with tab4:
    st.header("Veri Yönetimi (CRUD)")
    
    crud_mode = st.radio("İşlem Seçin", ["Listele/Sil", "Hızlı Ekle"])
    
    conn = db.get_connection()
    if crud_mode == "Listele/Sil":
        df_visitors = pd.read_sql_query("SELECT * FROM Visitors ORDER BY visitor_id DESC LIMIT 50", conn)
        st.subheader("Son 50 Ziyaretçi")
        st.dataframe(df_visitors, use_container_width=True)
        
        delete_id = st.number_input("Silinecek Ziyaretçi ID", min_value=1)
        if st.button("Ziyaretçiyi Sil"):
            cursor = conn.cursor()
            cursor.execute("DELETE FROM Visitors WHERE visitor_id = ?", (delete_id,))
            conn.commit()
            st.rerun()
            
    elif crud_mode == "Hızlı Ekle":
        st.subheader("Yeni Ziyaretçi Ekle")
        new_v_type = st.selectbox("Tip", ["Returning_Visitor", "New_Visitor", "Other"], key="new_v")
        new_weekend = st.checkbox("Hafta sonu mu?", key="new_w")
        if st.button("Kaydet"):
            cursor = conn.cursor()
            cursor.execute("INSERT INTO Visitors (visitor_type, is_weekend) VALUES (?, ?)", (new_v_type, new_weekend))
            conn.commit()
            st.success("Ziyaretçi eklendi.")
            
    conn.close()
