#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Membangun Laporan Project (DOCX) UAS PBO 2026 - D13 Smart Scholarship Selection System."""
import re, sys, json, subprocess
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from PIL import Image

ROOT = '/home/claude/uas'
IMG = ROOT + '/docs/img/'
SRC = ROOT + '/src/main/java/beasiswa/'
TOC = json.load(open(sys.argv[1])) if len(sys.argv) > 1 else {}
OUT = sys.argv[2] if len(sys.argv) > 2 else ROOT + '/out/01_Laporan_Project.docx'

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
sec.left_margin, sec.right_margin = Cm(3), Cm(2.5)
sec.top_margin, sec.bottom_margin = Cm(2.5), Cm(2.5)
sec.different_first_page_header_footer = True

st = doc.styles['Normal']
st.font.name = 'Times New Roman'; st.font.size = Pt(12)
st.element.rPr.rFonts.set(qn('w:eastAsia'), 'Times New Roman')
st.paragraph_format.line_spacing = 1.3
st.paragraph_format.space_after = Pt(6)
for name, size in (('Heading 1', 14), ('Heading 2', 12), ('Heading 3', 12)):
    h = doc.styles[name]
    h.font.name = 'Times New Roman'; h.font.size = Pt(size); h.font.bold = True
    h.font.color.rgb = RGBColor(0, 0, 0)
    for a in ('w:ascii', 'w:hAnsi', 'w:eastAsia', 'w:cs'):
        h.element.rPr.rFonts.set(qn(a), 'Times New Roman')
    for a in ('w:asciiTheme', 'w:hAnsiTheme', 'w:eastAsiaTheme', 'w:cstheme'):
        if h.element.rPr.rFonts.get(qn(a)) is not None: del h.element.rPr.rFonts.attrib[qn(a)]
    h.paragraph_format.space_before = Pt(14 if name != 'Heading 3' else 8)
    h.paragraph_format.space_after = Pt(6)
    h.paragraph_format.keep_with_next = True
doc.styles['Heading 3'].font.italic = True

HEADINGS = []   # (level, text)


def shade(el, color):
    shd = OxmlElement('w:shd'); shd.set(qn('w:val'), 'clear'); shd.set(qn('w:color'), 'auto'); shd.set(qn('w:fill'), color)
    el.append(shd)


def P(text='', bold=False, italic=False, align=None, size=None, after=None, indent=True, keep=False):
    p = doc.add_paragraph()
    if align == 'c': p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif align == 'j' or (align is None and indent): p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if indent and align is None: p.paragraph_format.first_line_indent = Cm(1)
    if after is not None: p.paragraph_format.space_after = Pt(after)
    if keep: p.paragraph_format.keep_with_next = True
    parts = re.split(r'(\*\*.+?\*\*)', text)
    for part in parts:
        if part.startswith('**') and part.endswith('**'):
            r = p.add_run(part[2:-2]); r.bold = True
        else:
            r = p.add_run(part); r.bold = bold
        r.italic = italic
        if size: r.font.size = Pt(size)
    return p


def H(text, level=1):
    HEADINGS.append((level, text))
    return doc.add_heading(text, level=level)


def bullets(items, numbered=False):
    for i, t in enumerate(items, 1):
        p = doc.add_paragraph(style='List Number' if numbered else 'List Bullet')
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_after = Pt(2)
        for part in re.split(r'(\*\*.+?\*\*)', t):
            if part.startswith('**'):
                p.add_run(part[2:-2]).bold = True
            else:
                p.add_run(part)


def table(headers, rows, widths=None, size=10, header_fill='D9E2F3', align_center_cols=()):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = 'Table Grid'; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]; c.text = ''
        r = c.paragraphs[0].add_run(h); r.bold = True; r.font.size = Pt(size)
        c.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        shade(c._tc.get_or_add_tcPr(), header_fill)
    # repeat header row
    trPr = t.rows[0]._tr.get_or_add_trPr(); th = OxmlElement('w:tblHeader'); th.set(qn('w:val'), 'true'); trPr.append(th)
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ''
            para = cells[i].paragraphs[0]
            para.paragraph_format.space_after = Pt(0); para.paragraph_format.line_spacing = 1.1
            for j, part in enumerate(re.split(r'(\*\*.+?\*\*)', str(v))):
                if part.startswith('**'):
                    rr = para.add_run(part[2:-2]); rr.bold = True
                else:
                    rr = para.add_run(part)
                rr.font.size = Pt(size)
            if i in align_center_cols: para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if widths:
        t.autofit = False
        for i, w in enumerate(widths):
            t.columns[i].width = Cm(w)
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def caption(text):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(10)
    r = p.add_run(text); r.italic = True; r.font.size = Pt(10)


def tcaption(text):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(4); p.paragraph_format.keep_with_next = True
    r = p.add_run(text); r.italic = True; r.font.size = Pt(10)


def fig(name, cap, maxw=15.5, maxh=19.0):
    im = Image.open(IMG + name + '.png'); w, h = im.size
    wcm = maxw; hcm = wcm * h / w
    if hcm > maxh: hcm = maxh; wcm = hcm * w / h
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True; p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(IMG + name + '.png', width=Cm(wcm))
    caption(cap)


def code(text, size=8):
    t = doc.add_table(rows=1, cols=1); t.style = 'Table Grid'; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    c = t.rows[0].cells[0]; shade(c._tc.get_or_add_tcPr(), 'F2F2F2'); c.text = ''
    lines = text.strip('\n').split('\n')
    for i, ln in enumerate(lines):
        para = c.paragraphs[0] if i == 0 else c.add_paragraph()
        para.paragraph_format.space_after = Pt(0); para.paragraph_format.line_spacing = 1.0
        r = para.add_run(ln if ln else ' '); r.font.name = 'Liberation Mono'; r.font.size = Pt(size)
        r._element.rPr.rFonts.set(qn('w:eastAsia'), 'Liberation Mono')
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def snip(path, start, n):
    lines = open(SRC + path, encoding='utf-8').read().split('\n')
    for i, l in enumerate(lines):
        if start in l:
            return '\n'.join(lines[i:i + n])
    raise ValueError('snippet tidak ditemukan: ' + start)


def pagebreak():
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def add_footer_pagenum():
    f = sec.footer; p = f.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run()
    for tag, txt in (('begin', None), (None, 'PAGE'), ('end', None)):
        if tag:
            e = OxmlElement('w:fldChar'); e.set(qn('w:fldCharType'), tag); r._r.append(e)
        else:
            e = OxmlElement('w:instrText'); e.set(qn('xml:space'), 'preserve'); e.text = txt; r._r.append(e)
    r.font.size = Pt(10)


add_footer_pagenum()

# =========================== COVER ===========================
P('LAPORAN PROJECT', bold=True, align='c', size=16, after=2)
P('UJIAN AKHIR SEMESTER', bold=True, align='c', size=14, after=2)
P('PEMROGRAMAN BERORIENTASI OBJEK', bold=True, align='c', size=14, after=24)
P('SMART SCHOLARSHIP SELECTION SYSTEM', bold=True, align='c', size=18, after=2)
P('Sistem Seleksi Beasiswa Berbasis Pemrograman Berorientasi Objek', italic=True, align='c', size=12, after=2)
P('Tema D13', align='c', size=12, after=30)
P('Dosen Pengampu: Rohmat Gunawan, M.T.', align='c', after=18)
P('Disusun oleh Kelompok:', bold=True, align='c', after=6)
table(['No', 'Nama Lengkap', 'NIM', 'Kelas'],
      [['1', '[Nama Anggota 1]', '[NIM 1]', '[Kelas]'],
       ['2', '[Nama Anggota 2]', '[NIM 2]', '[Kelas]'],
       ['3', '[Nama Anggota 3]', '[NIM 3]', '[Kelas]']],
      widths=[1.2, 7.0, 3.8, 2.0], size=11, align_center_cols=(0, 2, 3))
