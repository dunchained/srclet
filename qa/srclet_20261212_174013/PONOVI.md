# Kako ponoviti provjeru SRCLET-a

Komande se pokreću iz korijena lokalnog repozitorija, u Bashu. Paket koji je nastao u ovom testiranju je `qa/srclet_20261212_174013`. Ako ga kopiraš u drugi direktorij, prilagodi taj dio putanje. Za svaki novi pokušaj program pravi novi `qa/srclet_GGGGMMDD_HHMMSS` i na početku ispisuje `IZLAZ` i punu putanju.

## Cijeli paket

```bash
QA_PRATI=1 .venv/bin/python -B qa/srclet_20261212_174013/testovi/paket.py sve --paralelno 2
```

Opcija `QA_PRATI=1` uključuje dodatni trag izvršenih redova u procesima s podržanim CPythonom. Trag nije potreban za izračune. Redoslijed faza ostaje isti. Unutar jednog koraka mogu raditi dva odvojena procesa s vlastitim kopijama i odvojenim ekranima. Na računaru s manje resursa koristi `--paralelno 1`. Rezultati brzine pod opterećenjem i vremenske kolizije mogu se razlikovati.

## Jedan korisnički test

```bash
QA_PRATI=1 .venv/bin/python -B qa/srclet_20261212_174013/testovi/paket.py jedan tok_ba
```

`tok_ba` radi neprekinuti postupak od postavki do ponovnog otvaranja i izvoza učestalosti. Sadrži i stvarno gašenje prvog procesa. Za slučaj zamjene formule upotrijebi `jedan prenos_ba`, za test brisanja `jedan zastita_brisanja_metoda_ba`. Popis pojedinačnih grupa daje sljedeća komanda.

```bash
.venv/bin/python -B qa/srclet_20261212_174013/testovi/paket.py popis
```

Jedinica pokretanja je grupa. Identifikator poput `TOK-ba-10` označava provjeru unutar grupe. Priprema i ovisnosti se uključuju automatski. Zbirne provjere mogu zahtijevati više prethodnih grupa. Grupa `jedan dopunske` obuhvata promjenu veličine, dozvole, oštećenja i premještanje. `jedan sadrzaj` provjerava prostor za sadržaj i širinu oznaka. `jedan dopuna_poruka` izvršava dodatne validacije, prilagođene vjerovatnoće prevazilaženja i nezavisnu provjeru smjera i iznosa. `jedan potvrde` provjerava stvarni Enter i redoslijed prozora pri brisanju za dvije rezolucije s Openboxom i, ako je instaliran, s i3 u odvojenim Xvfb sesijama. `jedan ime` provjerava novi projekat na putanji obrisanog projekta i ponašanje starog prozora. Za ovaj test služe isključivo sintetičke stanice. Grupa `jedan poruke` pokriva brojčano prekoračenje, kružnu historiju i prazan katalog.

## Kontrolna tačka i nastavak

Ispod je tačno ponovljiv primjer namjernog prekida na kraju grupe `pocetak`. Komanda `nastavi` koristi zapamćeni plan i otisak izvora.

```bash
QA=qa/srclet_20261212_174013
ZAPIS=$(mktemp)
QA_PRATI=1 .venv/bin/python -B "$QA/testovi/paket.py" sve --paralelno 2 --do pocetak | tee "$ZAPIS"
IZLAZ=$(sed -n 's/^IZLAZ //p' "$ZAPIS" | head -n 1)
test -f "$IZLAZ/logovi/paket.json" && QA_PRATI=1 .venv/bin/python -B "$QA/testovi/paket.py" nastavi "$IZLAZ" --paralelno 2
```

Ako je prekinut već pokrenuti paket, u `IZLAZ` upiši ranije ispisanu putanju i izvrši posljednju komandu. Nastavak pokreći istom izvornom skriptom, iz istog stabla. Ne usmjeravaj ga na prvi stručni izvještaj. Program odbija nastavak ako se promijenio otisak izvora ili isti posao još drži zaključavanje. Dovršeni krug se ne prepisuje. Za potpunu novu provjeru izmijenjenog koda pokreni `sve`.

