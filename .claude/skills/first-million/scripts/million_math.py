"""Matematik juta terbalik (framework Kallaway).

Juta = klien x harga x margin. Kira ke belakang: klien -> consult -> emel -> views.
Semua kadar ialah ANDAIAN; sahkan dengan ujian 30 hari.

Contoh:
  python million_math.py --target 1000000 --price 15000 --margin 0.6 \
      --close 0.25 --show 0.7 --book 0.08 --optin 0.01 --videos-week 7
  # beberapa senario harga sekali gus:
  python million_math.py --price 3000 15000 50000 --margin 0.6
"""
import argparse
import math


def run(target, price, margin, close, show, book, optin, videos_week, months):
    profit_per_client = price * margin
    clients_year = math.ceil(target / profit_per_client)
    clients_month = clients_year / months
    consults_held = clients_month / close
    consults_booked = consults_held / show
    emails_month = consults_booked / book
    views_month = emails_month / optin
    videos_month = videos_week * 52 / 12
    views_video = views_month / videos_month
    return {
        "untung / klien": profit_per_client,
        "klien / tahun": clients_year,
        "klien / bulan": clients_month,
        "consult hadir / bulan": consults_held,
        "consult ditempah / bulan": consults_booked,
        "emel baru / bulan": emails_month,
        "views / bulan": views_month,
        "views / video": views_video,
    }


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--target", type=float, default=1_000_000, help="untung sasaran (bersih)")
    p.add_argument("--price", type=float, nargs="+", required=True, help="harga tawaran utama (boleh beberapa)")
    p.add_argument("--margin", type=float, default=0.5, help="margin 0-1")
    p.add_argument("--close", type=float, default=0.25, help="consult hadir -> klien")
    p.add_argument("--show", type=float, default=0.7, help="ditempah -> hadir")
    p.add_argument("--book", type=float, default=0.05, help="emel -> tempah consult (dalam tempoh)")
    p.add_argument("--optin", type=float, default=0.01, help="views -> emel (komen kata kunci)")
    p.add_argument("--videos-week", type=float, default=7)
    p.add_argument("--months", type=float, default=12)
    a = p.parse_args()

    print(f"Sasaran {a.target:,.0f} | margin {a.margin:.0%} | tutup {a.close:.0%} | hadir {a.show:.0%} "
          f"| emel->consult {a.book:.1%} | views->emel {a.optin:.2%} | {a.videos_week:g} video/minggu")
    print("SEMUA KADAR = ANDAIAN\n")
    rows = [(price, run(a.target, price, a.margin, a.close, a.show, a.book, a.optin, a.videos_week, a.months))
            for price in a.price]
    keys = list(rows[0][1].keys())
    w = max(len(k) for k in keys)
    print(" " * w + "".join(f"{('harga ' + format(pr, ',.0f')):>18}" for pr, _ in rows))
    for k in keys:
        print(k.ljust(w) + "".join(f"{r[k]:>18,.1f}" for _, r in rows))
    for pr, r in rows:
        flag = "OK (< 25k)" if r["views / video"] <= 25_000 else "TINGGI: semak tawaran / harga / funnel dulu"
        print(f"\nharga {pr:,.0f}: {r['views / video']:,.0f} views/video -> {flag}")


if __name__ == "__main__":
    main()