P('', after=40)
for line in ('PROGRAM STUDI INFORMATIKA', 'FAKULTAS TEKNIK', 'UNIVERSITAS SILIWANGI', 'TASIKMALAYA', '2026'):
    P(line, bold=True, align='c', size=13, after=0)
pagebreak()

# =========================== TOC ===========================
P('DAFTAR ISI', bold=True, align='c', size=14, after=10)
TOC_ANCHOR = len(doc.element.body)
toc_entries = []   # filled at end
toc_marker = doc.add_paragraph()   # placeholder for TOC; replaced later
pagebreak()

# =========================== BAB I ===========================
H('BAB I – PENDAHULUAN')
H('1.1 Latar Belakang', 2)
P('Beasiswa merupakan salah satu instrumen penting untuk memperluas akses pendidikan tinggi. Dalam praktiknya, panitia seleksi '
  'harus memeriksa persyaratan puluhan hingga ribuan pendaftar, memverifikasi dokumen, menilai berbagai kriteria '
  '(akademik, kondisi ekonomi, prestasi, keaktifan organisasi), lalu menentukan penerima sesuai kuota yang terbatas. '
  'Jika dilakukan manual, proses ini rawan kesalahan hitung, tidak konsisten antarpenilai, sulit ditelusuri alasan keputusannya, '
  'dan memakan waktu.')
P('Aplikasi **Smart Scholarship Selection System** dikembangkan untuk mengotomatiskan proses tersebut: pemeriksaan persyaratan, '
  'verifikasi kelayakan, pembobotan kriteria, perhitungan nilai seleksi, pemeringkatan, serta rekomendasi calon penerima '
  'sesuai kuota. Pengembangan dilakukan dengan paradigma berorientasi objek melalui tahapan Object-Oriented Analysis (OOA), '
  'Object-Oriented Design (OOD), dan Object-Oriented Programming (OOP) menggunakan bahasa Java.')
H('1.2 Rumusan Masalah', 2)
bullets(['Bagaimana memodelkan pendaftar, program beasiswa, persyaratan, dan kriteria penilaian ke dalam kelas-kelas yang saling berelasi?',
         'Bagaimana memverifikasi kelayakan pendaftar terhadap persyaratan yang berbeda untuk setiap jenis beasiswa?',
         'Bagaimana menghitung nilai seleksi berbobot dan menentukan peringkat yang adil, termasuk aturan ketika nilai seri?',
         'Bagaimana merekomendasikan penerima sesuai kuota beserta daftar cadangan?',
         'Bagaimana menerapkan Encapsulation, Inheritance, Polymorphism, dan Abstraction secara nyata pada sistem ini?'], numbered=True)
H('1.3 Tujuan', 2)
bullets(['Menghasilkan hasil OOA (kebutuhan, use case, kelas konseptual) untuk sistem seleksi beasiswa.',
         'Menghasilkan rancangan OOD (design class diagram, sequence diagram, activity diagram, antarmuka, penyimpanan data).',
         'Mengimplementasikan rancangan menjadi aplikasi Java yang dapat dijalankan dan diuji.',
         'Menerapkan konsep Class, Object, Constructor, Encapsulation, Inheritance, Polymorphism, Abstraction, '
         'Association/Aggregation/Composition, Exception Handling, dan Collection.'])
H('1.4 Batasan dan Asumsi', 2)
bullets(['Aplikasi berbasis desktop (console) tanpa dependensi eksternal sehingga mudah dijalankan di mana pun JDK 17+ tersedia.',
         'Terdapat dua program beasiswa contoh: **Beasiswa Prestasi Akademik (BPA)** dan **Beasiswa Kurang Mampu (BKM)**, '
         'masing-masing dengan persyaratan, bobot, dan ukuran daftar cadangan yang berbeda.',
         'Dokumen persyaratan diwakili oleh status unggah dan status verifikasi (bukan berkas fisik).',
         'Data disimpan dalam berkas CSV; tidak ada autentikasi pengguna (fokus pada logika bisnis dan desain OO).',
         'Aturan penilaian (konversi skor, ambang penghasilan, poin prestasi) adalah asumsi kelompok yang dapat diubah.'])
H('1.5 Teknologi yang Digunakan', 2)
table(['Komponen', 'Keterangan'],
      [['Bahasa pemrograman', 'Java (OpenJDK 21; kompatibel Java 17+)'],
       ['Antarmuka', 'Console (menu teks, bahasa Indonesia)'],
       ['Penyimpanan', 'Berkas CSV melalui java.nio.file (antarmuka DataRepository)'],
       ['Pengujian', 'Test runner sederhana (AllTests.java) tanpa pustaka tambahan, 20 skenario'],
       ['Pemodelan', 'UML: use case, class, sequence, dan activity diagram']],
      widths=[4.5, 11.0])

# =========================== BAB II ===========================
pagebreak()
H('BAB II – OBJECT-ORIENTED ANALYSIS (OOA)')
H('2.1 Analisis Permasalahan dan Tujuan Pengembangan', 2)
P('Permasalahan utama proses seleksi beasiswa manual dirangkum pada tabel berikut beserta solusi yang ditawarkan sistem.')
table(['No', 'Permasalahan', 'Solusi pada sistem'],
      [['1', 'Pemeriksaan persyaratan lambat dan tidak konsisten', 'Persyaratan dimodelkan sebagai objek (Requirement) yang diperiksa otomatis untuk setiap pendaftar'],
       ['2', 'Alasan penolakan sulit ditelusuri', 'Seluruh alasan kegagalan dikumpulkan dan ditampilkan per pendaftar'],
       ['3', 'Bobot penilaian berbeda untuk tiap beasiswa dan sering berubah', 'Kriteria berbobot (Criterion) yang dapat diatur dan divalidasi total 100%'],
       ['4', 'Kesalahan hitung dan nilai seri', 'Perhitungan otomatis dengan aturan tie-break yang tegas'],
       ['5', 'Penentuan penerima sesuai kuota dan cadangan memakan waktu', 'Rekomendasi otomatis: penerima, cadangan, tidak lolos'],
       ['6', 'Data tersebar dan sulit diarsipkan', 'Penyimpanan CSV dan ekspor hasil seleksi']],
      widths=[1.0, 6.5, 8.0], align_center_cols=(0,))
P('**Tujuan pengembangan:** membangun sistem yang mampu memverifikasi kelayakan, menghitung nilai seleksi berbobot, '
  'memeringkat, dan merekomendasikan calon penerima sesuai kuota secara transparan dan dapat diperluas.')

