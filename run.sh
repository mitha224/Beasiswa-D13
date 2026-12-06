#!/bin/bash
# ./run.sh           -> aplikasi interaktif
# ./run.sh --demo    -> demo otomatis seleksi 2 beasiswa
# ./run.sh test      -> jalankan 20 skenario pengujian
if [ "$1" = "test" ]; then java -cp out/classes:out/test beasiswa.AllTests; else java -cp out/classes beasiswa.Main "$@"; fi
