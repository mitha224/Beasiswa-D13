# Smart Scholarship Selection System (UAS PBO 2026 — Tema D13)

Aplikasi seleksi beasiswa berbasis Java (console, tanpa dependensi eksternal).

## Cara menjalankan
    ./build.sh          # kompilasi
    ./run.sh            # aplikasi interaktif (data di folder data/)
    ./run.sh --demo     # demo otomatis
    ./run.sh test       # 20 skenario pengujian

## Struktur paket (src/main/java/beasiswa)
- model       : Person (abstract) -> Applicant/Reviewer/Admin, Scholarship (abstract) -> AcademicExcellence/NeedBased, Application, Achievement, Document, enum
- requirement : Requirement (abstract) + 4 implementasi persyaratan
- criteria    : Criterion (abstract) + 4 implementasi kriteria berbobot
- service     : SelectionService (logika bisnis), ScholarshipSystem (facade), SampleData
- storage     : DataRepository (interface) -> CsvDataRepository, InMemoryRepository
- exception   : hierarki ScholarshipException
- ui          : ConsoleApp