H('2.2 Identifikasi Aktor dan Aturan Bisnis', 2)
H('2.2.1 Aktor', 3)
table(['Aktor', 'Peran', 'Kelas terkait'],
      [['Pendaftar (mahasiswa)', 'Mengisi data diri, prestasi, mengunggah dokumen, dan mendaftar ke beasiswa', 'Applicant'],
       ['Verifikator', 'Memeriksa dan mengesahkan dokumen persyaratan pendaftar', 'Reviewer'],
       ['Admin Panitia', 'Mengelola program beasiswa, bobot, menjalankan seleksi, dan mengekspor hasil', 'Admin']],
      widths=[4.0, 8.0, 3.5])
H('2.2.2 Aturan Bisnis', 3)
table(['Kode', 'Aturan bisnis'],
      [['BR-01', 'Satu pendaftar hanya boleh mendaftar satu kali pada satu program beasiswa.'],
       ['BR-02', 'Pendaftar dinyatakan **layak** hanya jika memenuhi SEMUA persyaratan program beasiswa.'],
       ['BR-03', 'Dokumen wajib dianggap terpenuhi hanya jika sudah diunggah DAN diverifikasi oleh verifikator.'],
       ['BR-04', 'Total bobot seluruh kriteria harus tepat 100% sebelum seleksi dijalankan.'],
       ['BR-05', 'Nilai seleksi = Σ (skor mentah kriteria 0–100 × bobot kriteria).'],
       ['BR-06', 'Peringkat berdasarkan nilai tertinggi; jika seri: IPK tertinggi, lalu penghasilan orang tua terendah, lalu nama A–Z.'],
       ['BR-07', 'Pendaftar peringkat ≤ kuota = direkomendasikan; berikutnya sebanyak ⌈20% × kuota⌉ (BPA) atau ⌈30% × kuota⌉ (BKM) = cadangan; sisanya tidak lolos.'],
       ['BR-08', 'Poin prestasi: Sekolah 5, Kota 10, Provinsi 20, Nasional 35, Internasional 50 (maksimum 100 poin = skor 100). Organisasi 25 poin per organisasi (maks. 100).'],
       ['BR-09', 'BPA mensyaratkan IPK ≥ 3,50, semester ≥ 3, KTM dan transkrip terverifikasi. BKM mensyaratkan IPK ≥ 2,75, penghasilan orang tua ≤ Rp4.000.000, KTM, transkrip, dan SKTM terverifikasi.']],
      widths=[1.8, 13.7], align_center_cols=(0,))

H('2.3 Kebutuhan Fungsional dan Nonfungsional', 2)
H('2.3.1 Kebutuhan Fungsional', 3)
table(['Kode', 'Kebutuhan fungsional', 'Aktor'],
      [['FR-01', 'Sistem dapat menambah, menampilkan, dan menghapus data pendaftar dengan validasi data (IPK, email, NIM, dll.).', 'Pendaftar/Admin'],
       ['FR-02', 'Sistem dapat mencatat prestasi (judul dan tingkat) serta jumlah organisasi pendaftar.', 'Pendaftar'],
       ['FR-03', 'Sistem dapat menerima unggahan dokumen dan mencatat status verifikasinya oleh verifikator.', 'Pendaftar, Verifikator'],
       ['FR-04', 'Sistem dapat mengelola program beasiswa beserta kuota, daftar persyaratan, dan kriteria penilaiannya.', 'Admin'],
       ['FR-05', 'Sistem dapat mendaftarkan pendaftar ke program beasiswa dan menolak pendaftaran ganda.', 'Pendaftar'],
       ['FR-06', 'Sistem dapat memverifikasi kelayakan pendaftar terhadap seluruh persyaratan dan mencatat semua alasan jika tidak layak.', 'Admin'],
       ['FR-07', 'Sistem dapat mengatur bobot kriteria dan menolak total bobot selain 100%.', 'Admin'],
       ['FR-08', 'Sistem dapat menghitung nilai seleksi berbobot (akademik, ekonomi, prestasi, organisasi) dan menampilkan rincian skor.', 'Admin'],
       ['FR-09', 'Sistem dapat memeringkat pendaftar layak dengan aturan tie-break yang tegas.', 'Admin'],
       ['FR-10', 'Sistem dapat merekomendasikan penerima sesuai kuota beserta daftar cadangan.', 'Admin'],
       ['FR-11', 'Sistem dapat menyimpan/memuat data pendaftar dan mengekspor hasil seleksi ke berkas CSV.', 'Admin'],
       ['FR-12', 'Sistem dapat menampilkan hasil seleksi beserta alasan ketidaklayakan setiap pendaftar.', 'Pendaftar, Admin']],
      widths=[1.6, 11.0, 2.9], align_center_cols=(0,))
H('2.3.2 Kebutuhan Nonfungsional', 3)
table(['Kode', 'Kategori', 'Kebutuhan nonfungsional'],
      [['NFR-01', 'Kinerja', 'Seleksi 2.000 pendaftar selesai dalam waktu kurang dari 2 detik (diuji pada TC-20).'],
       ['NFR-02', 'Keandalan', 'Input tidak valid ditangani dengan exception terarah; aplikasi tidak berhenti tiba-tiba.'],
       ['NFR-03', 'Kegunaan', 'Menu teks berbahasa Indonesia, pesan kesalahan informatif, dan hasil tampil dalam tabel ringkas.'],
       ['NFR-04', 'Pemeliharaan', 'Persyaratan, kriteria, jenis beasiswa, atau penyimpanan baru dapat ditambah lewat subclass/implementasi baru tanpa mengubah logika seleksi (prinsip Open/Closed).'],
       ['NFR-05', 'Portabilitas', 'Berjalan di JDK 17+ pada Windows/Linux/macOS tanpa pustaka eksternal.'],
       ['NFR-06', 'Integritas data', 'Data domain divalidasi pada saat pembuatan objek (constructor/setter) sehingga objek selalu dalam keadaan valid.']],
      widths=[1.8, 2.8, 10.9], align_center_cols=(0,))

H('2.4 Use Case Diagram', 2)
fig('usecase', 'Gambar 2.1 Use Case Diagram Smart Scholarship Selection System', maxw=14.5, maxh=14.5)
table(['Kode', 'Use case', 'Aktor', 'Deskripsi singkat'],
      [['UC-01', 'Kelola data pendaftar', 'Pendaftar', 'Tambah/lihat/hapus data pendaftar'],
       ['UC-02', 'Kelola prestasi & dokumen', 'Pendaftar', 'Menambah prestasi dan mengunggah dokumen'],
       ['UC-03', 'Daftar ke beasiswa', 'Pendaftar', 'Mengajukan pendaftaran ke satu program beasiswa'],
       ['UC-04', 'Verifikasi dokumen', 'Verifikator', 'Mengesahkan dokumen yang diunggah'],
       ['UC-05', 'Kelola program beasiswa', 'Admin', 'Melihat program, persyaratan, kuota'],
       ['UC-06', 'Atur bobot kriteria', 'Admin', 'Mengubah bobot; total harus 100%'],
       ['UC-07', 'Verifikasi kelayakan', 'Sistem', 'Memeriksa semua persyaratan (di-include UC-09)'],
       ['UC-08', 'Hitung nilai seleksi', 'Sistem', 'Menghitung skor tertimbang (di-include UC-09)'],
       ['UC-09', 'Peringkat & rekomendasi penerima', 'Admin', 'Memeringkat dan menetapkan penerima/cadangan'],
       ['UC-10', 'Ekspor hasil seleksi', 'Admin', 'Menyimpan hasil ke CSV'],
       ['UC-11', 'Lihat hasil & alasan', 'Pendaftar', 'Melihat status, peringkat, dan alasan tidak layak']],
      widths=[1.6, 4.6, 2.4, 6.9], size=9.5, align_center_cols=(0,))

