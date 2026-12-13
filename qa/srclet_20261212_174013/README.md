# SRCLET · provjera radne verzije `db884c9`

**Zaključak je da aplikacija još nije spremna za pouzdan stručni rad u provjerenom obimu.** Uvoz, račun i kasniji nastavak nepromijenjenog projekta prošli su na sva tri jezika. Nakon promjene podataka moguć je račun sa starim ET₀ i novom padavinom bez upozorenja. [Provjereni primjer](GRESKE.md#g01) pokazuje tri različita iznosa za isti mjesec. [Trag oba ulaza za sva tri jezika](inventar/trag_verzija.csv) povezuje sačuvane rezultate i njihove nezavisne provjere.

| Šta želiš provjeriti | Gdje početi |
|---|---|
| Spremnost, granice i redoslijed popravki | [Objedinjeni izvještaj](IZVJESTAJ.md) |
| Problem od pokretanja do koraka za ponavljanje | [Registar nalaza](GRESKE.md) i [veze sa svim testovima](inventar/veze_gresaka.csv) |
| Korisničke komande i statusi | [Matrica](MATRICA_TESTOVA.csv), [prozori](inventar/prozori.csv), [komande](inventar/komande.csv), [signali po prozoru i kartici](aktivacije/inventar/aktivacije.csv) |
| Referentni iznosi, tolerancije i pretpostavke | [Proračuni](PRORACUNI.csv), [izvori](reference/IZVORI.md), [pojedinačna odstupanja](inventar/odstupanja.csv) |
| Prikaz teksta i jedinica | [Jezički nalazi](PREVODI.csv), [dopuna poruka](poruke/PREVODI.csv), [odabrane slike](snimci/) |
| Izvedba na vlastitoj kopiji | [Priprema, jedan test, cijeli krug i nastavak](PONOVI.md) |

## Čitanje dokaza

Svi generisani podaci su sintetički. U [izvornom rasporedu podataka](podaci/OPIS.md) opisani su sadržaj, sjeme i jedinice. Upotrijebi datoteke pod `podaci/` za ponavljanje testa. U arhivama su i namjerno oštećene kopije. Raspakuj ih zasebno, izvan radnih projekata i instalacije aplikacije.

- [Za svaki FAIL i BLOCKED](izdanje/padovi.csv) potraži ID u koloni `ID`. Ako je `Arhiva` popunjena, otvori pripadajući ZIP iz [izdanja](izdanje/) i u njemu pronađi `Javna datoteka`. Inače datoteku otvori direktno iz ovog direktorija. Za 32 slike s lokalnim korisničkim putanjama postoje jasno označene zamjene iz izolovanog ponavljanja. Izvorni snimci nisu mijenjani.
- [Projekti](izdanje/projekti.zip) sadrže sačuvane testne projekte i kopije kataloga. [Popis](izdanje/projekti.csv) i [zasebna arhiva integracijskih lanaca](projekti/lanci.zip) povezuju ih s provjerama.
- [Izvozi](izdanje/izvozi.zip) sadrže svih 941 nastalih datoteka i [popis otisaka](izdanje/izvozi.csv). Datoteke s nastavkom `.dokaz` potiču iz namjernih graničnih proba. U [tabeli izvoza](inventar/svi_izvozi.csv) provjeri kolone `Sadržaj` i `Neispravna namjena`.
- [Dnevnici](izdanje/dnevnici.zip) i [popis obrade](izdanje/dnevnici.csv) prate tekstualne dokaze iz matrice i tabele proračuna. Veliki komprimovani dnevnici brojeva su direktno u `logovi/`. Arhive zadržavaju relativni raspored. Tako je datoteka navedena kao `projekti/…/results/…json` pod istim imenom u `izdanje/projekti.zip`.
- [Pojedinačne provjere svih 22 kritična nalaza](inventar/kriticni.csv) imaju po jedan izabrani ID i komandu. U [arhivi za P0](izdanje/kriticni.zip) su zasebne matrice, dnevnici i slike. Za promjene koje zahvataju više mjesta ponovi i cijeli krug.
- [Dodatna pokretanja](izdanje/ponavljanja.zip) sadrže po jednu matricu i dnevnik pokretača za svaki dovršeni prolaz. [Popis po pokretanju](inventar/izvedbe.csv) i [popis članova](izdanje/ponavljanja.csv) daju putanje unutar arhive i otiske. Svako pokretanje ima vlastiti broj provjera. Ovi brojevi se ne sabiraju s glavnim krugom.
- Za pregled sučelja postoje zasebne arhive na [bosanskom](izdanje/ekrani_ba.zip), [engleskom](izdanje/ekrani_en.zip) i [francuskom](izdanje/ekrani_fr.zip). Svaka sadrži 58 izvornih PNG snimaka. Putanja je u koloni `Snimak` popisa [prozora](inventar/prozori.csv), [komandi](inventar/komande.csv), [menija](inventar/meniji.csv) i [kartica](inventar/kartice.csv). Za [svako poglavlje uputstva](inventar/uputstvo.csv) dostupni su `Prikaz` i `Uvećano`. Isti snimak može prikazati više kontrola.
- Lokalni direktorij sadrži sve sirove izlaze te pojedinačne i ponovljene snimke. Ovdje su izdvojeni snimci iz izvještaja i jezičkog pregleda. Kad prikaz otkriva lokalnu putanju, za javni pregled postoji [zaseban snimak ponovljenog testa](izdanje/ponovljeni.csv). U `PREVODI.csv` koristi kolonu `Snimak za javni pregled`.
- [Javni popis datoteka](izdanje/manifest.csv) sadrži veličine i SHA-256 svih datoteka ovog paketa osim samog popisa. Za provjeru iz korijena repozitorija pokreni `python3 -B qa/srclet_20261212_174013/testovi/provjeri_izdanje.py`. Provjera ne raspakuje arhive na disk.

Za pregled jednog nalaza bez pokretanja aplikacije iz korijena repozitorija upotrijebi `python3 -I -B qa/srclet_20261212_174013/testovi/nalaz.py G01`. Umjesto G01 možeš upisati ID iz matrice, na primjer `NAST-ba-mijesanje`. [Primjeri za mjesec, polje i jezički nalaz](PONOVI.md#čitanje-jedne-provjere-bez-pokretanja-srclet-a).

## Prvi test

U već pripremljenom Linux okruženju iz korijena repozitorija pokreni

```bash
QA_PRATI=1 .venv/bin/python -B qa/srclet_20261212_174013/testovi/paket.py jedan tok_ba
```

Ovaj test kreće iz čistog profila, uvozi primjer, bira proračune, sprema projekt i nastavlja s učestalošću u novom procesu. Puni krug zahtijeva više vremena. Njegov izlazni direktorij i naredbe opisani su u [PONOVI.md](PONOVI.md).
