import streamlit as st
import pandas as pd
import sqlite3
import os
import time

# --- SAYFA AYARLARI ---
st.set_page_config(
    page_title="Naslı Altyapı",
    page_icon="👑",
    layout="centered",
    initial_sidebar_state="auto"
)

# --- İMPARATOR CSS (SİYAH & GOLD TASARIM) ---
st.markdown("""
    <style>
    /* GENEL ARKAPLAN */
    .stApp { background-color: #000000; color: #d4af37; }
    
    /* YAN MENÜ */
    section[data-testid="stSidebar"] { background-color: #111111; border-right: 1px solid #d4af37; }
    
    /* YAZILAR */
    h1, h2, h3, h4, label, .stMarkdown, p, span, div { color: #d4af37 !important; font-family: 'Segoe UI', sans-serif; }
    
    /* TABLO TASARIMI */
    .stDataFrame { border: 1px solid #333; border-radius: 5px; }
    
    /* INPUT KUTULARI */
    .stTextInput input, .stNumberInput input, .stSelectbox div[data-baseweb="select"] {
        color: #ffffff !important; 
        background-color: #222222 !important;
        border: 1px solid #d4af37;
        border-radius: 8px;
    }
    
    /* BUTONLAR */
    .stButton>button { 
        background-color: #d4af37; 
        color: #000000; 
        border-radius: 8px; 
        font-weight: bold; 
        border: none;
        padding: 0.6rem;
        width: 100%;
        transition: 0.3s;
    }
    .stButton>button:hover { background-color: #ffffff; box-shadow: 0 0 15px #d4af37; transform: scale(1.02); }
    
    /* KART GÖRÜNÜMÜ KUTULARI */
    .css-card {
        background-color: #1a1a1a;
        padding: 15px;
        border-radius: 10px;
        border-left: 5px solid #d4af37;
        margin-bottom: 10px;
    }
    
    /* İSTATİSTİK RAKAMLARI */
    div[data-testid="stMetricValue"] { color: #ffffff !important; font-size: 1.8rem !important; }
    div[data-testid="stMetricLabel"] { color: #d4af37 !important; }
    
    /* GİZLENECEK STANDART OGE'LER */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    </style>
    """, unsafe_allow_html=True)

# --- VERİTABANI BAĞLANTISI (AKILLI ADRES) ---
MEVCUT_KLASOR = os.path.dirname(os.path.abspath(__file__))
DB_FILE = os.path.join(MEVCUT_KLASOR, 'nasli_altyapi.db')

GIZLI_KELIMELER = ['password', 'sifre', 'parola', 'hash', 'salt', 'token', 'created_at']

def baglanti_al():
    return sqlite3.connect(DB_FILE, check_same_thread=False)

def metin_duzenle(metin):
    """ tbl_personel -> Personel """
    if not metin: return ""
    yeni = metin
    if yeni.startswith("tbl_"): yeni = yeni[4:]
    elif yeni.startswith("tb_"): yeni = yeni[3:]
    return yeni.replace("_", " ").title()

# --- YAN MENÜ ---
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/5556/5556468.png", width=80)
    st.title("YÖNETİM PANELİ")
    st.caption("Naslı Altyapı Sistemleri")
    
    if st.button("🔄 SİSTEMİ YENİLE"):
        st.cache_data.clear()
        st.rerun()
    
    st.markdown("---")
    
    secilen_tablo = None
    if os.path.exists(DB_FILE):
        try:
            conn = baglanti_al()
            cur = conn.cursor()
            cur.execute("SELECT name FROM sqlite_master WHERE type='table';")
            tablolar = [row[0] for row in cur.fetchall()]
            conn.close()
            
            if tablolar:
                secilen_tablo = st.selectbox(
                    "📂 ÇALIŞMA ALANI:", 
                    tablolar, 
                    format_func=metin_duzenle,
                    index=None,
                    placeholder="Tablo Seçiniz..."
                )
            else:
                st.warning("Veritabanı boş.")
        except:
            st.error("Veritabanı hatası.")
    else:
        st.error("Veritabanı bulunamadı!")