H('2.5 Use Case Scenario', 2)
tcaption('Tabel 2.1 Use Case Scenario UC-03: Daftar ke Beasiswa')
table(['Item', 'Uraian'],
      [['Aktor', 'Pendaftar'],
       ['Prasyarat', 'Data pendaftar sudah ada pada sistem; program beasiswa tersedia.'],
       ['Pascakondisi', 'Objek Application berstatus TERDAFTAR tersimpan pada SelectionService.'],
       ['Alur utama', '1. Pendaftar memilih menu “Daftarkan ke beasiswa”.\n2. Sistem meminta ID pendaftar dan ID beasiswa.\n3. Sistem mencari pendaftar dan beasiswa.\n4. Sistem memeriksa bahwa pasangan tersebut belum terdaftar (BR-01).\n5. Sistem membuat Application berstatus TERDAFTAR.\n6. Sistem menampilkan konfirmasi pendaftaran.'],
       ['Alur alternatif', 'A1 (langkah 3): ID tidak ditemukan → DataNotFoundException, sistem menampilkan pesan dan kembali ke menu.\nA2 (langkah 4): sudah terdaftar → DuplicateApplicationException, pendaftaran ditolak.']],
      widths=[3.0, 12.5], size=10)
tcaption('Tabel 2.2 Use Case Scenario UC-04: Verifikasi Dokumen')
table(['Item', 'Uraian'],
      [['Aktor', 'Verifikator (dibantu Pendaftar yang mengunggah)'],
       ['Prasyarat', 'Pendaftar sudah ada pada sistem.'],
       ['Pascakondisi', 'Dokumen berstatus terverifikasi sehingga dapat memenuhi DocumentRequirement.'],
       ['Alur utama', '1. Aktor memilih menu “Unggah/verifikasi dokumen”.\n2. Sistem meminta ID pendaftar dan jenis dokumen.\n3. Sistem mencatat dokumen sebagai diunggah.\n4. Verifikator memilih memverifikasi sekarang.\n5. Reviewer menandai dokumen terverifikasi.\n6. Sistem menampilkan konfirmasi.'],
       ['Alur alternatif', 'A1: jenis dokumen tidak dikenal → pesan “Pilihan tidak valid”.\nA2: dokumen belum diunggah saat diverifikasi → InvalidDataException.\nA3: verifikator memilih tidak → dokumen menunggu verifikasi.']],
      widths=[3.0, 12.5], size=10)
tcaption('Tabel 2.3 Use Case Scenario UC-09: Peringkat dan Rekomendasi Penerima')
table(['Item', 'Uraian'],
      [['Aktor', 'Admin Panitia'],
       ['Prasyarat', 'Minimal satu pendaftar terdaftar pada beasiswa; total bobot kriteria = 100%.'],
       ['Pascakondisi', 'Setiap Application memiliki status akhir, nilai, dan peringkat; SelectionResult dihasilkan.'],
       ['Alur utama', '1. Admin memilih menu “Jalankan seleksi”.\n2. Sistem memvalidasi total bobot = 100% (BR-04).\n3. Untuk setiap pendaftar, sistem memeriksa seluruh persyaratan (UC-07).\n4. Untuk pendaftar layak, sistem menghitung nilai seleksi (UC-08).\n5. Sistem mengurutkan pendaftar layak (BR-06) dan memberi nomor peringkat.\n6. Sistem menetapkan status: direkomendasikan (≤ kuota), cadangan, tidak lolos (BR-07).\n7. Sistem menampilkan tabel hasil dan daftar tidak layak beserta alasannya.'],
       ['Alur alternatif', 'A1 (langkah 2): bobot ≠ 100% → InvalidWeightException, seleksi dibatalkan.\nA2 (langkah 3): belum ada pendaftar → DataNotFoundException.\nA3 (langkah 5): nilai seri → tie-break IPK, penghasilan, nama.']],
      widths=[3.0, 12.5], size=10)

H('2.6 Identifikasi Objek dan Kelas Konseptual', 2)
P('Identifikasi dilakukan dengan analisis kata benda (noun analysis) pada deskripsi masalah dan aturan bisnis.')
table(['Kandidat', 'Keputusan', 'Alasan'],
      [['Pendaftar / mahasiswa', 'Kelas Pendaftar', 'Entitas utama yang dinilai'],
       ['Verifikator, Admin', 'Kelas Verifikator, Admin', 'Aktor dengan perilaku berbeda'],
       ['Beasiswa', 'Kelas Beasiswa', 'Memiliki kuota, persyaratan, kriteria; terdiri dari beberapa jenis'],
       ['Persyaratan', 'Kelas Persyaratan', 'Aturan kelayakan, bervariasi (IPK, penghasilan, semester, dokumen)'],
       ['Kriteria / bobot', 'Kelas Kriteria', 'Penilaian berbobot, bervariasi cara hitungnya'],
       ['Pendaftaran', 'Kelas Pendaftaran', 'Menghubungkan pendaftar dan beasiswa, menyimpan status, nilai, peringkat'],
       ['Prestasi', 'Kelas Prestasi', 'Dimiliki pendaftar; memiliki tingkat dan poin'],
       ['Dokumen', 'Kelas Dokumen', 'Memiliki jenis dan status verifikasi'],
       ['IPK, semester, penghasilan', 'Atribut Pendaftar', 'Nilai sederhana tanpa perilaku'],
       ['Kuota, bobot', 'Atribut Beasiswa/Kriteria', 'Nilai sederhana'],
       ['Peringkat, nilai seleksi', 'Atribut Pendaftaran', 'Hasil perhitungan'],
       ['Hasil seleksi', 'Objek hasil (SelectionResult)', 'Pengelompokan hasil akhir'],
       ['Laporan / sistem', 'Diabaikan', 'Di luar domain / bukan objek bisnis']],
      widths=[4.2, 4.6, 6.7], size=9.5)
fig('conceptual', 'Gambar 2.2 Conceptual Class Diagram', maxw=11.5, maxh=14.5)

# =========================== BAB III ===========================
pagebreak()
H('BAB III – OBJECT-ORIENTED DESIGN (OOD)')
H('3.1 Arsitektur Perangkat Lunak', 2)
P('Aplikasi dirancang berlapis agar tanggung jawab terpisah jelas (Separation of Concerns):')
table(['Lapisan (paket)', 'Tanggung jawab', 'Kelas utama'],
      [['ui', 'Interaksi dengan pengguna (menu, input, tampilan)', 'ConsoleApp'],
       ['service', 'Logika bisnis seleksi dan facade aplikasi', 'SelectionService, ScholarshipSystem, SelectionResult'],
       ['model', 'Entitas domain', 'Person, Applicant, Reviewer, Admin, Scholarship (+2 subclass), Application, Achievement, Document'],
       ['requirement', 'Aturan kelayakan (strategi)', 'Requirement + 4 subclass'],
       ['criteria', 'Aturan penilaian berbobot (strategi)', 'Criterion + 4 subclass'],
       ['storage', 'Penyimpanan data', 'DataRepository, CsvDataRepository, InMemoryRepository'],
       ['exception', 'Exception khusus domain', 'ScholarshipException dan 5 turunannya']],
      widths=[3.2, 6.0, 6.3], size=9.5)
