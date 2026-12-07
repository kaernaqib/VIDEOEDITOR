"""Bina plan.json dari spesifikasi ringkas. Klip: 'IMG:in-out:nota' atau 'IMG' (live photo, 0-2 s).
Nama fail penuh dan tempoh dari probe.json (ffprobe semua footage Drive)."""
import json, sys
probe = json.load(open(sys.argv[1])); out = sys.argv[2]
idx = {n.split('IMG_')[1][:4]: n for n in probe}
R = [
 ("01", "Daki gelap ke Gunung Baling", ["JAM 5 PAGI REDAH GELAP", "DEMI LAUTAN AWAN"], """
  4589:0-5:01:33 tidur dalam van | 4617:0-6:05:13 parking gelap | 4590:0-4:'Awa la guys' | 4618:0-5:lampu kepala
  4619:0-6:pintu masuk Gunung Baling | 4620:3-25:'kita dekat 1st checkpoint... kambing apa?' | 4621:0-5:daki tangga gelap
  4622:0-14:'baru sampai Bukit Kambing, second checkpoint, jauh juga lah' | 4623:0-4:subuh | 4624:0-6:langit mula cerah
  4637:0-2 | 4592:0-12:'naik, naik!' panjat batu | 4625:0-6:awan di celah pokok | 4626:5-22:'menuju ke puncak... oh cantik!'
  4627:0-12:'Oh my god... Bismillah' lautan awan | 4600 | 4602 | 4603:0-2:papan GUNUNG BALING 546M"""),
 ("02", "Lautan awan di Puncak Baling", ["LAUTAN AWAN DEPAN MATA", "PUNCAK GUNUNG BALING"], """
  4754 | 4755 | 4756 | 4604 | 4751:0-6:'Waalaikumsalam guys' | 4763 | 4628:0-6:berdiri tepi tebing | 4765 | 4767 | 4771 | 4773
  4629:0-6:awan bawah tebing | 4593:0-6 | 4638 | 4640 | 4644 | 4647 | 4650:0-2:geng tunjuk awan | 4654 | 4594:0-6
  4657 | 4659 | 4661 | 4595:0-5 | 4630:0-6:awan bergerak | 4752:0-5:bendera | 4631:0-6:papan Tahniah | 4662 | 4663 | 4667
  4632:0-8:'Geng geng geng' | 4633:4-14:'kita dah selamat sampai ke Puncak Gunung Baling' | 4671 | 4673 | 4676 | 4681
  4689 | 4696 | 4699 | 4607:0-2:duduk tepi tebing, pandang puncak sebelah"""),
 ("03", "Sarapan atas puncak, turun Baling", ["MAKAN ATAS PUNCAK", "LAGI SEDAP KE?"], """
  4703 | 4706 | 4707 | 4712 | 4715 | 4720:0-2:group photo bendera kelab | 4634:0-6:kaki tepi tebing | 4597:0-3:keluar bekal
  4598:0-9:'nak abluh... dah berset' | 4599:0-12:'boleh bolo din dulu guys... mantap kan?' | 4735 | 4753:0-8:'mantap!'
  4736 | 4740 | 4743 | 4746:0-2:group photo papan Tahniah | 4635:0-8:mula turun | 4636:0-8:rabung batu
  4747 | 4749:0-2:papan BALING di kaki gunung | 4591:0-10:11:55 nasi ayam"""),
 ("04", "Hujan malam, jadi tak naik Pulai?", ["HUJAN LEBAT MALAM TADI", "JADI KE NAIK PULAI?!"], """
  4786:0-12:'lebat tak nampak macam nak berhenti... jadi tak jadi?' | 4791:0-11:22:06 'Awallah gaiss... mari kita pergi'
  4792:0-6:04:28 kira kepala | 4793:0-10:'So second day kita naik ke Pulai... siap guys' | 4843:0-4 | 4844:0-4 | 4845:0-4
  4846:0-13:'sini licin tau... oh ada tali' | 4847:0-6 | 4848:0-8:06:45 lampu pekan dari atas | 4849:0-6:'video, video'
  4795:0-6:'steady, cepat' | 4850:0-4:selfie senyum lautan awan | 4867:0-8 | 4796:0-6 | 4885 | 4800 | 4802 | 4887 | 4889
  4893 | 4899 | 4905 | 4911 | 4870:0-6 | 4871:0-6"""),
 ("05", "Puncak Pulai 620 m", ["SEMALAM DI SANA", "HARI INI PUNCAK PULAI"], """
  4872:0-6:lautan awan | 4851:0-6:kaki tergantung atas awan | 4874:0-6 | 4915 | 4917 | 4920:0-2 | 4922 | 4923
  4875:0-6:papan GUNUNG PULAI 620 METER | 4853:0-6:awan terjun ikut rabung | 4876:0-5:'1, 2, 3' | 4854:0-8:'buah awan dia nampak'
  4877:0-6 | 4824 | 4829 | 4830 | 4833:0-2:pose depang tangan | 4797:0-6 | 4812 | 4814:0-2:selfie | 4878:0-7:'jom ambil gambar group'
  4930 | 4933:0-2 | 4799:0-13:'kita dah sampai ke Puncak Gunung Pulai. Semalam kita dekat sana, hari ini dekat sini, besok?'
  4856:0-5:'tunggu!' | 4857:8-14:'satu, dua, tiga' | 4858:0-5 | 4820 | 4822 | 4972 | 4983:0-2:papan Congratulation
  5194:0-6:selfie geng | 4988:0-2:pokok mati | 4859:0-3 | 4996:0-2 | 5184:0-1"""),
 ("06", "Turun Pulai: jambatan nak roboh", ["JAMBATAN NAK ROBOH", "MACAM MANA NAK BALIK?!"], """
  4879:0-7:'bomb satu, bomb dua' | 4860:0-6:turun curam | 4861:0-4 | 4863:0-4:batu kapur | 4864:4-12:'nice view'
  4865:0-12:sungai melimpah 'hujan malam tadi' | 5003:0-2:tangan kotor | 4866:0-6:kaki dalam air | 4880:0-8:'aduhai'
  5175:0-6:'janganlah duduk!' | 5205:0-5 | 4881:0-6:padang | 4882:0-12:'kau nak nampak ni apa? swimming pool'
  4883:0-15:'kena lalu jambatan, tapi semalam hujan lebat, jambatan pun nak roboh... jangan risau, ada jalan lain'
  5176:0-8:redah air dalam ladang | 4884:0-6 | 4794:0-10:11:54 makan tengah hari | 5202:0-8:tol balik | 5226:0-6:21:47 makan malam"""),
]
plan = {"project": "gunung-baling-pulai", "card": "projects/aermlkblkw55kz2a097y",
        "source": "https://drive.google.com/drive/folders/1hlAxXZEZIWEGBSrppSrcTuh8vywW9Fdt (subfolder GUNUNG BALING PULAI)",
        "shot": "11-12 Jun 2022: Gunung Baling 546 m (hari 1) dan Gunung Pulai 620 m (hari 2), Baling, Kedah",
        "footage": "401 video, 35.8 min mentah; 311 klip < 4.5 s (Live Photo, banyak burst serupa). Campur menegak dan landskap 4:3. Percakapan sedikit: vlog suasana, subtitle hanya ayat sebenar.",
        "rule": "Klip tanpa julat = live photo, ambil 0-2 s. Julat dalam saat fail asal. Kronologi ikut jam rakaman.",
        "reels": []}