# --- ANA EKRAN ---
if secilen_tablo:
    baslik = metin_duzenle(secilen_tablo)
    st.title(f"👑 {baslik}")
    
    # Veri Çekme
    conn = baglanti_al()
    df = pd.read_sql(f"SELECT * FROM {secilen_tablo}", conn)
    conn.close()
    
    # Sütun Temizliği
    gorunur_sutunlar = [col for col in df.columns if not any(yasak in col.lower() for yasak in GIZLI_KELIMELER)]
    df_temiz = df[gorunur_sutunlar]

    # Üst Bilgi Kartları
    col1, col2 = st.columns([1, 2])
    with col1:
        st.metric("Toplam Kayıt", len(df))
    with col2:
        arama = st.text_input("🔍 Hızlı Arama", placeholder=f"{baslik} içinde ara...")

    # Filtreleme
    if arama:
        mask = df_temiz.apply(lambda x: x.astype(str).str.contains(arama, case=False).any(), axis=1)
        df_goster = df_temiz[mask]
    else:
        df_goster = df_temiz

    # --- GÖRÜNÜM SEÇENEKLERİ (TABLO vs KART) ---
    st.markdown("---")
    gorunum_modu = st.radio("Görünüm Modu:", ["📱 Kart Görünümü (Mobil)", "📋 Tablo Görünümü (Detaylı)"], horizontal=True)

    if df_goster.empty:
        st.info("⚠️ Gösterilecek kayıt bulunamadı.")
    else:
        if "Kart" in gorunum_modu:
            # MOBİL İÇİN KART TASARIMI
            for index, row in df_goster.iterrows():
                ilk_veri = row[gorunur_sutunlar[1]] if len(gorunur_sutunlar) > 1 else "Bilinmiyor"
                # Kartın Başlığı
                st.markdown(f"""
                <div class="css-card">
                    <h4 style="margin:0; color:#ffffff;">{ilk_veri}</h4>
                    <hr style="border-color:#333;">
                """, unsafe_allow_html=True)
                
                # Kartın Detayları
                for col in gorunur_sutunlar:
                    if col.lower() == 'id': continue
                    val = row[col]
                    col_name = metin_duzenle(col)
                    st.markdown(f"**{col_name}:** <span style='color:white'>{val}</span>", unsafe_allow_html=True)
                
                st.markdown("</div>", unsafe_allow_html=True)
        else:
            # KLASİK TABLO GÖRÜNÜMÜ
            df_ekran = df_goster.rename(columns={col: metin_duzenle(col) for col in df_goster.columns})
            st.dataframe(df_ekran, use_container_width=True, hide_index=True)

    # --- İŞLEM MENÜSÜ (EKLE / SİL) ---
    st.markdown("---")
    with st.expander("➕ YENİ KAYIT EKLEMEK İÇİN TIKLA", expanded=False):
        with st.form("ekleme_formu", clear_on_submit=True):
            st.caption("Veriler doğrudan merkeze işlenir.")
            girdi_verileri = {}
            
            for col in gorunur_sutunlar:
                if col.lower() == 'id': continue
                guzel_isim = metin_duzenle(col)
                girdi_verileri[col] = st.text_input(guzel_isim, placeholder=f"{guzel_isim} giriniz...")
            
            if st.form_submit_button("💾 SİSTEME KAYDET"):
                try:
                    conn = baglanti_al()
                    cur = conn.cursor()
                    cols = ', '.join(girdi_verileri.keys())
                    vals = list(girdi_verileri.values())
                    q = ', '.join(['?'] * len(vals))
                    cur.execute(f"INSERT INTO {secilen_tablo} ({cols}) VALUES ({q})", vals)
                    conn.commit()
                    conn.close()
                    st.success("✅ Kayıt Başarıyla Eklendi!")
                    time.sleep(1)
                    st.rerun()
                except Exception as e:
                    st.error(f"Hata: {e}")

    with st.expander("🗑️ KAYIT SİLME İŞLEMİ", expanded=False):
        st.warning("Bu işlem geri alınamaz!")
        if not df.empty:
            ref_col = df.columns[0] # ID
            secilen_id = st.selectbox("Silinecek Kayıt ID:", df[ref_col].tolist(), index=None, placeholder="Silinecek kaydı seç...")
            
            if secilen_id and st.button("🔥 KAYDI SİL"):
                try:
                    conn = baglanti_al()
                    cur = conn.cursor()
                    cur.execute(f"DELETE FROM {secilen_tablo} WHERE {ref_col} = ?", (secilen_id,))
                    conn.commit()
                    conn.close()
                    st.success("✅ Kayıt Silindi!")
                    time.sleep(1)
                    st.rerun()
                except Exception as e:
                    st.error(f"Hata: {e}")

else:
    # AÇILIŞ EKRANI
    st.markdown("""
    <div style="text-align: center; padding: 50px;">
        <h1>👑 NASLI ALTYAPI</h1>
        <h3>Mobil Yönetim Merkezi</h3>
        <p>İşlem yapmak için lütfen sol üstteki menüden <br>bir çalışma alanı seçiniz.</p>
    </div>
    """, unsafe_allow_html=True)