P('Persyaratan dan kriteria dimodelkan sebagai hirarki kelas tersendiri (variasi pola Strategy) sehingga penambahan aturan baru '
  'cukup dengan membuat subclass, tanpa mengubah SelectionService.')

H('3.2 Design Class Diagram', 2)
P('Design Class Diagram terdiri atas 26 kelas/antarmuka dan disajikan dalam empat tampilan agar terbaca jelas; '
  'keempatnya merupakan satu model yang sama. Visibility mengikuti notasi UML: “-” private, “+” public, “~” package-private; '
  'nama miring menandakan anggota abstrak.')
fig('dcdA', 'Gambar 3.1 DCD – Hirarki Person dan data pendaftar', maxw=10.5, maxh=17)
fig('dcdB1', 'Gambar 3.2 DCD – Scholarship dan Requirement', maxw=15.5, maxh=11)
fig('dcdB2', 'Gambar 3.3 DCD – Scholarship dan Criterion', maxw=15.5, maxh=9)
fig('dcdC', 'Gambar 3.4 DCD – Layanan, Application, dan Penyimpanan', maxw=15.5, maxh=13)

H('3.3 Perancangan Atribut, Method, Visibility, dan Relasi', 2)
tcaption('Tabel 3.1 Ringkasan rancangan kelas utama')
table(['Kelas', 'Atribut (private)', 'Method penting (public)'],
      [['Person «abstract»', 'id, name, email', 'getRole() abstract; setName(), setEmail() dengan validasi'],
       ['Applicant', 'nim, major, semester, gpa, monthlyParentIncome, organizationCount, achievements, documents', 'addAchievement(), submitDocument(), hasVerifiedDocument(), getTotalAchievementPoints(), getRole()'],
       ['Reviewer / Admin', '(warisan Person)', 'verifyDocument() / getRole()'],
       ['Scholarship «abstract»', 'id, name, quota, requirements, criteria', 'getType() abstract, getWaitlistSize(), setWeight(), validateWeights()'],
       ['Requirement «abstract»', 'name', 'isMetBy(), failureMessage(), describe() (abstract)'],
       ['Criterion «abstract»', 'name, weight', 'rawScore() abstract, weightedScore() final'],
       ['Application', 'applicant, scholarship, status, totalScore, rank, reasons', 'compareTo() (Comparable), setStatus(), addReason()'],
       ['SelectionService', 'applications', 'register(), verifyEligibility(), calculateScore(), runSelection()'],
       ['ScholarshipSystem (facade)', 'repository, applicants, scholarships, service, reviewer', 'load(), save(), addApplicant(), register(), runSelection(), exportResult()'],
       ['DataRepository «interface»', '–', 'loadApplicants(), saveApplicants(), saveResult()']],
      widths=[3.6, 5.8, 6.1], size=9)
tcaption('Tabel 3.2 Hubungan antarkelas')
table(['Jenis relasi', 'Pasangan kelas', 'Penjelasan'],
      [['Inheritance', 'Person → Applicant, Reviewer, Admin', 'Pengguna sistem berbagi id, nama, email'],
       ['Inheritance', 'Scholarship → AcademicExcellence, NeedBased', 'Jenis beasiswa dengan konfigurasi berbeda'],
       ['Inheritance', 'Requirement → 4 persyaratan; Criterion → 4 kriteria', 'Aturan kelayakan dan penilaian yang dapat ditukar'],
       ['Realization', 'DataRepository ← CsvDataRepository, InMemoryRepository', 'Penyimpanan dapat diganti'],
       ['Composition', 'Applicant ◆— Achievement, Document', 'Prestasi dan dokumen dibuat dan dimiliki pendaftar'],
       ['Composition', 'Scholarship ◆— Requirement, Criterion', 'Aturan dimiliki program beasiswa'],
       ['Aggregation', 'Application ◇— Applicant, Scholarship', 'Pendaftar dan beasiswa hidup mandiri dari Application'],
       ['Aggregation', 'SelectionService ◇— Application', 'Layanan mengelola kumpulan pendaftaran'],
       ['Association', 'ScholarshipSystem → SelectionService, DataRepository, Reviewer', 'Facade berkolaborasi dengan komponen lain'],
       ['Dependency', 'SelectionService ⇢ SelectionResult; Reviewer ⇢ Applicant', 'Membuat/menggunakan sementara']],
      widths=[2.8, 6.4, 6.3], size=9)

H('3.4 Sequence Diagram', 2)
fig('seq1', 'Gambar 3.5 Sequence Diagram 1 – Daftar ke Beasiswa (UC-03)', maxw=15.5, maxh=11)
fig('seq2', 'Gambar 3.6 Sequence Diagram 2 – Verifikasi Dokumen (UC-04)', maxw=15.5, maxh=10)
fig('seq3', 'Gambar 3.7 Sequence Diagram 3 – Jalankan Seleksi dan Ekspor Hasil (UC-09, UC-10)', maxw=15.5, maxh=12)

H('3.5 Activity Diagram', 2)
fig('act1', 'Gambar 3.8 Activity Diagram 1 – Verifikasi Kelayakan Pendaftar', maxw=9.5, maxh=15)
fig('act2', 'Gambar 3.9 Activity Diagram 2 – Proses Seleksi, Peringkat, dan Rekomendasi', maxw=10.5, maxh=21)

H('3.6 Perancangan Antarmuka', 2)
P('Antarmuka berbasis console dengan menu bernomor. Prinsip rancangan: (1) satu menu utama yang selalu ditampilkan kembali, '
  '(2) setiap input diminta satu per satu dengan label jelas, (3) kesalahan ditampilkan diawali tanda “!” beserta penyebabnya, '
  '(4) hasil seleksi ditampilkan dalam tabel dengan kolom peringkat, nama, IPK, penghasilan, nilai, dan status.')
table(['Menu', 'Fungsi', 'Use case'],
      [['1', 'Lihat daftar pendaftar', 'UC-01'], ['2', 'Tambah pendaftar', 'UC-01'], ['3', 'Tambah prestasi', 'UC-02'],
       ['4', 'Unggah/verifikasi dokumen', 'UC-02, UC-04'], ['5', 'Daftarkan ke beasiswa', 'UC-03'],
       ['6', 'Atur bobot kriteria', 'UC-06'], ['7', 'Jalankan seleksi & peringkat', 'UC-07, 08, 09, 11'],
       ['8', 'Ekspor hasil (CSV)', 'UC-10'], ['9', 'Lihat program beasiswa', 'UC-05'],
       ['10', 'Rincian skor pendaftar', 'UC-08, UC-11'], ['0', 'Simpan & keluar', '–']],
      widths=[1.6, 9.0, 4.9], size=10, align_center_cols=(0,))
P('Rancangan tata letak tabel hasil seleksi:', indent=False, keep=True)
code('''HASIL SELEKSI: <nama beasiswa> (kuota <q>, cadangan <w>)
Rank Nama                   IPK Penghasilan   Nilai  Status
<n>  <nama>                 <x.xx>   <rupiah>  <xx.xx> <Direkomendasikan|Cadangan|Tidak Lolos>
-- Tidak layak (<k>) --
  <nama>   <alasan 1>; <alasan 2>; ...''', size=9)

