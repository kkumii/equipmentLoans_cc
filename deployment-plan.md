# Rencana Implementasi: Equipment Loans Serverless API

## Tujuan & Konteks
Dokumen ini merangkum langkah implementasi API peminjaman alat laboratorium dengan pendekatan **Track C (Serverless)**. Pemilihan **Amazon S3** sebagai penyimpan dokumen JSON dan **Lambda Function URL** sebagai endpoint publik dilakukan untuk menghindari hambatan perizinan IAM pada pembuatan API Gateway maupun tabel DynamoDB di akun sandbox.

## Tahapan Implementasi

### Tahap A — Penyimpanan Data (Amazon S3)
* Membuat bucket privat `equipment-loans-javier-2026` di region `us-east-1`.
* Menetapkan pola kunci objek `loans/{loanId}.json` agar setiap record peminjaman berdiri sendiri dan mudah dibaca ulang.

### Tahap B — Fungsi Compute (AWS Lambda)
* Membuat fungsi `equipment-loans-api` dengan runtime **Python 3.12**.
* Melampirkan execution role **`LabRole`** agar fungsi dapat membaca, menulis, mendaftar, dan menghapus objek di bucket S3 serta mengirim log ke CloudWatch.
* Mengatur handler untuk membaca metode HTTP dari `requestContext.http.method` dan mengekstrak `loanId` dari `rawPath`.

### Tahap C — Ekspos Endpoint (Lambda Function URL)
* Mengaktifkan Function URL dengan **Auth type: NONE** dan **Invoke mode: BUFFERED**.
* Mengaktifkan **CORS** untuk memfasilitasi akses lintas origin saat pengujian.

## Rencana Verifikasi
* Menguji alur `POST`, `GET`, dan `PUT` melalui PowerShell (`Invoke-RestMethod`) ke endpoint Function URL.
* Memastikan objek JSON (`LN-001.json`) muncul dan terbarui isinya di dalam folder `loans/` pada bucket S3.
* Memeriksa log eksekusi fungsi pada CloudWatch Logs bila terjadi error.