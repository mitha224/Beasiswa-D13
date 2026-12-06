#!/bin/bash
# Kompilasi aplikasi dan pengujian (butuh JDK 17+)
set -e
mkdir -p out/classes out/test
javac -d out/classes $(find src/main -name '*.java')
javac -cp out/classes -d out/test src/test/java/beasiswa/AllTests.java
echo "Build selesai."