H('3.7 Perancangan Mekanisme Penyimpanan Data', 2)
P('Data pendaftar disimpan pada berkas CSV (UTF-8) di folder data/ melalui antarmuka DataRepository. CSV dipilih karena sederhana, '
  'mudah diperiksa/diubah dengan spreadsheet, dan tidak membutuhkan server basis data. Karena aplikasi hanya bergantung pada '
  'antarmuka, penyimpanan dapat diganti basis data tanpa mengubah logika bisnis (InMemoryRepository dipakai untuk pengujian).')
tcaption('Tabel 3.3 Skema applicants.csv')
table(['Kolom', 'Tipe', 'Keterangan'],
      [['id', 'String', 'Kode unik pendaftar, mis. P001'],
       ['name, email', 'String', 'Identitas (koma pada nama diganti spasi saat disimpan)'],
       ['nim', 'String', '6–15 digit, unik'],
       ['major', 'String', 'Program studi'],
       ['semester, org', 'Integer', 'Semester (1–14) dan jumlah organisasi'],
       ['gpa', 'Decimal', 'IPK 0,00–4,00'],
       ['income', 'Long', 'Penghasilan orang tua per bulan (Rp)'],
       ['achievements', 'String', 'Daftar “judul~TINGKAT” dipisah “|”'],
       ['documents', 'String', 'Daftar “JENIS:status” dipisah “|”, status 1 = terverifikasi']],
      widths=[3.2, 2.5, 9.8], size=9.5)
P('Contoh baris:', indent=False, keep=True)
code('P001,Aulia Rahmawati,aulia1@student.unsil.ac.id,2271050001,Informatika,5,3.92,3500000,2,'
     'Juara 1 Hackathon~NASIONAL|Lomba Web~PROVINSI,KTM:1|TRANSKRIP:1|SKTM:1', size=8)
P('Hasil seleksi diekspor ke hasil_<nama_beasiswa>.csv dengan kolom rank, nim, name, gpa, income, score, status, reasons. '
  'Kegagalan baca/tulis atau format berkas rusak dilaporkan sebagai StorageException.')

# =========================== BAB IV ===========================
pagebreak()
H('BAB IV – OBJECT-ORIENTED PROGRAMMING (OOP)')
H('4.1 Lingkungan dan Struktur Proyek', 2)
code('''uas/
├── src/main/java/beasiswa/
│   ├── Main.java
│   ├── model/        (Person, Applicant, Reviewer, Admin, Scholarship, ... )
│   ├── requirement/  (Requirement + 4 subclass)
│   ├── criteria/     (Criterion + 4 subclass)
│   ├── service/      (SelectionService, ScholarshipSystem, SelectionResult, SampleData)
│   ├── storage/      (DataRepository, CsvDataRepository, InMemoryRepository)
│   ├── exception/    (ScholarshipException + 5 turunan)
│   └── ui/           (ConsoleApp)
├── src/test/java/beasiswa/AllTests.java
├── data/             (applicants.csv, hasil_*.csv)
├── build.sh, run.sh, README.md''', size=9)
P('Proyek berisi 38 berkas sumber aplikasi (±1.500 baris) dan 1 berkas pengujian. Cara menjalankan: ./build.sh (kompilasi), ./run.sh (aplikasi interaktif), '
  './run.sh --demo (demo otomatis), dan ./run.sh test (pengujian).')

H('4.2 Penerapan Konsep PBO', 2)
H('4.2.1 Class, Object, dan Constructor', 3)
P('Setiap entitas domain adalah kelas. Constructor memvalidasi data sehingga objek yang berhasil dibuat selalu valid (NFR-06). '
  'Contoh constructor Applicant yang memanggil constructor Person melalui super(...):')
code(snip('model/Applicant.java', 'public Applicant(String id', 15), size=8)
H('4.2.2 Encapsulation', 3)
P('Seluruh atribut dideklarasikan private dan diakses melalui getter/setter yang memvalidasi nilai. Koleksi dikembalikan sebagai '
  'unmodifiable list agar tidak dapat diubah dari luar. Status verifikasi Document hanya dapat diubah lewat method package-private '
  'sehingga hanya jalur Reviewer → Applicant yang sah.')
code(snip('model/Applicant.java', 'public void setGpa', 4) + '\n\n' + snip('model/Applicant.java', 'public List<Achievement> getAchievements', 1)
     + '\n\n' + snip('model/Document.java', 'void markVerified', 1), size=8.5)
H('4.2.3 Abstraction', 3)
P('Kelas abstrak Person, Scholarship, Requirement, dan Criterion mendefinisikan kontrak tanpa implementasi lengkap; '
  'DataRepository adalah interface. Contoh Criterion memakai template method: rawScore() abstrak, weightedScore() final.')
code(snip('criteria/Criterion.java', 'public abstract class', 24), size=8.5)
H('4.2.4 Inheritance', 3)
P('Hirarki pewarisan: Person → {Applicant, Reviewer, Admin}; Scholarship → {AcademicExcellenceScholarship, NeedBasedScholarship}; '
  'Requirement → 4 subclass; Criterion → 4 subclass. Subclass beasiswa hanya mengonfigurasi persyaratan dan bobotnya:')
code(snip('model/NeedBasedScholarship.java', 'public NeedBasedScholarship', 14), size=8.5)
H('4.2.5 Polymorphism', 3)
P('Polimorfisme dipakai pada (1) overriding: getRole(), getType(), getWaitlistSize(), rawScore(), isMetBy(); '
  '(2) dynamic dispatch: SelectionService memanggil isMetBy() dan weightedScore() pada tipe induk tanpa mengetahui subclass konkretnya; '
  '(3) interface DataRepository dengan dua implementasi. Contoh:')
code(snip('service/SelectionService.java', 'public boolean verifyEligibility', 10) + '\n\n' +
     snip('service/SelectionService.java', 'public double calculateScore', 9), size=8.5)
P('Contoh override rawScore() yang berbeda pada tiap kriteria:')
code(snip('criteria/EconomicCriterion.java', '@Override public double rawScore', 6) + '\n\n' +
     snip('criteria/AcademicCriterion.java', '@Override public double rawScore', 1), size=8.5)
H('4.2.6 Association, Aggregation, dan Composition', 3)
bullets(['**Composition**: Applicant memiliki Achievement dan Document; Scholarship memiliki Requirement dan Criterion (dibuat di dalam konstruktor subclass, tidak bermakna tanpa pemiliknya).',
         '**Aggregation**: Application merujuk Applicant dan Scholarship yang hidup mandiri; SelectionService mengumpulkan Application.',
         '**Association**: ScholarshipSystem berkolaborasi dengan SelectionService, DataRepository, dan Reviewer.'])
H('4.2.7 Exception Handling', 3)
P('Dibuat hirarki exception domain (checked) yang diturunkan dari ScholarshipException: InvalidDataException, InvalidWeightException, '
  'DuplicateApplicationException, DataNotFoundException, dan StorageException. UI menangkapnya dan menampilkan pesan tanpa menghentikan aplikasi.')
code(snip('ui/ConsoleApp.java', '} catch (ScholarshipException e)', 6), size=8.5)
H('4.2.8 Collection', 3)
table(['Collection', 'Pemakaian'],
      [['ArrayList', 'Daftar prestasi, dokumen, persyaratan, kriteria, aplikasi, hasil seleksi'],
       ['LinkedHashMap', 'Registri pendaftar dan beasiswa berdasarkan ID (urutan tetap, pencarian O(1))'],
       ['Collections.sort + Comparable', 'Pemeringkatan Application (aturan tie-break di compareTo)'],
       ['Collections.unmodifiableList', 'Melindungi koleksi internal (encapsulation)'],
       ['Optional, Stream', 'Pencarian dokumen pendaftar']],
      widths=[5.2, 10.3], size=10)