for rid, title, head, spec in R:
    clips = []
    for tok in spec.replace('\n', '|').split('|'):
        tok = tok.strip()
        if not tok: continue
        parts = tok.split(':', 2)
        n = idx[parts[0]]; a, b = (0.0, min(2.0, probe[n]['dur']))
        if len(parts) > 1: a, b = map(float, parts[1].split('-'))
        b = min(b, probe[n]['dur'])
        clips.append([n, a, b, parts[2] if len(parts) > 2 else ""])
    tot = round(sum(c[2]-c[1] for c in clips))
    plan["reels"].append({"id": rid, "title": title, "headline": head, "length_s": tot, "clips": clips})
    print(rid, len(clips), tot, title)

# Vlog panjang: kedua-dua hari, bab ikut kronologi. Live photo 1.5 s.
V = [
 ("Teaser", "", "4627:2-7:'Oh my god' lautan awan | 4799:5-10:'Semalam kita dekat sana, hari ini dekat sini' | 4883:5-9:'jambatan pun nak roboh' | 4850:0-3:selfie senyum"),
 ("Hari 1 · Daki gelap ke Gunung Baling", "kad tajuk: 2 GUNUNG, 2 HARI / BALING, KEDAH", "4589:0-3:01:33 tidur dalam van | 4617:0-4 | 4590:0-3:'Awa la guys' | 4619:0-4:pintu masuk | 4620:3-18:'1st checkpoint... kambing apa?' | 4622:0-10:'Bukit Kambing, second checkpoint' | 4624:0-4:subuh | 4592:0-8:'naik, naik!' | 4626:5-18:'oh cantik!' | 4627:0-10:'Oh my god' | 4603:0-2:papan 546M"),
 ("Puncak Gunung Baling", "", "4751:0-4:'Waalaikumsalam guys' | 4754 | 4756 | 4763 | 4767 | 4773 | 4628:0-5 | 4629:0-5 | 4640 | 4647 | 4650 | 4594:0-4 | 4657 | 4661 | 4630:0-5 | 4631:0-4:papan Tahniah | 4633:4-14:'selamat sampai ke Puncak Gunung Baling' | 4673 | 4681 | 4696 | 4607"),
 ("Sarapan atas puncak & turun", "", "4707 | 4720 | 4598:0-6 | 4599:0-10:'mantap kan?' | 4753:0-6 | 4746 | 4635:0-6:mula turun | 4636:0-5 | 4749:0-2:papan BALING | 4591:0-6:nasi ayam"),
 ("Malam: hujan lebat", "", "4785:0-8:makan malam | 4786:0-12:'jadi tak jadi?' | 4791:0-8:'mari kita pergi'"),
 ("Hari 2 · Daki gelap ke Gunung Pulai", "kad tajuk: HARI 2 / GUNUNG PULAI", "4793:0-10:'second day kita naik ke Pulai' | 4844:0-4 | 4846:0-10:'licin... ada tali' | 4847:0-5 | 4848:0-6:lampu pekan | 4795:0-5:'steady' | 4850:0-4 | 4867:0-6 | 4796:0-5 | 4887 | 4889 | 4899 | 4911 | 4871:0-5"),
 ("Puncak Gunung Pulai 620 m", "", "4872:0-6 | 4851:0-6:kaki atas awan | 4917 | 4923 | 4875:0-5:papan 620 METER | 4853:0-6:awan terjun | 4854:0-6:'buah awan' | 4829 | 4833 | 4812 | 4878:0-6:'jom ambil gambar group' | 4933 | 4799:0-13:'Semalam kita dekat sana...' | 4857:8-14:'satu, dua, tiga' | 4983 | 5194:0-5 | 4988"),
 ("Turun, jambatan nak roboh & balik", "", "4879:0-6 | 4860:0-5 | 4864:4-12:'nice view' | 4865:0-10:sungai melimpah | 5003 | 4880:0-5:'aduhai' | 5175:0-5 | 4882:0-10:'swimming pool' | 4883:0-15:'jambatan pun nak roboh... ada jalan lain' | 5176:0-6:redah air | 4794:0-8:makan | 5202:0-6:tol | 5226:0-6:makan malam | 5227:0-5:pulang"),
]
vl = {"id": "vlog", "title": "Vlog penuh: 2 gunung, 2 hari", "headline": ["2 GUNUNG, 2 HARI", "BALING & PULAI"], "chapters": []}
for ch, card, spec in V:
    clips = []
    for tok in spec.split('|'):
        parts = tok.strip().split(':', 2); n = idx[parts[0]]
        a, b = (0.0, min(1.5, probe[n]['dur']))
        if len(parts) > 1: a, b = map(float, parts[1].split('-'))
        clips.append([n, a, min(b, probe[n]['dur']), parts[2] if len(parts) > 2 else ""])
    t = round(sum(c[2]-c[1] for c in clips))
    vl["chapters"].append({"title": ch, "card": card, "length_s": t, "clips": clips})
    print('  ', ch, len(clips), t)
vl["length_s"] = sum(c["length_s"] for c in vl["chapters"])
print('vlog', vl["length_s"])
plan["vlog"] = vl
json.dump(plan, open(out, 'w'), ensure_ascii=False, indent=1)
