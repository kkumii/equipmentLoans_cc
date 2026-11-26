# Lab Equipment Loan Tracker — AWS Serverless (Track C)

Layanan REST API nirserver (*serverless*) untuk mengelola siklus peminjaman dan pengembalian perangkat laboratorium. Solusi ini dibangun di atas **AWS Lambda**, **Lambda Function URL**, dan **Amazon S3** agar tetap berjalan optimal di lingkungan sandbox dengan hak akses terbatas.

## Ringkasan Komponen
* **Titik Masuk Publik:** Lambda Function URL (`BUFFERED`, CORS aktif) sebagai gerbang HTTPS langsung ke fungsi compute.
* **Pemrosesan Logika:** AWS Lambda ber-runtime Python 3.12 yang memetakan metode HTTP (`GET`, `POST`, `PUT`, `DELETE`) dan path `/loans`.
* **Penyimpanan Objek:** Amazon S3 bucket (`equipment-loans-javier-2026`) tempat setiap transaksi disimpan sebagai berkas JSON terpisah di bawah prefix `loans/`.
* **Otorisasi & Log:** Menggunakan `LabRole` untuk akses S3 via `boto3` serta pencatatan eksekusi ke CloudWatch Logs.

## Daftar Endpoint
| Metode | Path | Fungsi |
| :--- | :--- | :--- |
| `POST` | `/loans` | Menambahkan catatan peminjaman baru (`loans/{loanId}.json`) |
| `GET` | `/loans` | Mengambil seluruh data peminjaman yang tersimpan |
| `PUT` | `/loans/{loanId}` | Memperbarui status peminjaman (`BORROWED` / `RETURNED`) |
| `DELETE` | `/loans/{loanId}` | Menghapus data peminjaman berdasarkan `loanId` |

## Contoh Payload (`POST /loans`)
```json
{
  "loanId": "LN-001",
  "borrowerName": "Harum Satiti",
  "itemName": "Hunger Games",
  "quantity": 1,
  "loanDate": "2026-11-26",
  "status": "BORROWED"
}