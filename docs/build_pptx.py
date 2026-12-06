from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from PIL import Image
IMG='/home/claude/uas/docs/img/'
NAVY=RGBColor(0x1F,0x3A,0x5F); ACC=RGBColor(0x2F,0x7D,0xC1); GR=RGBColor(0x33,0x33,0x33)
prs=Presentation(); prs.slide_width=Inches(13.333); prs.slide_height=Inches(7.5)
blank=prs.slide_layouts[6]
def tb(s,x,y,w,h,text,size=18,bold=False,color=GR,align=None):
    t=s.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h)); tf=t.text_frame; tf.word_wrap=True
    lines=text if isinstance(text,list) else [text]
    for i,l in enumerate(lines):
        p=tf.paragraphs[0] if i==0 else tf.add_paragraph()
        r=p.add_run(); r.text=l; r.font.size=Pt(size); r.font.bold=bold; r.font.color.rgb=color; r.font.name='Calibri'
        p.space_after=Pt(6)
        if align: p.alignment=align
    return t
def slide(title,n):
    s=prs.slides.add_slide(blank)
    bar=s.shapes.add_shape(1,0,0,prs.slide_width,Inches(1.0)); bar.fill.solid(); bar.fill.fore_color.rgb=NAVY; bar.line.fill.background()
    tb(s,0.5,0.15,12,0.7,title,30,True,RGBColor(255,255,255))
    tb(s,12.2,7.0,1,0.4,str(n),12,False,RGBColor(120,120,120))
    return s
def pic(s,name,x,y,maxw,maxh):
    w,h=Image.open(IMG+name+'.png').size; sc=min(maxw/w,maxh/h)
    s.shapes.add_picture(IMG+name+'.png',Inches(x+(maxw-w*sc)/2),Inches(y),Inches(w*sc),Inches(h*sc))
n=1
s=prs.slides.add_slide(blank)
bg=s.shapes.add_shape(1,0,0,prs.slide_width,prs.slide_height); bg.fill.solid(); bg.fill.fore_color.rgb=NAVY; bg.line.fill.background()
W=RGBColor(255,255,255)
tb(s,0.8,1.6,11.7,1.4,'Smart Scholarship Selection System',48,True,W)
tb(s,0.8,3.0,11.7,0.8,'Sistem Seleksi Beasiswa Berbasis Pemrograman Berorientasi Objek (Tema D13)',24,False,RGBColor(0xBF,0xD7,0xEF))
tb(s,0.8,4.4,11.7,2,['UAS Pemrograman Berorientasi Objek 2026 – Dosen: Rohmat Gunawan, M.T.','Kelompok: [Nama 1 – NIM 1] · [Nama 2 – NIM 2] · [Nama 3 – NIM 3] · Kelas [XX]','Informatika – Fakultas Teknik – Universitas Siliwangi'],18,False,W)

s=slide('Deskripsi Permasalahan & Solusi',2)
tb(s,0.5,1.3,6,5.5,['Permasalahan seleksi manual','• Pemeriksaan persyaratan lambat & tidak konsisten','• Alasan penolakan sulit ditelusuri','• Bobot kriteria berbeda tiap beasiswa','• Nilai seri & salah hitung','• Penentuan penerima sesuai kuota memakan waktu'],20)
tb(s,6.9,1.3,6,5.5,['Solusi sistem','• Persyaratan = objek Requirement yang diperiksa otomatis','• Semua alasan tidak layak dicatat','• Kriteria berbobot, total wajib 100%','• Peringkat dengan tie-break tegas','• Rekomendasi: penerima, cadangan, tidak lolos','• Simpan & ekspor CSV'],20)

s=slide('OOA – Aktor, Kebutuhan, Aturan Bisnis',3)
tb(s,0.5,1.3,4,5.5,['Aktor','• Pendaftar','• Verifikator','• Admin Panitia','','Kebutuhan','• 12 fungsional (FR-01–12)','• 6 nonfungsional (kinerja, keandalan, kegunaan, pemeliharaan, portabilitas, integritas)'],18)
tb(s,4.8,1.3,8,5.5,['Aturan bisnis utama','• Layak jika SEMUA persyaratan terpenuhi; dokumen harus terverifikasi','• Total bobot kriteria = 100%','• Nilai = Σ skor kriteria × bobot','• Urutan: nilai ↓, IPK ↓, penghasilan ↑, nama A–Z','• Penerima = peringkat ≤ kuota; cadangan ⌈20%/30%⌉ kuota','• BPA: IPK ≥ 3,50, semester ≥ 3 · BKM: IPK ≥ 2,75, penghasilan ≤ Rp4 jt, SKTM'],18)

s=slide('OOA – Use Case Diagram',4)
pic(s,'usecase',0.4,1.15,7.2,6.1)
tb(s,7.9,1.3,5,5.5,['11 use case, 3 skenario:','• UC-03 Daftar ke beasiswa','• UC-04 Verifikasi dokumen','• UC-09 Peringkat & rekomendasi','','Alur UC-09: validasi bobot → cek syarat → hitung nilai → urutkan → tetapkan status → tampilkan hasil','','Alternatif: bobot ≠ 100% (InvalidWeightException), belum ada pendaftar, nilai seri'],18)

