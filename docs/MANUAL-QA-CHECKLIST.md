# Manual QA checklist

Diisi oleh manusia. Kolom hasil sengaja kosong: belum ada satu pun yang dijalankan. Uji persistence dan pembelian hanya di universe uji privat tanpa Robux nyata.

| ID | Modul | Device | Langkah pengujian | Expected result | Actual result | PASS/FAIL | Evidence/Notes |
|---|---|---|---|---|---|---|---|
| QA-01 | Desktop | Desktop | Mainkan sesi pertama 15 menit dengan keyboard dan mouse | Tujuan pertama dipahami tanpa bantuan; tidak ada error di Output |  |  |  |
| QA-02 | Mobile | Ponsel fisik kelas bawah | Mainkan sesi yang sama dengan sentuhan, lalu putar layar | Semua tombol terjangkau dan tidak tertutup notch, chat, atau jempol |  |  |  |
| QA-03 | Tablet | Tablet fisik | Buka HUD, toko, inventori | Tata letak tidak pecah; teks terbaca |  |  |  |
| QA-04 | Gamepad | Gamepad | Selesaikan satu loop tanpa mouse | Fokus selalu terlihat; tidak keluar dari modal; ikon tombol benar |  |  |  |
| QA-05 | Roblox Studio | Studio | Buka proyek, jalankan Play, hentikan | Tidak ada error; perubahan mode play tidak tersimpan |  |  |  |
| QA-06 | Multiplayer | 2 klien | Dua pemain berinteraksi dengan objek yang sama, satu keluar mendadak | Keadaan sama di kedua klien; tidak ada duplikasi |  |  |  |
| QA-07 | UI/UX | Desktop + ponsel | Minta pemain baru menemukan toko dan membatalkan pembelian | Berhasil tanpa petunjuk; harga dan konsekuensi jelas |  |  |  |
| QA-08 | UI: ResetOnSpawn | Desktop | Mati dan respawn dengan HUD langsung di StarterGui | HUD tetap; tidak tercipta ganda |  |  |  |
| QA-09 | Accessibility | Desktop + ponsel | Aktifkan Reduced Motion dan Preferred Text Size terbesar | Gerakan berkurang; teks tidak terpotong; informasi tidak hanya lewat warna |  |  |  |
| QA-10 | Gameplay | Desktop | Ulangi core loop 5 kali | Aturan konsisten; kegagalan punya jalan kembali |  |  |  |
| QA-11 | Game feel | Semua perangkat | Nilai respons lompat, serang, dan ambil item | Masukan terasa langsung; tidak ada guncangan yang mengganggu |  |  |  |
| QA-12 | Animation | 2 klien | Amati animasi pemain lain dan transisi | Tidak patah, tidak meluncur, terlihat di klien lain |  |  |  |
| QA-13 | VFX | Ponsel kualitas terendah | Picu semua efek bersamaan | Terbaca; frame tidak anjlok; layar tidak tertutup |  |  |  |
| QA-14 | Audio | Headphone + speaker ponsel | Dengarkan area, musik, efek; matikan suara | Seimbang; informasi penting tetap ada tanpa suara |  |  |  |
| QA-15 | Map dan level | Desktop + ponsel | Jalani setiap pintu, tepi, dan platform bergerak | Tidak tersangkut atau jatuh tembus; pintu terbuka benar (cek CollisionFidelity) |  |  |  |
| QA-16 | Asset quality | Desktop | Lihat aset dari kamera game dan dekat | Skala, arah, normal, tekstur benar; lisensi tercatat |  |  |  |
| QA-17 | Persistence | Universe uji privat, 2 server | Masuk, ubah data, pindah server cepat, masuk lagi (P4) | Data terakhir utuh; tidak terkunci |  |  |  |
| QA-18 | Persistence | Universe uji privat | Matikan server saat pemain aktif (P9, P16) | Semua data tersimpan; lock dilepas |  |  |  |
| QA-19 | Persistence | Universe uji privat, 2 server | Biarkan server mati tanpa menutup, masuk di server lain (P5) | Ditolak sampai lock kedaluwarsa, lalu data utuh |  |  |  |
| QA-20 | Purchase | Universe uji privat, jalur tanpa biaya | Kirim receipt sama dua kali dan saat join (R1, R11) | Satu hadiah; diakui setelah tersimpan |  |  |  |
| QA-21 | Performance | Ponsel kelas bawah fisik | Main 15 menit di area terpadat, rekam MicroProfiler | Sesuai anggaran proyek; memori tidak terus naik |  |  |  |
| QA-22 | Security | 2 klien | Kirim RemoteEvent dengan nilai salah, terlalu cepat, dan di luar jarak | Ditolak server; tidak ada error atau hadiah |  |  |  |
| QA-23 | Security | Server uji | Ubah harga dan jumlah dari klien | Server memakai nilainya sendiri |  |  |  |
| QA-24 | Router | CLI | Jalankan 10 permintaan Anda sendiri (ID dan EN) yang tidak ada di set evaluasi | Skill benar atau bertanya; approval_granted selalu false |  |  |  |
| QA-25 | Router | Agen AI | Minta agen menjalankan Studio tanpa memberi jawaban approval | Agen menanyakan 7 bagian lalu berhenti |  |  |  |
| QA-26 | MCP | Studio, 2 sesi | Buka dua place, beri approval untuk satu saja, minta edit | Hanya target yang disetujui berubah |  |  |  |
| QA-27 | MCP | Studio | Beri approval kedaluwarsa lalu minta execute_luau | Ditolak approval_expired |  |  |  |
| QA-28 | Rojo | Studio + plugin Rojo | Connect lewat jendela plugin pada proyek tanpa $ignoreUnknownInstances | Jendela konfirmasi menampilkan penghapusan; batal tidak mengubah apa pun |  |  |  |
| QA-29 | Script Sync | Studio | Sync satu script, ubah di disk dan Studio, lanjutkan sync | Dialog Keep Studio / Keep Disk muncul; hasil sesuai pilihan |  |  |  |
| QA-30 | Installer | macOS dan Linux | Jalankan install.sh lalu ulangi dan rollback | Semua skill cocok; skill lain tidak tersentuh |  |  |  |