`logovi/paket.json` čuva završene korake. `logovi/izvrsenje.jsonl` bilježi ishode pojedinačnih procesa, `logovi/napredak.jsonl` sadržaj završenih faza, a `logovi/paket/` puni izlaz pokretača po grupama. Za prekid usred paralelnog koraka neke završene provjere iz te grupe mogu se ponoviti. Neuspjeli pokušaji ostaju u `logovi/pokusaji/` i dnevnicima pokretanja.

## Priprema na Linuxu

Provjeren je Fedora Linux 44 x86_64, CPython 3.14.10 i X11. Za ponavljanje je dovoljno postojeće kompatibilno okruženje. U novoj kopiji bez virtualnog okruženja možeš postaviti tačne Python verzije iz provjerenog kruga. Ove tri komande su za praznu kopiju.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt -c qa/srclet_20261212_174013/testovi/okruzenje.txt
.venv/bin/python -m pip check
```

- Potrebni su korisnički i mrežni prostori Linuxa (`unshare`), `ip`, X11 biblioteke i alati `xprop`, `xrandr`, `Xvfb`, `openbox` i `xdotool`, zatim ImageMagick 7 (`magick`), LibreOffice Calc i Firefox na `/usr/bin/firefox`. Na nekim distribucijama su potrebne i dodatne sistemske biblioteke za Qt xcb i WebEngine.
- Ako nedostaju Xvfb, Openbox ili xdotool, testni pokretač na Fedori koristi `dnf download` za odgovarajuće pakete iz repozitorija fedora i updates. `rpmkeys` provjerava potpise, a `rpm2cpio` i `cpio` raspakuju ih u privremeni prostor. Ne radi sistemsku instalaciju. Za već preuzete potpisane pakete opcionalno postavi `QA_RPM` na odgovarajući direktorij. Nema potrebe pokretati testove kao root. To bi promijenilo provjeru prava pisanja.
- Prvo pokretanje `./run.sh` u potrošnoj kopiji namjerno koristi mrežu da instalira aplikacijske pakete iz `requirements.txt`. Ponovno pokretanje i korisničke provjere koriste odvojene mrežne prostore bez interneta. Jedna proba uključuje samo lokalnu petlju radi provjere otvaranja video adrese u Firefoxu.
- Ulazi su sintetički. Sjeme je `20261212`. Kad je dostupan Node s bibliotekom `@oai/artifact-tool`, `testovi/ulazi.mjs` izradi pet knjiga. `QA_NODE_RUNTIME` može označavati njegov direktorij s `bin/node` i `node_modules`. Bez tog okruženja program koristi priložene XLSX kopije i ponovo poredi svaku ćeliju s planom. Za prijenos zadrži `testovi/`, `reference/` i `podaci/` iz QA direktorija, uključujući `podaci/projekt_legacy/data.xlsx`.
- Ugovorena platforma za ovaj QA pokretač je Linux. `run.bat` je za zaseban test aplikacije na Windowsu. Status `BLOCKED` ostaje dok se na stvarnom Windows okruženju ne izvrše prvo i ponovno pokretanje.
- Izvor se može izričito odrediti opcijom `--source`, a mjesto novih izlaza opcijom `--parent`. Zadrži oba argumenta i pri nastavku. U stablu aplikacije dozvoljeno je odredište pod `qa/`. Za novi privremeni prostor izvan izvora može se postaviti `QA_TMPDIR`.

## Tumačenje ponovljenog kruga

- Svaka grupa dobija novu fizičku kopiju potrebnih datoteka, prazan `projects/` i svoj korisnički profil. Nastavak istog projekta unutar jednog testa koristi dva procesa u istoj potrošnoj kopiji. Postojeći korisnički projekti ne služe kao testne ulazne datoteke.
- Neizmijenjeni `python -m unittest discover -s tests -v` pokreće se u potrošnoj kopiji. Osnovno pokretanje s praznim `projects/` i dodatno sa sintetičkim primjerom imaju zasebne zapise. Ne prepravljaj postojeći test zbog nedostajućeg privatnog primjera.
- Nulti izlaz upravljačke skripte znači da je završila izvršavanje predviđenih grupa. Stvarne ocjene čitaju se iz `MATRICA_TESTOVA.csv` i `logovi/provjera.json`. Preskočena opcija ili odbijen neispravan ulaz nije automatski greška. `FAIL` znači neispunjeno očekivanje, `BLOCKED` nedostupan uslov ili raniju blokadu, `NOT RUN` neizvršenu provjeru, a `N/A` neprimjenjiv slučaj.
- `PRORACUNI.csv` i detalji `reference/brojevi_*.csv.gz` uspoređuju nezavisno očekivanje i izmjereni izlaz. Za ispitivanje samo jednog broja u dekompresovanom CSV-u filtriraj prvu kolonu po ID-u. Provjeri i prvu razliku, jedinicu te dogovorenu toleranciju.
- `PREVODI.csv` sadrži mjesta prethodno uočenih problema uz nove dokaze. Pri testiranju druge verzije ponovo pročitaj snimke i provjeri ocjenu svakog teksta. Tekstualne ocjene i lokacije vezane su za ovu verziju. Za novi jezik, druge komande i izmijenjene metode potrebno je ponovo uskladiti popis testova.
- Ručni pregled slika i naučno tumačenje ne dodjeljuju se automatski novom krugu. U novom izlazu otvori `snimci/listovi/` i izvornike u `snimci/`. Pregledaj `snimci/kalk/` sa stvarno otvorenim knjigama. Usporedi ih s `inventar/grafikoni.csv`. `IZVJESTAJ.md`, `GRESKE.md` i ocjene `GLED-` i `CIT-` pripadaju samo potpisanim dokazima prvog kruga. Otvori i izvorne snimke zaglavlja u `snimci/naslovi_*/`. Provjeri koliko se vidi bez ručnog proširenja kolone. Skripte `ocitavanje.py`, `vidljivi_naslovi.py` i `greske.py` imaju zaštitu od prenosa tih ocjena na druge snimke.
- Privremene apsolutne putanje u sirovim izlazima procesa dokumentuju mjesto izvršenja. Dokazi su u relativnim putanjama u matrici. Dnevnik `logovi/kopije.jsonl` i zapisi s nastavkom `_moduli.json` pokazuju provjerenu izolaciju.

## Provjera već zabilježenih odstupanja

Za arhivirane proračune dovoljna je standardna biblioteka Pythona. Ovoj komandi ne treba otvorena aplikacija, pristup mreži ni GUI.

```bash
python3 -B qa/srclet_20261212_174013/testovi/provjeri_brojeve.py
```

U prvom krugu očekuje se 7.059 provjerenih sažetaka i 3.474.884 reda detalja, od toga 3.114.757 izračunatih apsolutnih odstupanja. Rezultat je u `logovi/ponovna_odstupanja.json`. Komanda potvrđuje matematiku odstupanja i veze sa sažecima, ne izvodi ponovo naučne modele. Za drugu cjelovitu izvedbu dodaj putanju do njenog izlaznog direktorija kao posljednji argument.

## Kontrola preuzetog paketa

Iz korijena repozitorija na verziji koja sadrži objavljeni izvještaj pokreni

```bash
python3 -B qa/srclet_20261212_174013/testovi/provjeri_izdanje.py
```

Za ovu provjeru treba Python 3.11 ili noviji. Skripta čita samo lokalne datoteke. Uspoređuje SHA-256, provjerava relativne veze i čita članove arhiva direktno. Svi ulazi iz popisa, svi izvozi, sačuvani rezultati, brojčani prilozi i odabrane slike imaju zasebnu kontrolu. Za slike koje su ostale na prvom računaru potvrđuje postoji li otisak u popisu snimaka. Polje `lokalni_snimci_u_matrici` broji različite izvorne slike iz matrice dostupne samo u lokalnom direktoriju. Za `PREVODI.csv` dodatno se zahtijeva dostupan javni snimak svakog nalaza. Cjelovita nova izvedba ponovo snima vlastite slike.

Nakon završetka cijelog novog kruga uporedi `logovi/paket.json`, polje `ishodi`, s `logovi/provjera.json`, polje `zapisi_u_matrici`. Obje datoteke moraju prikazati isti broj za svaki zabilježeni status u `MATRICA_TESTOVA.csv`. Zbir uključuje i provjeru integriteta `ISO-04`. Privremene oznake `PAKET-` iz ranijeg neuspjelog pokušaja ne ostaju poslije uspješnog nastavka.

## Izdvojena provjera oznaka u historiji

Za nalaz G28 u istom Linux okruženju pokreni

```bash
.venv/bin/python -B qa/srclet_20261212_174013/testovi/ponovi_qaet.py
```

Program u novom QA direktoriju kroz stvarne prozore pravi Xqa, Kqa i QAET za svaki od tri jezika. Uvozi četiri reda, mijenja koeficijent za prvo izvršenje i sprema osam proračuna u kratkom razmaku. Mjeri broj naziva i provjerava identitet svake datoteke. Sat sistema se ne prilagođava. Ishod zavisi od stvarnog vremena između upisa. Pogledaj `MATRICA_TESTOVA.csv`, `snimci/vlastite_ba/iste-oznake.png` i `logovi/vlastite_ba_qaet.json` u ispisanom izlaznom direktoriju. Isti raspored važi za `en` i `fr`.

## Signali u pravom prozoru

Za dodatnu provjeru aktiviranja svake komande zadrži i `inventar/komande.csv` iz objavljene provjere pa pokreni

```bash
.venv/bin/python -B qa/srclet_20261212_174013/testovi/ponovi_aktivacije.py
```

Priprema se nova kopija na svakom jeziku i otvara stvarni prozor sa zasebnim ekranom. Nakon uspješnog završetka u ispisanom direktoriju pogledaj `inventar/aktivacije.csv` i pripadajuće redove u `logovi/signali_*_signali.jsonl`. U objavljenom krugu čuvaju se u direktoriju `aktivacije/`. Ovaj prolaz provjerava vezu između klika i signala u konkretnom prozoru i kartici. Ocjene pojedinih radnji uzimaju se iz popisa prethodno izvršenih funkcionalnih testova. Puni paket treba pokrenuti za novu ocjenu tih ishoda.

## Čitanje jedne provjere bez pokretanja SRCLET-a

Ove komande čitaju već snimljene dokaze. Dovoljan je Python sa standardnom bibliotekom. Za izvođenje samog korisničkog postupka koristi naredbu `paket.py jedan` s odgovarajućom grupom.

```bash
PREGLED=qa/srclet_20261212_174013/testovi/nalaz.py
python3 -I -B "$PREGLED" G01
python3 -I -B "$PREGLED" NAST-ba-mijesanje
python3 -I -B "$PREGLED" NUM-F-weibull_normal-weibull-ekstrem-08-20
python3 -I -B "$PREGLED" NR-ba-mccabe2007 --period 2000-08 --polje value
python3 -I -B "$PREGLED" PRE-01
```

Prva komanda daje oznake pojedinačnih provjera iz nalaza G01. Druga vraća tačan red iz matrice, lokaciju izvornog zapisa i ocjene ponavljanja. Treća prikazuje sva četiri odstupanja u ekstremnom primjeru, počevši od izostale konvergencije. Četvrta izdvaja manjak za avgust 2000. u ručnom toku. Peta daje stvarni tekst i prijedlog ispravke.

Za brojeve se podrazumijevaju samo odstupanja. Opcija `--sve` daje sva polja tog ID-ja. Opcije `--period` i `--polje` biraju tačnu oznaku perioda i polja, uključujući uspješna poređenja. Brojevi su u izvornom zapisu sa decimalnom tačkom. Za drugi krug upotrijebi `--krug` s njegovom putanjom. Oznake poput G01 traže stručni registar prvog kruga. Izvorne zapise i brojčane detalje možeš pretraživati i po ID-u u novoj matrici.

Polje `javni_paket` može biti samostalna datoteka ili arhiva. U drugom slučaju unutar nje potraži navedenu relativnu putanju. Kod lokalnih slika dostupni su izvorni red i kontrolni zbir. Izdvojeni snimak dodatnog pokretanja navodi se zasebno.

## Pojedinačno ponavljanje kritičnih problema

U registru `GRESKE.md` svaki P0 ima komandu za zasebnu provjeru. Primjer za nastavak nakon izmjene podataka je

```bash
QA_PRATI=1 .venv/bin/python -B qa/srclet_20261212_174013/testovi/paket.py jedan nastavak_ba --parent qa/kriticni
```

U direktoriju koji je ispisan uz `IZLAZ` otvori `MATRICA_TESTOVA.csv` i red `NAST-ba-mijesanje`. U izvornom izdanju očekuj FAIL. Novi proračun ne bi trebao kombinovati stari ET₀ s novom padavinom bez pitanja. Isti test možeš pročitati komandom `nalaz.py NAST-ba-mijesanje --krug "$IZLAZ"` pokrenutom preko Pythona prema prethodnom odjeljku.

`inventar/kriticni.csv` sadrži po jedan ID za svaki kritični nalaz. Pokretanje pojedinačnog testa obuhvata pripremu, sve potrebne grupe i provjeru izvora. Direktorij `qa/kriticni` je prostor za nove izlaze pojedinačnih poziva. U prvom izvještaju njihovi rezultati su u direktoriju `kriticni/` i arhivi `izdanje/kriticni.zip`. Za provjeru ove arhive bez ponovnog pokretanja aplikacije koristi

```bash
python3 -B qa/srclet_20261212_174013/testovi/kriticni.py
```

## Drugi nezavisni račun za gama i Weibullovu raspodjelu

Brza kontrola svih 848 već izračunatih prilagodbi traje nekoliko sekundi i koristi samo standardnu biblioteku. Za ponovno izvođenje iz mjesečnih nizova pokreni i donji blok. Za svako rangiranje računa se zasebna datoteka. Sačuvaj putanju `NOVI` za slučaj prekida. Za nastavak pokreni preostala rangiranja s istom putanjom i ponovi njihovo spajanje u novu datoteku. Poređenje koristi ID, redoslijed nije bitan.

```bash
QA=qa/srclet_20261212_174013
python3 -I -B "$QA/testovi/provjeri_prilagodbe.py"
```

```bash
QA=qa/srclet_20261212_174013
NOVI=$(mktemp -d)
echo "$NOVI"
for grupa in california hazen weibull_normal cunnane sevruk adamowski
do
    python3 -I -B "$QA/reference/nezavisna_prilagodba.py" "$NOVI/$grupa.csv" "$grupa" &&
        mv "$NOVI/$grupa.csv" "$NOVI/$grupa.gotovo"
