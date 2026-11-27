import streamlit as st
import pandas as pd


def tampilkan_menu(koneksi):
    st.markdown("""
    <style>
    /* Latar gelap */
    .stApp { background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 100%); }
    #MainMenu, footer { visibility: hidden; }

    /* Sidebar */
    section[data-testid="stSidebar"] { background: #0b1120; border-right: 1px solid #334155; }
    section[data-testid="stSidebar"] * { color: #e2e8f0; }

    /* Judul dan teks */
    .stApp h1 { color: #a5b4fc !important; font-weight: 800; }
    .stApp h2, .stApp h3 { color: #e2e8f0 !important; }
    [data-testid="stMarkdownContainer"] p { color: #e2e8f0; }
    [data-testid="stWidgetLabel"] p { color: #e2e8f0 !important; }

    /* Kartu */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: #1e293b;
        border: 1px solid #334155;
        border-radius: 16px;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.5);
    }

    /* Kolom isian, angka, tanggal, dan pilihan */
    div[data-baseweb="input"] > div { background-color: #0f172a !important; border-color: #334155 !important; }
    div[data-baseweb="select"] > div { background-color: #0f172a !important; border-color: #334155 !important; }
    input { color: #f1f5f9 !important; }
    input::placeholder { color: #64748b !important; }
    div[data-baseweb="select"] div { color: #f1f5f9; }

    /* Kotak pesan (berhasil, gagal, info) */
    div[data-testid="stAlert"] { background: rgba(255, 255, 255, 0.08) !important; }
    div[data-testid="stAlert"] p { color: #e2e8f0 !important; }
    </style>
    """, unsafe_allow_html=True)

    # Sidebar: pilihan menu, dan tombol logout
    st.sidebar.title("🚗 Menu")
    st.sidebar.write("Halo, " + st.session_state.nama)
    menu = st.sidebar.radio("Pilih halaman", ["📊 Dashboard", "➕ Tambah Data", "📋 Lihat Data"])

    if st.sidebar.button("🚪 Logout", use_container_width=True):
        st.session_state.login = False
        st.rerun()

    # Tampilkan pesan "Login berhasil" satu kali setelah login
    if "pesan" in st.session_state:
        st.success(st.session_state.pesan)
        del st.session_state["pesan"]

    # ====== DASHBOARD ======
    if menu == "📊 Dashboard":
        st.title("📊 Dashboard")
        with st.container(border=True):
            st.subheader("Selamat datang, " + st.session_state.nama + "! 👋")
            st.write("Aplikasi ini digunakan untuk mencatat data penyewaan kendaraan.")

    # ====== TAMBAH DATA (INSERT) ======
    elif menu == "➕ Tambah Data":
        st.title("➕ Tambah Data Penyewaan")

        with st.container(border=True):
            kode_sewa = st.text_input("Kode Sewa")
            nama_barang = st.text_input("Jenis Kendaraan")
            nama_penyewa = st.text_input("Nama Penyewa")
            tanggal_sewa = st.date_input("Tanggal Sewa")
            tanggal_kembali = st.date_input("Tanggal Kembali")
            biaya = st.number_input("Biaya (Rp)", min_value=0, step=100000)
            status = st.selectbox("Status", ["Disewa", "Dikembalikan"])

            simpan = st.button("💾 Simpan", use_container_width=True, type="primary")

        if simpan:
            if kode_sewa == "" or nama_barang == "" or nama_penyewa == "":
                st.error("Kode sewa, nama barang, dan nama penyewa harus diisi!")
            elif tanggal_kembali < tanggal_sewa:
                st.error("Tanggal kembali tidak boleh sebelum tanggal sewa!")
            else:
                db = koneksi()
                cursor = db.cursor()

                # Cek kode sewa agar tidak kembar
                cursor.execute("SELECT id FROM penyewaan WHERE kode_sewa = %s", (kode_sewa,))
                if cursor.fetchone():
                    st.error("Kode sewa sudah ada!")
                else:
                    lama_sewa = (tanggal_kembali - tanggal_sewa).days + 1

                    # Simpan data ke database
                    cursor.execute(
                        """INSERT INTO penyewaan
                        (kode_sewa, nama_barang, nama_penyewa, tanggal_sewa,
                         tanggal_kembali, lama_sewa, biaya, status, user_id)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)""",
                        (kode_sewa, nama_barang, nama_penyewa, tanggal_sewa,
                         tanggal_kembali, lama_sewa, biaya, status,
                         st.session_state.user_id)
                    )
                    db.commit()
                    st.success("Data berhasil disimpan!")
                db.close()

    # ====== LIHAT DATA (SELECT) ======
    elif menu == "📋 Lihat Data":
        st.title("📋 Data Penyewaan")

        db = koneksi()
        cursor = db.cursor()

        # Ambil data milik user yang sedang login
        cursor.execute(
            """SELECT kode_sewa, nama_barang, nama_penyewa, tanggal_sewa,
                      tanggal_kembali, lama_sewa, biaya, status
               FROM penyewaan WHERE user_id = %s""",
            (st.session_state.user_id,)
        )
        data = cursor.fetchall()
        db.close()

        if len(data) == 0:
            st.info("Belum ada data.")
        else:
            tabel = pd.DataFrame(data, columns=[
                "Kode Sewa", "Jenis Kendaraan", "Nama Penyewa", "Tanggal Sewa",
                "Tanggal Kembali", "Lama Sewa (hari)", "Biaya", "Status"
            ])
            st.dataframe(
                tabel,
                hide_index=True,
                use_container_width=True,
                column_config={"Biaya": st.column_config.NumberColumn("Biaya", format="Rp %d")}
            )