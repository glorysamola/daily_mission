import streamlit as st
import json
import os
import uuid
from datetime import date, datetime, time, timedelta

# Konfigurasi Halaman
st.set_page_config(
    page_title="Daily Mission - To-Do List Kuliah",
    page_icon="🎯",
    layout="wide"
)

DATA_FILE = "missions.json"

NAMA_HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
NAMA_BULAN = [
    "", "Januari", "Februari", "Maret", "April", "Mei", "Juni",
    "Juli", "Agustus", "September", "Oktober", "November", "Desember"
]


def format_tanggal_indo(tgl: date) -> str:
    hari = NAMA_HARI[tgl.weekday()]
    bulan = NAMA_BULAN[tgl.month]
    return f"{hari}, {tgl.day} {bulan} {tgl.year}"


def buat_data_awal():
    """Membuat contoh tugas awal agar fitur pengingat langsung terlihat saat dijalankan."""
    hari_ini = date.today()
    return [
        {
            "id": uuid.uuid4().hex[:8],
            "judul": "Makalah Nilai Pancasila di Era Digital",
            "matkul": "Pendidikan Pancasila",
            "deadline": (hari_ini + timedelta(days=1)).isoformat(),  # Otomatis H-1 (Besok)
            "jam": "23:59",
            "prioritas": "Tinggi",
            "catatan": "Minimal 5 halaman, format PDF, kumpul di e-learning.",
            "selesai": False
        },
        {
            "id": uuid.uuid4().hex[:8],
            "judul": "Laporan Praktikum Linked List",
            "matkul": "Struktur Data",
            "deadline": (hari_ini + timedelta(days=3)).isoformat(),
            "jam": "17:00",
            "prioritas": "Sedang",
            "catatan": "Sertakan screenshot output program.",
            "selesai": False
        }
    ]


def load_missions():
    if not os.path.exists(DATA_FILE):
        data_awal = buat_data_awal()
        save_missions(data_awal)
        return data_awal
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_missions(missions):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(missions, f, indent=4, ensure_ascii=False)


# Inisialisasi State
if "missions" not in st.session_state:
    st.session_state.missions = load_missions()

if "toast_shown" not in st.session_state:
    st.session_state.toast_shown = False


# ================= SIDEBAR: TAMBAH TUGAS & SIMULASI =================
with st.sidebar:
    st.header("➕ Tambah Misi Baru")
    with st.form("form_tambah_misi", clear_on_submit=True):
        judul = st.text_input("Nama Tugas", placeholder="Contoh: Resume Bab 4")
        matkul = st.text_input("Mata Kuliah", placeholder="Contoh: Pendidikan Pancasila")
        col_tgl, col_jam = st.columns(2)
        with col_tgl:
            deadline_input = st.date_input("Deadline", value=date.today() + timedelta(days=1))
        with col_jam:
            jam_input = st.time_input("Jam", value=time(23, 59))
        prioritas = st.selectbox("Prioritas", ["Tinggi", "Sedang", "Rendah"])
        catatan = st.text_area("Catatan (Opsional)", placeholder="Link pengumpulan, ketentuan format, dll.")
        submit = st.form_submit_button("Simpan Misi", type="primary", use_container_width=True)

        if submit:
            if not judul.strip() or not matkul.strip():
                st.error("Nama tugas dan mata kuliah wajib diisi!")
            else:
                misi_baru = {
                    "id": uuid.uuid4().hex[:8],
                    "judul": judul.strip(),
                    "matkul": matkul.strip(),
                    "deadline": deadline_input.isoformat(),
                    "jam": jam_input.strftime("%H:%M"),
                    "prioritas": prioritas,
                    "catatan": catatan.strip(),
                    "selesai": False
                }
                st.session_state.missions.append(misi_baru)
                save_missions(st.session_state.missions)
                st.session_state.toast_shown = False
                st.rerun()

    st.divider()
    with st.expander("🧪 Simulasi Tanggal Hari Ini"):
        st.caption("Ubah tanggal di bawah untuk menguji bagaimana sistem mengingatkan tugas H-1 atau hari-H.")
        tanggal_acuan = st.date_input("Anggap hari ini tanggal:", value=date.today(), key="simulasi_tgl")


# ================= HEADER & STATISTIK =================
st.title("🎯 Daily Mission")
st.caption(f"Hari ini: **{format_tanggal_indo(tanggal_acuan)}** | Daftar Misi & Pengingat Tugas Perkuliahan")

total_misi = len(st.session_state.missions)
misi_selesai = sum(1 for m in st.session_state.missions if m["selesai"])
misi_aktif = [m for m in st.session_state.missions if not m["selesai"]]

# Klasifikasi Urgensi Tugas Aktif
tugas_terlewat = []
tugas_hari_ini = []
tugas_besok = []  # H-1 (Contoh: Hari Rabu mengingatkan tugas hari Kamis)
tugas_dekat = []  # H-2 sampai H-3

for m in misi_aktif:
    tgl_dl = date.fromisoformat(m["deadline"])
    selisih = (tgl_dl - tanggal_acuan).days
    if selisih < 0:
        tugas_terlewat.append((m, abs(selisih)))
    elif selisih == 0:
        tugas_hari_ini.append(m)
    elif selisih == 1:
        tugas_besok.append(m)
    elif 2 <= selisih <= 3:
        tugas_dekat.append((m, selisih))

jumlah_mendesak = len(tugas_terlewat) + len(tugas_hari_ini) + len(tugas_besok)

# Kartu Metrik Ringkasan
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Misi", total_misi)
col2.metric("Misi Selesai", misi_selesai)
col3.metric("Belum Selesai", len(misi_aktif))
col4.metric("Mendesak (≤ H-1)", jumlah_mendesak)

