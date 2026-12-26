# Nalarin

Nalarin membantu mahasiswa mengenali tingkat kognitif pertanyaan kuliah berbahasa Indonesia berdasarkan Taksonomi Bloom. Setiap hasil analisis memuat petunjuk menjawab dan contoh pertanyaan lanjutan.

## Cara kerja

Linear SVM mengklasifikasikan pertanyaan berdasarkan fitur TF-IDF. Nalarin memeriksa frasa perintah untuk menyesuaikan prediksi dan menyimpan topik terakhir selama percakapan. Model berasal dari pelatihan pada terjemahan [DASQBT](https://github.com/YesNLP/QYTL/tree/main/data/DASQBT). Riwayat dan panduan Bloom tersedia di aplikasi.

## Aplikasi Streamlit

Python 3.11 atau 3.12. Titik masuk aplikasi adalah `app.py`.

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Model terlatih dan aset antarmuka tersedia di repositori. Panduan lokal berfungsi tanpa kunci API. Integrasi Groq bersifat opsional melalui variabel lingkungan atau Streamlit Secrets bernama `GROQ_API_KEY`.

## Pengujian

```sh
python test_app.py
python test_rubrik.py
python test_percakapan.py
python test_cakupan.py
python test_coach.py
```

Enam skenario percakapan mencakup pertanyaan dasar, perhitungan rata-rata, perpindahan konteks, pertanyaan ambigu, permintaan di luar cakupan, dan batas pengetahuan.

Pengujian tambahan mencakup 24 variasi percakapan dan 18 kasus pembeda antara soal akademik, pesan ambigu, dan permintaan sehari-hari. Contoh-contoh ini dipakai selama pengembangan sehingga keberhasilannya tidak mewakili akurasi pada pesan baru.

## Evaluasi

Pada 348 pertanyaan uji, Nalarin menghasilkan 242 klasifikasi yang sesuai dengan label DASQBT (akurasi 69,54% dan Macro F1 0,6611). Lima respons klarifikasi dihitung sebagai kesalahan. Akurasi Linear SVM pada data latih mencapai 100% sementara akurasi validasi sebesar 64,37%. Selisih tersebut menunjukkan risiko overfitting. Kualitas terjemahan dan cakupan aturan bahasa juga memengaruhi hasil analisis.

## Eksperimen optimasi

Aplikasi menggunakan `model.json`. Berkas `model_kandidat.json` disimpan terpisah untuk perbandingan. Keduanya memakai TF-IDF dan Linear SVM.

| Konfigurasi | Fitur | Akurasi latih | Akurasi validasi | Macro F1 rata-rata 5 lipatan (SVM) | Akurasi uji agen |
|---|---:|---:|---:|---:|---:|
| Awal | 17.011 | 100% | 64,37% | 0,5920 | 69,54% |
| Ringkas | 1.278 | 87,07% | 64,94% | 0,5825 | 67,24% |
| Kandidat CV | 4.154 | 95,63% | 65,52% | 0,6237 | 68,68% |

Kandidat CV memperoleh skor yang lebih tinggi dalam validasi silang. Pada 348 soal uji yang sama, agen dengan kandidat ini mengklasifikasikan 239 soal dengan benar, sedangkan agen dengan model awal mengklasifikasikan 242 soal dengan benar. Hasil ini belum menunjukkan peningkatan yang konsisten.

Eksperimen lengkap tersedia di notebook UAS. Modul opsional `optimasi.py` menggunakan CSV `Nalarin_DASQBT_ID.csv` yang tersedia di folder kerja `nalarin_uas` setelah eksekusi notebook, serta pustaka pada `requirements-eksperimen.txt`. Aplikasi Streamlit hanya memerlukan `requirements.txt`.
