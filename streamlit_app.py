from __future__ import annotations

import os
import html
from typing import Optional

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="MeteNusa | Dashboard Jambu Mete NTT",
    page_icon="🌰",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ----------------------------- THEME ---------------------------------------
PALETTE = {
    "green": "#147D55", "dark": "#0B3B2E", "mint": "#DFF5E9",
    "lime": "#B7E36A", "gold": "#F4B942", "orange": "#F08A4B",
    "blue": "#4D9DE0", "purple": "#8A72C6", "red": "#D95D5D",
    "ink": "#173B32", "muted": "#6C827B", "paper": "#F5F8F5",
}

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@600;700;800&display=swap');
:root { --forest:#0B3B2E; --green:#147D55; --lime:#B7E36A; --gold:#F4B942; }
html, body, [class*="css"] { font-family:'DM Sans',sans-serif; }
.stApp { background: linear-gradient(140deg,#F7FAF6 0%,#EFF7F1 55%,#FDF8ED 100%); }
[data-testid="stHeader"] { background:rgba(247,250,246,.78); }
[data-testid="stSidebar"] { background:linear-gradient(180deg,#0B3B2E 0%,#12543E 68%,#17674A 100%); }
[data-testid="stSidebar"] * { color:#F3FFF7 !important; }
[data-testid="stSidebar"] [data-testid="stRadio"] label { padding:7px 10px; border-radius:10px; }
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover { background:rgba(255,255,255,.10); }
.block-container { padding-top:1.6rem; padding-bottom:2.5rem; max-width:1500px; }
h1,h2,h3 { font-family:'Manrope','DM Sans',sans-serif; color:#123D30; letter-spacing:-.02em; }
.hero { background:linear-gradient(115deg,#0B3B2E 0%,#147D55 58%,#27986A 100%); padding:28px 30px; border-radius:22px; color:#fff; box-shadow:0 14px 36px rgba(12,74,49,.16); position:relative; overflow:hidden; }
.hero:after { content:'🌰'; position:absolute; right:35px; top:10px; font-size:78px; opacity:.18; transform:rotate(-18deg); }
.hero h1 { color:#fff!important; margin:0 0 7px 0; font-size:2.15rem; }
.hero p { color:#E4F6E9!important; margin:0; font-size:1rem; max-width:760px; }
.eyebrow { color:#D8F4A7; font-weight:800; text-transform:uppercase; letter-spacing:.13em; font-size:.72rem; margin-bottom:8px; }
.kpi { border-radius:18px; padding:17px 18px; min-height:124px; box-shadow:0 8px 24px rgba(17,58,42,.07); border:1px solid rgba(20,80,54,.07); }
.kpi .label { font-size:.82rem; font-weight:700; opacity:.82; }
.kpi .value { font-family:'Manrope',sans-serif; font-size:1.68rem; font-weight:800; margin-top:9px; line-height:1.16; }
.kpi .hint { font-size:.75rem; margin-top:7px; opacity:.76; }
.kpi.green {background:linear-gradient(135deg,#DFF5E9,#BDE9D0);color:#0D573B;}
.kpi.gold {background:linear-gradient(135deg,#FFF3D5,#FCE3A4);color:#76500A;}
.kpi.blue {background:linear-gradient(135deg,#E3F1FF,#C6E1FA);color:#1D5686;}
.kpi.purple {background:linear-gradient(135deg,#F0EAFE,#DCD2FA);color:#58418D;}
.panel { background:rgba(255,255,255,.88); border:1px solid #E4EEE6; border-radius:18px; padding:18px 20px; box-shadow:0 7px 22px rgba(14,65,43,.045); }
.panel-title { font-family:'Manrope',sans-serif; font-weight:800; font-size:1.05rem; color:#143F31; margin-bottom:3px; }
.panel-sub { color:#6F8278; font-size:.8rem; margin-bottom:10px; }
.insight { border-left:4px solid #F4B942; background:#FFF9E9; padding:12px 14px; border-radius:10px; color:#5C4A21; margin:7px 0; font-size:.9rem; }
.good { color:#157347; font-weight:700; }
.warn { color:#9A6500; font-weight:700; }
.bad { color:#B42318; font-weight:700; }
.small-note { color:#73857D; font-size:.78rem; }
div[data-testid="stMetric"] { background:#fff; border:1px solid #E6EEE8; padding:14px 15px; border-radius:14px; }
[data-testid="stDataFrame"] { border:1px solid #E4EEE6; border-radius:12px; overflow:hidden; }
[data-testid="stVerticalBlockBorderWrapper"] { background:rgba(255,255,255,.88); border:1px solid #E4EEE6; border-radius:18px; padding:10px 12px; box-shadow:0 7px 22px rgba(14,65,43,.045); }
.stTabs [data-baseweb="tab"] { font-weight:700; }
hr { border-color:#DFEAE1; }
.footer { color:#71847A; font-size:.76rem; padding:16px 0 4px 0; text-align:center; }
</style>
""", unsafe_allow_html=True)

# ----------------------------- DATA ----------------------------------------
DATA_PATH = os.path.join(os.path.dirname(__file__), "data", "jambu_mete_referensi_lampiran.csv")
NUMERIC_COLS = ["produksi_ton", "produktivitas_kg_ha", "luas_tm_ha", "luas_tbm_ha", "luas_tt_tr_ha"]
DB_COLUMNS = [
    "kode_wilayah", "nama_wilayah", "tahun", "luas_tm_ha", "luas_tbm_ha",
    "luas_tt_tr_ha", "produksi_ton", "produktivitas_kg_ha", "produktivitas_hitung",
    "status_data", "updated_at"
]

@st.cache_data(ttl=300, show_spinner=False)
def load_reference_data() -> pd.DataFrame:
    return pd.read_csv(DATA_PATH, dtype={"kode_wilayah": str})


def get_secret_url() -> Optional[str]:
    # Streamlit Cloud: set NEON_DATABASE_URL in App settings > Secrets.
    # Local run: set it in .streamlit/secrets.toml or as an environment variable.
    url = os.getenv("NEON_DATABASE_URL") or os.getenv("DB_PUSAT_JAMBU_METE")
    try:
        if not url:
            url = st.secrets.get("NEON_DATABASE_URL", "") or st.secrets.get("DB_PUSAT_JAMBU_METE", "")
    except Exception:
        pass
    return url.strip() if url else None


@st.cache_data(ttl=300, show_spinner="Mengambil data dari Neon...")
def load_neon_data(db_url: str) -> pd.DataFrame:
    import psycopg2
    with psycopg2.connect(db_url, connect_timeout=12) as conn:
        with conn.cursor() as cur:
            cur.execute(f"SELECT {', '.join(DB_COLUMNS)} FROM jambu_mete_pusat ORDER BY kode_wilayah, tahun")
            rows = cur.fetchall()
            columns = [d[0] for d in cur.description]
    return pd.DataFrame(rows, columns=columns)


def prepare_data(raw: pd.DataFrame) -> pd.DataFrame:
    df = raw.copy()
    for col in ["kode_wilayah", "nama_wilayah"]:
        if col not in df.columns:
            df[col] = ""
        df[col] = df[col].astype(str)
    if "tahun" not in df.columns:
        df["tahun"] = pd.NA
    df["tahun"] = pd.to_numeric(df["tahun"], errors="coerce")
    for col in NUMERIC_COLS + ["produktivitas_hitung"]:
        if col not in df.columns:
            df[col] = pd.NA
        df[col] = pd.to_numeric(df[col], errors="coerce")
    # Recalculate the indicator from production and mature area (TM), while preserving
    # the stored value from the guide's central table when it is already populated.
    calculated = (df["produksi_ton"] * 1000) / df["luas_tm_ha"].where(df["luas_tm_ha"] > 0)
    df["produktivitas_hitung"] = df["produktivitas_hitung"].where(df["produktivitas_hitung"].notna(), calculated)
    df["luas_total_ha"] = df[["luas_tm_ha", "luas_tbm_ha", "luas_tt_tr_ha"]].sum(axis=1, min_count=1)
    required = NUMERIC_COLS
    df["status_data_dashboard"] = df[required].notna().all(axis=1).map({True:"Lengkap", False:"Belum lengkap"})
    df["selisih_produktivitas"] = df["produktivitas_kg_ha"] - df["produktivitas_hitung"]
    df["selisih_produktivitas_pct"] = (
        df["selisih_produktivitas"].abs() / df["produktivitas_kg_ha"].replace(0, pd.NA) * 100
    )
    if "sumber_data" not in df.columns:
        df["sumber_data"] = "Panduan Neon + Google Colab Jambu Mete NTT, Lampiran A.1–A.5"
    df["tahun"] = df["tahun"].astype("Int64")
    return df.sort_values(["nama_wilayah", "tahun"]).reset_index(drop=True)


def fmt_num(value, digits=0):
    if pd.isna(value):
        return "—"
    s = f"{float(value):,.{digits}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def fmt_pct(value, digits=1):
    if pd.isna(value):
        return "—"
    return f"{value:+.{digits}f}%".replace(".", ",")


def kpi_card(label, value, hint, tone="green"):
    st.markdown(
        f'<div class="kpi {tone}"><div class="label">{html.escape(label)}</div>'
        f'<div class="value">{value}</div><div class="hint">{html.escape(hint)}</div></div>',
        unsafe_allow_html=True,
    )


def panel_heading(title, subtitle=""):
    st.markdown(f'<div class="panel-title">{title}</div><div class="panel-sub">{subtitle}</div>', unsafe_allow_html=True)


def style_fig(fig, height=360):
    fig.update_layout(
        height=height, margin=dict(l=8,r=8,t=28,b=8),
        paper_bgcolor="rgba(255,255,255,0)", plot_bgcolor="rgba(255,255,255,0)",
        font=dict(family="DM Sans", color="#27473C", size=12),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        hoverlabel=dict(bgcolor="#123D30", font_color="white"),
    )
    fig.update_xaxes(showgrid=False, linecolor="#DCE8DF")
    fig.update_yaxes(gridcolor="#EAF0EB", zerolinecolor="#DCE8DF")
    return fig


def filter_data(df: pd.DataFrame, years, wilayah):
    out = df[df["tahun"].isin(years)].copy()
    if wilayah != "Semua kabupaten/kota":
        out = out[out["nama_wilayah"] == wilayah]
    return out

# ----------------------------- LOAD ----------------------------------------
secret_url = get_secret_url()
data_mode = "Data referensi dari lampiran panduan"
connection_error = None
if secret_url:
    try:
        raw_df = load_neon_data(secret_url)
        if raw_df.empty:
            connection_error = "Tabel jambu_mete_pusat ditemukan, tetapi belum memiliki baris data. Jalankan sinkronisasi Colab terlebih dahulu."
            raw_df = load_reference_data()
        else:
            data_mode = "Terhubung langsung ke Neon · db_PUSAT_JAMBU_METE"
    except Exception as exc:
        connection_error = f"Koneksi Neon gagal: {type(exc).__name__}: {exc}"
        raw_df = load_reference_data()
else:
    raw_df = load_reference_data()

df = prepare_data(raw_df)

# ----------------------------- SIDEBAR -------------------------------------
with st.sidebar:
    st.markdown("<div style='font-size:2.2rem'>🌰</div><div style='font-family:Manrope;font-size:1.35rem;font-weight:800'>MeteNusa</div><div style='font-size:.78rem;opacity:.82'>Agribusiness Data Intelligence</div>", unsafe_allow_html=True)
    st.markdown("---")
    page = st.radio(
        "NAVIGASI DASHBOARD",
        ["Ikhtisar", "Analisis Produksi", "Produktivitas", "Struktur Areal", "Data Kabupaten/Kota", "Kualitas Data"],
        label_visibility="visible",
    )
    st.markdown("---")
    st.markdown("**SUMBER DATA**")
    st.caption(data_mode)
    if connection_error:
        st.warning("Mode pratinjau aktif. " + connection_error)
    elif secret_url:
        st.success("Koneksi Neon aktif")
    else:
        st.info("Mode pratinjau CSV. Tambahkan NEON_DATABASE_URL untuk data live.")
    st.markdown("---")
    st.markdown("<div style='font-size:.75rem;opacity:.8'>Periode data<br><b>2022—2025</b><br><br>Cakupan<br><b>22 kabupaten/kota · NTT</b></div>", unsafe_allow_html=True)

# ----------------------------- FILTERS -------------------------------------
all_years = sorted([int(x) for x in df["tahun"].dropna().unique()])
all_regions = sorted(df["nama_wilayah"].dropna().unique().tolist())
with st.container():
    st.markdown('<div class="hero"><div class="eyebrow">NUSA TENGGARA TIMUR · 2022—2025</div><h1>Dashboard Jambu Mete NTT</h1><p>Integrasi produksi, produktivitas, dan struktur areal tanaman untuk membaca kinerja komoditas jambu mete di seluruh kabupaten/kota.</p></div>', unsafe_allow_html=True)
    f1, f2, f3 = st.columns([1.1,1.5,2.4])
    with f1:
        selected_years = st.multiselect("Tahun", all_years, default=all_years)
        if not selected_years:
            selected_years = all_years
    with f2:
        selected_region = st.selectbox("Wilayah", ["Semua kabupaten/kota"] + all_regions)
    with f3:
        st.markdown(f'<div style="padding-top:29px;color:#60786B;font-size:.84rem">Menampilkan <b>{len(filter_data(df, selected_years, selected_region))}</b> baris data · Satuan: produksi (ton), produktivitas (kg/ha), luas (ha)</div>', unsafe_allow_html=True)

view = filter_data(df, selected_years, selected_region)
latest_year = max(selected_years) if selected_years else int(df["tahun"].max())
latest = df[df["tahun"] == latest_year].copy()
if selected_region != "Semua kabupaten/kota":
    latest = latest[latest["nama_wilayah"] == selected_region]

# ----------------------------- PAGE: OVERVIEW ------------------------------
if page == "Ikhtisar":
    st.markdown("## Gambaran umum komoditas")
    st.caption(f"Ringkasan indikator pada tahun {latest_year}. Ubah filter di atas untuk melihat periode atau wilayah lain.")
    prod = latest["produksi_ton"].sum(min_count=1)
    tm = latest["luas_tm_ha"].sum(min_count=1)
    tbm = latest["luas_tbm_ha"].sum(min_count=1)
    tttr = latest["luas_tt_tr_ha"].sum(min_count=1)
    weighted = (prod * 1000 / tm) if pd.notna(prod) and pd.notna(tm) and tm else None
    prev_year = latest_year - 1
    prev = df[(df["tahun"] == prev_year) & ((df["nama_wilayah"] == selected_region) if selected_region != "Semua kabupaten/kota" else True)]["produksi_ton"].sum(min_count=1)
    change = ((prod / prev) - 1) * 100 if pd.notna(prev) and prev else None
    c1,c2,c3,c4 = st.columns(4)
    with c1: kpi_card("Total produksi", f"{fmt_num(prod,1)} <span style='font-size:.8rem'>ton</span>", f"Perubahan vs {prev_year}: {fmt_pct(change)}", "green")
    with c2: kpi_card("Luas tanaman menghasilkan", f"{fmt_num(tm,1)} <span style='font-size:.8rem'>ha</span>", "Areal TM (tanaman menghasilkan)", "gold")
    with c3: kpi_card("Produktivitas tertimbang", f"{fmt_num(weighted,1)} <span style='font-size:.8rem'>kg/ha</span>", "Produksi ÷ luas TM × 1.000", "blue")
    with c4: kpi_card("Wilayah terdata", f"{latest['nama_wilayah'].nunique()} <span style='font-size:.8rem'>wilayah</span>", f"Tahun pengamatan {latest_year}", "purple")

    a,b = st.columns([1.35,1])
    with a:
        rank = latest.groupby("nama_wilayah",as_index=False)["produksi_ton"].sum().sort_values("produksi_ton",ascending=True).tail(12)
        fig = px.bar(rank, x="produksi_ton", y="nama_wilayah", orientation="h", color="produksi_ton", color_continuous_scale=["#B7E36A","#147D55"], labels={"produksi_ton":"Produksi (ton)","nama_wilayah":""})
        fig.update_layout(coloraxis_showscale=False)
        with st.container(border=True):
            panel_heading("Produksi per kabupaten/kota", f"Peringkat produksi pada {latest_year} · ton")
            st.plotly_chart(style_fig(fig,420), use_container_width=True)
    with b:
        area = pd.DataFrame({"Jenis areal":["TM","TBM","TT/TR"],"Luas (ha)":[tm,tbm,tttr]}).dropna()
        fig = px.pie(area, names="Jenis areal", values="Luas (ha)", hole=.58, color="Jenis areal", color_discrete_map={"TM":"#147D55","TBM":"#F4B942","TT/TR":"#F08A4B"})
        fig.update_traces(textposition="inside", textinfo="percent+label", marker=dict(line=dict(color="white",width=3)))
        with st.container(border=True):
            panel_heading("Komposisi areal", f"Luas areal pada {latest_year} · ha")
            st.plotly_chart(style_fig(fig,420), use_container_width=True)

    st.markdown("### Tren indikator provinsi")
    trend = df[df["tahun"].isin(selected_years)].groupby("tahun",as_index=False).agg(produksi_ton=("produksi_ton","sum"),luas_tm_ha=("luas_tm_ha","sum"))
    trend["produktivitas_tertimbang"] = trend["produksi_ton"] * 1000 / trend["luas_tm_ha"]
    if selected_region != "Semua kabupaten/kota":
        trend = df[(df["nama_wilayah"]==selected_region)&df["tahun"].isin(selected_years)].groupby("tahun",as_index=False).agg(produksi_ton=("produksi_ton","sum"),luas_tm_ha=("luas_tm_ha","sum"))
        trend["produktivitas_tertimbang"] = trend["produksi_ton"]*1000/trend["luas_tm_ha"]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=trend["tahun"],y=trend["produksi_ton"],name="Produksi (ton)",mode="lines+markers",line=dict(color="#147D55",width=4),marker=dict(size=9)))
    fig.add_trace(go.Scatter(x=trend["tahun"],y=trend["produktivitas_tertimbang"],name="Produktivitas (kg/ha)",mode="lines+markers",line=dict(color="#F08A4B",width=3,dash="dot"),marker=dict(size=8),yaxis="y2"))
    fig.update_layout(yaxis=dict(title="Produksi (ton)"),yaxis2=dict(title="Produktivitas (kg/ha)",overlaying="y",side="right"),legend=dict(orientation="h",y=1.12),margin=dict(l=8,r=8,t=38,b=8),height=360,paper_bgcolor="rgba(255,255,255,0)",plot_bgcolor="rgba(255,255,255,0)")
    st.plotly_chart(fig,use_container_width=True)

    if len(latest):
        top = latest.loc[latest["produksi_ton"].idxmax()]
        best = latest.loc[latest["produktivitas_kg_ha"].idxmax()]
        st.markdown("### Insight cepat")
        st.markdown(f'<div class="insight"><b>{html.escape(str(top["nama_wilayah"]))}</b> memiliki produksi tertinggi pada {latest_year}, yaitu <b>{fmt_num(top["produksi_ton"],2)} ton</b>.</div>',unsafe_allow_html=True)
        st.markdown(f'<div class="insight"><b>{html.escape(str(best["nama_wilayah"]))}</b> mencatat produktivitas sumber tertinggi pada {latest_year}, yaitu <b>{fmt_num(best["produktivitas_kg_ha"],1)} kg/ha</b>.</div>',unsafe_allow_html=True)

# ----------------------------- PAGE: PRODUCTION ----------------------------
elif page == "Analisis Produksi":
    st.markdown("## Analisis produksi jambu mete")
    st.caption("Membaca perubahan produksi dari waktu ke waktu dan membandingkan kontribusi kabupaten/kota.")
    agg = view.groupby("tahun",as_index=False)["produksi_ton"].sum().sort_values("tahun")
    if len(agg) >= 2:
        start, end = agg.iloc[0], agg.iloc[-1]
        delta = (end["produksi_ton"]/start["produksi_ton"]-1)*100 if start["produksi_ton"] else None
    else: delta = None
    c1,c2,c3 = st.columns(3)
    with c1: st.metric("Produksi dalam filter (ton)",fmt_num(view["produksi_ton"].sum(),1))
    with c2: st.metric("Perubahan awal–akhir",fmt_pct(delta))
    with c3: st.metric("Kabupaten/kota",str(view["nama_wilayah"].nunique()))
    left,right=st.columns(2)
    with left:
        fig=px.area(agg,x="tahun",y="produksi_ton",markers=True,color_discrete_sequence=["#147D55"],labels={"tahun":"Tahun","produksi_ton":"Produksi (ton)"})
        fig.update_traces(line=dict(width=3),fillcolor="rgba(20,125,85,.16)")
        with st.container(border=True):
            panel_heading("Tren produksi tahunan","Total produksi wilayah yang terpilih")
            st.plotly_chart(style_fig(fig,340),use_container_width=True)
    with right:
        rank=view.groupby("nama_wilayah",as_index=False)["produksi_ton"].sum().sort_values("produksi_ton",ascending=False).head(12)
        fig=px.bar(rank,x="nama_wilayah",y="produksi_ton",color="produksi_ton",color_continuous_scale=["#F4B942","#147D55"],labels={"nama_wilayah":"Kabupaten/kota","produksi_ton":"Produksi (ton)"})
        fig.update_layout(coloraxis_showscale=False); fig.update_xaxes(tickangle=-35)
        with st.container(border=True):
            panel_heading("Peringkat produksi","Kabupaten/kota berdasarkan total tahun terpilih")
            st.plotly_chart(style_fig(fig,340),use_container_width=True)
    table=view.groupby("nama_wilayah",as_index=False).agg(total_produksi_ton=("produksi_ton","sum"),rata_rata_produksi_ton=("produksi_ton","mean"),tahun_teramati=("tahun","nunique")).sort_values("total_produksi_ton",ascending=False)
    st.markdown("### Tabel analisis produksi")
    st.dataframe(table.rename(columns={"nama_wilayah":"Kabupaten/kota","total_produksi_ton":"Total produksi (ton)","rata_rata_produksi_ton":"Rata-rata produksi (ton/tahun)","tahun_teramati":"Jumlah tahun"}),use_container_width=True,hide_index=True)

# ----------------------------- PAGE: PRODUCTIVITY -------------------------
elif page == "Produktivitas":
    st.markdown("## Analisis produktivitas")
    st.caption("Produktivitas sumber dibandingkan dengan produktivitas hitung dari produksi dan luas TM.")
    pview=view.dropna(subset=["produktivitas_kg_ha"])
    avg_source=pview["produktivitas_kg_ha"].mean() if len(pview) else None
    total_p=view["produksi_ton"].sum(min_count=1); total_tm=view["luas_tm_ha"].sum(min_count=1)
    weighted=total_p*1000/total_tm if pd.notna(total_p) and pd.notna(total_tm) and total_tm else None
    high=pview.loc[pview["produktivitas_kg_ha"].idxmax()] if len(pview) else None
    c1,c2,c3=st.columns(3)
    with c1: kpi_card("Rata-rata nilai sumber",f"{fmt_num(avg_source,1)} kg/ha","Rata-rata sederhana baris wilayah-tahun","blue")
    with c2: kpi_card("Produktivitas tertimbang",f"{fmt_num(weighted,1)} kg/ha","Total produksi ÷ total TM × 1.000","green")
    with c3: kpi_card("Nilai sumber tertinggi",f"{fmt_num(high['produktivitas_kg_ha'],1)} kg/ha" if high is not None else "—",str(high['nama_wilayah']) if high is not None else "Tidak tersedia","gold")
    left,right=st.columns(2)
    with left:
        rank=view.groupby("nama_wilayah",as_index=False)["produktivitas_kg_ha"].mean().sort_values("produktivitas_kg_ha",ascending=False).head(12)
        fig=px.bar(rank,x="produktivitas_kg_ha",y="nama_wilayah",orientation="h",color="produktivitas_kg_ha",color_continuous_scale=["#C6E7D2","#147D55"],labels={"produktivitas_kg_ha":"Rata-rata (kg/ha)","nama_wilayah":""})
        fig.update_layout(coloraxis_showscale=False)
        with st.container(border=True):
            panel_heading("12 wilayah dengan produktivitas tertinggi","Rata-rata nilai produktivitas sumber untuk tahun terpilih")
            st.plotly_chart(style_fig(fig,390),use_container_width=True)
    with right:
        comp=view.dropna(subset=["produktivitas_kg_ha","produktivitas_hitung"])
        fig=px.scatter(comp,x="produktivitas_hitung",y="produktivitas_kg_ha",color="tahun",hover_name="nama_wilayah",labels={"produktivitas_hitung":"Hasil hitung (kg/ha)","produktivitas_kg_ha":"Nilai sumber (kg/ha)"},color_continuous_scale="Viridis")
        with st.container(border=True):
            panel_heading("Nilai sumber vs hasil perhitungan","Titik dekat garis diagonal menunjukkan dua nilai yang berdekatan")
            fig.add_shape(type="line",x0=0,y0=0,x1=max(900,float(comp[["produktivitas_hitung","produktivitas_kg_ha"]].max().max()) if len(comp) else 900),y1=max(900,float(comp[["produktivitas_hitung","produktivitas_kg_ha"]].max().max()) if len(comp) else 900),line=dict(dash="dash",color="#D95D5D"))
            st.plotly_chart(style_fig(fig,390),use_container_width=True)
    detail=view[["nama_wilayah","tahun","produktivitas_kg_ha","produktivitas_hitung","selisih_produktivitas","selisih_produktivitas_pct"]].copy().sort_values("selisih_produktivitas_pct",ascending=False)
    st.markdown("### Rincian perbandingan produktivitas")
    detail.columns=["Kabupaten/kota","Tahun","Nilai sumber (kg/ha)","Hasil hitung (kg/ha)","Selisih (kg/ha)","Selisih (%)"]
    st.dataframe(detail,use_container_width=True,hide_index=True)
    st.caption("Catatan: produktivitas hitung = produksi (ton) × 1.000 ÷ luas TM (ha). Selisih bukan otomatis kesalahan; gunakan sebagai bahan pemeriksaan kesesuaian antar-dataset.")

# ----------------------------- PAGE: AREA ----------------------------------
elif page == "Struktur Areal":
    st.markdown("## Struktur areal tanaman jambu mete")
    st.caption("Membandingkan tanaman menghasilkan, belum menghasilkan, serta tanaman tua/rusak.")
    area_year=view.groupby("tahun",as_index=False).agg(TM=("luas_tm_ha","sum"),TBM=("luas_tbm_ha","sum"),TT_TR=("luas_tt_tr_ha","sum"))
    area_year["Total areal"] = area_year[["TM","TBM","TT_TR"]].sum(axis=1)
    left,right=st.columns([1.4,1])
    with left:
        fig=px.bar(area_year,x="tahun",y=["TM","TBM","TT_TR"],barmode="stack",color_discrete_map={"TM":"#147D55","TBM":"#F4B942","TT_TR":"#F08A4B"},labels={"value":"Luas (ha)","tahun":"Tahun","variable":"Jenis areal"})
        with st.container(border=True):
            panel_heading("Perkembangan luas areal","Stacked bar: total luas dibagi berdasarkan status tanaman")
            st.plotly_chart(style_fig(fig,390),use_container_width=True)
    with right:
        if len(area_year):
            pick=int(area_year["tahun"].max())
            ar=area_year[area_year["tahun"]==pick].iloc[0]
            donut=pd.DataFrame({"Status":["TM","TBM","TT/TR"],"Luas (ha)":[ar["TM"],ar["TBM"],ar["TT_TR"]]})
            fig=px.pie(donut,names="Status",values="Luas (ha)",hole=.6,color="Status",color_discrete_map={"TM":"#147D55","TBM":"#F4B942","TT/TR":"#F08A4B"})
            fig.update_traces(textinfo="percent+label")
            with st.container(border=True):
                panel_heading("Komposisi areal",f"Komposisi untuk {pick}")
                st.plotly_chart(style_fig(fig,390),use_container_width=True)
    st.markdown("### Tabel struktur areal")
    st.dataframe(area_year.rename(columns={"tahun":"Tahun","TM":"Tanaman menghasilkan (ha)","TBM":"Tanaman belum menghasilkan (ha)","TT_TR":"Tanaman tua/rusak (ha)"}),use_container_width=True,hide_index=True)
    if len(area_year)>=2:
        first=area_year.iloc[0]; last=area_year.iloc[-1]
        delta_tm=(last["TM"]/first["TM"]-1)*100 if first["TM"] else None
        delta_tbm=(last["TBM"]/first["TBM"]-1)*100 if first["TBM"] else None
        delta_tt=(last["TT_TR"]/first["TT_TR"]-1)*100 if first["TT_TR"] else None
        st.markdown(f'<div class="insight">Dari {int(first["tahun"])} ke {int(last["tahun"])}, luas TM berubah <b>{fmt_pct(delta_tm)}</b>, TBM <b>{fmt_pct(delta_tbm)}</b>, dan TT/TR <b>{fmt_pct(delta_tt)}</b> pada wilayah yang sedang dipilih.</div>',unsafe_allow_html=True)

# ----------------------------- PAGE: TABLE -------------------------------
elif page == "Data Kabupaten/Kota":
    st.markdown("## Data terintegrasi kabupaten/kota")
    st.caption("Data mengikuti bentuk tabel pusat pada panduan Neon: satu baris untuk setiap kode wilayah dan tahun.")
    search=st.text_input("Cari kabupaten/kota",placeholder="Contoh: Sumba Barat, Belu, Kupang...")
    table=view.copy()
    if search:
        table=table[table["nama_wilayah"].str.contains(search,case=False,na=False)]
    display=table[["kode_wilayah","nama_wilayah","tahun","produksi_ton","produktivitas_kg_ha","luas_tm_ha","luas_tbm_ha","luas_tt_tr_ha","produktivitas_hitung","status_data_dashboard"]].copy()
    display.columns=["Kode","Kabupaten/kota","Tahun","Produksi (ton)","Produktivitas sumber (kg/ha)","TM (ha)","TBM (ha)","TT/TR (ha)","Produktivitas hitung (kg/ha)","Status data"]
    st.markdown(f"**{len(display)} baris ditemukan**")
    st.dataframe(display,use_container_width=True,hide_index=True,height=540)
    csv_bytes=display.to_csv(index=False).encode("utf-8-sig")
    st.download_button("⬇️ Unduh tabel hasil filter (CSV)",data=csv_bytes,file_name="data_jambu_mete_ntt.csv",mime="text/csv")

# ----------------------------- PAGE: QUALITY ------------------------------
elif page == "Kualitas Data":
    st.markdown("## Pemeriksaan kualitas dan kelengkapan data")
    st.caption("Pemeriksaan ini membantu memastikan data hasil integrasi Colab siap dibaca dan dianalisis.")
    expected=22*4
    total=len(df)
    complete=int((df["status_data_dashboard"]=="Lengkap").sum())
    missing=total-complete
    duplicate=int(df.duplicated(subset=["kode_wilayah","tahun"]).sum())
    c1,c2,c3,c4=st.columns(4)
    with c1: kpi_card("Jumlah baris",str(total),f"Target panduan: {expected} baris","green")
    with c2: kpi_card("Data lengkap",str(complete),f"{(complete/total*100 if total else 0):.1f}% dari baris","blue")
    with c3: kpi_card("Data belum lengkap",str(missing),"Belum terisi pada satu/lebih indikator","gold")
    with c4: kpi_card("Duplikasi kode-tahun",str(duplicate),"Kunci utama: kode_wilayah + tahun","purple")
    st.markdown("### Kelengkapan setiap indikator")
    completeness=pd.DataFrame({"Indikator":["Produksi","Produktivitas sumber","Luas TM","Luas TBM","Luas TT/TR"],"Kolom":NUMERIC_COLS})
    completeness["Terisi"]=[int(df[col].notna().sum()) for col in completeness["Kolom"]]
    completeness["Kosong"]=[int(df[col].isna().sum()) for col in completeness["Kolom"]]
    completeness["Kelengkapan (%)"]=[(v/total*100 if total else 0) for v in completeness["Terisi"]]
    st.dataframe(completeness.drop(columns="Kolom").style.format({"Kelengkapan (%)":"{:.1f}%"}),use_container_width=True,hide_index=True)
    st.markdown("### Perbandingan dengan ringkasan pada panduan")
    prov=df.groupby("tahun",as_index=False).agg(produksi_ton=("produksi_ton","sum"),luas_tm_ha=("luas_tm_ha","sum"))
    prov["produktivitas_tertimbang_kg_ha"]=prov["produksi_ton"]*1000/prov["luas_tm_ha"]
    st.dataframe(prov.rename(columns={"tahun":"Tahun","produksi_ton":"Produksi (ton)","luas_tm_ha":"Luas TM (ha)","produktivitas_tertimbang_kg_ha":"Produktivitas tertimbang (kg/ha)"}).style.format({"Produksi (ton)":"{:,.3f}","Luas TM (ha)":"{:,.2f}","Produktivitas tertimbang (kg/ha)":"{:,.2f}"}),use_container_width=True,hide_index=True)
    if total==expected and missing==0 and duplicate==0:
        st.success("Struktur data sesuai target panduan: 88 baris, indikator terisi, dan tidak ada duplikasi kunci wilayah-tahun.")
    else:
        st.warning("Periksa kembali jumlah baris, kolom kosong, atau duplikasi sebelum analisis digunakan.")
    diff=view.dropna(subset=["selisih_produktivitas_pct"]).sort_values("selisih_produktivitas_pct",ascending=False)
    st.markdown("### Selisih produktivitas sumber dan hasil hitung")
    st.caption("Selisih dihitung dari produktivitas sumber dibandingkan produksi × 1.000 ÷ luas TM. Ini indikator pemeriksaan, bukan penetapan bahwa salah satu sumber pasti keliru.")
    if len(diff):
        diff_show=diff[["nama_wilayah","tahun","produktivitas_kg_ha","produktivitas_hitung","selisih_produktivitas_pct"]].head(15).copy()
        diff_show.columns=["Kabupaten/kota","Tahun","Produktivitas sumber","Produktivitas hitung","Selisih (%)"]
        st.dataframe(diff_show.style.format({"Produktivitas sumber":"{:,.2f}","Produktivitas hitung":"{:,.2f}","Selisih (%)":"{:,.1f}%"}),use_container_width=True,hide_index=True)
    else:
        st.info("Belum ada nilai produktivitas yang dapat dibandingkan.")
    st.markdown("### Catatan sumber dan batasan")
    st.markdown("- Data referensi dashboard diekstrak dari Lampiran A.1–A.5 pada panduan Neon + Google Colab yang diberikan.\n- Data mencakup produksi, produktivitas, luas TM, luas TBM, dan luas TT/TR tahun 2022–2025.\n- Website mengambil data langsung dari `jambu_mete_pusat` ketika koneksi Neon tersedia.\n- Untuk kepastian sumber primer dan definisi indikator, tetap rujuk dokumen/sumber statistik asal yang digunakan saat menyusun lampiran.")

st.markdown('<div class="footer">METENUSA · Dashboard Integrasi Data Jambu Mete Nusa Tenggara Timur · 2022–2025</div>',unsafe_allow_html=True)
