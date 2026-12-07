import json
R = [
 ("01","3 jam redah hutan",["3 JAM REDAH HUTAN PACAK","DEMI TEMPAT NI"],"Hook: hasil akhir (air terjun) 3 s, imbas kembali sarapan, mula trek dengan geng, 'pacak lagi, 3 jam lagi', tangga, kanopi, anak sungai, 'akhirnya', reveal air terjun. Lihat edit_r01.json.",
  [["3641",2,5],["3610",0,4.5],["3622",0.7,5.2],["3662",0,5],["3611",2,11.6],["3663",0,6],["3638",6.2,10],["3624",0,9],["3625",2,6.9],["3626",0,5],["3640",0.3,5.3]]),
 ("02","Sampai air terjun pertama",["3 JAM JALAN KAKI","INI YANG KAMI JUMPA"],"Reveal air terjun pertama, masuk air, berenang, suasana kolam.",
  [["3626",0,5],["3641",0,10],["3639",0,5.3],["3631",0,10],["3617",0,10.7],["3629",4,16],["3619",0,8],["3640",0,7.4]]),
 ("03","Terjun pertama: okay go!",["DIA KIRA 1, 2, 3","TERUS TERJUN!"],"Build-up atas batu, 'Okay go!', terjun, 'woohoo, mantap!', reaksi kawan dalam air.",
  [["3625",0,6.9],["3626",0,5],["3632",0,6],["3627",0,23.4],["3629",4,14],["3617",0,6],["3641",0,8]]),
 ("04","Siapa tahan nafas paling lama?",["CABARAN TAHAN NAFAS","DALAM AIR TERJUN SEJUK"],"Kira 1-10 dalam air dua kali, terapung, kawan bersorak, kolam.",
  [["3631",0,8],["3618",0,10.9],["3617",0,10.7],["3632",0,16.4],["3619",0,8],["3639",0,5.3],["3641",10,18]]),
 ("05","Sesi gambar air terjun",["SATU, DUA, TIGA...","SATU LAGI!"],"Sesi gambar 1-2-3 dengan Live Photo di kedua-dua air terjun, berdiri bawah air terjun, gambar kumpulan.",
  [["3650",0,2.8],["3651",0,2],["3652",0,1.9],["3653",0,2.3],["3645",0,14],["3654",0,2.8],["3655",0,2.8],["3656",0,2.9],["3657",0,1.8],["3647",0,10],["3646",0,8],["3648",0,6],["3641",0,5]]),
 ("06","Kami terlajak",["SALAH JALAN","KENA PATAH BALIK"],"Rehat, 'hari ni kena tekan dengan member belakang', terlajak, turun balik, B-roll trek.",
  [["3642",0,8.1],["3643",0,39.4],["3662",0,6],["3624",4,12],["3663",0,6]]),
 ("07","Air terjun kedua",["SAMPAI AIR TERJUN KEDUA","LAGI CANTIK DARI YANG PERTAMA?"],"'Dah sampai second waterfall', berdiri bawah air terjun, aliran air ke batu.",
  [["3644",0,13.6],["3645",0,26.6],["3646",0,12.8],["3648",0,10],["3654",0,2.8],["3647",8,17.8]]),
 ("08","Penat lah, kau yang tekan",["TURUN BATU LICIN","SAMBIL GADUH MANJA"],"Turun batu licin, usik-mengusik 'laju gila', 'penat lah', 'kau yang tekan', sampai kolam.",
  [["3649",0,20],["3649",26,34],["3649",44,52],["3649",60,70.8],["3658",0,9.1],["3659",0,8],["3660",0,6]]),
 ("09","Tiba-tiba masuk bandar",["KELUAR HUTAN","TIBA-TIBA MASUK BANDAR?!"],"Jalan pulang, tergelincir, finishing line, 'budak-budak ni keluar dari mana, tahu-tahu jalan raya'.",
  [["3659",0,8],["3662",0,8],["3663",0,10],["3664",0,35]]),
 ("10","Recap Bukit Wawasan",["BERBALOI KE","HIKING BUKIT WAWASAN?"],"Recap highlight semua momen ikut beat, tutup dengan pandangan akhir dan 'take off'.",
  [["3611",4,9],["3624",2,6],["3626",0,4],["3627",9,18],["3618",3,7],["3653",0,2.3],["3643",25,31],["3644",0,3],["3645",2,7],["3649",5,10],["3664",17,25],["3662",0,5],["3638",6.2,10],["3665",0,9.5]]),
]
out = {"project":"bukit-wawasan","version":2,"card":"projects/trje51nvtuuncltcuwxz",
 "rule":"10 reel 60-75 s, setiap satu ada konteks (anchor cakap/aksi), B-roll boleh berulang antara reel (dia setuju 7 Dis).",
 "duplicates":{"3661":"3624","3612":"3663","3613":"3662","3614":"3665","3660":"3665","3666":"3665"},
 "duplicates_note":"Salinan 720p / muat naik semula dalam folder Drive (isi sama). Jangan guna kedua-dua dalam satu reel; pilih fail 4K asal.",
 "reels":[]}
for i,t,h,s,c in R:
    d = round(sum(b-a for _,a,b in c),1)
    out["reels"].append({"id":i,"title":t,"headline":h,"story":s,"dur":d,"clips":c})
    print(i, d, t)
json.dump(out, open("plan.json","w"), ensure_ascii=False, indent=1)
