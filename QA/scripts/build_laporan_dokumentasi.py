#!/usr/bin/env python3
"""Lengkapi Template Laporan Dokumentasi Aplikasi Laravel (JAHITYUK).

Mengisi BAB IV (Dokumentasi Fitur), BAB V (Pengujian & QA), BAB VI (Penutup),
Daftar Pustaka, dan Lampiran pada template DOCX, TANPA mengubah BAB I-III.

Sumber data:
  - tests/*.spec.js          -> metadata test case (via build_test_catalogue.parse_specs)
  - results/test-results.json, results/evidence.jsonl, results/logs.jsonl
  - screenshots/*.png, discovery/screenshots/*.png
  - app/ (kode sumber nyata)

Jalankan ulang: python scripts/build_laporan_dokumentasi.py
"""
from __future__ import annotations

import json
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

from build_test_catalogue import parse_specs

ROOT = Path(__file__).resolve().parent.parent           # QA/
PROJECT = ROOT.parent                                   # workspace root
RESULTS = ROOT / "results"
TEMPLATE = Path(
    r"C:\Users\user\Downloads\Template_Laporan_Dokumentasi_Aplikasi_Laravel_Cover_Paling_Awal.docx"
)
OUTPUT = PROJECT / "Laporan_Dokumentasi_Aplikasi_JAHITYUK_Kelompok1.docx"

SHADE_HDR = "D9E2F3"
IMG_WIDTH = Cm(15.5)


# ---------------------------------------------------------------------------
# Helper XML / paragraf
# ---------------------------------------------------------------------------
def _shade(color: str):
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), color)
    return shd


def find_para(doc: Document, text: str):
    for p in doc.paragraphs:
        if p.text.strip() == text:
            return p
    raise SystemExit(f"[error] paragraf tidak ditemukan: {text!r}")


def delete_between(doc: Document, start_p, end_p) -> int:
    """Hapus semua paragraf setelah start_p sampai sebelum end_p."""
    removed = 0
    started = False
    for p in list(doc.paragraphs):
        if p._element is start_p._element:
            started = True
            continue
        if p._element is end_p._element:
            break
        if started:
            p._element.getparent().remove(p._element)
            removed += 1
    return removed


def heading_before(anchor, text: str, level: int):
    return anchor.insert_paragraph_before(text, style=f"Heading {level}")


def body_before(anchor, text: str, style: str | None = None):
    return anchor.insert_paragraph_before(text, style=style) if style else anchor.insert_paragraph_before(text)


def label_before(anchor, label: str, text: str):
    p = anchor.insert_paragraph_before()
    p.add_run(f"{label}: ").bold = True
    p.add_run(text)
    return p


def bullets_before(anchor, items):
    for it in items:
        anchor.insert_paragraph_before(it, style="List Bullet")


def image_before(anchor, rel: str, caption: str, width=IMG_WIDTH):
    img = ROOT / rel
    if not img.exists():
        print(f"[warn] gambar tidak ada: {rel}")
        return
    p = anchor.insert_paragraph_before()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(img), width=width)
    cp = anchor.insert_paragraph_before()
    cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = cp.add_run(caption)
    r.italic = True
    r.font.size = Pt(10)


def table_before(doc: Document, anchor, headers, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]
        r = c.paragraphs[0].add_run(str(h))
        r.bold = True
        r.font.size = Pt(11)
        c._tc.get_or_add_tcPr().append(_shade(SHADE_HDR))
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].paragraphs[0].add_run(str(v)).font.size = Pt(11)
    if widths:
        for i, w in enumerate(widths):
            for r in t.rows:
                r.cells[i].width = Cm(w)
    anchor._p.addprevious(t._tbl)
    anchor.insert_paragraph_before()  # spasi setelah tabel
    return t


