"""Projekt: Elections Scraper
﻿

Cíl projektu
Tvým posledním úkolem bude vytvořit scraper výsledků voleb z roku 2017, který vytáhne data přímo z webu.

﻿

Tvůj skript by měl umět vybrat jakýkoliv územní celek z hlavní tabulky, tedy tohoto odkazu https://volby.gov.cz/pls/ps2017nss/ps3?xjazyk=CZ (např. X u Benešov odkazuje sem).

Následně vyscrapuje výsledky hlasování pro všechny obce daného celku.

Výsledky stáhneš pomocí odkazů ve sloupci číslo, např. 529303  (případně odkazem ve sloupci Výběr okrsku  se symbolem X)

﻿

Je na tobě, který sloupec použiješ, ale dobře si jednotlivé odkazy prohlédni, jestli tě opravdu odkážou na výsledky obce.

﻿

Struktura projektu
⚠️ Vytvoř jeden repozitář určený pouze pro tento projekt
⚠️ V repozitáři musí být pouze jeden soubor s názvem main.py. Pokud soubor pojmenuješ jinak (main_1.py, projekt.py, apod.), nebo bude repozitář obsahovat více .py souborů, projekt nebude uznán
⚠️ Každý projekt má svůj vlastní, oddělený repozitář
⚠️ Vygeneruješ soubor requirements.txt, který obsahuje soupis všech knihoven a jejich verzí (nevypisovat ručně!)
⚠️ Sepíšeš README.md soubor, který uživatele seznámí s projektem. Jak nainstalovat potřebné knihovny z requirements.txt, jak spustit projekt, příp. doplnit ukázku, kde ukážeš kód na konkrétním odkaze
⚠️ Přiložíš jeden soubor, s příponou .csv, s uloženými výstupy.
﻿
﻿
﻿

﻿

Jak postupovat
Na svém počítači si vytvoříš virtuální prostředí (speciálně pro tento úkol),
Do nově vytvořeného prostředí si přes IDE (nebo příkazový řádek) nainstaluješ potřebné knihovny třetích stran,
Pro takové virtuální prostředí vygeneruješ seznam tebou použitých knihoven třetích stran do souboru requirements.txt
Výsledný soubor budeš spouštět pomocí 2 argumentů (ne pomocí funkce input). První argument obsahuje odkaz, který územní celek chcete scrapovat (př. územní celek Prostějov ), druhý argument obsahuje jméno výstupního souboru (př. vysledky_prostejov.csv)
Pokud uživatel nezadá oba argumenty (ať už nesprávné pořadí, nebo nesprávný odkaz), program jej upozorní a skončí.
﻿

﻿

Požadavky na kód
⚠️ pokud funkce něco vytváří nebo mění (např. počítá výsledek, generuje číslo, upravuje vstup), musí tuto hodnotu vrátit pomocí return (nepoužívej globální proměnné k ukládání těchto hodnot — funkce by neměly přepisovat proměnné mimo sebe)
⚠️ Rozdělení řešení na menší, přehledné funkce, které se soustředí na jeden konkrétní úkol
⚠️ zdrojový kód v souboru main.py nesmí být delší než 200 řádků (do limitu se započítávají i prázdné řádky a komentáře)
⚠️ uspořádáné naimportované knihovny v úvodu souboru
funkce by měly obsahovat popisky (docstring), složitější syntaxe vysvětlující komentáře a definice type hints
dodržuj doporučení z PEP8﻿
﻿

Požadavky na výstupní CSV soubor
Ve výstupním souboru každý řádek obsahuje informace pro konkrétní obec. Tedy sloupečky:

- kód obce
- název obce
- voliči v seznamu
- vydané obálky
- platné hlasy
- kandidující strany (co sloupec, to počet hlasů pro stranu pro všechny strany).
﻿

Ukázka výstupního .csv souboru """
import csv
import sys
import time

from bs4 import BeautifulSoup as BS
import requests


