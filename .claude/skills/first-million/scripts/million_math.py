"""Matematik juta terbalik (Kallaway + Hormozi).

Untung = klien x LTGP (lifetime gross profit), BUKAN revenue.
  LTGP = (harga depan x margin) + (bayaran berulang x margin berulang x lifetime)
  lifetime (bulan) = 1 / churn bulanan
Kemudian ke belakang: klien -> consult -> emel -> views.
Kalau --cac diberi: LTGP:CAC (min 3:1), untung kasar 30 hari vs 2x CAC, payback.

SEMUA KADAR IALAH ANDAIAN; sahkan dengan ujian 30 hari.

Contoh:
  # tawaran sekali, beberapa harga sekali gus
  python million_math.py --price 3000 15000 50000 --margin 0.6
  # onboarding + retainer bulanan (kes stylist Hormozi)
  python million_math.py --price 8500 --margin 0.6 --recurring 2000 --rec-margin 0.7 --churn 0.03 --cac 1500
"""
import argparse
import math


def ltgp(price, margin, recurring, rec_margin, churn, horizon):
    front = price * margin
    if recurring <= 0:
        return front, 0.0, front
    life = min(1 / churn, horizon) if churn > 0 else horizon
    # dalam tempoh sasaran, hanya bulan dalam horizon dikira sebagai untung tahun ni
    rec = recurring * rec_margin * life
    return front, life, front + rec


def run(a, price):
    front, life, lt = ltgp(price, a.margin, a.recurring, a.rec_margin, a.churn, a.lifetime_cap)
    clients_year = math.ceil(a.target / lt)
    clients_month = clients_year / a.months
    consults_held = clients_month / a.close
    consults_booked = consults_held / a.show
    emails_month = consults_booked / a.book
    views_month = emails_month / a.optin
    videos_month = a.videos_week * 52 / 12
    r = {
        "untung depan / klien": front,
        "bulan berulang dikira": life,
        "LTGP / klien": lt,
        "klien / tahun": clients_year,
        "klien / bulan": clients_month,
        "consult hadir / bulan": consults_held,
        "consult ditempah / bulan": consults_booked,
        "emel baru / bulan": emails_month,
        "views / bulan": views_month,
        "views / video": views_month / videos_month,
    }
    if a.recurring > 0 and a.churn > 0:
        r["klien aktif maks (jual/churn)"] = clients_month / a.churn
    if a.cac:
        gp30 = front + a.recurring * a.rec_margin
        r["CAC"] = a.cac
        r["LTGP : CAC"] = lt / a.cac
        r["untung 30 hari / CAC"] = gp30 / a.cac
        monthly = a.recurring * a.rec_margin
        if front >= a.cac:
            pb = 0.0
        elif monthly > 0:
            pb = (a.cac - front) / monthly
        else:
            pb = float("inf")
        r["payback (bulan)"] = pb
    return r


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--target", type=float, default=1_000_000, help="untung kasar sasaran dalam tempoh")
    p.add_argument("--price", type=float, nargs="+", required=True, help="harga depan (boleh beberapa senario)")
    p.add_argument("--margin", type=float, default=0.5, help="margin kasar harga depan 0-1")
    p.add_argument("--recurring", type=float, default=0, help="bayaran berulang sebulan (0 = tiada)")
    p.add_argument("--rec-margin", type=float, default=0.7, help="margin kasar bayaran berulang")
    p.add_argument("--churn", type=float, default=0.05, help="churn bulanan (0.05 = 5%%)")
    p.add_argument("--lifetime-cap", type=float, default=12, help="had bulan berulang yang dikira (default 12 = setahun)")
    p.add_argument("--cac", type=float, default=0, help="kos dapat satu klien (iklan + gaji + software)")
    p.add_argument("--close", type=float, default=0.25, help="consult hadir -> klien")
    p.add_argument("--show", type=float, default=0.7, help="ditempah -> hadir")
    p.add_argument("--book", type=float, default=0.05, help="emel -> tempah consult")
    p.add_argument("--optin", type=float, default=0.01, help="views -> emel (komen kata kunci)")
    p.add_argument("--videos-week", type=float, default=7)
    p.add_argument("--months", type=float, default=12)
    a = p.parse_args()

    print(f"Sasaran {a.target:,.0f} untung kasar dalam {a.months:g} bulan | margin {a.margin:.0%}"
          + (f" | berulang {a.recurring:,.0f}/bln @ {a.rec_margin:.0%}, churn {a.churn:.1%}" if a.recurring else "")
          + f"\ntutup {a.close:.0%} | hadir {a.show:.0%} | emel->consult {a.book:.1%} | views->emel {a.optin:.2%}"
          f" | {a.videos_week:g} video/minggu")
    print("SEMUA KADAR = ANDAIAN. Emel dianggap menukar dalam bulan yang sama (anggaran kasar).\n")

    rows = [(pr, run(a, pr)) for pr in a.price]
    keys = list(rows[0][1].keys())
    w = max(len(k) for k in keys)
    print(" " * w + "".join(f"{('harga ' + format(pr, ',.0f')):>18}" for pr, _ in rows))
    for k in keys:
        print(k.ljust(w) + "".join(f"{r[k]:>18,.1f}" for _, r in rows))

    for pr, r in rows:
        notes = []
        v = r["views / video"]
        notes.append("views OK (< 25k)" if v <= 25_000 else "views TINGGI: semak tawaran / harga / funnel dulu")
        if "LTGP : CAC" in r:
            notes.append("LTGP:CAC OK" if r["LTGP : CAC"] >= 3 else "LTGP:CAC < 3: terlalu terhad untuk skala")
            notes.append("untung 30 hari >= 2x CAC (pelanggan biaya pelanggan)" if r["untung 30 hari / CAC"] >= 2
                         else "untung 30 hari < 2x CAC: tambah yuran depan / upsell / bayar di depan")
        print(f"\nharga {pr:,.0f}: " + " | ".join(notes))


if __name__ == "__main__":
    main()