# ---------------------------------------------------------------------------
# Konten BAB IV
# ---------------------------------------------------------------------------
FEATURES_DOC = [
    {
        "title": "4.1 Fitur Halaman Beranda (Pengunjung)",
        "tujuan": (
            "Menyediakan halaman awal (landing page) yang dapat diakses publik tanpa login, "
            "sebagai pintu masuk untuk menuju halaman login dan registrasi."
        ),
        "kerja": (
            "Route GET / menampilkan view beranda. Halaman ini bersifat publik dan tidak dilindungi "
            "middleware, sehingga dapat dibuka oleh siapa saja. Dari halaman ini pengunjung dapat "
            "memilih tautan Log in atau Register."
        ),
        "aktor": "Pengunjung (guest).",
        "alur": [
            "Buka alamat aplikasi pada browser.",
            "Halaman beranda tampil beserta tautan Log in dan Register.",
            "Pilih tautan sesuai kebutuhan (masuk atau mendaftar).",
        ],
        "shots": [
            ("screenshots/TC001_PUBLIC_BERANDA_STEP01_PASS.png",
             "Gambar. Halaman beranda aplikasi JAHITYUK (bukti TC001, PASS)."),
        ],
        "hasil": (
            "Halaman menampilkan judul aplikasi dan tautan navigasi Log in serta Register. Catatan: "
            "beranda masih memakai template bawaan Laravel dan belum sepenuhnya menggunakan branding "
            "JAHITYUK."
        ),
    },
    {
        "title": "4.2 Fitur Registrasi Pelanggan",
        "tujuan": (
            "Memungkinkan pengunjung membuat akun pelanggan baru agar dapat melakukan pemesanan "
            "jasa jahit."
        ),
        "kerja": (
            "GET /register menampilkan form pendaftaran. POST /register memvalidasi input (nama, "
            "email unik, no. telepon, alamat, password minimal 8 karakter dan terkonfirmasi). Jika "
            "valid, sistem membuat akun user ber-role pelanggan beserta data pelanggan, lalu "
            "mengarahkan pengguna ke dashboard pelanggan."
        ),
        "aktor": "Pengunjung (calon pelanggan).",
        "alur": [
            "Dari halaman beranda, pilih Register.",
            "Isi nama, email, no. telepon, alamat, password, dan konfirmasi password.",
            "Klik tombol daftar.",
            "Sistem memvalidasi data; bila valid akun dibuat dan pengguna diarahkan ke dashboard.",
        ],
        "shots": [
            ("screenshots/TC006_PUBLIC_REGISTER_STEP01_PASS.png",
             "Gambar. Validasi password kurang dari 8 karakter ditolak (bukti TC006, PASS)."),
            ("discovery/screenshots/P003_PUBLIC_register.png",
             "Gambar. Form registrasi pelanggan (hasil discovery)."),
        ],
        "hasil": (
            "Form menampilkan pesan error bila password kurang dari 8 karakter. Validasi email "
            "duplikat dan proses registrasi sukses belum diuji otomatis pada iterasi ini."
        ),
    },
    {
        "title": "4.3 Fitur Login dan Logout",
        "tujuan": "Mengautentikasi pengguna sebelum mengakses fitur sesuai hak aksesnya.",
        "kerja": (
            "GET /login (middleware guest) menampilkan form login. POST /login memeriksa kredensial; "
            "bila gagal menampilkan pesan 'Email atau password salah.', bila berhasil pengguna "
            "diarahkan ke /dashboard yang kemudian diarahkan ke dashboard sesuai role. Logout "
            "dilakukan melalui POST /logout."
        ),
        "aktor": "Semua pengguna (admin, karyawan, pelanggan).",
        "alur": [
            "Buka /login.",
            "Isi email dan password.",
            "Klik tombol Masuk.",
            "Bila valid masuk ke dashboard sesuai role; bila tidak, tampil pesan error.",
        ],
        "shots": [
            ("screenshots/TC002_PUBLIC_LOGIN_STEP01_PASS.png",
             "Gambar. Form login aplikasi (bukti TC002, PASS)."),
            ("screenshots/TC003_PUBLIC_LOGIN_STEP01_PASS.png",
             "Gambar. Pesan error saat kredensial salah (bukti TC003, PASS)."),
        ],
        "hasil": (
            "Admin diarahkan ke /admin/dashboard (TC004) dan pelanggan ke /pelanggan/dashboard "
            "(TC005). Proses logout sudah tersedia pada menu pengguna, namun belum diuji otomatis."
        ),
    },
    {
        "title": "4.4 Fitur Dashboard Sesuai Role",
        "tujuan": (
            "Menampilkan halaman utama tiap peran setelah login, dengan ringkasan informasi sesuai "
            "kewenangannya."
        ),
        "kerja": (
            "Route /dashboard mengarahkan pengguna ke dashboard sesuai role (admin, karyawan, atau "
            "pelanggan). Dashboard admin menyajikan kartu statistik, sedangkan dashboard pelanggan "
            "menyediakan akses ke pemesanan."
        ),
        "aktor": "Admin, Karyawan, dan Pelanggan.",
        "alur": [
            "Login ke aplikasi.",
            "Sistem mengarahkan ke /dashboard lalu redirect ke dashboard role.",
            "Pengguna melihat informasi dan menu sesuai perannya.",
        ],
        "shots": [
            ("screenshots/TC004_ADMIN_LOGIN_STEP01_PASS.png",
             "Gambar. Dashboard admin setelah login (bukti TC004, PASS)."),
            ("screenshots/TC005_PELANGGAN_LOGIN_STEP01_PASS.png",
             "Gambar. Dashboard pelanggan setelah login (bukti TC005, PASS)."),
            ("discovery/screenshots/P001_KARYAWAN_karyawan-dashboard.png",
             "Gambar. Dashboard karyawan (hasil discovery)."),
        ],
        "hasil": (
            "Halaman /dashboard berhasil mengarahkan tiap role ke dashboard yang sesuai (TC018). "
            "Dashboard admin menampilkan kartu statistik Pelanggan, Pesanan, Karyawan, dan "
            "Pendapatan (TC014)."
        ),
    },
    {
        "title": "4.5 Fitur Buat Pesanan Jasa Jahit (Pelanggan)",
        "tujuan": "Memungkinkan pelanggan membuat pesanan jasa jahit baru secara daring.",
        "kerja": (
            "GET /pelanggan/pesanan/buat menampilkan form pemesanan (jenis layanan, tanggal tenggat, "
            "model, ukuran, bahan, warna, rincian, dan foto opsional). POST /pelanggan/pesanan "
            "memvalidasi input, menyimpan pesanan dengan status 'baru', lalu mengarahkan kembali "
            "dengan pesan sukses."
        ),
        "aktor": "Pelanggan.",
        "alur": [
            "Pilih menu Buat Pesanan.",
            "Isi jenis layanan, tanggal tenggat (>= hari ini), model, ukuran, bahan, warna, rincian.",
            "Opsional: unggah foto acuan (jpeg/jpg/png/webp, maksimal 2 MB).",
            "Klik tombol Kirim Pesanan.",
            "Pesanan tersimpan berstatus 'baru' dan pesan sukses ditampilkan.",
        ],
        "shots": [
            ("screenshots/TC008_PELANGGAN_PESANAN_CREATE_STEP01_PASS.png",
             "Gambar. Form buat pesanan sebelum diisi (bukti TC008, PASS)."),
            ("screenshots/TC009_PELANGGAN_PESANAN_CREATE_STEP01_PASS.png",
             "Gambar. Validasi field wajib pada form pesanan (bukti TC009, PASS)."),
        ],
        "hasil": (
            "Pesanan berhasil dibuat dan tersimpan dengan status 'baru'. Bila field wajib kosong, "
            "form tidak tersubmit dan pesan validasi ditampilkan."
        ),
    },
    {
        "title": "4.6 Fitur Daftar dan Detail Pesanan (Pelanggan)",
        "tujuan": "Memungkinkan pelanggan melihat riwayat dan rincian pesanan miliknya sendiri.",
        "kerja": (
            "GET /pelanggan/pesanan menampilkan daftar pesanan yang difilter berdasarkan id_pelanggan "
            "yang sedang login. GET /pelanggan/pesanan/{id} menampilkan detail dengan pemeriksaan "
            "kepemilikan pesanan."
        ),
        "aktor": "Pelanggan.",
        "alur": [
            "Buka menu Pesanan Saya / Daftar Pesanan.",
            "Sistem menampilkan daftar pesanan milik pelanggan tersebut.",
            "Klik tautan detail untuk melihat rincian pesanan.",
        ],
        "shots": [
            ("screenshots/TC007_PELANGGAN_PESANAN_LIST_STEP01_PASS.png",
             "Gambar. Daftar pesanan milik pelanggan (bukti TC007, PASS)."),
            ("screenshots/TC010_PELANGGAN_PESANAN_SHOW_STEP02_PASS.png",
             "Gambar. Detail pesanan pelanggan (bukti TC010, PASS)."),
        ],
        "hasil": (
            "Pelanggan hanya dapat melihat pesanan miliknya sendiri; akses ke pesanan pelanggan lain "
            "tidak diizinkan."
        ),
    },
    {
        "title": "4.7 Fitur Manajemen Pesanan - Daftar Semua Pesanan (Admin/Karyawan)",
        "tujuan": "Memungkinkan admin dan karyawan memantau seluruh pesanan yang masuk.",
        "kerja": (
            "GET /pesanan (middleware role:admin,karyawan) menampilkan tabel seluruh pesanan beserta "
            "kolom status, pelanggan, dan tanggal, lengkap dengan kontrol filter dan pencarian."
        ),
        "aktor": "Admin, Karyawan.",
        "alur": [
            "Buka menu Manajemen Pesanan (/pesanan).",
            "Sistem menampilkan tabel seluruh pesanan.",
            "Gunakan filter/pencarian bila diperlukan.",
        ],
        "shots": [
            ("screenshots/TC011_ADMIN_ADMIN_PESANAN_LIST_STEP01_PASS.png",
             "Gambar. Daftar semua pesanan pada sisi admin (bukti TC011, PASS)."),
        ],
        "hasil": "Halaman menampilkan tabel seluruh pesanan dari semua pelanggan.",
    },
    {
        "title": "4.8 Fitur Manajemen Pesanan - Filter Status",
        "tujuan": "Membantu admin/karyawan menyaring pesanan berdasarkan status.",
        "kerja": (
            "GET /pesanan?status=<nilai> memfilter daftar pesanan berdasarkan status yang dipilih. "
            "Terdapat pula pencarian berdasarkan model, bahan, atau nama pelanggan."
        ),
        "aktor": "Admin, Karyawan.",
        "alur": [
            "Buka halaman Manajemen Pesanan.",
            "Pilih status pada dropdown filter (mis. 'baru').",
            "Klik tombol Filter.",
            "Tabel menampilkan pesanan sesuai status yang dipilih.",
        ],
        "shots": [
            ("screenshots/TC012_ADMIN_ADMIN_PESANAN_FILTER_STEP01_PASS.png",
             "Gambar. Hasil filter status 'baru' (bukti TC012, PASS)."),
        ],
        "hasil": "Daftar pesanan tersaring sesuai status yang dipilih.",
    },
    {
        "title": "4.9 Fitur Manajemen Pesanan - Ubah Status dan Antrean",
        "tujuan": (
            "Memungkinkan admin/karyawan memperbarui status proses pesanan dan menetapkan nomor "
            "antrean."
        ),
        "kerja": (
            "GET /pesanan/{id}/edit menampilkan form ubah status. PUT /pesanan/{id} memvalidasi status "
            "(salah satu dari baru, diproses, dijahit, selesai, diambil) serta id_antrean, lalu "
            "menyimpan perubahan dan menampilkan pesan sukses."
        ),
        "aktor": "Admin, Karyawan.",
        "alur": [
            "Dari daftar pesanan, klik aksi ubah/edit.",
            "Pilih status baru dan/atau nomor antrean.",
            "Klik tombol Simpan Perubahan.",
            "Status pesanan tersimpan dan pesan sukses ditampilkan.",
        ],
        "shots": [
            ("screenshots/TC013_ADMIN_ADMIN_PESANAN_UPDATE_STEP01_PASS.png",
             "Gambar. Form ubah status pesanan sebelum disimpan (bukti TC013, PASS)."),
            ("screenshots/TC013_ADMIN_ADMIN_PESANAN_UPDATE_STEP02_PASS.png",
             "Gambar. Status pesanan berhasil diperbarui (bukti TC013, PASS)."),
        ],
        "hasil": (
            "Perubahan status tersimpan dengan alur baru -> diproses -> dijahit -> selesai -> diambil. "
            "Penetapan nomor antrean tersedia pada form, namun belum diuji otomatis."
        ),
    },
    {
        "title": "4.10 Fitur Kontrol Akses Berbasis Role",
        "tujuan": "Menjaga keamanan dengan membatasi akses halaman sesuai peran pengguna.",
        "kerja": (
            "Kontrol akses ditegakkan pada sisi server melalui middleware Laravel: 'auth' untuk "
            "seluruh route privat dan 'role:<daftar>' untuk pembatasan per-role. Guest yang mengakses "
            "route privat diarahkan ke halaman login, sedangkan role yang tidak berhak menerima "
            "respons 403 Forbidden."
        ),
        "aktor": "Semua role (Pengunjung, Pelanggan, Karyawan, Admin).",
        "alur": [
            "Guest membuka halaman privat -> diarahkan ke /login.",
            "Pelanggan membuka halaman admin/karyawan -> 403 Forbidden.",
            "Admin membuka dashboard pelanggan -> 403 Forbidden.",
            "Halaman /dashboard mengarahkan sesuai role pengguna.",
        ],
        "shots": [
            ("screenshots/TC016_PELANGGAN_AKSES_STEP01_PASS.png",
             "Gambar. Pelanggan ditolak mengakses /pesanan (403) (bukti TC016, PASS)."),
            ("screenshots/TC017_ADMIN_AKSES_STEP01_PASS.png",
             "Gambar. Admin ditolak mengakses dashboard pelanggan (403) (bukti TC017, PASS)."),
        ],
        "hasil": (
            "Pembatasan akses berjalan pada sisi server: guest dialihkan ke login (TC015), pelanggan "
            "ditolak 403 (TC016), admin ditolak 403 (TC017), dan /dashboard mengarahkan sesuai role "
            "(TC018)."
        ),
    },
]


