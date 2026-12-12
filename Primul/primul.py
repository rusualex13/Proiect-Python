import os
import subprocess
import time
import argparse

os.system("")   # activează culorile în terminalul de Windows

# ---------------- Culori ----------------
VERDE      = "\033[92m"
ALBASTRU   = "\033[94m"
GALBEN     = "\033[93m"
ROSU       = "\033[91m"
ALB        = "\033[97m"
PORTOCALIU = "\033[38;5;208m"
RESET      = "\033[0m"

CULORI = {
    "INFO": ALBASTRU,
    "WARNING": GALBEN,
    "CRITICAL": ROSU,
}
NIVELURI = list(CULORI.keys())


# ---------------- Argumente CLI ----------------
def citeste_argumente():
    parser = argparse.ArgumentParser(
        description="Monitorizare site-uri din sites.txt",
        epilog=(
            "Exemple:\n"
            "  python primul.py\n"
            "  python primul.py --interval 5\n"
            "  python primul.py --nivel CRITICAL\n"
            "  python primul.py -i 3 -n WARNING CRITICAL"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "-i", "--interval",
        type=int,
        default=10,
        help="secunde între verificări (implicit 10)",
    )
    parser.add_argument(
        "-n", "--nivel",
        nargs="+",
        type=str.upper,               # acceptă și "critical" scris mic
        choices=NIVELURI,
        default=NIVELURI,
        help="nivelurile monitorizate: INFO, WARNING, CRITICAL (implicit toate)",
    )
    args = parser.parse_args()

    if args.interval <= 0:
        parser.error("intervalul trebuie să fie mai mare decât 0")
    return args


# ---------------- Meniu ----------------
def afiseaza_meniu(args):
    print(f"{ALB}=========================================={RESET}")
    print(f"{ALB}        MONITORIZARE SITE-URI{RESET}")
    print(f"{ALB}=========================================={RESET}")
    print(f"{ALB}Comenzi disponibile:{RESET}")
    print(f"{ALB}  -i, --interval N      verifică la fiecare N secunde{RESET}")
    print(f"{ALB}  -n, --nivel ce vrei (CRITICAL/WARNING/INFO) monitorizează doar nivelurile alese{RESET}")
    print(f"{ALB}  -h, --help            afișează ajutorul complet{RESET}")
    print(f"{ALB}  Ctrl+C                oprește monitorizarea{RESET}")
    print()
    print(f"{ALB}Legenda culori:{RESET}")
    print(f"  {VERDE}accesibil{RESET}")
    print(f"  {ALBASTRU}INFO - inaccesibil{RESET}")
    print(f"  {GALBEN}WARNING - inaccesibil{RESET}")
    print(f"  {ROSU}CRITICAL - inaccesibil{RESET}")
    print()
    print(f"{ALB}Setări curente:{RESET}")
    print(f"{ALB}  Interval: {args.interval} secunde{RESET}")
    print(f"{ALB}  Niveluri: {', '.join(args.nivel)}{RESET}")
    print(f"{ALB}=========================================={RESET}")
    print()


# ---------------- Fișier ----------------
def exista_fisier():
    try:
        url = []
        with open("sites.txt", encoding="utf-8") as f:
            for linie in f:
                url.append(linie.strip())
        return url
    except FileNotFoundError:
        print(f"{ALB}Fisierul nu exista{RESET}")
        return None


def curata_url(site):
    # scoate http:// sau https:// și tot ce e după primul /
    site = site.replace("https://", "").replace("http://", "")
    return site.split("/")[0]


def imparteala():
    url = exista_fisier()
    if not url:
        return {}

    site_uri = {}
    for linie in url:
        parti = linie.split()
        if len(parti) != 2:
            if linie:   # nu afișa mesaj pentru liniile goale
                print(f"{ALB}Linie invalida: {linie}{RESET}")
            continue

        site, tip = parti
        tip = tip.upper()
        if tip not in CULORI:
            print(f"{ALB}Importanta invalida: {linie}{RESET}")
            continue

        site_uri[curata_url(site)] = tip
    return site_uri


# ---------------- Verificare ----------------
def ping(site):
    r = subprocess.run(["ping", "-n", "1", site], capture_output=True)
    return r.returncode == 0


def culoare(site_uri):
    for site, tip in site_uri.items():
        if ping(site):
            print(f"{VERDE}{site} este accesibil{RESET}")
        else:
            print(f"{CULORI[tip]}{site} NU este accesibil [{tip}]{RESET}")


# ---------------- Program principal ----------------
def main():
    args = citeste_argumente()
    afiseaza_meniu(args)

    site_uri = imparteala()

    # păstrează doar site-urile cu nivelul ales
    site_uri = {site: tip for site, tip in site_uri.items() if tip in args.nivel}

    if not site_uri:
        print(f"{ALB}Nu am site-uri de verificat pentru nivelurile alese{RESET}")
        return

    try:
        while True:
            print(f"{ALB}--- Verificare {time.strftime('%H:%M:%S')} ---{RESET}")
            culoare(site_uri)
            time.sleep(args.interval)
    except KeyboardInterrupt:
        print(f"{PORTOCALIU}Ai oprit tu manual{RESET}")


main()