code(snip('model/Application.java', 'public int compareTo', 10), size=8.5)

H('4.3 Logika Bisnis: Penilaian dan Pemeringkatan', 2)
table(['Kriteria', 'Skor mentah (0–100)'],
      [['Akademik', 'IPK ÷ 4,00 × 100'],
       ['Ekonomi', '100 bila penghasilan ≤ Rp1.000.000; 0 bila ≥ batas (BPA: Rp8 juta, BKM: Rp4 juta); linier di antaranya'],
       ['Prestasi', 'min(100, total poin prestasi)'],
       ['Organisasi', 'min(100, jumlah organisasi × 25)']],
      widths=[3.0, 12.5], size=10)
table(['Beasiswa', 'Akademik', 'Prestasi', 'Organisasi', 'Ekonomi', 'Kuota', 'Cadangan'],
      [['BPA – Prestasi Akademik', '50%', '30%', '10%', '10%', '3', '⌈20%⌉ = 1'],
       ['BKM – Kurang Mampu', '30%', '10%', '10%', '50%', '4', '⌈30%⌉ = 2']],
      widths=[4.5, 1.9, 1.9, 2.1, 1.8, 1.5, 1.8], size=9, align_center_cols=(1, 2, 3, 4, 5, 6))
P('**Contoh perhitungan** – Aulia Rahmawati pada BPA (IPK 3,92; penghasilan Rp3.500.000; prestasi Nasional 35 + Provinsi 20 = 55 poin; 2 organisasi). '
  'Hasil keluaran program (menu rincian skor):', indent=False, keep=True)
code('''Akademik   skor  98.00 x bobot 50.0% =  49.00
Prestasi   skor  55.00 x bobot 30.0% =  16.50
Organisasi skor  50.00 x bobot 10.0% =   5.00
Ekonomi    skor  64.29 x bobot 10.0% =   6.43
                                TOTAL =  76.93''', size=9)
P('Verifikasi manual: 98 × 0,5 = 49; 55 × 0,3 = 16,5; 50 × 0,1 = 5; ekonomi (8.000.000 − 3.500.000) ÷ 7.000.000 × 100 = 64,29 → 6,43; jumlah = 76,93. '
  'Sesuai keluaran program.', indent=False)

# =========================== BAB V ===========================
pagebreak()
H('BAB V – PENGUJIAN DAN PEMBAHASAN')
H('5.1 Skenario Pengujian', 2)
P('Pengujian dilakukan dengan 20 skenario (melebihi minimum 10) yang dijalankan otomatis melalui AllTests.java. '
  'Pengujian mencakup validasi data, aturan bisnis, perhitungan, pemeringkatan, penyimpanan, polimorfisme, dan kinerja.')
tests = [
 ('TC-01', 'Pembuatan pendaftar valid', 'IPK 3,5; semester 5', 'Objek terbentuk, getRole() = Pendaftar'),
 ('TC-02', 'IPK di luar rentang', 'IPK 4,5', 'InvalidDataException'),
 ('TC-03', 'Email tidak valid', 'email “bukan-email”', 'InvalidDataException'),
 ('TC-04', 'Total bobot ≠ 100%', 'Bobot Akademik 60', 'InvalidWeightException'),
 ('TC-05', 'Bobot negatif', 'Bobot −5', 'InvalidWeightException'),
 ('TC-06', 'Skor akademik', 'IPK 4,0 dan 2,0', 'Skor 100 dan 50'),
 ('TC-07', 'Skor ekonomi', 'Rp0,9 jt; Rp4 jt; Rp2,5 jt (batas 4 jt)', 'Skor 100; 0; 50'),
 ('TC-08', 'Batas poin prestasi', '2 internasional + 1 nasional (135 poin)', 'Skor dibatasi 100'),
 ('TC-09', 'IPK di bawah syarat', 'IPK 3,0 pada BPA', 'TIDAK_LAYAK, alasan menyebut IPK'),
 ('TC-10', 'Dokumen belum diverifikasi', 'KTM, transkrip, SKTM diunggah tanpa verifikasi', 'Tidak layak; setelah verifikasi menjadi layak'),
 ('TC-11', 'Pendaftaran ganda', 'Daftar dua kali ke beasiswa sama', 'DuplicateApplicationException'),
 ('TC-12', 'Peringkat dan kuota', '5 pendaftar, kuota 2', '2 penerima terurut, 1 cadangan, 2 tidak lolos'),
 ('TC-13', 'Tie-break nilai sama', '2 pendaftar identik', 'Urutan nama alfabet menentukan'),
 ('TC-14', 'Seleksi tanpa pendaftar', 'Beasiswa kosong', 'DataNotFoundException'),
 ('TC-15', 'Kuota nol', 'Kuota 0', 'InvalidDataException'),
 ('TC-16', 'Polimorfisme', 'BPA vs BKM; Applicant vs Reviewer', 'Tipe, persyaratan, peran berbeda'),
 ('TC-17', 'Simpan–muat CSV', '16 pendaftar contoh', 'Data identik setelah dimuat ulang'),
 ('TC-18', 'CSV rusak', 'Baris dengan email/angka tidak valid', 'StorageException'),
 ('TC-19', 'Alur lengkap facade', '16 pendaftar → BPA → ekspor', '3 penerima, 16 terhitung, hasil tersimpan'),
 ('TC-20', 'Kinerja', '2.000 pendaftar', 'Selesai < 2 detik'),
]
table(['ID', 'Skenario', 'Input', 'Hasil yang diharapkan', 'Hasil'],
      [list(t) + ['Lulus'] for t in tests], widths=[1.3, 3.2, 4.6, 4.8, 1.5], size=9, align_center_cols=(0, 4))
P('Keluaran eksekusi pengujian (./run.sh test):', indent=False, keep=True)
code(open(ROOT + '/out/test_result.txt').read(), size=7.5)
P('Seluruh 20 skenario lulus (20 lulus, 0 gagal).', indent=False)

H('5.2 Hasil Eksekusi Aplikasi', 2)
fig('scr_menu', 'Gambar 5.1 Menu utama dan daftar pendaftar', maxw=14.0, maxh=9)
fig('scr_bpa', 'Gambar 5.2 Hasil seleksi Beasiswa Prestasi Akademik (BPA)', maxw=15.5, maxh=9)
fig('scr_bkm', 'Gambar 5.3 Hasil seleksi Beasiswa Kurang Mampu (BKM)', maxw=15.5, maxh=9)
fig('scr_error', 'Gambar 5.4 Penanganan exception (pendaftaran ganda dan bobot tidak valid)', maxw=13, maxh=6)

H('5.3 Pembahasan', 2)
P('**Kelayakan berbeda per program.** Dengan data yang sama (16 pendaftar), BPA meloloskan 6 pendaftar layak sedangkan BKM 9 pendaftar layak. '
  'Misalnya Dimas Prakoso (IPK 3,45) tidak layak BPA karena di bawah 3,50 tetapi menjadi peringkat 1 pada BKM; Eka Putri (peringkat 2 BPA) tidak layak BKM karena '
  'penghasilan Rp7,5 juta melebihi batas Rp4 juta dan tidak memiliki SKTM. Ini menunjukkan polimorfisme Requirement bekerja benar.')