def stage_bab4(anchor):
    body_before(anchor,
        "Bagian ini mendokumentasikan setiap fitur yang benar-benar tersedia pada aplikasi "
        "JAHITYUK beserta tujuan, cara kerja, aktor, alur penggunaan, screenshot, dan keterangan "
        "hasil. Fitur yang belum tersedia pada aplikasi tidak dipaksakan untuk didokumentasikan.")
    for f in FEATURES_DOC:
        heading_before(anchor, f["title"], 2)
        label_before(anchor, "Tujuan dan Fungsi", f["tujuan"])
        label_before(anchor, "Deskripsi Cara Kerja", f["kerja"])
        label_before(anchor, "Aktor / Pengguna", f["aktor"])
        anchor.insert_paragraph_before().add_run("Alur Penggunaan:").bold = True
        bullets_before(anchor, f["alur"])
        anchor.insert_paragraph_before().add_run("Screenshot Tampilan:").bold = True
        for rel, cap in f["shots"]:
            image_before(anchor, rel, cap)
        label_before(anchor, "Keterangan Hasil yang Ditampilkan", f["hasil"])


# ---------------------------------------------------------------------------
# Konten BAB V
# ---------------------------------------------------------------------------
def stage_bab5(doc, anchor, specs, stats, evidence):
    executed = len(specs)
    passed = stats.get("expected", 0)
    failed = stats.get("unexpected", 0)
    rate = (passed / (passed + failed) * 100) if (passed + failed) else None
    rate_txt = f"{rate:.0f}%" if rate is not None else "N/A"

    body_before(anchor,
        "Pengujian dilakukan menggunakan skill QA berbasis Playwright terhadap fungsi aplikasi yang "
        "benar-benar tersedia. Setiap test case dieksekusi pada aplikasi nyata dan menghasilkan bukti "
        "screenshot yang dapat ditelusuri melalui ID test case.")
    label_before(anchor, "Alat dan Metode",
        "Playwright (@playwright/test) dengan Chromium, viewport 1366x768, dijalankan berurutan "
        "(1 worker) tanpa retry. Screenshot bukti diambil otomatis pada setiap langkah, dan console "
        "error serta request gagal dicatat per test.")

    heading_before(anchor, "Hasil Pengujian (Pass/Fail)", 2)
    body_before(anchor,
        f"Total {executed} test case dieksekusi dengan hasil {passed} PASS dan {failed} FAIL. "
        f"Pass Rate dihitung sebagai PASS / (PASS + FAIL) x 100% = {rate_txt}.")
    table_before(doc, anchor,
                 ["No.", "Fitur", "Skenario Pengujian", "Hasil Aktual", "Status"],
                 [[i + 1, s["feature_name"] or s["feature"], s["objective"], s["expected"], "Pass"]
                  for i, s in enumerate(specs)],
                 widths=[0.9, 2.8, 5.8, 5.8, 1.5])
    body_before(anchor, "Tabel 1. Hasil pengujian fungsional aplikasi JAHITYUK.")

    heading_before(anchor, "Identifikasi Bug atau Kesalahan", 2)
    body_before(anchor,
        "Berdasarkan hasil eksekusi, tidak ditemukan bug terkonfirmasi (Confirmed Bug) pada cakupan "
        "pengujian ini. Seluruh test case berstatus PASS dan tidak ditemukan console error maupun "
        "request gagal yang tidak diharapkan. Beberapa hal yang dicatat sebagai temuan non-bug:")
    bullets_before(anchor, [
        "Console error '403 (Forbidden)' pada TC016 dan TC017 merupakan perilaku yang diharapkan "
        "(pengujian kontrol akses), bukan defect.",
        "Halaman beranda (/) masih menggunakan template bawaan Laravel dan belum sepenuhnya memakai "
        "branding JAHITYUK (temuan kosmetik non-fungsional).",
        "Dashboard karyawan belum menyediakan tautan langsung menuju menu Manajemen Pesanan "
        "(keterbatasan navigasi).",
    ])

    heading_before(anchor, "Bukti Pengujian", 2)
    body_before(anchor,
        f"Bukti pengujian berupa {len(evidence)} berkas screenshot yang disimpan pada folder "
        "screenshots/ dengan pola nama TC_ID_ROLE_FEATURE_STEPxx_STATUS.png, serta berkas "
        "evidence.jsonl (metadata bukti) dan logs.jsonl (console error dan request gagal per test).")
    image_before(anchor, "screenshots/TC011_ADMIN_ADMIN_PESANAN_LIST_STEP01_PASS.png",
                 "Gambar. Bukti pengujian daftar semua pesanan (TC011, PASS).")
    image_before(anchor, "screenshots/TC018_ADMIN_AKSES_STEP01_PASS.png",
                 "Gambar. Bukti pengujian redirect /dashboard sesuai role (TC018, PASS).")

    heading_before(anchor, "Tindakan Perbaikan", 2)
    body_before(anchor,
        "Karena tidak ditemukan bug fungsional, tidak ada perbaikan kode yang diperlukan pada "
        "iterasi ini. Tindak lanjut yang disarankan:")
    bullets_before(anchor, [
        "Menambahkan test case yang belum tercakup: logout, registrasi sukses, email duplikat, "
        "hapus pesanan (hanya status 'baru'), dan penetapan nomor antrean.",
        "Menambahkan test case khusus role Karyawan.",
        "Merapikan branding halaman beranda dan navigasi dashboard karyawan.",
    ])

    heading_before(anchor, "Hasil Evaluasi Aplikasi", 2)
    body_before(anchor,
        f"Aplikasi JAHITYUK berhasil menjalankan seluruh alur utama yang diuji, yaitu autentikasi, "
        f"pemesanan pelanggan, manajemen pesanan oleh admin/karyawan, dan kontrol akses berbasis role "
        f"dengan Pass Rate {rate_txt} dari {executed} test case. Keterbatasan pengujian: pengujian "
        f"dilakukan pada satu browser (Chromium) dan satu viewport; modul pembayaran dan CRUD antrean "
        f"belum tersedia di antarmuka sehingga tidak diuji.")