s=slide('OOA – Kelas Konseptual',5)
pic(s,'conceptual',0.4,1.15,5.2,6.1)
tb(s,6.0,1.3,7,5.5,['Hasil noun analysis:','• Kelas: Pendaftar, Verifikator, Admin, Beasiswa, Persyaratan, Kriteria, Pendaftaran, Prestasi, Dokumen','• Atribut: IPK, semester, penghasilan, kuota, bobot, nilai, peringkat','• Composition: Beasiswa ◆ Persyaratan/Kriteria','• Hasil akhir dibungkus SelectionResult'],20)

s=slide('OOD – Design Class Diagram (1/2): Beasiswa, Persyaratan, Kriteria',6)
pic(s,'dcdB1',0.3,1.3,6.5,4.0); pic(s,'dcdB2',6.9,1.3,6.2,4.0)
tb(s,0.5,5.6,12.3,1.5,['Scholarship (abstract) → AcademicExcellence / NeedBased; Requirement (abstract) → 4 subclass; Criterion (abstract) → 4 subclass','Composition: Scholarship ◆ Requirement & Criterion'],18)
s=slide('OOD – Design Class Diagram (2/2): Pengguna & Layanan',7)
pic(s,'dcdA',0.3,1.2,4.3,6.1); pic(s,'dcdC',4.8,1.2,8.2,6.1)
s=slide('OOD – Sequence Diagram',8)
pic(s,'seq1',0.2,1.15,4.2,5.0); pic(s,'seq2',4.5,1.15,4.2,5.0); pic(s,'seq3',8.8,1.15,4.4,5.0)
tb(s,0.5,6.4,12.3,0.9,'Daftar ke beasiswa · Verifikasi dokumen · Jalankan seleksi & ekspor hasil',16,False,GR,PP_ALIGN.CENTER)

s=slide('OOD – Activity Diagram, Antarmuka & Penyimpanan',9)
pic(s,'act1',0.3,1.15,3.2,6.1); pic(s,'act2',3.6,1.15,3.4,6.1)
tb(s,7.3,1.3,5.7,5.5,['Antarmuka console: 10 menu bernomor, error diawali "!"','','Penyimpanan: CSV via DataRepository (applicants.csv, hasil_*.csv); mudah diganti basis data','','Arsitektur berlapis: ui → service → model/requirement/criteria → storage'],18)

s=slide('OOP – Penerapan Konsep PBO',10)
tb(s,0.5,1.3,6.2,5.8,['Encapsulation','Atribut private, setter memvalidasi, koleksi unmodifiable','','Inheritance','Person → Applicant/Reviewer/Admin; Scholarship → 2 jenis; Requirement & Criterion → 4 subclass','','Abstraction','Kelas abstrak Person, Scholarship, Requirement, Criterion; interface DataRepository'],17)
tb(s,6.9,1.3,6,5.8,['Polymorphism','Override getRole(), getType(), rawScore(), isMetBy(); SelectionService memanggil tipe induk (dynamic dispatch)','','Lainnya','Constructor berantai super(); Composition & Aggregation; 5 exception khusus; Collection: ArrayList, LinkedHashMap, Comparable + sort'],17)

s=slide('Tampilan Aplikasi',11)
pic(s,'scr_bpa',0.3,1.2,6.3,2.9); pic(s,'scr_bkm',6.8,1.2,6.3,2.9); pic(s,'scr_menu',0.3,4.2,5.0,3.1); pic(s,'scr_error',5.6,4.4,6.0,2.4)

s=slide('Hasil Pengujian',12)
tb(s,0.5,1.3,6.2,5.8,['20 skenario – 20 lulus, 0 gagal','• Validasi data: IPK, email, kuota, bobot','• Aturan bisnis: kelayakan, dokumen, pendaftaran ganda','• Perhitungan skor & batas poin','• Pemeringkatan, kuota, cadangan, tie-break','• Penyimpanan CSV (normal & rusak)','• Polimorfisme & alur lengkap','• Kinerja: 2.000 pendaftar < 2 detik'],19)
tb(s,6.9,1.3,6,5.8,['Temuan pembahasan','• 16 pendaftar: BPA 6 layak, BKM 9 layak','• Eka Putri peringkat 2 BPA, tidak layak BKM (penghasilan Rp7,5 jt, tanpa SKTM)','• Bobot Akademik 70% / Prestasi 10% mengubah penerima ke-3 (Budi Santoso menggantikan Citra Lestari)','','Contoh nilai Aulia (BPA): 49,00 + 16,50 + 5,00 + 6,43 = 76,93'],19)

s=slide('Pembagian Tugas Anggota',13)
tb(s,0.5,1.4,12.3,5.5,['[Nama 1] – OOA, paket model & requirement, Bab I–II','[Nama 2] – OOD diagram, paket criteria/service/exception, Bab III–IV','[Nama 3] – storage & UI, pengujian, video, slide, Bab V–VI','','(sesuaikan dengan kontribusi sebenarnya)'],24)

s=slide('Kesimpulan',14)
tb(s,0.5,1.3,12.3,5.8,['• OOA, OOD, dan OOP dilaksanakan lengkap untuk sistem seleksi beasiswa','• Empat pilar PBO + composition/aggregation, exception, collection diterapkan nyata','• Sistem memverifikasi kelayakan, menghitung nilai berbobot, memeringkat, dan merekomendasikan penerima sesuai kuota','• Mudah diperluas: aturan/kriteria/penyimpanan baru cukup lewat subclass atau implementasi baru','','Saran: GUI/web, basis data, autentikasi, notifikasi, metode AHP','','Terima kasih'],22)
prs.save('/home/claude/uas/out/02_Slide_Presentasi.pptx'); print(len(prs.slides))