P('**Aturan tie-break.** Kartika Sari dan Maya Anggraini memiliki data identik (nilai 66,67) pada BKM; keduanya sama-sama masuk kuota sehingga tidak ada '
  'ketidakadilan, namun urutan ditentukan secara deterministik melalui nama (TC-13).')
P('**Sensitivitas bobot.** Pada BPA, bila bobot Akademik dinaikkan menjadi 70% dan Prestasi diturunkan menjadi 10% (total tetap 100%), '
  'Budi Santoso (IPK 3,75) naik dari cadangan peringkat 4 menjadi penerima peringkat 3 menggantikan Citra Lestari (IPK 3,60), '
  'sementara dua peringkat teratas tidak berubah. Fitur pengaturan bobot terbukti berpengaruh nyata terhadap hasil dan perlu dikendalikan '
  'dengan validasi total 100%.')
P('**Transparansi.** Alasan ketidaklayakan ditampilkan lengkap, misalnya Joko Susilo pada BKM: KTM, transkrip, dan SKTM belum diverifikasi.')
P('**Kinerja.** Seleksi 2.000 pendaftar selesai kurang dari 2 detik (TC-20) karena kompleksitas dominan adalah pengurutan O(n log n).')
H('5.4 Keterbatasan', 2)
bullets(['Antarmuka masih console dan belum multi-pengguna/autentikasi.',
         'Penyimpanan CSV tidak cocok untuk data sangat besar atau akses bersamaan.',
         'Aturan skor (misalnya konversi penghasilan linier dan poin prestasi) bersifat asumsi dan belum divalidasi dengan panitia nyata.',
         'Data contoh dibuat fiktif untuk keperluan demonstrasi.'])

# =========================== BAB VI ===========================
pagebreak()
H('BAB VI – KESIMPULAN DAN SARAN')
H('6.1 Kesimpulan', 2)
bullets(['Tahap OOA menghasilkan 12 kebutuhan fungsional, 6 kebutuhan nonfungsional, 9 aturan bisnis, 11 use case dengan 3 skenario, serta kelas konseptual.',
         'Tahap OOD menghasilkan Design Class Diagram 26 kelas/antarmuka, 3 sequence diagram, 2 activity diagram, rancangan antarmuka, dan skema penyimpanan CSV.',
         'Tahap OOP menghasilkan aplikasi Java yang berjalan, menerapkan Class, Object, Constructor, Encapsulation, Inheritance, Polymorphism, Abstraction, '
         'Composition/Aggregation/Association, Exception Handling, dan Collection.',
         'Sistem berhasil memverifikasi kelayakan, menghitung nilai seleksi berbobot, memeringkat dengan tie-break, dan merekomendasikan penerima sesuai kuota; '
         '20 skenario pengujian seluruhnya lulus.',
         'Desain berbasis hirarki Requirement dan Criterion memudahkan perluasan aturan tanpa mengubah logika inti.'])
H('6.2 Saran', 2)
bullets(['Mengembangkan antarmuka grafis (JavaFX/Swing) atau web agar lebih ramah pengguna.',
         'Mengganti CSV dengan basis data relasional (cukup membuat implementasi baru DataRepository) dan menambah autentikasi per peran.',
         'Menambah kriteria baru (misalnya wawancara atau esai) dan metode pembobotan seperti AHP.',
         'Menambah notifikasi hasil seleksi kepada pendaftar dan pengunggahan berkas dokumen nyata.',
         'Memvalidasi aturan skor bersama panitia beasiswa yang sebenarnya.'])

# =========================== DAFTAR PUSTAKA ===========================
H('DAFTAR PUSTAKA')
for ref in ['Booch, G., Maksimchuk, R. A., Engle, M. W., Young, B. J., Conallen, J., & Houston, K. A. (2007). Object-Oriented Analysis and Design with Applications (3rd ed.). Addison-Wesley.',
            'Bloch, J. (2018). Effective Java (3rd ed.). Addison-Wesley.',
            'Fowler, M. (2003). UML Distilled: A Brief Guide to the Standard Object Modeling Language (3rd ed.). Addison-Wesley.',
            'Gamma, E., Helm, R., Johnson, R., & Vlissides, J. (1994). Design Patterns: Elements of Reusable Object-Oriented Software. Addison-Wesley.',
            'Horstmann, C. S. (2022). Core Java, Volume I – Fundamentals (12th ed.). Pearson.',
            'Larman, C. (2004). Applying UML and Patterns: An Introduction to Object-Oriented Analysis and Design and Iterative Development (3rd ed.). Prentice Hall.',
            'Oracle. (n.d.). The Java Tutorials. https://docs.oracle.com/javase/tutorial/']:
    p = P(ref, indent=False, align='j'); p.paragraph_format.left_indent = Cm(1); p.paragraph_format.first_line_indent = Cm(-1)

# =========================== LAMPIRAN ===========================
pagebreak()
H('LAMPIRAN')
H('Lampiran A – Tautan Repository Source Code', 2)
P('Repository: [tempelkan tautan GitHub/GitLab repository kelompok di sini]', indent=False)
P('Struktur berkas dan cara menjalankan tersedia pada README.md di repository.', indent=False)
H('Lampiran B – Pembagian Tugas Anggota Kelompok', 2)
table(['Anggota', 'Tanggung jawab'],
      [['[Nama Anggota 1] ([NIM 1])', 'OOA: analisis masalah, kebutuhan, use case & skenario; OOP: paket model dan requirement; penyusunan Bab I–II'],
       ['[Nama Anggota 2] ([NIM 2])', 'OOD: class, sequence, dan activity diagram; OOP: paket criteria, service, dan exception; penyusunan Bab III–IV'],
       ['[Nama Anggota 3] ([NIM 3])', 'OOP: storage dan UI; pengujian (20 skenario); video demonstrasi, slide, Bab V–VI']],
      widths=[5.0, 10.5], size=10)
P('Catatan: sesuaikan pembagian tugas di atas dengan kontribusi sebenarnya masing-masing anggota.', italic=True, indent=False)

# =========================== TOC fill ===========================
def fill_toc():
    body = doc.element.body
    anchor = toc_marker._p
    for lvl, text in HEADINGS:
        if lvl > 2: continue
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(2); p.paragraph_format.line_spacing = 1.1
        p.paragraph_format.left_indent = Cm(0 if lvl == 1 else 0.8)
        pPr = p._p.get_or_add_pPr(); tabs = OxmlElement('w:tabs'); tab = OxmlElement('w:tab')
        tab.set(qn('w:val'), 'right'); tab.set(qn('w:leader'), 'dot'); tab.set(qn('w:pos'), str(int(16 * 567 * 0.98)))
        tabs.append(tab); pPr.append(tabs)
        r = p.add_run(text + '\t' + str(TOC.get(text, ''))); r.bold = (lvl == 1); r.font.size = Pt(11)
        anchor.addprevious(p._p)
    anchor.getparent().remove(anchor)


fill_toc()
doc.save(OUT)
json.dump([t for l, t in HEADINGS if l <= 2], open(ROOT + '/out/headings.json', 'w'), ensure_ascii=False)
print('saved', OUT)