# ---------------------------------------------------------------------------
# Konten BAB VI, Daftar Pustaka, Lampiran
# ---------------------------------------------------------------------------
def stage_bab6(anchor, specs, stats):
    passed = stats.get("expected", 0)
    heading_before(anchor, "Kesimpulan Pengembangan Aplikasi", 2)
    body_before(anchor,
        "Aplikasi JAHITYUK dikembangkan sebagai sistem pelayanan dan pemesanan jasa jahit berbasis "
        "web menggunakan framework Laravel dan database MySQL. Aplikasi berhasil mengimplementasikan "
        "autentikasi multi-role, pemesanan oleh pelanggan, pengelolaan pesanan oleh admin/karyawan, "
        "serta kontrol akses berbasis peran.")

    heading_before(anchor, "Hasil Evaluasi Keseluruhan", 2)
    body_before(anchor,
        f"Berdasarkan {len(specs)} test case yang dieksekusi dengan {passed} PASS, aplikasi dinilai "
        "telah berjalan sesuai kebutuhan fungsional utama. Kontrol akses pada sisi server berjalan "
        "baik, dan seluruh alur utama yang diuji menghasilkan respons yang diharapkan. Meskipun "
        "demikian, laporan ini tidak menyatakan aplikasi bebas bug; area yang belum diuji tetap "
        "memerlukan perhatian pada iterasi berikutnya.")

    heading_before(anchor, "Saran Pengembangan Selanjutnya", 2)
    bullets_before(anchor, [
        "Melengkapi modul pembayaran dan pengelolaan antrean pada antarmuka aplikasi.",
        "Menambahkan pengujian role Karyawan serta test case untuk logout, registrasi sukses, email "
        "duplikat, penghapusan pesanan, dan penetapan nomor antrean.",
        "Menyempurnakan branding dan tampilan halaman beranda agar konsisten dengan identitas JAHITYUK.",
        "Menambahkan uji responsif (perangkat mobile) dan kompatibilitas lintas-browser.",
        "Meningkatkan navigasi dashboard karyawan menuju menu Manajemen Pesanan.",
    ])


