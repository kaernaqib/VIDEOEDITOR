"""Jana data/edit_vlog.json: vlog panjang 9:16 (~10 min) trip Bukit Wawasan, ikut masa sebenar.
Gaya sama dengan reel yang diluluskan (hook 3 s, subtitle paras dada, teks naratif + jam dari nama fail).
Cold open = momen terbaik, kemudian 10 bab dari 06:55 hingga keluar hutan.
Fail salinan tidak dipakai: 3661=3624, 3612=3663, 3613=3662, 3614/3666=3665, 3660 (terjun sama dengan 3665)."""
import json
from make_edits import S, I, T, K

shots = [
 # cold open: momen terbaik dulu
 S("3627", 12.0, 16.5, 1.0, subs=True, punch=[0.6], kw=[K(0.6, "BOOM!", 1.4)]),
 S("3645", 9, 12, 0.6),
 S("3649", 8, 11, 1.0, subs=True),
 S("3658", 0, 3, 0.6),
 S("3664", 20, 24, 1.0, subs=True, punch=[2.1], kw=[K(2.1, "JALAN RAYA?!", 1.6)]),
 # 1. pagi
 S("3610", 0, 8.1, 0.7, look="film", flash="film", text=[T(0.3, 7, "Isi perut dulu", "06:55 · PAGI")]),
 S("3611", 0, 11.6, 1.0, subs=True, punch=[10.4], kw=[K(10.4, "3 JAM LAGI?!", 1.2)], text=[T(0.1, 2.5, "", "07:52")]),
 S("3622", 0, 12, 0.35, text=[T(0.5, 5, "Masuk hutan dengan geng", "08:35")]),
 # 2. ke air terjun pertama
 S("3623", 0, 5, 0.5),
 S("3624", 0, 12, 0.5, text=[T(0.3, 5, "Bunyi air makin kuat", "08:48")]),
 S("3625", 0, 6.9, 0.6, text=[T(0.3, 5, "Akhirnya!", "08:50")]),
 S("3626", 0, 5, 0.8, flash="bw", punch=[0.15], kw=[K(0.15, "AIR TERJUN!", 2.2)]),
 # 3. air terjun pertama: terjun & terapung
 S("3627", 0, 23.4, 1.0, subs=True, punch=[12.6], kw=[K(12.6, "BOOM!")], text=[T(0.3, 5, "Siapa terjun dulu?", "08:51")]),
 S("3617", 0, 10.7, 0.8, text=[T(4.5, 5.5, "Gaya bintang laut")]),
 S("3629", 4, 27, 0.8, punch=[17.3], kw=[K(17.3, "SPLASH!")], text=[T(9.3, 4.3, "Lama sangat fikir...")]),
 S("3618", 0, 10.9, 1.0, subs=True, punch=[9.6], kw=[K(9.6, "10!", 1.3)], text=[T(0.1, 2.4, "Cabaran terapung")]),
 S("3631", 0, 16.9, 0.8, punch=[10.5], kw=[K(10.5, "TERBAIK!")], text=[T(3.3, 4.5, "Gaya terjun kepala")]),
 S("3632", 0, 16.4, 1.0, subs=True, punch=[9.8], kw=[K(9.8, "LULUS!")], text=[T(0.5, 5, "Giliran kawan pulak")]),
 S("3619", 0, 15, 0.8, punch=[11], kw=[K(11, "GAYA BEBAS!")], text=[T(0.3, 4.5, "Jalan atas kayu dulu")]),
 # 4. lepak & sesi gambar
 S("3638", 0, 8, 0.6, text=[T(0.3, 6, "Lepak tepi air", "09:15")]),
 S("3639", 0, 5.3, 0.6),
 S("3640", 0, 7.4, 0.6),
 S("3641", 0, 20, 0.6, text=[T(1, 6, "Air jernih sampai nampak dasar")]),
 S("3650", 0, 2.8, 1.0, subs=True, text=[T(0.1, 2.6, "Sesi gambar bermula", "09:20")]),
 I("3650", 2.2, flash="shutter"),
 S("3651", 0, 2.0, 1.0),
 I("3651", 2.2, flash="shutter"),
 I("3616", 2.5, flash="shutter", text=[T(0.2, 2.2, "Pose wajib dalam air")]),
 I("3620", 2.5, flash="shutter"),
 S("3652", 0, 1.9, 1.0),
 I("3652", 2.3, flash="shutter"),
 S("3653", 0, 2.3, 1.0),
 I("3653", 2.3, flash="shutter"),
 I("3635", 2.5, flash="shutter", text=[T(0.2, 2.2, "Bawah air terjun")]),
 I("3636", 2.5, flash="shutter"),
 # 5. rehat & terlajak
 S("3642", 0, 8.1, 0.6, text=[T(0.3, 7.5, "Rehat dulu, ramai orang", "10:03")]),
 S("3643", 0, 39.4, 1.0, subs=True, punch=[26.3], kw=[K(26.3, "TERLAJAK!")], text=[T(0.1, 2.5, "", "10:19")]),
 # 6. air terjun kedua
 S("3644", 0, 14.9, 1.0, subs=True, kw=[K(6.6, "AIR TERJUN KEDUA!", 1.6)], text=[T(0.1, 2.5, "", "10:24")]),
 S("3648", 0, 17.1, 0.6, text=[T(0.5, 6, "Tinggi dia lain macam")]),
 S("3646", 0, 12.8, 0.6, text=[T(6, 6.5, "Masuk bawah air terjun")]),
 S("3645", 0, 22, 0.6, text=[T(13.5, 6, "Urut percuma")]),
 S("3654", 0, 2.8, 1.0, subs=True),
 I("3654", 2.2, flash="shutter"),
 S("3655", 0, 2.8, 1.0, subs=True),
 I("3655", 2.2, flash="shutter"),
 S("3656", 0, 2.9, 1.0, subs=True),
 I("3656", 2.2, flash="shutter"),
 S("3657", 0, 1.8, 1.0),
 I("3657", 3.0, flash="shutter"),
 S("3647", 3, 17.8, 0.6, text=[T(8, 6, "Lepas ni: panjat bukit pacak")]),
 # 7. panjat bukit pacak
 S("3649", 0, 70.8, 1.0, subs=True, punch=[8.2], kw=[K(8.2, "LAJU GILA!")], text=[T(0.1, 2.5, "", "10:36")]),
 # 8. nasi lemak + terjun terakhir
 S("3658", 0, 9.1, 0.8, text=[T(0.3, 7, "Hadiah: nasi lemak tepi air terjun", "11:26")]),
 S("3659", 0, 21.9, 0.7, text=[T(4, 7.5, "Makan atas kayu, kaki dalam air")]),
 S("3665", 0, 11.9, 0.8, punch=[4.6], kw=[K(4.6, "TAKE OFF!")], text=[T(0.3, 4, "Terjun terakhir sebelum balik")]),
 # 9. keluar hutan
 S("3662", 0, 14.2, 0.4, text=[T(0.3, 5, "Perjalanan pulang", "12:38")]),
 S("3663", 0, 12, 0.4, text=[T(0.3, 5, "Hampir sampai", "12:58")]),
 S("3664", 0, 35, 1.0, subs=True, punch=[22.1], kw=[K(22.1, "JALAN RAYA?!")], text=[T(0.5, 4, "", "13:11"), T(9.5, 5, "Garisan penamat")]),
 # 10. penutup
 S("3641", 20, 25.6, 0.5, text=[T(0.3, 5.2, "Follow untuk trip seterusnya", "BUKIT WAWASAN")]),
]

E = {"id": "vlog", "out": "renders/vlog_bukit_wawasan.mp4",
     "headline": ["VLOG HIKING", "BUKIT WAWASAN"], "hook_s": 3.0, "music": "piano", "shots": shots}
total = sum(s.get("out", 0) - s.get("in", 0) for s in shots)
json.dump(E, open("edit_vlog.json", "w"), ensure_ascii=False, indent=1)
print(f"{len(shots)} shot, {total:.1f} s ({int(total // 60)}:{int(total % 60):02d})")
