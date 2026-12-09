"""Jana data/edit_vlog.json: vlog 9:16 (~4 min, v2: tiada shot yang sama/berulang) trip Bukit Wawasan, ikut masa sebenar.
Gaya sama dengan reel yang diluluskan (hook 3 s, subtitle paras dada, teks naratif + jam dari nama fail).
Cold open = momen terbaik, kemudian 10 bab dari 06:55 hingga keluar hutan.
Fail salinan tidak dipakai: 3661=3624, 3612=3663, 3613=3662, 3614/3666=3665, 3660 (terjun sama dengan 3665)."""
import json
from make_edits import S, I, T, K

shots = [
 # cold open: terjun terakhir (tak diguna lagi dalam badan vlog)
 S("3665", 2, 8, 0.8, punch=[2.6], kw=[K(2.6, "TAKE OFF!", 1.4)]),
 # 1. pagi
 S("3610", 0, 5, 0.7, look="film", flash="film", text=[T(0.3, 4.5, "Isi perut dulu", "06:55 · PAGI")]),
 S("3611", 0, 11.6, 1.0, subs=True, punch=[10.4], kw=[K(10.4, "3 JAM LAGI?!", 1.2)], text=[T(0.1, 2.5, "", "07:52")]),
 S("3622", 2, 8, 0.35, text=[T(0.3, 5.5, "Masuk hutan dengan geng", "08:35")]),
 # 2. jumpa air terjun pertama
 S("3624", 3, 9, 0.5, text=[T(0.3, 5.5, "Bunyi air makin kuat", "08:48")]),
 S("3626", 0, 5, 0.8, flash="bw", punch=[0.15], kw=[K(0.15, "AIR TERJUN!", 2.2)]),
 # 3. terjun: satu shot untuk setiap orang / aksi
 S("3627", 6, 17, 1.0, subs=True, punch=[6.6], kw=[K(6.6, "BOOM!")], text=[T(0.3, 5, "Siapa terjun dulu?", "08:51")]),
 S("3629", 15, 24, 0.8, punch=[6.3], kw=[K(6.3, "SPLASH!")], text=[T(0.3, 4.5, "Lama sangat fikir...")]),
 S("3631", 4, 14, 0.8, punch=[6.5], kw=[K(6.5, "TERBAIK!")], text=[T(0.3, 4.5, "Gaya terjun kepala")]),
 S("3618", 0, 10.9, 1.0, subs=True, punch=[9.6], kw=[K(9.6, "10!", 1.3)], text=[T(0.1, 2.4, "Cabaran terapung")]),
 # 4. lepak & gambar (ringkas)
 S("3641", 0, 6, 0.6, text=[T(0.3, 5.5, "Air jernih sampai nampak dasar", "09:20")]),
 S("3650", 0, 2.8, 1.0, subs=True),
 I("3616", 2.2, flash="shutter", text=[T(0.2, 2, "Pose wajib")]),
 I("3620", 2.2, flash="shutter"),
 # 5. rehat & terlajak
 S("3642", 0, 5, 0.6, text=[T(0.3, 4.5, "Rehat dulu, ramai orang", "10:03")]),
 S("3643", 0, 36.5, 1.0, subs=True, punch=[26.3], kw=[K(26.3, "TERLAJAK!")], text=[T(0.1, 2.5, "", "10:19")]),
 # 6. air terjun kedua
 S("3644", 0, 13.5, 1.0, subs=True, kw=[K(6.6, "AIR TERJUN KEDUA!", 1.6)], text=[T(0.1, 2.5, "", "10:24")]),
 S("3648", 2, 9, 0.6, text=[T(0.3, 6, "Tinggi dia lain macam")]),
 S("3645", 12, 22, 0.6, text=[T(1.5, 6, "Urut percuma")]),
 S("3654", 0, 2.8, 1.0, subs=True),
 I("3654", 2.2, flash="shutter"),
 I("3656", 2.2, flash="shutter"),
 # 7. panjat bukit pacak: dua momen sahaja
 S("3649", 0, 15, 1.0, subs=True, punch=[8.2], kw=[K(8.2, "LAJU GILA!")], text=[T(0.1, 2.5, "Panjat bukit pacak", "10:36")]),
 S("3649", 44.5, 52, 1.0, subs=True, punch=[2.2], kw=[K(2.2, "PENAT!", 1.2)]),
 # 8. nasi lemak
 S("3658", 0, 6, 0.8, text=[T(0.3, 5.5, "Hadiah: nasi lemak tepi air terjun", "11:26")]),
 S("3659", 4, 12, 0.7, text=[T(0.3, 7, "Makan atas kayu, kaki dalam air")]),
 # 9. keluar hutan
 S("3662", 0, 6, 0.4, text=[T(0.3, 5.5, "Perjalanan pulang", "12:38")]),
 S("3664", 9, 33.5, 1.0, subs=True, punch=[13.1], kw=[K(13.1, "JALAN RAYA?!")], text=[T(0.3, 4, "Garisan penamat", "13:11")]),
 # 10. penutup
 S("3641", 20, 25.6, 0.5, text=[T(0.3, 5.2, "Follow untuk trip seterusnya", "BUKIT WAWASAN")]),
]

E = {"id": "vlog", "out": "renders/vlog_bukit_wawasan.mp4",
     "headline": ["VLOG HIKING", "BUKIT WAWASAN"], "hook_s": 3.0, "music": "piano", "shots": shots}
total = sum(s.get("out", 0) - s.get("in", 0) for s in shots)
json.dump(E, open("edit_vlog.json", "w"), ensure_ascii=False, indent=1)
print(f"{len(shots)} shot, {total:.1f} s ({int(total // 60)}:{int(total % 60):02d})")