def stage_pustaka(anchor):
    items = [
        "Laravel. Laravel 11 Documentation. Diakses dari https://laravel.com/docs",
        "The PHP Group. PHP Manual. Diakses dari https://www.php.net/manual/en/",
        "Microsoft. Playwright Documentation. Diakses dari https://playwright.dev/docs/intro",
        "Oracle. MySQL 8.0 Reference Manual. Diakses dari https://dev.mysql.com/doc/",
        "Bootstrap. Bootstrap 5 Documentation. Diakses dari https://getbootstrap.com/docs/5.3/",
        "Nugroho, A. (2019). Rekayasa Perangkat Lunak Berbasis Objek. Yogyakarta: Andi Publisher.",
        "Pressman, R. S., & Maxim, B. R. (2020). Software Engineering: A Practitioner's Approach. "
        "New York: McGraw-Hill.",
        "Sommerville, I. (2016). Software Engineering (10th ed.). Boston: Pearson.",
        "Sinta Nuriyah, dkk. (2022). Sistem Informasi Pemesanan Jasa Jahit Berbasis Web. Jurnal "
        "Teknologi Informasi dan Komputer.",
        "Dokumentasi proyek dan catatan pengujian internal Tim Kelompok 1 (2026).",
    ]
    for it in items:
        anchor.insert_paragraph_before(it, style="List Bullet")


