# Elections Scraper

Program stáhne z webu [volby.gov.cz](https://volby.gov.cz/pls/ps2017nss/ps3?xjazyk=CZ) výsledky voleb do Poslanecké sněmovny z roku 2017 pro všechny obce vybraného okresu a uloží je do souboru CSV.

## Instalace

Je potřeba Python 3.10 nebo novější. Ve složce projektu vytvořte virtuální prostředí a nainstalujte knihovny:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Ve Windows se prostředí aktivuje příkazem `.venv\Scripts\activate`.

## Spuštění

Program se spouští se dvěma argumenty:

```bash
python main.py "<odkaz>" <soubor.csv>
```

1. **Odkaz na výběr obcí daného okresu.** Najdete ho na [stránce s přehledem okresů](https://volby.gov.cz/pls/ps2017nss/ps3?xjazyk=CZ) ve sloupci *Výběr obce* pod symbolem `X`.
Nezapomeň že odkaz musí být v "odkaz"!

2. **Název výstupního souboru** s příponou `.csv`.

Odkaz musí být v uvozovkách, protože obsahuje znak `&`, který má v terminálu zvláštní význam.

Pokud některý argument chybí, je chybný nebo jsou argumenty prohozené, program vypíše upozornění a skončí.

## Ukázka

Výsledky pro okres Prostějov:

```bash
python main.py "https://volby.gov.cz/pls/ps2017nss/ps32?xjazyk=CZ&xkraj=12&xnumnuts=7103" vysledky_prostejov.csv
```

Průběh stahování:

```text
Stahuji: Alojzov
Stahuji: Bedihošť
Stahuji: Bílovice-Lutotín
...
```

Začátek souboru `vysledky_prostejov.csv` (zkráceno):

```text
code,location,registered,envelopes,valid,Občanská demokratická strana,...
506761,Alojzov,205,145,144,29,...
589268,Bedihošť,834,527,524,51,...
```

## Výstupní soubor

Každý řádek odpovídá jedné obci.

| Sloupec | Význam |
|---|---|
| `code` | kód obce |
| `location` | název obce |
| `registered` | voliči v seznamu |
| `envelopes` | vydané obálky |
| `valid` | platné hlasy |
| další sloupce | počet hlasů pro jednotlivé strany |