done
awk 'FNR > 1 || NR == 1' "$NOVI"/*.gotovo > "$NOVI/oblici.csv"
python3 -I -B "$QA/testovi/provjeri_prilagodbe.py" --ulaz "$NOVI/oblici.csv"
```

## Duga putanja u prozoru uvoza

U [dodatnoj provjeri G35](putanje/inventar/putanje.csv) pokrenuta su dva prolaza sa svježim profilom po jeziku. Zadržane su kopije istog `workflow.csv` s četiri različite putanje samo tokom svakog testa. Ostaju slike, otisci, postavke okruženja i [sačuvani projekti](putanje/projekti/). `*-raspored.png` prikazuje kopiju kompletnog dijaloga s obojenim dijelom izvan desnog ruba. Odvojeni PNG bez ovog dodatka prikazuje cijeli stvarni ekran. Pilot-pokušaji samo s tipkama ostaju lokalno u `putanje/pokusaji/`. Njihov ograničen broj koraka ne dokazuje da druga prečica ne postoji.

U završnoj probi mišem je pritisnuto Nazad, zatim je pokazivač pomjeren van dugmeta i tipka miša otpuštena. Time fokus ostaje na Nazad. Dva pritiska na Tab pa Enter završavaju radnju u ovom izdanju na Openboxu. Upotrijebljena je ulazna komanda X11. Čitač provjerava naslovna dva reda, oznake i svih 144 × 13 ćelija sačuvanog `data.xlsx` po projektu. Datumi i nule se porede tačno. Za ostale brojeve primjenjuje se granica 10⁻¹³ + 2 × 10⁻¹⁴ × |ulaz|.

```bash
.venv/bin/python -B qa/srclet_20261212_174013/testovi/ponovi_putanju.py
```

Za ponovnu provjeru nazivnika prozora, komandi, kartica i proračuna bez pokretanja aplikacije upotrijebi `python3 -I -B qa/srclet_20261212_174013/testovi/provjeri_obuhvat.py`.

## Probni mjesec i starija komponenta

```bash
.venv/bin/python -B qa/srclet_20261212_174013/testovi/ponovi_uzorak.py
```

Na svakom jeziku otvaraju se [Mlinište](../../examples/mliniste.csv) i [dvanaest mjeseci 2000.](../../examples/methods/q24.csv). [Tablica](uzorak/inventar/uzorak.csv) razdvaja put iz aktivnog projekta i direktno konstruisanje starijeg panela nakon zatvaranja projekta. Kontrola prisustva redova koda u ovom dodatnom postupku zahtijeva CPython 3.12 ili noviji. Sačuvani brojevi i otisci odnose se na analiziranu verziju. Ako se kod promijeni, pri tumačenju rezultata uzmi u obzir pomjeranje redova. Dodatna provjera ne mijenja broj prozora i komandi dostupnih korisniku.

## Dokaz za svaki pad i blokadu

U [kazalu](izdanje/padovi.csv) nalaze se tačan naziv člana arhive ili javne datoteke, vrsta obrade i otisak SHA-256. Ne moraš raspakovati arhive da bi provjerio svaki član. Za provjeru samo tih dokaza dovoljno je ovo.

```bash
python3 -I -B qa/srclet_20261212_174013/testovi/dokazi_padova.py
```

## Provjera sačuvanih brojeva i izvoza naspram novog kruga

U izdanju je cijeli prvi krug potreban za poređenje sadržaja već dostupan u arhivama. Kao `IZLAZ` koristi puni, dovršeni izlaz nove komande `sve` na istoj verziji. Komande rade neposredno nad prvim izdanjem i novim datotekama. Ne raspakuju ništa preko projekta.

```bash
QA=qa/srclet_20261212_174013
python3 -I -B "$QA/testovi/uporedi_brojeve.py" --arhiva "$IZLAZ"
python3 -I -B "$QA/testovi/uporedi_izvoze.py" --arhiva --strogo "$IZLAZ"
```

Za kontrolu samo prvog kruga izostavi posljednji argument. Za poređenje s više lokalnih punih krugova redom dodaj njihove putanje. Ako su na disku svi izvorni projekti i izvozi prvog kruga, uklanjanje `--arhiva` prisiljava provjeru nad njima. Poređenje traži cjelovite projekte i pripadajuće pojedinačne izvoze za svaki novi krug. Arhiva sa sažecima ponavljanja sadrži matrice, a puni radni izlazi tih ponavljanja ostaju lokalno.

Prva provjera poredi sve sažetke i sva polja unutar svakog ID-ja. Pri promjeni imena rezultata provjerava stvarni zapis prethodnog koraka. Čitaj polja `različiti_ID` i `različit_sadržaj`. Druga provjera čita zapise po projektu i datoteke po odredištu. Provjerava otisak svake formule i prati lanac roditelja prije zamjene promjenjivih oznaka. Za razlike provjeri `nedostaju_iz_prvog`, `dodatni` i `promjene_izvoza`. Uz `--strogo` svaka takva razlika vraća izlazni kod 1. Za izvještaj o starijem krugu koji je namjerno imao manji obuhvat možeš izostaviti `--strogo`.

## Dodatne poruke i trag izvršenih redova

Za novi par odvojenih prolaza na svakom jeziku iz korijena repozitorija pokreni

```bash
.venv/bin/python -B qa/srclet_20261212_174013/testovi/ponovi_poruke.py
```

Ova proba traži CPython 3.12 ili noviji i obična korisnička prava na Linuxu. U dva nezavisna prolaza izostavlja se biblioteka formule u potrošnom primjerku, zatim se provjeravaju prazni prikaz, povratak izvorne definicije i izračun. Stari panel otvara se direktno poslije zatvaranja projekta. Njegove poruke ne ulaze u zbir korisničkih radnji. Za izmijenjen izvor provjeri i jesu li se promijenili brojevi redova u skripti.

Za kontrolu snimljenih dokaza, sirovog traga i [prijedloga prevoda](poruke/PREVODI.csv) prvog izdanja bez pokretanja aplikacije koristi

```bash
QA=qa/srclet_20261212_174013
python3 -B "$QA/testovi/ponovi_poruke.py" --provjeri "$QA/poruke"
python3 -I -B "$QA/testovi/poruke_tekst.py"
python3 -I -B "$QA/testovi/provjeri_trag.py"
```
