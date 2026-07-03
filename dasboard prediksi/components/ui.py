import pandas as pd  # Gunanya untuk membantu membaca data angka saat mengatur grafik.
import streamlit as st  # Gunanya untuk membuat tampilan dashboard Streamlit.

from config import LOGO_PATH  # Gunanya untuk mengambil lokasi file logo dari config.py.


def load_dashboard_css():  # Fungsi ini memuat CSS utama agar tampilan dashboard lebih rapi.
    st.markdown(
        """
        <style>
        .stApp {
            background: #f5f8fc;
        } /* Background utama dashboard. */

        header[data-testid="stHeader"] {
            background: rgba(245,248,252,0.96) !important;
            border-bottom: 1px solid #d9e6f2;
        } /* Header atas dashboard. */

        .block-container {
            padding-top: 4rem !important;
            padding-left: 2rem;
            padding-right: 2rem;
            padding-bottom: 2rem;
            max-width: 1280px;
        } /* Jarak dan lebar konten. */

        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #002b5c 0%, #003f88 55%, #001d3d 100%);
        } /* Warna sidebar. */

        section[data-testid="stSidebar"] * {
            color: #ffffff !important;
        } /* Teks sidebar putih. */

        section[data-testid="stSidebar"] h3 {
            color: #ffffff !important;
            font-weight: 800 !important;
            font-size: 17px !important;
        } /* Judul sidebar. */

        section[data-testid="stSidebar"] div[role="radiogroup"] label {
            padding: 10px 11px !important;
            border-radius: 10px !important;
            margin-bottom: 5px !important;
            font-weight: 700 !important;
            transition: 0.2s ease;
        } /* Tombol menu sidebar. */

        section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
            background: rgba(255,255,255,0.16) !important;
        } /* Efek hover menu. */

        h1, h2, h3 {
            color: #082f63 !important;
            font-weight: 800 !important;
        } /* Judul halaman. */

        p {
            color: #334155 !important;
            line-height: 1.55;
        } /* Paragraf. */

        label {
            color: #0f172a !important;
            font-weight: 700 !important;
        } /* Label input. */

        .page-title {
            color: #082f63;
            font-size: 34px;
            font-weight: 800;
            margin-bottom: 6px;
            line-height: 1.25;
        } /* Judul halaman utama. */

        .page-subtitle {
            color: #475569;
            font-size: 17px;
            margin-bottom: 24px;
            line-height: 1.45;
        } /* Subjudul halaman. */

        .summary-card {
            background: #ffffff;
            border: 1px solid #d9e6f2;
            border-radius: 14px;
            padding: 12px 16px;
            min-height: 90px;
            box-shadow: 0 6px 14px rgba(15,23,42,0.05);
        } /* Kartu ringkasan. */

        .summary-icon {
            font-size: 18px;
            margin-bottom: 4px;
        } /* Ikon kartu. */

        .summary-label {
            color: #334155;
            font-size: 12px;
            font-weight: 700;
            margin-bottom: 4px;
        } /* Label kartu. */

        .summary-value {
            color: #0f172a;
            font-size: 22px;
            font-weight: 800;
            line-height: 1.15;
            overflow-wrap: break-word;
        } /* Nilai utama kartu. */

        .summary-note {
            color: #64748b;
            font-size: 10px;
            margin-top: 4px;
        } /* Catatan kecil kartu. */

        div[data-testid="stDataFrame"],
        div[data-testid="stPlotlyChart"] {
            background: #ffffff;
            border: 1px solid #d9e6f2;
            border-radius: 16px;
            overflow: hidden;
            box-shadow: 0 8px 22px rgba(15,23,42,0.04);
        } /* Kotak tabel dan grafik. */

        section[data-testid="stFileUploaderDropzone"] {
            background: #ffffff !important;
            border: 2px dashed #93c5fd !important;
            border-radius: 16px !important;
            padding: 22px !important;
        } /* Kotak upload file. */

        section[data-testid="stFileUploaderDropzone"] button {
            background: linear-gradient(135deg, #0b63ce, #0f8bff) !important;
            color: #ffffff !important;
            border: none !important;
            border-radius: 10px !important;
            font-weight: 700 !important;
        } /* Tombol upload. */

        div.stButton > button {
            background: linear-gradient(135deg, #0b63ce, #0f8bff) !important;
            color: #ffffff !important;
            border: none !important;
            border-radius: 12px !important;
            padding: 0.65rem 1.35rem !important;
            font-weight: 750 !important;
        } /* Tombol umum. */

        div.stDownloadButton > button {
            background: #ffffff !important;
            color: #0b63ce !important;
            border: 1px solid #bfdbfe !important;
            border-radius: 10px !important;
            font-weight: 700 !important;
        } /* Tombol download. */

        div[data-baseweb="select"] > div {
            background-color: #ffffff !important;
            border: 1px solid #b8cce0 !important;
            border-radius: 12px !important;
            min-height: 45px !important;
        } /* Selectbox. */

        div[data-baseweb="select"] * {
            color: #0f172a !important;
        } /* Teks selectbox. */
        </style>
        """,
        unsafe_allow_html=True,
    )