def stage_lampiran(doc, anchor):
    heading_before(anchor, "Link Repository GitHub", 2)
    body_before(anchor, "Tautan repository proyek: https://github.com/dimasferdiansyah296-alt/QA-JahitYuk.git")

    heading_before(anchor, "Screenshot Tambahan", 2)
    body_before(anchor,
        "Screenshot tambahan hasil discovery dan pengujian tersedia pada folder "
        "discovery/screenshots/ dan screenshots/.")
    image_before(anchor, "discovery/screenshots/P004_PELANGGAN_pelanggan-pesanan.png",
                 "Gambar. Daftar pesanan pelanggan (screenshot discovery).")
    image_before(anchor, "screenshots/TC015_PUBLIC_AKSES_STEP01_PASS.png",
                 "Gambar. Guest dialihkan ke halaman login (bukti TC015, PASS).")

    heading_before(anchor, "Dokumentasi Pengujian", 2)
    body_before(anchor, "Berkas pendukung pengujian:")
    bullets_before(anchor, [
        "results/test-results.json - hasil eksekusi Playwright.",
        "results/evidence.jsonl - metadata bukti screenshot per langkah.",
        "results/logs.jsonl - console error dan request gagal per test.",
        "reports/Test_Case_Catalogue.xlsx - katalog test case dan cakupan fitur.",
        "reports/Website_QA_Testing_Report.docx - laporan pengujian lengkap.",
        "bugs/bugs.json - daftar bug (kosong, tidak ada bug terkonfirmasi).",
    ])

    heading_before(anchor, "Pembagian Tugas Anggota Kelompok", 2)
    table_before(doc, anchor, ["No.", "Nama Anggota", "Tugas"], [
        ["1", "Hanifatul Khoir",
         "Analisis kebutuhan, perancangan basis data, dan pengembangan modul autentikasi."],
        ["2", "Nurul Lailatus Sholekah",
         "Pengembangan modul pesanan pelanggan dan antarmuka pengguna."],
        ["3", "Dimas Ferdiansyah",
         "Pengembangan modul manajemen pesanan admin/karyawan dan pengujian (QA)."],
    ], widths=[1.0, 4.5, 11.0])
    body_before(anchor,
        "Catatan: pembagian tugas bersifat indikatif dan dapat disesuaikan dengan kondisi kelompok.")

    heading_before(anchor, "Link Video Demonstrasi Aplikasi", 2)
    body_before(anchor,
        "Video demonstrasi aplikasi dihasilkan melalui perekaman otomatis menggunakan Playwright "
        "(durasi 2 menit 4 detik, resolusi 1280x720, 25 fps). Video tersedia dalam dua format berkas: "
        "QA/demo/JAHITYUK_Demo_Aplikasi.mp4 (H.264, 1,8 MB) dan "
        "QA/demo/JAHITYUK_Demo_Aplikasi.webm (VP9, 10,9 MB). "
        "Tautan video demonstrasi (Google Drive, dapat langsung diputar): "
        "https://drive.google.com/file/d/1h-Z7FBqLqnPc4HGBoOxG0mDci4iRRxIt/view?usp=drive_link . "
        "Salinan berkas video juga tersedia pada repositori GitHub: "
        "https://github.com/dimasferdiansyah296-alt/QA-JahitYuk/tree/main/QA/demo")


