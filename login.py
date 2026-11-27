import streamlit as st
import mysql.connector
import hashlib
from menu import tampilkan_menu

st.set_page_config(page_title="Aplikasi Penyewaan", page_icon="🏷️", layout="centered")

# Fungsi untuk menyambung ke database MySQL (Laragon)
def koneksi():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="db_penyewaan"
    )


# Fungsi untuk mengacak password (hash) agar tidak tersimpan sebagai teks biasa
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


# Status login disimpan di session_state
if "login" not in st.session_state:
    st.session_state.login = False


# ====== JIKA SUDAH LOGIN: tampilkan menu ======
if st.session_state.login == True:
    tampilkan_menu(koneksi)

# ====== JIKA BELUM LOGIN: tampilkan Login / Register ======
else:
    st.markdown("""
    <style>
    /* Latar gelap */
    .stApp { background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 100%); }
    #MainMenu, footer { visibility: hidden; }

    /* Judul */
    .ikon { text-align: center; font-size: 64px; margin-top: 10px; }
    .judul { text-align: center; font-size: 36px; font-weight: 800; color: #a5b4fc; margin-bottom: 0; }
    .sub { text-align: center; color: #94a3b8; margin-bottom: 20px; }

    /* Kartu */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: #1e293b;
        border: 1px solid #334155;
        border-radius: 16px;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.5);
    }

    /* Teks di dalam kartu */
    h3 { color: #e2e8f0 !important; }
    [data-testid="stWidgetLabel"] p { color: #e2e8f0 !important; }

    /* Kolom isian */
    div[data-baseweb="input"] > div { background-color: #0f172a !important; border-color: #334155 !important; }
    input { color: #f1f5f9 !important; }
    input::placeholder { color: #64748b !important; }

    /* Tab */
    button[data-baseweb="tab"] p { color: #94a3b8 !important; }
    button[data-baseweb="tab"][aria-selected="true"] p { color: #a5b4fc !important; }
    </style>
    """, unsafe_allow_html=True)

    st.markdown("<div class='ikon'>🚗</div>", unsafe_allow_html=True)
    st.markdown("<h1 class='judul'>Aplikasi Penyewaan Kendaraan</h1>", unsafe_allow_html=True)
    st.markdown("<p class='sub'>Catat dan kelola data penyewaan dengan mudah</p>", unsafe_allow_html=True)

    # Kartu berisi tab Login dan Register
    with st.container(border=True):
        tab_login, tab_register = st.tabs(["🔑 Login", "📝 Register"])

        # ---------- LOGIN ----------
        with tab_login:
            st.subheader("Silakan Login")
            username = st.text_input("🧑 Username", placeholder="Wajib Memasukkan Username!!!", key="login_user")
            password = st.text_input("🔒 Password", type="password", placeholder="Wajib Memasukkan Password!!!", key="login_pass")

            if st.button("Login", use_container_width=True, type="primary"):
                with st.spinner("Memeriksa akun..."):
                    db = koneksi()
                    cursor = db.cursor()

                    sql = """SELECT id, nama FROM users WHERE username = %s AND password = %s"""
                    # Cari akun yang username dan password-nya cocok
                    cursor.execute(
                        sql,
                        (username, hash_password(password))
                    )
                    user = cursor.fetchone()
                    db.close()

                if user:
                    st.session_state.login = True
                    st.session_state.user_id = user[0]
                    st.session_state.nama = user[1]
                    st.session_state.pesan = "Login berhasil! Selamat datang."
                    st.rerun()
                else:
                    st.error("Login gagal! Username atau password salah.")

        # ---------- REGISTER ----------
        with tab_register:
            st.subheader("Buat Akun Baru")
            nama = st.text_input("👤 Nama", placeholder="Wajib Memasukkan Nama!!!", key="reg_nama")
            username = st.text_input("🧑 Username", placeholder="Wajib Memasukkan Username!!!", key="reg_user")
            password = st.text_input("🔒 Password", type="password", placeholder="Wajib Memasukkan Password!!!", key="reg_pass")

            if st.button("Daftar", use_container_width=True, type="primary"):
                if nama == "" or username == "" or password == "":
                    st.error("Semua kolom harus diisi!")
                else:
                    db = koneksi()
                    cursor = db.cursor()

                    # Cek apakah username sudah dipakai
                    cursor.execute("SELECT id FROM users WHERE username = %s", (username,))
                    if cursor.fetchone():
                        st.error("Username sudah dipakai!")
                    else:
                        # Simpan akun baru ke database
                        cursor.execute(
                            "INSERT INTO users (nama, username, password) VALUES (%s, %s, %s)",
                            (nama, username, hash_password(password))
                        )
                        db.commit()
                        st.success("Register berhasil! Silakan pindah ke tab Login.")
                    db.close()