def najdi_obce(soup: BS, url: str) -> list[dict[str, str]]:
    """Vrátí seznam obcí v územním celku."""
    obce = []
    radky = soup.find_all("tr")

    for radek in radky:
        bunka = radek.find("td", class_="cislo")
        if bunka is None:
            continue

        kod = bunka.get_text()
        nazev = radek.find("td", class_="overflow_name").get_text()
        odkaz = requests.compat.urljoin(url, bunka.find("a")["href"])
        obec = {"code": kod, "location": nazev, "odkaz": odkaz}   
        obce.append(obec)                                         

    return obce


def preved_na_cislo(text: str) -> int:
    """Převede text s pevnou mezerou na celé číslo."""
    bez_mezery = text.replace("\xa0", "")
    return int(bez_mezery)


def nacti_souhrn(soup_obec: BS) -> dict[str, int]:
    """Vrátí počet voličů, vydaných obálek a platných hlasů v obci."""
    volici = preved_na_cislo(soup_obec.find("td", headers="sa2").get_text())
    obalky = preved_na_cislo(soup_obec.find("td", headers="sa3").get_text())
    platne = preved_na_cislo(soup_obec.find("td", headers="sa6").get_text())

    return {"registered": volici, "envelopes": obalky, "valid": platne}


def nacti_strany(soup_obec: BS) -> dict[str, int]:
    """Vrátí počet hlasů pro jednotlivé strany v obci."""
    strany = {}

    for radek in soup_obec.find_all("tr"):
        if radek.find("td", class_="overflow_name") is None:
            continue

        bunky = radek.find_all("td")
        nazev = bunky[1].get_text()
        hlasy = preved_na_cislo(bunky[2].get_text())
        strany[nazev] = hlasy

    return strany

def stahni_stranku(url: str) -> BS:
    """Stáhne stránku a vrátí ji připravenou k prohledávání."""
    try:
        odpoved = requests.get(url, timeout=30)
        odpoved.raise_for_status()
    except requests.RequestException as chyba:
        sys.exit(f"Stránku se nepodařilo stáhnout: {url}\n{chyba}")

    return BS(odpoved.content, "html.parser")


def sloz_radek(obec: dict[str, str]) -> dict[str, str | int]:
    """Vrátí kompletní údaje o jedné obci jako řádek pro CSV."""
    soup_obec = stahni_stranku(obec["odkaz"])

    radek = {"code": obec["code"], "location": obec["location"]}
    radek.update(nacti_souhrn(soup_obec))
    radek.update(nacti_strany(soup_obec))
    return radek


def zapis_csv(radky: list[dict[str, str | int]], soubor: str) -> None:
    """Zapíše řádky s výsledky obcí do CSV souboru."""
    with open(soubor, "w", newline="", encoding="utf-8-sig") as f:
        zapisovac = csv.DictWriter(f, fieldnames=radky[0].keys())
        zapisovac.writeheader()
        zapisovac.writerows(radky)


def over_argumenty(argumenty: list[str]) -> tuple[str, str]:
    """Zkontroluje argumenty a vrátí odkaz a název souboru."""
    if len(argumenty) != 3:
        sys.exit('Použití: python main.py "<odkaz>" <soubor.csv>')

    odkaz = argumenty[1]
    soubor = argumenty[2]

    if "/ps2017nss/ps32?" not in odkaz:
        sys.exit("První argument musí být odkaz na výběr obcí (ps32).")
    if not soubor.endswith(".csv"):
        sys.exit("Druhý argument musí být soubor s příponou .csv.")
    return odkaz, soubor


def main() -> None:
    """Spustí celý program."""
    url, soubor = over_argumenty(sys.argv)
  
    soup = stahni_stranku(url)
    obce = najdi_obce(soup, url)
    if not obce:
        sys.exit("Na zadaném odkazu nejsou žádné obce.")
    radky = []
    for obec in obce:
        print("Stahuji:", obec["location"])
        radky.append(sloz_radek(obec))
        time.sleep(0.2)
    zapis_csv(radky, soubor)

if __name__ == "__main__":
    main()