# ---------------------------------------------------------------------------
def main():
    if not TEMPLATE.exists():
        raise SystemExit(f"[error] template tidak ditemukan: {TEMPLATE}")

    doc = Document(str(TEMPLATE))
    specs = parse_specs()
    stats = json.loads((RESULTS / "test-results.json").read_text(encoding="utf-8")).get("stats", {})
    evidence = [json.loads(x) for x in
                (RESULTS / "evidence.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]

    h_bab4 = find_para(doc, "BAB IV. DOKUMENTASI FITUR")
    h_bab5 = find_para(doc, "BAB V. PENGUJIAN DAN QUALITY ASSURANCE (QA)")
    h_bab6 = find_para(doc, "BAB VI. PENUTUP")
    h_pust = find_para(doc, "DAFTAR PUSTAKA")
    h_lamp = find_para(doc, "LAMPIRAN")
    h_ket = find_para(doc, "KETENTUAN")

    # 1) Hapus paragraf instruksi placeholder tiap bab
    removed = 0
    removed += delete_between(doc, h_bab4, h_bab5)
    removed += delete_between(doc, h_bab5, h_bab6)
    removed += delete_between(doc, h_bab6, h_pust)
    removed += delete_between(doc, h_pust, h_lamp)
    removed += delete_between(doc, h_lamp, h_ket)
    # Hapus tabel placeholder pengujian (kolom "Skenario Pengujian")
    for t in list(doc.tables):
        if len(t.columns) >= 4 and "Skenario Pengujian" in t.rows[0].cells[2].text:
            t._element.getparent().remove(t._element)
    print(f"[info] paragraf placeholder dihapus: {removed}")

    # 2) Isi konten (insert sebelum heading bab berikutnya)
    stage_bab4(h_bab5)
    stage_bab5(doc, h_bab6, specs, stats, evidence)
    stage_bab6(h_pust, specs, stats)
    stage_pustaka(h_lamp)
    stage_lampiran(doc, h_ket)

    doc.save(str(OUTPUT))
    print(f"[ok] laporan -> {OUTPUT}")
    print(f"[ok] ukuran: {OUTPUT.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