if total_misi > 0:
    st.progress(misi_selesai / total_misi, text=f"Progres Penyelesaian: {int((misi_selesai / total_misi) * 100)}%")

st.divider()

# ================= SISTEM NOTIFIKASI & PENGINGAT =================
if tugas_terlewat or tugas_hari_ini or tugas_besok or tugas_dekat:
    st.subheader("🔔 Pengingat Deadline Mendesak")

    for m, telat in tugas_terlewat:
        st.error(
            f"**TERLEWAT {telat} HARI!** Tugas **{m['judul']}** (*{m['matkul']}*) "
            f"seharusnya dikumpulkan pada **{format_tanggal_indo(date.fromisoformat(m['deadline']))}** pukul {m['jam']}."
        )

    for m in tugas_hari_ini:
        st.error(
            f"**DEADLINE HARI INI!** Segera selesaikan **{m['judul']}** (*{m['matkul']}*) "
            f"sebelum pukul **{m['jam']}**!"
        )
        if not st.session_state.toast_shown:
            st.toast(f"🚨 HARI INI DEADLINE: {m['judul']} ({m['matkul']})!", icon="🔥")

    for m in tugas_besok:
        tgl_dl = date.fromisoformat(m["deadline"])
        st.warning(
            f"**PENGINGAT H-1 (BESOK)!** Tugas **{m['judul']}** (*{m['matkul']}*) "
            f"harus dikumpulkan besok (**{format_tanggal_indo(tgl_dl)}**) pukul **{m['jam']}**."
        )
        if not st.session_state.toast_shown:
            st.toast(f"⏰ Besok Deadline: {m['judul']} ({m['matkul']})!", icon="⚠️")

    for m, sisa in tugas_dekat:
        tgl_dl = date.fromisoformat(m["deadline"])
        st.info(
            f"**Mendekati Deadline ({sisa} hari lagi):** **{m['judul']}** (*{m['matkul']}*) — "
            f"{format_tanggal_indo(tgl_dl)} pukul {m['jam']}."
        )

    st.session_state.toast_shown = True
else:
    st.success("Semua misi aman terkendali! Tidak ada deadline mendesak dalam waktu dekat.")

st.divider()

# ================= DAFTAR MISI (AKTIF & SELESAI) =================
tab_aktif, tab_selesai = st.tabs([f"📋 Misi Aktif ({len(misi_aktif)})", f"✅ Misi Selesai ({misi_selesai})"])

with tab_aktif:
    if not misi_aktif:
        st.info("Belum ada misi aktif. Tambahkan tugas perkuliahan baru melalui panel di sebelah kiri.")
    else:
        # Urutkan berdasarkan deadline terdekat
        misi_aktif_sorted = sorted(misi_aktif, key=lambda x: (x["deadline"], x["jam"]))

        for m in misi_aktif_sorted:
            tgl_dl = date.fromisoformat(m["deadline"])
            selisih = (tgl_dl - tanggal_acuan).days

            if selisih < 0:
                badge = f"🔴 Terlewat {abs(selisih)} hari"
            elif selisih == 0:
                badge = "🔴 HARI INI"
            elif selisih == 1:
                badge = "🟠 BESOK (H-1)"
            else:
                badge = f"🟢 {selisih} hari lagi"

            with st.container(border=True):
                c1, c2, c3 = st.columns([5, 1.5, 1])
                with c1:
                    st.markdown(f"### {m['judul']}")
                    st.markdown(
                        f"**Mata Kuliah:** {m['matkul']} &nbsp;|&nbsp; "
                        f"**Deadline:** {format_tanggal_indo(tgl_dl)} ({m['jam']}) &nbsp;|&nbsp; "
                        f"**Prioritas:** `{m['prioritas']}` &nbsp;|&nbsp; {badge}"
                    )
                    if m["catatan"]:
                        st.caption(f"📝 {m['catatan']}")
                with c2:
                    if st.button("✔ Selesai", key=f"done_{m['id']}", type="primary", use_container_width=True):
                        for item in st.session_state.missions:
                            if item["id"] == m["id"]:
                                item["selesai"] = True
                        save_missions(st.session_state.missions)
                        st.rerun()
                with c3:
                    if st.button("🗑️ Hapus", key=f"del_{m['id']}", use_container_width=True):
                        st.session_state.missions = [item for item in st.session_state.missions if item["id"] != m["id"]]
                        save_missions(st.session_state.missions)
                        st.rerun()

with tab_selesai:
    list_selesai = [m for m in st.session_state.missions if m["selesai"]]
    if not list_selesai:
        st.caption("Belum ada misi yang diselesaikan.")
    else:
        for m in list_selesai:
            tgl_dl = date.fromisoformat(m["deadline"])
            with st.container(border=True):
                c1, c2, c3 = st.columns([5, 1.5, 1])
                with c1:
                    st.markdown(f"~~**{m['judul']}**~~ — *{m['matkul']}*")
                    st.caption(f"Deadline: {format_tanggal_indo(tgl_dl)} pukul {m['jam']}")
                with c2:
                    if st.button("↩ Batal", key=f"undo_{m['id']}", use_container_width=True):
                        for item in st.session_state.missions:
                            if item["id"] == m["id"]:
                                item["selesai"] = False
                        save_missions(st.session_state.missions)
                        st.rerun()
                with c3:
                    if st.button("🗑️ Hapus", key=f"del_done_{m['id']}", use_container_width=True):
                        st.session_state.missions = [item for item in st.session_state.missions if item["id"] != m["id"]]
                        save_missions(st.session_state.missions)
                        st.rerun()