def tampilkan_header(judul, subjudul=None):  # Fungsi ini menampilkan judul dan subjudul halaman.
    st.markdown(
        f'<div class="page-title">{judul}</div>',
        unsafe_allow_html=True
    )

    if subjudul:
        st.markdown(
            f'<div class="page-subtitle">{subjudul}</div>',
            unsafe_allow_html=True
        )


def kartu_ringkasan(label, value, icon="📊", note=None):  # Fungsi ini membuat kartu ringkasan angka.
    note_html = f'<div class="summary-note">{note}</div>' if note else ""

    st.markdown(
        f"""
        <div class="summary-card">
            <div class="summary-icon">{icon}</div>
            <div class="summary-label">{label}</div>
            <div class="summary-value">{value}</div>
            {note_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def tampilkan_kotak_mulai():  # Fungsi ini menampilkan pesan awal saat data belum diproses.
    st.info("Silakan unggah file Excel terlebih dahulu, lalu klik tombol Proses Data.")


def tampilkan_logo_sidebar():  # Fungsi ini menampilkan logo dan identitas kampus di sidebar.
    col_logo, col_text = st.columns([1, 2.4], gap="small")

    with col_logo:
        if LOGO_PATH.exists():
            st.image(str(LOGO_PATH), width=58)
        else:
            st.markdown(
                '<div style="width:58px;height:58px;border-radius:50%;background:rgba(255,255,255,0.18);display:flex;align-items:center;justify-content:center;font-weight:800;color:white;">UA</div>',
                unsafe_allow_html=True
            )

    with col_text:
        st.markdown(
            """
            <div style="font-size:16px;font-weight:800;color:white;margin-top:6px;">Universitas Adzkia</div>
            <div style="font-size:11px;color:#dbeafe;">Dashboard Minat Mahasiswa SARIMA</div>
            """,
            unsafe_allow_html=True,
        )


def plotly_layout(fig, title=None, xaxis_title=None, yaxis_title=None):  # Fungsi ini merapikan tampilan grafik Plotly.
    fig.update_layout(
        title=title,  # Judul grafik.
        xaxis_title=xaxis_title,  # Judul sumbu X.
        yaxis_title=yaxis_title,  # Judul sumbu Y.

        plot_bgcolor="#ffffff",  # Background area grafik putih.
        paper_bgcolor="#ffffff",  # Background luar grafik putih.

        font=dict(
            color="#1e293b",  # Warna teks dibuat gelap, tapi tidak sehitam pekat.
            size=15,  # Ukuran tulisan dibuat jelas, tapi tidak terlalu besar.
            family="Arial"
        ),

        title_font=dict(
            color="#0f172a",  # Judul grafik dibuat gelap.
            size=21,  # Ukuran judul cukup besar.
            family="Arial"
        ),

        legend=dict(
            bgcolor="rgba(255,255,255,0)",  # Background legenda transparan.
            font=dict(
                color="#334155",  # Warna legenda dibuat jelas tapi tetap soft.
                size=14,
                family="Arial"
            ),
            title=dict(
                font=dict(
                    color="#334155",
                    size=14,
                    family="Arial"
                )
            )
        ),

        margin=dict(
            l=75,  # Ruang kiri agar angka sumbu Y tidak kepotong.
            r=40,  # Ruang kanan agar tidak mepet.
            t=95,  # Ruang atas untuk judul dan tombol grafik.
            b=80  # Ruang bawah untuk tulisan bulan.
        ),

        hoverlabel=dict(
            bgcolor="#ffffff",
            font_size=14,
            font_color="#0f172a"
        )
    )

    fig.update_xaxes(
        showgrid=True,
        gridcolor="#cbd5e1",  # Garis bantu dibuat lebih jelas, tapi tidak terlalu gelap.
        gridwidth=1,

        zeroline=False,

        linecolor="#64748b",  # Garis sumbu X abu-abu sedang, tidak terlalu tebal.
        linewidth=1,

        tickfont=dict(
            color="#334155",  # Tulisan Juni, Juli, Agustus dibuat jelas tapi tidak terlalu hitam.
            size=15,
            family="Arial"
        ),

        title_font=dict(
            color="#334155",  # Judul sumbu X dibuat jelas.
            size=16,
            family="Arial"
        ),

        tickcolor="#64748b",
        tickwidth=1,
        ticks="outside",
        automargin=True
    )

    fig.update_yaxes(
        showgrid=True,
        gridcolor="#cbd5e1",  # Garis bantu horizontal dibuat jelas tapi tetap lembut.
        gridwidth=1,

        zeroline=False,

        linecolor="#64748b",  # Garis sumbu Y abu-abu sedang.
        linewidth=1,

        tickfont=dict(
            color="#334155",  # Angka sumbu Y dibuat lebih jelas.
            size=15,
            family="Arial"
        ),

        title_font=dict(
            color="#334155",  # Judul sumbu Y dibuat jelas.
            size=16,
            family="Arial"
        ),

        tickcolor="#64748b",
        tickwidth=1,
        ticks="outside",
        automargin=True,
        separatethousands=True
    )

    return fig


def atur_label_grafik(fig, posisi="top center"):  # Fungsi ini mengatur label angka pada grafik.
    fig.update_traces(
        textfont=dict(
            size=16,  # Angka di grafik diperbesar secukupnya, tidak terlalu besar.
            color="#111827",  # Warna angka gelap agar jelas.
            family="Arial"
        ),
        texttemplate="%{text}",  # Angka tidak dibuat bold agar tampilannya lebih rapi.
        textposition=posisi,
        cliponaxis=False
    )

    fig.update_layout(
        margin=dict(
            l=75,
            r=40,
            t=105,
            b=85
        ),
        uniformtext_minsize=13,
        uniformtext_mode="show"
    )

    return fig


def tambah_padding_y(fig, data, persen=0.22):  # Fungsi ini memberi ruang atas grafik agar label angka tidak menempel.
    try:
        nilai = pd.Series(data).dropna().astype(float)

        if nilai.empty:
            return fig

        nilai_maks = nilai.max()
        nilai_min = nilai.min()

        if nilai_maks == nilai_min:
            fig.update_yaxes(
                range=[0, nilai_maks + 20]
            )
        else:
            jarak = nilai_maks - nilai_min

            fig.update_yaxes(
                range=[
                    max(0, nilai_min - jarak * 0.12),
                    nilai_maks + jarak * persen
                ]
            )

        return fig

    except Exception:
        return fig