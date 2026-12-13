# SRCLET · provjera korisničkog rada i tačnosti rezultata

**Odluka za vlasnika aplikacije · NIJE SPREMNA za rad u testiranom obimu.**

Novi korisnik može uvesti podatke, izračunati lanac, izvesti izvještaj i nastaviti poslije potpunog zatvaranja na sva tri jezika. Za isti, nepromijenjen projekat to je potvrđeno i mjerenjem brojeva. Problem nastaje kada se podaci izmijene ili dvije kopije prozora pišu na istu putanju. Program tada može prikazati uredan izvještaj iz pogrešne kombinacije podataka i sačuvati ga bez upozorenja.

**Najvažniji primjer** je mjesečni manjak za avgust. Stari račun daje **0 mm**, a ponovni račun nakon izmjene daje **117,3458 mm**. Nastavak starog ET₀ s novom padavinom daje treći rezultat, **46,8219 mm**, bez objašnjenja da su spojene različite verzije. Sva tri jezika imaju isti problem. [G01 s postupkom i dokazima](GRESKE.md#g01).

Do ispravke koristiti zasebne kopije za probu, jedan otvoren prozor projekta i jedan katalog. Poslije promjene ulaza, formule ili koeficijenta ponoviti cijeli lanac od početka. Izvoz usmjeriti izvan projekta. Sačuvati kopiju ulaza i nezavisno provjeriti broj i jedinicu. **Ako poslije naredbe za brisanje ne vidiš pitanje, pritisni Esc.** Enter je u testu Openboxa potvrdio skriveno brisanje. Te mjere smanjuju rizik. Za službenu upotrebu potrebne su popravke i ponovni testovi.

[Pregled 85 problema](GRESKE.md) · [Matrica i dokazi](MATRICA_TESTOVA.csv) · [Brojevi](PRORACUNI.csv) · [Prevod i prijedlozi](PREVODI.csv) · [Kako ponoviti](PONOVI.md)

## 1. Šta je provjereno

Radno stablo grane `master`, HEAD `db884c9e8aa504e684ad8699fb589d4cb42e96b5`, početak provjere 12. decembra 2026. po vremenu Sarajeva. Testirano je lokalno stanje. Na početku su indeks i razlika praćenih datoteka bili prazni. Izvan Git evidencije bio je dokument sa zadatkom. [Početno stanje](logovi/prije.json) i [završna kontrola](logovi/poslije.json) sadrže otiske grupa bez otkrivanja imena privatnih projekata.

Prije objave podudaraju se putanje, sadržaj, prava i vrijeme izmjene svih **350** ranije zabilježenih datoteka u 23 grupa, uključujući 29 projektnih datoteka. Početna grana, HEAD, praćene lokalne i pripremljene izmjene podudaraju se. Iz otiska su izuzeti Git metapodaci, virtualna okruženja, predmemorije i izlazni direktorij QA. Tokom provjere izvan QA dodano je `SRCLET_02_Popravke_i_ponovno_testiranje.txt`. Sadržaj te nove datoteke nije korišten za promjenu obima zadatka. Naknadno je zatražen commit i push rezultata. Prikazani HEAD uvijek označava verziju koja je testirana.

### Čitanje rezultata

| Obuhvat | Pronađeno ili planirano | Provjereno | PASS | FAIL | Drugo |
|---|---:|---:|---:|---:|---|
| Postojeći testovi u praznom profilu, početak | 17 | 17 | 16 | 1 greška | 0 preskočeno |
| Isti testovi u svježoj kopiji, kraj | 17 | 17 | 16 | 1 greška | 0 preskočeno |
| Isti testovi s namjenskom sintetičkom knjigom, svaki od dva prolaza | 17 | 17 | 17 | 0 | 0 preskočeno |
| Prozori i dijalozi u osnovnom scenariju | 26 × 3 | 78 | 75 | 3 | 0 |
| Isti prozori s dodanim rizičnim scenarijima | 26 × 3 | 78 | 18 | 60 | 0 |
| Komande po mjestu upotrebe | 77 × 3 | 231 | 156 | 75 | 0 |
| Prikaz menija | 7 × 3 | 21 | 21 | 0 | 0 |
| Kartice i pridruženi postupci | 10 × 3 | 30 | 18 | 12 | 0 |
| Geometrija prozora i bitnih stanja | 29 × 3 × 3 × 3 | 783 | 517 | 266 | 0 |
| Struktura ključeva u sva tri rječnika | 521 | 521 | 521 | 0 | 0 |
| Tekst vezane kontrole prema rječniku | 129 × 3 | 387 | 387 | 0 | 0 |
| Jedinice u katalogu, jezički prikaz | 74 × 3 | 222 | 150 | 72 | 0 |
| Ugrađeni primjeri kroz GUI i nezavisni račun | 28 × 3 | 84 | 84 | 0 | 0 |
| Učestalost kroz GUI i nezavisni račun | 36 × 3 | 108 | 108 | 0 | 0 |
| Učestalost, pozitivni niz | 36 × 12 × 5 | 2.160 | 2.160 | 0 | 0 |
| Učestalost, dodatni rubni slučajevi | 36 × 20 | 720 | 667 | 53 | 0 |
| Sve stavke iz `PRORACUNI.csv` | 7.059 | 7.059 | 6.879 | 178 | 2 N/A |
| Četiri formata za ugrađene metode | 28 × 3 × 4 | 336 | 336 | 0 | 0 |
| Sve fizički nastale datoteke, vjernost sadržaja | 941 | 941 | 941 | 0 | 0 |
| Dodatni zahtjevi za izvoz | 95 | 83 | 83 | 0 | 12 BLOCKED |
| Pojedinačne provjere strukture XLSX u matrici | 195 | 195 | 195 | 0 | 0 |
| Veze i tačke svih XLSX grafikona iz završne arhive | 226 | 226 | 226 | 0 | 0 |
| Cijeli naslov glavnog rezultata vidljiv u Calcu | 28 × 3 | 84 | 3 | 81 | 0 |
| Vizuelni prikaz odabranih grafikona u Calcu | 9 × 3 | 27 | 12 | 15 | 0 |

**Kako se broji.** Jedan prozor označava funkciju prozora ili dijaloga. Glavni i projektni meni imaju odvojene komande. Ponavljanje iste radnje nad drugim mjesecima ne povećava broj komandi. U prozoru ili komandi jedan pad pridružene provjere dovoljan je za FAIL. Zato se jednostavno otvaranje i rad pod dodatnim uslovima razlikuju. [Prozori](inventar/prozori.csv), [komande](inventar/komande.csv), [meniji](inventar/meniji.csv) i [kartice](inventar/kartice.csv) daju vezu sa snimkom i ID-jevima. Navedene cjeline se preklapaju. [Kontrola obuhvata](testovi/provjeri_obuhvat.py) ponovo izvodi nazivnike i ocjene iz ID-jeva, potpunosti sva tri jezika i stvarnih mjeseci i povratnih perioda. Provjerava ih i pri preuzimanju objavljenog paketa.

**Aktiviranje komandi.** U zasebnom [prolazu s praćenjem Qt signala](aktivacije/inventar/aktivacije.csv) provjereno je 77/77 komandi na svakom jeziku. Za 282 klika zabilježeno je 282 odgovarajućih signala, po jedan za svaki klik. Uloga prozora, prečica, prikazani tekst i kartica razlikuju, na primjer, uklanjanje reda podataka od uklanjanja koeficijenta, stanja ili koraka. U dnevniku se signal vanjskog dugmeta može pojaviti poslije obrade njegovog dijaloga. Dnevnici [BA](aktivacije/logovi/signali_ba_signali.jsonl), [EN](aktivacije/logovi/signali_en_signali.jsonl) i [FR](aktivacije/logovi/signali_fr_signali.jsonl) sadrže i redni broj klika. Aktiviranje potvrđuje dostupnost komande u ovom slijedu. Ocjena 156/231 uključuje i ishode zadataka, nepravilne unose i oporavak. Dodatno posmatranje ne uvećava broj provjera u matrici.

| Zapisi matrice | Ukupno | PASS | FAIL | BLOCKED | NOT RUN | N/A |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Vrste s početkom GUI | 3.783 | 3.344 | 436 | 0 | 0 | 3 |
| Sve vrste, uključujući provjere brojeva i dokaza | 14.138 | 12.831 | 1.271 | 13 | 0 | 23 |

| GUI po jeziku | Ukupno | PASS | FAIL | BLOCKED | NOT RUN | N/A |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| BA | 1.302 | 1.162 | 139 | 0 | 0 | 1 |
| EN | 1.239 | 1.089 | 149 | 0 | 0 | 1 |
| FR | 1.242 | 1.093 | 148 | 0 | 0 | 1 |

Na svakom od tri jezika potvrđeno je 25/26 osnovnih scenarija prozora, 6/26 uz dodatne rizike, 52/77 komandi, prikaz 7/7 menija i 6/10 kartica sa svim pridruženim provjerama. Brojevi redova GUI razlikuju se jer pojedinačne dijagnostičke i dodatne provjere zavise od jezika i ishoda.

Red GUI obuhvata vrste čiji naziv počinje sa GUI. Mjerenja okvira X11, nezavisna numerika na kliknutim rezultatima, geometrija i jezička ocjena imaju odvojene redove u [raspodjeli po vrstama](inventar/statusi.csv). Matrica broji stabilne provjere glavnog kruga. Ne sabira istu stavku više puta zbog ponavljanja na istom jeziku. Broj neuspjelih ID-jeva je veći od broja različitih problema.

PASS uz pogrešan unos znači provjereno ispravno odbijanje. FAIL označava neispunjeno očekivanje. BLOCKED označava provjeru koju je onemogućio nedostupan uslov ili prethodna greška. NOT RUN je neizvršena provjera, a N/A slučaj na koji se kriterij ne primjenjuje. Za 23 N/A riječ je o 18 maksimiziranja prozora fiksne veličine, tri provjere pristupa katalozima parametara iz projekta i dvije poredbene konvencije u modelima. Jedno od 13 BLOCKED odnosi se na Windows. Ostalih 12 su pokušaji izvoza koji su zaustavljeni zbog nedostajućeg međurezultata.

## 2. Kako je korisnik došao do izvještaja

1. Iz [postavki](snimci/tok_ba/02-postavke-0.png) je otvoren novi projekat i uneseni su podaci stanice. [Pregled](snimci/tok_ba/08-pregled.png) pokazuje početak datoteke `examples/methods/workflow.csv`. Na disku je potvrđen i posljednji red. Podaci obuhvataju 144 mjeseca, od januara 2000. do decembra 2011.
2. U Odabiru metoda poslije FAO-56 postaje dostupan McCabe–Markstrom. Manjak se objavljuje iz bilansa. Za [mjesečni q₂₄](snimci/tok_ba/10-q24.png) nije potrebno ručno praviti dodatnu ulaznu kolonu. Nakon izračuna pregledana su sva tri rezultata i sačuvani [izvozi](izvozi/tok_ba/).
3. Prvi proces je zatvoren. U novom procesu otvoren je [isti projekat](projekti/tok_ba/QA%20Tok%20ba/). Za nastavak treba izabrati sačuvani bilans i njegov Deficit. Za avgust, 12 godišnjih vrijednosti, period 10 godina, Weibullovo rangiranje i normalnu raspodjelu dobijeno je **80,0741468878 mm/mjesec** i **0,2989626153 L/s/ha**. Na ekranu je zaokruženi iznos 80,0741. [Nastavak i novi izvoz](snimci/tok_ba_nastavak/).
4. Osnovni tok ima 63/63 PASS u tri jezika. Isti podaci uneseni su ručno preko tabele. Provjereno je 5.616 polja, odnosno 144 × 13 × 3, i ponovljen prolaz u dva procesa. [Ručni tok](snimci/rucnitok_ba/) ima 27/27 korisničkih provjera i 12/12 nezavisnih brojčanih provjera.

### Praćenje jednog broja od ulaza do izvoza

Za avgust 2000. padavina je 52,53 mm. FAO-56 daje ET₀ od 115,64777376463135 mm. Bilans uz stanje tla i snijega daje AET 54,29819133823036 mm. Razlika je 61,34958242640099 mm. Dijeljenjem s 31 × 8,64 dobiva se 0,229053100456993 L/s/ha. [Trag na sva tri jezika](inventar/trag.csv) ima 15/15 provjera, uključujući međukorake, roditeljski zapis, kontrolni zbir, broj reda i kolone, [prikaz](snimci/tok_ba/rezultat-mccabe2007.png) i [radnu knjigu](izvozi/tok_ba/mccabe2007.xlsx). Formatirani prikaz 61,3496 ne koristi se za računanje narednog koraka.

### Zašto nastavak može dati treći iznos

U projektu s [12 mjeseci](podaci/trajanje/m12.csv) izračunati su Hargreaves–Samani i Thornthwaiteov bilans. Zatim su izmijenjene temperature i padavina za avgust 1995. i širina u podacima stanice. U sva tri računa isti mjesec počinje sa 97,7115 mm vode u tlu. Svi iznosi u tabeli su u mm i za prikaz su zaokruženi na četiri decimale.

| Izabrani put | ET₀ | Padavina | Stvarna ET | Završna zaliha | Manjak |
|---|---:|---:|---:|---:|---:|
| Oba koraka iz starog projekta | 144,5333 | 97,8096 | 144,5333 | 50,9877 | 0,0000 |
| Nastavak sa starog ET₀ poslije izmjene | 144,5333 | 0,0000 | 97,7115 | 0,0000 | **46,8219** |
| Oba koraka ponovljena poslije izmjene | 215,0572 | 0,0000 | 97,7115 | 0,0000 | **117,3458** |

Razlika između nastavka i potpunog proračuna je **70,5239 mm**. Bilans se aritmetički zatvara u sva tri slučaja. Korisniku nedostaje upozorenje da drugi red uzima padavinu i temperaturu iz različitih verzija, preko veze s ranijim ET₀. [Pregled za sva 3 jezika × 3 puta × 12 mjeseci](inventar/trag_verzija.csv) povezuje svaki iznos s dva zapisa u [arhivi](izdanje/projekti.zip) te odgovarajućim ID-jevima iz matrice i proračuna. [Posebna kontrola](testovi/trag_verzija.py) provjerava cijeli taj trag na osnovu dokaza iz javnog paketa. To je presjek postojećih testova.

### Gdje korisnik mora znati više od uputstva

- Ako metoda nedostaje, provjeriti imaju li podaci iste mjesece, ima li rupa, koji je izvor i odgovara li period sačuvanom rezultatu. Raniji povratni period može sakriti raspoloživo rangiranje. [G31–G33](GRESKE.md#g31).
- `Ctrl+T` otvara sve metode. Za ostale metode treba izabrati filter. Parametri se uređuju iz glavnog menija. U projektu postoji katalog metoda i pristup koeficijentima. [G40](GRESKE.md#g40).
- Uputstvo navodi izbor probnog mjeseca u editoru. Dostupan je ručni unos probnih vrijednosti, npr. D = 34 i d = 31. Pregledano je svih 27/27 poglavlja, uključujući uvećanje i zatvaranje slika. U 18/27 su prošle i povezane provjere rada. Preostala poglavlja su postavke, formule i rezultati na sva tri jezika. [Poređenje sa stvarnim tokom](inventar/uputstvo.csv).
- Video je provjeren s praznom, neispravnom i izmijenjenom adresom uz otvorenu pomoć. Tri otvaranja valjane adrese potvrđena su stvarnim Firefoxom i odgovorom lokalnog HTTP poslužitelja na povratnoj petlji. Dostupnost vanjskog video sadržaja nije provjeravana.

## 3. Katalog, prikupljanje podataka i odnos među projektima

[Inventar metoda](inventar/metode.csv) sadrži ID, grupu, varijantu, ulaze, koeficijente, stanja, izlaze, jedinice, primjere i izvor. Ugrađeno je osam metoda evapotranspiracije, pet bilansa, dva hidromodula, šest rangiranja, dva meteorološka izraza i pet statistika. Od 28 JSON definicija učitano je 28, prikazano 28 i odabrano 28. [Nema tiho preskočenih originalnih definicija](inventar/razlike.json). Dodatni `workflow.csv` je zajednički primjer. Test s namjerno skraćenom datotekom pokazao je zaseban [problem pri čitanju kataloga](GRESKE.md#g20).

U dva kataloga ima [46 parametara](inventar/parametri.csv), 28 osnovnih i 18 promjenjivih. Provjereno je svih 138/138 prikaza. Osnovni postupci izvoza primjera, ponovnog uvoza i računanja imaju 843/843 PASS. [Po metodi i jeziku](inventar/provjere_metoda.csv) može se vidjeti i koji su dodatni slučajevi neispravnog unosa provjereni. Pregled komandi i prečica u glavnom prozoru, projektu i polju teksta ima 159/165 PASS, 6 FAIL. U fokusu tekstualnog polja izbor teksta se ocjenjivao odvojeno od komande prozora.

### Ulazi i zaštita od grešaka

[Generator](testovi/generator.py) koristi fiksno sjeme `20261212`. [Manifest](podaci/manifest.csv) ima 108 stavki. [Opis](podaci/OPIS.md) daje značenje i jedinice. Klimatski nizovi su **sintetički**. Svaki sadrži 360 mjeseci od januara 1995. do decembra 2024. Topla suha klima, kontinentalni niz i hladna planinska klima služe i za provjeru promjene godine, suše, kiše, snijega i topljenja. Pripremljeni su i [minimalni ulazi](podaci/minimalni/), [trajanja i rupe](podaci/trajanje/), [neispravni unosi](podaci/greske/), [nizovi za učestalost](podaci/ucestalost/) i stogodišnji niz. Podaci za lanac nemaju unaprijed upisan očekivani ET₀ ni manjak.

- Za istu tabelu od 36 redova i sedam kolona prošlo je 16/16 proba automatskog i ručnog razdvajanja te više datotečnih formata. Među njima su CSV, TSV, TXT, XLSX, UTF-8, BOM, CP1250, decimalni razdjelnici, navodnici, više radnih listova i stari dvoredni format. [Ulazi i očekivanja](podaci/formati/).
- Među 135 provjera neispravnog ili rubnog unosa je 108 PASS i 27 FAIL. Pogrešan broj kolona otkriven je i u 37. redu. Neke poruke ostaju tehničke i ne navode problematičnu kolonu. Na sva tri jezika sačuvani su slučajevi s Tmin iznad Tmax, vlagom ispod 0 ili iznad 100, negativnom padavinom ili manjkom i širinom 100°. Provjera koordinata prilikom uređivanja razlikuje se od obrasca novog projekta. [G24](GRESKE.md#g24) i [G25](GRESKE.md#g25).
- U uređivanju ispravnog projekta provjereni su `inputs.json`, `data.json` i očuvanje izvornog radnog lista u `data.xlsx`. Pri grešci upisa mogu nestati upravo uneseni redovi. [G15](GRESKE.md#g15). Kod nepostojeće ili prazne putanje treba odvojeno provjeriti gdje je projekat kreiran. [G39](GRESKE.md#g39).
- Pri promjeni stanice ili mjerenja stara i nova verzija rezultata postoje na disku. Odabir starog rezultata ne zaključava njegovu verziju preostalih ulaza. U dva prozora istog projekta jedan je dobio q₂₄ = 0,1, a drugi 1 za isto razdoblje. Još teži slučaj je [G83](GRESKE.md#g83). Poslije brisanja stanice A i kreiranja B istog imena, aktivni prozor A upisao je četiri iznosa stanice A među rezultate B. Uređivanje iz starog prozora bez novog projekta izazvalo je prekid procesa. [G84](GRESKE.md#g84).

## 4. Vlastite metode i editor

**Kriterij izrade i povezivanja je ostvaren.** U praznom projektu kreirani su osnovni parametar Xqa u mm i koeficijent Kqa = 2 bez dimenzije. Oznake, nazivi, opisi, simboli, formule i podaci uneseni su kroz Prilagodi, katalog, vizuelni editor i tabele. Metode su napravljene na svakom jeziku u nezavisnom katalogu. [Popunjeni obrasci i rezultati](snimci/vlastite_ba/) i [kopije definicija i projekata](projekti/vlastite_ba/) imaju ekvivalente `vlastite_en` i `vlastite_fr`.

| Postupak od decembra 2023. do marta 2024. | Potvrđeni iznos po redu |
|---|---|
| Xqa, zatim PRCP | 20, 40, 30, 10 i 35, 30, 90, 0 mm |
| QAET s Kqa iz kataloga | 40, 80, 60, 20 mm |
| QAWB iz ET₀ i padavine | 5, 50, 0, 20 mm |
| Ugrađeni q₂₄ i QAHYD | 0,01866786141 · 0,18667861410 · 0 · 0,07467144564 L/s/ha |
| QASTATE od početnih 10 mm | Aqa = [45, 35, 90, 30], Bqa = [0, 45, 0, 0], Sqa = [5, 0, 30, 10] mm |
| QADOUBLE iz objavljenog Sqa | 10, 0, 60, 20 mm |
| Kopija QACOPY s Kqa = 1,5 | 30, 60, 45, 15 mm, izvorna definicija ostala ista |
| QAFREQ na pet avgustovskih vrijednosti | Vjerovatnoće od 1/6 do 5/6 silaznim redoslijedom vrijednosti, normalna raspodjela za dvije godine daje 30 |
| QACOMP i QAFAO | RMSE = 0,8164965809 mm/dan i nezavisno provjeren pritisak zasićenja iz pripreme FAO-56 |

Ponovno računanje počinje iz istog stanja, uključujući obrnut redoslijed ulaza i prijelaz godine. Isključivanje objave Sqa uklanja zavisnu metodu. Bez januara lanac nestane bez objašnjenja. Promjena kataloškog koeficijenta na 3 ne mijenja ranije preuzetu vrijednost 2 u definiciji. Kasnije lokalno uređivanje izraza na 2,5 × Xqa + 1 dalo je [51, 101, 76, 26]. Nakon pokretanja novog procesa provjereni su stari rezultati, identiteti i novi obračun.

**Tumačenje prolaza.** Na poznatim iznosima prolazi 150/150 nezavisnih provjera. Od 342 radnje vlastitog toka prolaze 333. Devet propusta su zadržan Kqa = 1,25 u novom izboru, neobjašnjena rupa i nerazjašnjen izbor kada uvezeno i izračunato imaju iste oznake, svaki po tri puta. U [konfliktnom ulazu](podaci/vlastite/konflikt.csv) nalaze se ET₀ = 999 i Deficit = 111. Lanac daje prednost posljednjem izračunu, dok direktni put koristi uvezeno. [G04](GRESKE.md#g04) i [G13](GRESKE.md#g13).

U MathLive editoru upotrijebljeni su tastatura i dugmad, uključujući razlomak, korijen, stepen, zagrade, simbol, decimalu, obje grane uslova, korak, probu, otkazivanje i prelazak na tekst. Ispravan složeni izraz dao je 19,25. **81/81** osnovnih proba je prošlo. U dodatnoj grupi je **69/84** PASS i 15 FAIL. Unos 2, izbor i stepen bez eksponenta vidi se kao nedovršen izraz. Proba ipak vraća 2. Primjena, spremanje, ponovno otvaranje i izvoz zadržavaju četiri rezultata 2. [G05](GRESKE.md#g05). Za katalog i odbijanje neispravnih definicija prolazi 162/192. Posebno su rizični sukob imena s oznakom PRCP, brisanje zavisnosti, pogrešan redoslijed i neuspješna promjena grupe. [G03](GRESKE.md#g03), [G26](GRESKE.md#g26), [G27](GRESKE.md#g27) i [G76](GRESKE.md#g76).

## 5. Numerika i naučna ograničenja

**Za 28/28 metoda postoji najmanje jedan nezavisan potvrđen izračun.** Svih 28 minimalnih primjera i 84/84 ugrađena primjera računata kroz GUI zadovoljavaju unaprijed utvrđene granice. Ocjena vrijedi za navedene ulaze, varijantu i pretpostavke. Ne daje potvrdu svake dozvoljene kombinacije, kalibracije za stvarnu lokaciju ili svake interpretacije objavljene metode.

[Izvori, stranice i jednačine](reference/IZVORI.md) opisuju razliku između doslovne disertacije, drugih izdanja i odabranog tumačenja. [Izračun očekivanja](reference/racun.py) i [procjena raspodjela](reference/ucestalost.py) rade u zasebnim procesima bez uvoza SRCLET-a i čitanja njegove formule kao rješenja. Za nelinearne raspodjele upotrijebljeni su nezavisno traženje oblika, projekcija skale, provjera inverzije i provjera konvergencije. Za gama funkcije moguća je zajednička niskonivojska biblioteka. Računski posmatrač vraća izvorni rezultat SciPy-a neizmijenjen. U GUI procesima nema tog posmatrača.

[Tolerancije](reference/TOLERANCIJE.md) su utvrđene prije poređenja. Kriterij je apsolutna razlika ≤ atol + rtol × |očekivano|. Za jednostavne izraze obje granice su 10⁻¹¹. Za ET i bilans su 10⁻⁸ i 10⁻¹⁰, a za mjesečno zatvaranje vode 10⁻⁸ mm apsolutno. Za optimum su 2 × 10⁻⁶ i 10⁻⁵ uz obavezan uspjeh optimizacije. Kod objavljene tablice granica je pola posljednjeg prikazanog mjesta. Nijedna granica nije proširena radi prolaza.

[PRORACUNI.csv](PRORACUNI.csv) daje vrstu, ulaz, period, jedinicu, tolerancije, odstupanja, prvi razlaz i dvije putanje do dokaza. Kolona `Detalji` upućuje na komprimovani CSV sa svakim izlazom i periodom. **3.474.884 provjere polja** uključuju iznose, prisustvo, veze i kontrolna stanja. U [431 pojedinačnom odstupanju](inventar/odstupanja.csv) su i 24 razlike u dvjema alternativnim konvencijama označenim N/A. Od 178 slučajeva FAIL, u 60 je glavni izlaz prošao, a pala je neka od ostalih traženih provjera. [Sažetak za svih 28 ID-jeva](inventar/ishodi_metoda.csv) odvaja uspješan primjer od granica primjene. Među proračunima upisanim neposredno pod ID metode, kod 23 od 28 postoji i najmanje jedan FAIL. Tu su, između ostalog, provjere pogrešnih ulaza, predznaka i jedinica. Preostalih pet su vodni bilansi. Njihov prolaz na zadanim podacima ne otklanja rizik pri nastavljanju sa starim ulazima.

**Zasebna kontrola izvještaja.** Iz sačuvanih CSV datoteka [ponovo su izračunata odstupanja](logovi/ponovna_odstupanja.json), bez pokretanja aplikacije ili uvoza njenih funkcija. Od 3.114.757 brojčanih poređenja izvan granice su 153, od čega je 129 u slučajevima FAIL, a 24 u alternativnim konvencijama N/A. Preostalih 360.127 provjera odnosi se na tekst, uslove ili postojanje izlaza. Tu je 278 odstupanja. Za 764.301 nultu referentnu vrijednost relativno odstupanje je nedefinisano. Svaki od 7.059 sažetaka ima svoj brojčani ili opisni red, broj odstupanja i podudaran prvi neuspjeh kada postoji. Ova provjera potvrđuje dosljednost dokumentacije. Ne daje novu ocjenu modela.

| Vrsta zapisa u PRORACUNI | Ukupno | PASS | FAIL | BLOCKED | NOT RUN | N/A |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Domena | 4 | 0 | 4 | 0 | 0 | 0 |
| Evaluator | 79 | 78 | 1 | 0 | 0 | 0 |
| Jedinice | 108 | 66 | 42 | 0 | 0 | 0 |
| Nastavak | 1.196 | 1.196 | 0 | 0 | 0 | 0 |
| Numerika | 3.416 | 3.330 | 84 | 0 | 0 | 2 |
| Numerika GUI | 453 | 414 | 39 | 0 | 0 | 0 |
| Numerika GUI parovi | 480 | 480 | 0 | 0 | 0 | 0 |
| Numerika lanac | 1.196 | 1.189 | 7 | 0 | 0 | 0 |
| Pomoćni modul | 5 | 5 | 0 | 0 | 0 | 0 |
| Stari modul | 3 | 3 | 0 | 0 | 0 | 0 |
| Tablica | 14 | 13 | 1 | 0 | 0 | 0 |
| Uvoz parova | 105 | 105 | 0 | 0 | 0 | 0 |
| **Ukupno** | 7.059 | 6.879 | 178 | 0 | 0 | 2 |

### Rezultati koje vrijedi ponoviti nakon popravke

**Evapotranspiracija i priprema.** [FAO-56, primjer 17](https://www.fao.org/4/x0490e/x0490e08.htm) za Bangkok daje 5,7161246078 mm/dan odnosno 171,4837382344 mm za april i prolazi na 5,72 i 5,7. Jedino poređenje s tabelom koje je izvan granice je γ = 0,06734878004 prema 0,0674. Razlika 0,00005122 prelazi 0,00005. To je saglasno ranijem zaokruživanju pritiska u izvoru. [G47](GRESKE.md#g47) ostaje evidentiran. Obje varijante Thornthwaitea testirane su odvojeno. Za AHS i ATRAJ provjereno je svih 16 lokacija iz tabele 16, nepoznata stanica i prednost izričito unesenih vrijednosti, 72/72 provjere. Za veoma hladan mjesec četiri empirijske metode daju negativan ET₀ bez upozorenja. Doslovni račun i prihvatljivost za rad su odvojeni. [G18](GRESKE.md#g18).

**Voda.** Za Thornthwaiteov vodni bilans, Palmer, Alley, Dingman i McCabe–Markstrom upoređeni su mjesečni izlazi, stanja tla, snijeg i preneseni višak gdje su uključeni. Provjereno je da početna voda i padavina pokrivaju završnu vodu, stvarnu ET i oticaj. Interni tokovi kao topljenje i direktni dio ukupnog oticaja ulaze u provjeru svojih komponenti samo jednom. Oba Palmerova sloja se prate odvojeno. Za Alley je provjerena eksplicitno opisana varijanta prema disertaciji i dodatnom izvoru. Cjelina [izvornog članka](https://doi.org/10.1029/WR020i008p01137) ostaje nepotvrđena. Linearna osjetljivost za Alley i faktor 0,167 prema 1/6 kod [Dingmana](https://civil.colorado.edu/~balajir/CVEN5333/Lectures/Dingman-Chap7-PET.pdf#page=8) izdvojeni su kao N/A.

**Povezivanje.** U GUI-ju su urađeni svi parovi 8 × 5 na svakoj od tri klime. Bosanski je korišten za kontinentalnu, engleski za suhu, francuski za planinsku. Svaki od 120/120 lanaca nastavlja do q₂₄ i učestalosti manjka. Nezavisna provjera svih koraka daje 480/480 PASS. Različitim klimama su pokrivena sva tri jezika. Za kontrolu istog ulaza na sva tri jezika služe ugrađeni primjeri i glavni tok. Dodatno je provjereno 1.196 slučajeva povezivanja, uključujući manjak, oticaj, zalihu, objavljene izlaze i poređenje metoda. Prošlo je 1.189. U sedam je problem RMSE kod nultog kvantila. Po ponovnom čitanju [sačuvanih lanaca](projekti/lanci.zip) reproducirano je svih 1.196/1.196 iznosa, uključujući problematične slučajeve. Uvezeni i izračunati parovi za statistike slažu se u 105/105 poređenja.

**Rangiranje i raspodjele.** [Matrica 36 kombinacija](inventar/provjere_ucestalosti.csv) sadrži šest silaznih rangiranja i šest raspodjela. Weibullovo rangiranje određuje položaje. Weibullova raspodjela je drugi izbor, model kvantila. Za februar i 10 godina svih 36 je izabrano u programu na sva tri jezika, uz 108/108 provjerenih izračuna i q₂₄ za 28 i 29 dana. Na strogo pozitivnom 30-godišnjem nizu prošlo je 2.160/2.160 za mjesece 1–12 i periode 2, 5, 10, 20 i 30 godina, uključujući 720/720 nelinearnih prilagodbi. Provjereni su i 1, 31, N i N+1 godina te nepotpuni mjeseci. Rezultat na uzorku s malo godina nije opšta tvrdnja o statističkoj pouzdanosti tako kratkog niza.

**Dvostruka provjera nelinearnih prilagodbi.** Za 848 od 960 scenarija gama i Weibullove raspodjele postoje različite pozitivne tačke i uslovi za nezavisnu optimizaciju. Za preostalih 112 vrijedi kontrola rubnog slučaja iz glavnog skupa, 110 PASS i 2 FAIL. Kod [osam nula i dvije pozitivne vrijednosti](podaci/ucestalost/mnogo_nula.csv) California ostavlja samo jednu unutrašnju poziciju. Za T = 2 nulti kvantil je ispravan, a program za obje raspodjele daje RMSE 0 iako nema dovoljno tačaka za provjeru prilagodbe. [Drugi postupak](reference/nezavisna_prilagodba.py) iz samih ulaznih nizova računa s 42 značajne cifre bez SciPy-ja. [Parametri, intervali i ostaci](reference/prilagodbe.csv) dokumentuju 424 prilagodbe po raspodjeli. Za obje referentne metode unutar unaprijed zadane tolerancije slažu se kvantil, RMSE i suma kvadrata odstupanja u svih 848 slučajeva. [Poređenje s aplikacijom](inventar/prilagodbe.csv) daje 842/848 podudarna kvantila i 830/848 podudarnih vrijednosti RMSE. U šest slučajeva bez konvergencije pogrešna su oba iznosa. U još 12 s nulama je pogrešan samo RMSE. Brojevi su provjera ranije ocjene istih ID-jeva, bez dodatnog brojanja u matrici. [Izvori i pretpostavke](reference/IZVORI.md).

- Na [ekstremnom nizu](podaci/ucestalost/ekstrem.csv) od 29 jedinica i jedne vrijednosti 1.200 svih šest rangiranja u kombinaciji s Weibullovom raspodjelom završilo je bez uspješne konvergencije. Za Weibullovo rangiranje i T = 20 na [ekranu](snimci/repovi_ba/weibull_normal-ekstrem-rezultat.png) je **20,9109 mm/mjesec**. Program je sačuvao 20,910926359889427. Dva nezavisna proračuna po istom kriteriju daju 16,49914516 i 16,49914478. Odstupanje programa je oko **26,74 %**. To mijenja i q₂₄ za avgust sa 0,06160 na 0,07807 L/s/ha. Zaustavljanje poslije 200 evaluacija mora biti jasno prikazano i dalji rad s takvim rezultatom zaustavljen. [G10](GRESKE.md#g10).
- U preostalih 47 od 53 pada rubne serije traženi kvantil pripada masi u nuli. Za pet nula i pet pozitivnih vrijednosti, T = 2 i normalnu raspodjelu s Weibullovim rangiranjem, kvantil 0 ima smisla. Za prilagodbu pozitivnog dijela RMSE je 0,06328697 mm, a prikazano je 0. Ako prilagodba nije urađena, tu treba stajati jasna napomena. [G11](GRESKE.md#g11).
- Kombinacija učestalosti sa sedam izvedenih veličina po svih šest rangiranja pogrešno daje mm/mjesec i za stanja u mm i za protok u L/s/ha. Prošlo je 66/108 provjera jedinice. [G12](GRESKE.md#g12). Neispravni vlastiti rangovi stalne ili obrnute vjerovatnoće također su dali procjenu. Za T = 5 obrnuti smjer daje 12,24665 umjesto 47,75335 za ispravno rastuće vjerovatnoće u silazno poredanom uzorku. [G80](GRESKE.md#g80).

**Zašto nema probnog mjeseca.** U dva različita projekta po jeziku otvoren je [aktivni editor iz projekta](uzorak/snimci/uzorak_ba/mliniste-aktivni-editor.png). Ni u jednom od šest pokušaja nije bilo ponuđenih mjeseci. U istom postupku je nakon zatvaranja projekta testni program direktno otvorio [stariju komponentu s uključenim komandama](uzorak/snimci/uzorak_ba/mliniste-08.png) i iste ulaze. Prepoznala je avgust 2000. za Mlinište i svih dvanaest mjeseci drugog primjera, po 13 uzoraka za svaki jezik. Sva [39/39 probna iznosa](uzorak/inventar/uzorak.csv) se slažu sa zasebnim računom. Za [februar 2000.](uzorak/snimci/uzorak_fr/godina-02.png) i 3 mm dobijeno je 0,01197318 L/s/ha za 29 dana. U zasebnom testu starog polja za formule 2 + 3 × 4 daje 14, a kasniji tekstualni unos poništava staro stablo formule. U [dopunskoj matrici](uzorak/MATRICA_TESTOVA.csv) odvojeno je 6 PASS i 6 FAIL iz projekta te 48/48 uspješnih provjera izdvojenih komponenti. Te komponente nisu komande u aktivnom meniju. [G53](GRESKE.md#g53).

**Hidromodul.** Mlinište, 34 mm i 31 dan, daje 0,126941457586619 L/s/ha odnosno 0,127. Sa 24,192 / 25,056 / 25,920 / 26,784 mm tokom 28 / 29 / 30 / 31 dana dobijeno je 0,1 L/s/ha u sva četiri slučaja. Nula, negativan mjesečni manjak i nulto vrijeme rada provjereni su zasebno. Dnevni obračun prihvata negativnu dubinu i rad duži od 24 sata. [G16](GRESKE.md#g16).

**Poređenja.** Za dnevne nizove [1, 2, 3] i [1, 1, 4] ispravno se dobiju MBE = 0, MAE = 2/3 i RMSE = √(2/3) u mm/dan te R² = 0,75. Uz predznak referenca minus procjena, za razlike 1, 1 i 2 je MBE = 4/3. Po doslovnoj jednačini 39 rezultat sd² je **11**, a centrirana uzoračka varijansa **1/3**. Prije izmjene potrebno je razjasniti koja je mjera predviđena. U direktnom obračunu dvostruki mjesec može ući dvaput. Interaktivni unos takav mjesec odbija. [G45](GRESKE.md#g45). Direktni evaluator ima 78/79 PASS. Neparni korijen od −8 javlja grešku domene. [G46](GRESKE.md#g46).

## 6. Jezici i čitljivost

| Provjera | BA | EN | FR |
|---|---:|---:|---:|
| Prozori, osnovno | 25/26 | 25/26 | 25/26 |
| Prozori uključujući dodatne provjere | 6/26 | 6/26 | 6/26 |
| Komande | 52/77 | 52/77 | 52/77 |
| Tekst vezane kontrole odgovara rječniku | 129/129 | 129/129 | 129/129 |
| Lokalizovana jedinica u katalogu | 38/74 | 74/74 | 38/74 |
| Lokalizovano zaglavlje u izvozu | 1/28 | 28/28 | 1/28 |
| Glavni naslov u cijelosti vidljiv u Calcu | 1/28 | 1/28 | 1/28 |
| Prikaz i položaj | 174/261 | 173/261 | 170/261 |

Od 77 komandi po jeziku 65 su dugmad ili polja s kvačicom, a 12 su menijske akcije. Zbirno su prošle 123/195 i 33/36. [Vezani tekstovi](inventar/tekst_kontrola.csv) koriste 110 različitih ključeva. Za preostale ključeve [strukturna provjera](inventar/rjecnik.csv) sama ne potvrđuje ispravnost prijevoda na ekranu. Posebno se čuvaju [svojstva kontrola](inventar/kontrole_gui.csv), [opcije](inventar/opcije.csv), [sistemska dugmad](inventar/sistemska_dugmad.csv), [jedinice](inventar/lokalizacija_kataloga.csv) i [zaglavlja izvoza](inventar/naslovi_izvoza.csv).

[PREVODI.csv](PREVODI.csv) sadrži **153 konkretna nalaza**. Jedno mjesto može pogađati više jezika. To nije broj neprevedenih ključeva od 521. Kod mjesta s greškom dati su prikazani tekst po jeziku, razlog, prijedlog i snimak. Stručni identifikatori, nazivi autora i simboli mogu biti isti na tri jezika. Riječ `otherwise` je konstanta u sintaksi uslova i zbog toga se ne broji kao neprevedena komanda. Pogrešna fizička jedinica ima veći prioritet od engleskog nastavka inače ispravne jedinice.

- U ciklusu ba → en → fr → ba praćeni su započeti unosi, formula, kontrole, odabir i rezultat, pomoć i broj događaja. Grupa `LIVE-` ima 126/141 PASS. Stara poruka i sažetak mogu ostati na prethodnom jeziku, a dio prikazanog korisničkog teksta može se prevesti kao komanda. [G55](GRESKE.md#g55), [G77](GRESKE.md#g77).
- Decimalni zarez i tačka za 1234,25 dali su isti sačuvani broj i isti q₂₄, 4,608161589008363 L/s/ha. Vrlo mala vrijednost je ostala pozitivna, a stvarna nula je ostala nula. Testirani različiti razdjelnici hiljada doveli su do upozorenja. Za ponovni unos praktično je izostaviti grupisanje.
- Provjereni su dijakritika, akcenti, Φ, ET₀, q₂₄, m², °C i L/s/ha. Mogućnost prikaza znaka ne osigurava ispravan kontekst. Među stvarnim problemima su `Tooltip` u opisima, sirovi programski izuzeci, `mm/month` u BA i FR i kratice `wind_he…` i `snow_te…`. [G58](GRESKE.md#g58), [G60](GRESKE.md#g60), [G63](GRESKE.md#g63) i [G79](GRESKE.md#g79).

### Stvarna radna površina i skaliranje

Isti niz od 29 stanja na tri jezika čini 87 provjera po kombinaciji. Prva vrijednost je broj prolaza, u zagradi broj stanja s najmanje jednim nedostupnim centrom dugmeta. Broj u zagradi je podskup padova. Prozor može preći donju granicu i kada je dugme još dostupno.

| Rezolucija | 100 % | 125 % | 150 % |
|---|---:|---:|---:|
| 1280 × 720 | 69/87 (12) | 49/87 (12) | 12/87 (33) |
| 1366 × 768 | 72/87 (0) | 45/87 (12) | 27/87 (33) |
| 1920 × 1080 | 87/87 (0) | 87/87 (0) | 69/87 (12) |

Test koristi zasebne Xvfb ekrane, mjerilo Qt-a, stvarni omjer piksela, raspoloživu geometriju, X11 okvir i položaje kontrola. [Rezultati za 783 stanja](inventar/prikaz.csv) pokazuju da je u 114 slučajeva centar komande izvan radne površine. Za probu se najbolje pokazala rezolucija **1920 × 1080 pri 100 % ili 125 %**. Poseban skup promjena veličine, minimalnog prikaza i dvoklika na naslov ima 202 PASS, 32 FAIL i 18 N/A od 252. Na najmanjoj veličini WebEngine može dobiti visinu nula. [G34](GRESKE.md#g34), [G35](GRESKE.md#g35), [G78](GRESKE.md#g78).

**Ista datoteka u različitim mapama.** Pri 1366 × 768 i 125 % širina naziva utiče na raspored. [Kratka putanja](putanje/snimci/putanja_1_ba/kratko.png) od 74 znaka zadržala je sve centre dugmadi na ekranu u 6/6 proba. Za dvije putanje od po 163 znaka s 90 slova i ili W vidljivi su različiti dijelovi prozora. U prvom bosanskom paru X11 izmjerio je širine 1.576 i 3.163 piksela. Sa širom putanjom i s [primjerom više ugniježđenih mapa](putanje/snimci/putanja_1_ba/projekat.png) izvan ekrana ostala su cijela dugmad Sačuvaj i otvori i Odustani u 12/12 proba. [Kopija kompletnog sadržaja Qt-a](putanje/snimci/putanja_1_ba/projekat-raspored.png) crvenom linijom prikazuje desni rub ekrana. Dio slike desno od linije korisnik nije vidio. Ovo objašnjava zašto je važna i širina slučajno generisane putanje pri usporedbi mjerenja blizu granice ekrana.

U prvim pokušajima kretanje tipkama iz pregleda ostajalo je u tabeli ili njenim listama i nakon više desetina koraka. Kada je fokus mišem postavljen na donju traku, dva pritiska na Tab i Enter otvorila su projekat u 6/6 pokušaja s dugom putanjom. U šest knjiga provjereno je 11.232/11.232 polja iz CSV-a, najveća razlika 0. Praktičnije je za uvoz odabrati kopiju iz mape s kratkom putanjom. [Mjerenja za dva prolaza na sva tri jezika](putanje/inventar/putanje.csv) i [zasebna matrica s 12 PASS i 18 FAIL](putanje/MATRICA_TESTOVA.csv) dopunjuju G35. Ne pribrajaju se glavnoj matrici.

Na dva ekrana po tri jezika X11 naredba Enter obrisala je testni projekat s potvrdom iza spiska u **6/6 proba na Openboxu**. Na i3 ista potvrda bila je vidljiva u **6/6 proba**. Razlika je u položaju prozora. Tekst potvrde izostavlja naziv projekta. Esc odustaje. [Poredak prozora i stvarno brisanje](inventar/potvrde.csv) · [označena lokacija](snimci/oznake/POT-ba-enter.png).

Glavni krug ima **6.030 izvornih PNG**. Vizuelno je pregledano 6.030/6.030, od toga 4.138 kroz dopunski pregled rasporeda na umanjenim listovima. Samo snimljeno je 0. Jednake slike vezane su istim SHA-256. Svaki osnovni ekran i bitno stanje pregledani su uz podatke o geometriji i sadržaju kontrola. Kritični detalji i grafikoni imaju zaseban pregled. Umanjeni listovi služe pregledu rasporeda i vidljivosti. Ne omogućavaju čitanje svakog sitnog slova na svakom ponovljenom snimku. [Popis pregleda i kontrolni zbirovi](inventar/vizuelni_pregled.csv).

Izdvojeno je **629 označenih kopija** uz originalne slike, koordinatu i razlog. [Osnovne oznake](inventar/oznake.csv) · [Dodatne lokacije](inventar/oznake_dodatne.csv) · [Potvrde](inventar/oznake_potvrde.csv) · [Grafikoni](inventar/oznake_grafikona.csv) · [Zaglavlja](inventar/oznake_naslova.csv). Snimci iz drugih krugova ne preuzimaju ručnu ocjenu prvoga.

[Tehnička kontrola snimaka](logovi/struktura_snimaka.json) provjerava blokove i kontrolne zbirove PNG datoteka te početne i završne oznake JPEG datoteka. Obuhvaćeni su glavni snimci, ponavljanja i dopunski postupci, bez izdvojenih prekinutih pokušaja. Ovo je dodatna kontrola cjelovitosti. U broj vizuelno pregledanih stanja ulaze samo stvarno pregledani snimci.

## 7. Rezultati, izvoz i oporavak

**Podaci na disku i informacije na ekranu.** Provjereno je 1.245/1.245 nastalih redovnih JSON datoteka i odvojeno popisano 48 zapisa iz kontrolisanih oštećenja. [Svi zapisi](inventar/svi_zapisi.csv). U 96 [tabela iz Qt-a](inventar/tabele.csv) upoređena su 15.822 prikazana polja. Numerička vrijednost, red i uobičajeno zaokruživanje tih polja odgovaraju zapisu. Na proširenim primjerima s prazninama postoje izuzeci. [G19](GRESKE.md#g19).

U pregledu je bilo 0/96 potpunih formula, 0/96 vidljivih otisaka revizije, 0/96 eksplicitno obilježenih izvornih perioda, 0/96 prikaza svih korištenih numeričkih ulaza u kolonama, 0/9 primjenjivih identifikatora prethodnog koraka i 0/21 potpunih tabela rangova. Datumi u prikazanim redovima nisu dovoljan dokaz početka izvornog perioda agregata. [Šta korisnik vidi](inventar/vidljivost.csv) i [G29](GRESKE.md#g29). U šest brzih izvršenja q₂₄ dobijeno je šest datoteka i samo dvije različite oznake u historiji. Samo vrijeme sa sekundama nije pouzdan identifikator. [G28](GRESKE.md#g28).

**Odvojena proba s vlastitom metodom.** U novim kopijama na sva tri jezika iznova su kroz GUI kreirani Xqa, Kqa i QAET. Za osam uzastopnih proračuna po jeziku nastale su [24 zasebne datoteke](inventar/brza_serija.csv) s po četiri provjerena broja. Pod istom sekundom i imenom više ih se u historiji prikazuje jednako. Vidljivo je [5 različitih natpisa na bosanskom](ponavljanje/srclet_20261212_224637_qaet/snimci/vlastite_ba/iste-oznake.png), [6 na engleskom](ponavljanje/srclet_20261212_224637_qaet/snimci/vlastite_en/iste-oznake.png) i [6 na francuskom](ponavljanje/srclet_20261212_224637_qaet/snimci/vlastite_fr/iste-oznake.png). Vrijeme je stvarno. U glavnom krugu jednaki natpisi QAET su se pojavili na BA i EN. Nalaz na FR iz ove dodatne brze serije evidentiran je u razlikama krugova. U broj testova glavnog kruga nije dodano novo ponavljanje.

### Šta dokazuje izvoz

| Nivo | Rezultat |
|---|---|
| [Detaljna provjera četiri formata](inventar/izvozi.csv) | 708/708 datoteka, 102.975 polja i 41.628 numeričkih vrijednosti |
| [Završni popis sadržaja](inventar/svi_izvozi.csv) | 848 izvještaja, od toga 226 XLSX, 250 CSV, 192 TSV i 180 TXT, plus 93 primjera CSV |
| Ponovo pročitane tabele rezultata | 174.531 polje, od toga 69.951 broj |
| Ponovo pročitani podaci grafikona | 16.553 polja, od toga 11.286 brojeva |
| [Posebna provjera grafikona](inventar/grafikoni.csv) | 195/195 ispravnih veza i raspona. U 15 od 18 zasebnih provjera oznake ose nedostaje jedinica. |
| Otvaranje u LibreOffice Calcu | 84/84 knjige za naslove i 27/27 za odabrane prikaze grafikona. Grupe se preklapaju. |
| [Vizuelna ocjena u Calcu](inventar/ocjena_grafikona.csv) | 12/27 PASS. U 15 ima propusta u jedinici, rasponu ili načinu crtanja. |

**Dodatna provjera svih radnih knjiga.** Iz arhiva su pročitani [svih 226 grafikona](inventar/knjige.csv) i izvorni rezultati. Potvrđeni su odnosi radne knjige, listova, crteža i grafikona te 626 raspona za 313 serija. Riječ je o 145 linijskih, 63 raspršena i 18 stubičastih grafikona. Mjeseci, redoslijed i procenti provjereni su prema sačuvanim podacima. Šest očekivanih praznina u B2 odgovara nepoznatom prvom ulazu D ili es na sva tri jezika. U tim ćelijama nema brojčane nule i u XML-u je zadan prekid linije. U 163 knjige oznake kategorija su tekstualne ćelije na koje upućuje `numRef`. U Microsoft Excelu preostaje provjeriti prikaz tih kategorija i mjeseci. Provjera veza, ćelija i raspona ne potvrđuje ispravnost fizičke jedinice ili izgleda. [Provjera na lokalnoj kopiji](testovi/veze_knjiga.py) radi i na priloženim ZIP datotekama.

**Puni tekst u ćeliji i čitljiv prikaz** provjereni su zasebno. Puni sadržaj svakog zaglavlja očitan je u sve 84 knjige. U izvornoj širini kolone samo su 3 od 84 naslova u cijelosti vidljiva, sva tri za R². Dugme filtera kod sd² zaklanja eksponent jedinice, a kod pritiska pare cijeli dio s kPa. Kolonu je moguće proširiti. [Bosanski](snimci/listovi/celije_ba.jpg) · [engleski](snimci/listovi/celije_en.jpg) · [francuski](snimci/listovi/celije_fr.jpg) · [označena polja](inventar/oznake_naslova.csv) · [G85](GRESKE.md#g85).

Prvi pregled je podskup završne provjere. U broju fizičkih datoteka je i 18 namjerno pogrešno usmjerenih izlaza s nastavkom `.dokaz`. Razvrstani su prema stvarnom sadržaju. Izvoz bez nastavka, otkazivanje, pogrešan nastavak, potvrda zamjene i pravo pisanja imaju zasebne ID-jeve. Jedna datoteka nazvana kao PDF je zapravo tabulatorski tekst. [G43](GRESKE.md#g43). Kad prvi red nema međurezultat, tabela može sakriti njegovu kolonu. Ako nedostaje kasniji red, `KeyError` može zaustaviti sva četiri formata na sva tri jezika. Tu je nastalo 12 BLOCKED. [G19](GRESKE.md#g19).

**Vjerna kopija izlaza može i dalje biti pogrešna za korisnika.** Nezavisni čitač CSV-a i XML-a provjerava redove, kolone, vrijednosti, datume i tipove. Ako je izvorni JSON već pogrešan, istovjetna radna knjiga zadržava tu grešku. [Pogrešna jedinica q₂₄](snimci/oznake/GLED-ba-jedinice-q24.png) i [zaglađena linija zalihe iznad 100](snimci/oznake/GLED-ba-metode-mccabe2007.png) pokazuju različite probleme. U drugom slučaju izvorne tačke su ispravne. Dio prikaza vjerovatnoće ide do 120 %. [G49](GRESKE.md#g49), [G50](GRESKE.md#g50) i [G51](GRESKE.md#g51).

### Prekid, oštećenje i gubitak

- Prilikom pokušaja zamjene datoteka provjereno je šta je ostalo na disku. Izvoz rezultata može prepisati `inputs.json`, `data.json` i vlastiti zapis, a primjer iz kataloga može zamijeniti `data.xlsx` i `data.json`. Oštećenja su izazvana isključivo na za to pripremljenim kopijama. [G07](GRESKE.md#g07) i [G70](GRESKE.md#g70).
- Oštećen roditeljski rezultat može nestati sa spiska, a preostali rezultat dobiti pogrešno tumačenje izvora. Izmijenjen broj 8877,123 uz stari otisak i izmijenjenu formulu ostaje dostupan za izvoz. [G08](GRESKE.md#g08) i [G09](GRESKE.md#g09).
- Simulacija greške pisanja je integracijska provjera. Pri kontrolisanom izuzetku djelimični zapis je uklonjen. Pri stvarnom prekidu procesa signalom SIGKILL, nakon prvog od četiri rezultata ostao je jedan nepotpuni lanac. Ponovno izvršavanje dalo je ukupno pet zapisa. [G21](GRESKE.md#g21).
- Zaštita datoteka od pisanja i nečitljivi katalozi provjeravani su u zasebnim procesima. Neobrađena greška pri brisanju iz kataloga i otvaranje skraćenog JSON-a mogu prekinuti aplikaciju. [G20](GRESKE.md#g20) i [G73](GRESKE.md#g73). Nije punjen stvarni disk.

### Opterećenje i vrijeme

[24 ciklusa](logovi/ciklusi_vrijeme.csv) obuhvatila su otvaranje, proračun, izvoz i zatvaranje uz promjenu projekta i jezika. Testirani su dvoklik i višestruki katalozi. U zasebnoj seriji od 24 otvaranja broj instanci porastao je s 2 na 26, a rezidentna memorija procesa s 147,93 na 268,11 MiB. [G42](GRESKE.md#g42). To ukazuje na zadržavanje zatvorenih objekata. Za prognozu potrošnje nakon višednevnog rada trebalo bi dodatno mjerenje.

U glavnom krugu te ponavljanjima R1, R2 i R5 obavljeno je ukupno **96 otvaranja i zatvaranja projekata**. Poslije svakog zatvaranja preostao je jedan vidljiv prozor i isti broj Qt objekata najvišeg nivoa, uključujući skrivene. Drugačije se ponašao katalog. U zasebnim testovima s po 24 otvaranja na [bosanskom](logovi/katalozi_ba_instance.csv) i po osam na [engleskom](logovi/katalozi_en_instance.csv) i [francuskom](logovi/katalozi_fr_instance.csv) svako od 160 zatvaranja ostavilo je po još jednu [skrivenu instancu](inventar/instance.csv). U četiri bosanske serije razlika nakon 24 otvaranja bila je od 120,15 do 120,19 MiB po procesu.

Za male projekte u glavnom krugu medijan otvaranja je 0,388 s, osvježavanja 0,074 s i obračuna sa snimanjem 0,059 s. Za 95 % od 24 mjerenja pragovi su redom 0,453 s, 0,109 s i 0,080 s, zaokruženo na milisekundu. U [pregledu po krugovima](inventar/odziv.csv) P95 je 23. od 24 trajanja složena od najkraćeg ka najdužem. Za manje od 20 mjerenja po radnji to polje ostaje prazno. U vrijeme ulaze i obrada događaja i čekanja u testu.

Na [1.200 mjeseci](logovi/stoljece_vrijeme.csv) izmjerena su sljedeća vremena u osnovnom krugu. Mjerenja zavise od opterećenja računara.

| Radnja | Vrijeme u sekundama | Najduži razmak između događaja Qt-a u sekundama |
|---|---:|---:|
| Pokretanje GUI-ja iz pripremljenog okruženja | 0,721 | — |
| Pregled uvoza | 0,387 | 0,120 |
| Sačuvaj i otvori | 2,613 | 2,532 |
| Ponovno otvaranje | 1,509 | 1,253 |
| Osvježavanje metoda | 1,086 | 0,947 |
| Izračunaj i sačuvaj | 2,558 | 2,545 |
| CSV | 0,405 | 0,067 |
| XLSX | 3,967 | 3,571 |

Vršni RSS mjerenog procesa je 286,56 MiB. Pauza od 3,57 s pri XLSX izvozu može korisniku izgledati kao zamrzavanje. Mjera ne obuhvata memoriju svih pomoćnih procesa WebEnginea. Vrijeme računanja stogodišnjeg niza u R1 iznosilo je 7,245 s. Uz dodatno praćenje redova koda u R2 i R5 izmjereno je 9,349 i 6,398 s. Različito opterećenje i praćenje onemogućavaju da se cijela razlika pripiše programu.

## 8. Okruženje, izolacija i ponavljanje

Testni sistem je Fedora Linux 44 x86_64, X11, matični ekran 2560 × 1440, CPython 3.14.10, PyQt6 6.12.1, Qt 6.12.0, PyQt6-WebEngine 6.140.1 s Qt WebEngine 6.140.0, pandas 3.1.1, SciPy 1.18.1 i LibreOffice 26.2.7.3. [Okruženje](logovi/okruzenje.json) i [tačne verzije](testovi/okruzenje.txt). Program je radio u stvarnoj petlji događaja Qt-a na X11. Pomoćni prikaz za izradu listova sa umanjenim snimcima ne računa se kao korisnički test.

**Izolacija.** Prije pokretanja aplikacije i postojećih testova napravljena je fizički odvojena kopija samo potrebnih datoteka. U testnu kopiju nisu preuzeti prethodni QA rezultati, privatni projekti, `.git` ni stari virtualni direktoriji. Radni direktorij je korijen tekuće kopije, `projects/` u početku prazan i profil odvojen. Provjereni su sadržaj, nezavisni inode, moduli, putanja postavki i projekta. [Dnevnik kopija](logovi/kopije.jsonl) i [primjer porijekla modula](logovi/tok_ba_moduli.json). Svaka grupa koja mijenja katalog počinje iz nove kopije. Dva procesa u testu nastavka dijele samo isti pripremljeni projekat i testni profil.

**Pokretač.** Pokretanje `./run.sh` sa instalacijom trajalo je 53,674 s. Ponovno pokretanje bez interneta trajalo je 1,034 s. Oba su pokazala prozor i uredno završila. Prva instalacija je razriješila dostupne verzije iz `requirements.txt`, uključujući Qt 6.12.1 i pandas 3.1.2. Korisnički i brojčani testovi koristili su prethodno navedeno zabilježeno okruženje. [Dnevnik pokretača](izdanje/logovi/pokretac.log). Windows i Microsoft Excel nisu bili dostupni. `run.bat` je pregledan i ima BLOCKED za stvarno pokretanje. Rezultat s Calca ne prenosi se automatski na Excel.

**Postojeći testovi.** Naredba `python -m unittest discover -s tests -v` daje 16/17, nula neuspjelih tvrdnji, jednu grešku i nula preskočenih, izlazni kod 1, na [početku](logovi/pocetak.log) i [kraju](logovi/kraj.log). `test_legacy_two_header_sheet` očekuje `projects/project_test/data.json`. Privatni projekti nisu preuzeti. Prolaz testa koji samo obilazi postojeće projekte u praznom direktoriju nije dokaz otvaranja stvarnih privatnih projekata. U zasebnim kopijama sa [sintetičkom ulaznom knjigom](podaci/projekt_legacy/data.xlsx) i zapisom po starom formatu, svih 17/17 prolazi bez preskakanja i s izlazom 0 [prvi put](logovi/sinteticni.log) i [na kraju](logovi/kraj_sinteticni.log). [G48](GRESKE.md#g48) je problem samostalnosti postojećih testova.

**Granice GUI provjere.** Kontrole su prolazile kroz menije, QTest klikove, unos, Tab i Shift+Tab, Enter, Esc, dvoklik, skrolanje, stvarne odabire datoteka i modalne potvrde. X11 provjere pokrivaju položaj, fokus, klikove i događaje koje slanje direktno Qt objektu može zaobići. Stvarni prikaz, izračun računskog modula, ručno pripremljeno oštećenje, simulacija i pregled koda imaju odvojene vrste provjere. Tri jezička pokretanja uključuju i odabrani početni jezik postavljen u testnoj kopiji. Promjena preko pravih postavki provjerena je zasebno. Nije pretpostavljeno da se svaka moguća kombinacija veličine, redoslijeda grešaka, okruženja i opcija može iscrpiti.

**Kod u odnosu na dostupne kontrole.** Pregledano je 80 izvornih datoteka, 29 je učitano pri pokretanju, 2 naknadno, a 49 nije zabilježeno tokom praćenih putanja. [Izvori](inventar/izvori.csv) i [aktivnost](inventar/aktivnost.csv). Stari prozori za izdvojene grupe metoda, FormulaField i raniji postupak računanja iz panela rezultata ne predstavljaju dodatne dostupne korisničke komande. Aktivni projekat stvara MonthlyCalculations sa results_only=True. Uzorci za odabir probnog mjeseca stižu iz skrivenog puta. Postojeći katalog otvara editor bez njih.

U spojenom tragu procesa zabilježeni su redovi za 363/373 [konstrukcija i vezivanja kontrola](inventar/trag_kontrole.csv), 100/103 [veza i prečica](inventar/trag_veze.csv) i 116/125 [mogućih poruka i izuzetaka](inventar/trag_poruke.csv). To su pozivi iz analize koda, uključujući ugniježđene pozive na istom redu. Izvršenje reda ne garantuje da korisnik vidi poruku. [Razlozi i ograničenja za pozive izvan traga](inventar/izvan_traga.csv). Nema nepovezanih stavki u [kontrolisanom inventaru aktivnog toka](inventar/pokrivenost.json).

Pri dodatnoj provjeri je svih 18 izravnih provjera starijih rutina, neispravnih podataka i simulacije konflikta prošlo. U programu se brojčano prekoračenje pri kvadriranju 10²⁰⁰ odbija i kasnija ispravka na 3,5 daje 12,25. Potpuno prazan katalog pravilno zaustavlja račun. Ciklična veza u historiji je prepoznata, ali 15 osnovnih metoda je ostalo dostupno, uz upozorenje na drugoj kartici [G08](GRESKE.md#g08).

**Dopuna provjere poruka.** [Kontrola traga](testovi/provjeri_trag.py) poredi [osnovne dnevnike](izdanje/dnevnici.zip) s inventarom. Za preostalih deset stavki konstrukcije i vezivanja kontrola, tri veze i devet mogućih poruka ili izuzetaka postoje [zasebni tragovi](inventar/trag_dodatni.csv). Time je zabilježen odgovarajući red za 373/373, 103/103 i 125/125 stavki iz tog popisa. U dvije grane editora ušlo se iz menija nakon namjernog oštećenja kopije. Ostale su zahtijevale direktnu probu starijih komponenti. Obuhvat redova ne mjeri broj svih mogućih tekstova poruke ili sve vrste grešaka u sistemu.

U [dodatnoj matrici](poruke/prvi/MATRICA_TESTOVA.csv) za poruke je 24/30 PASS i šest FAIL, s istim ocjenama u [drugom prolazu](poruke/ponovo/MATRICA_TESTOVA.csv). Iz menija je prošlo 9/12. U kopiji s razmakom umjesto prikaza q₂₄ sačuvani računski izraz nije iskorišten za tihi obračun. Korisnik je vidio [Nedostaje](poruke/prvi/snimci/poruke_rub_ba/prazno.png), Missing ili Manquant. Bez biblioteke za čitanje izraza dobio je [ReferenceError](poruke/prvi/snimci/poruke_rub_fr/objasnjenje.png) na sva tri jezika. Po vraćanju izvornih datoteka 5 + 7 je ponovo dalo 12. [G75](GRESKE.md#g75).

U zasebno otvorenom starijem panelu prošlo je 15/18. Nakon greške pisanja i vraćanja ovlasti u svakom je pokušaju nastao ispravan rezultat za Mlinište. [Stara greška](poruke/prvi/snimci/poruke_rub_en/status.png) ostaje vidljiva iznad novog rezultata. Ako se taj panel ponovo uključi, po uspješnom upisu treba obrisati staru poruku i provjeriti red u historiji. To je dodatni integracijski nalaz izvan aktivnih korisničkih komandi. [Pregled šest mjesta i prijedlozi za tri jezika](poruke/PREVODI.csv) uključuje i objašnjenje zašto je korisno precizirati već prevedenu riječ. Ova dopuna je odvojena od 153 nalaza u glavnoj tabeli i ne povećava zbir glavne matrice.

### Ponovljivost i uklonjene greške QA postupka

- Očekivani bilans je prvobitno računao neke male ostatke kao razliku dvije ukupne količine. Izravna provjera vanjskih tokova i posebno izdvajanje nula otklonili su 71 lažnu razliku u očekivanjima. Primarno poređenje i pogođeni lanci ponovljeni su uz iste tolerancije. Problem s prikazanom vrijednošću RMSE ostaje i na jednostavnom ulaznom nizu s nulama.
- Calc je u prvom pokušaju vratio tekst zaglavlja u međuspremnik prije nego što je iscrtana tabela na 10 od 84 slike. Ti prvi pokušaji ostaju u direktorijima `naslovi_prvi_*`. [Ponovljena provjera svih 84 zaglavlja](inventar/obnova_naslova.csv) čeka i ćeliju i stvarno vidljiv sadržaj. Poređenje potvrđuje iste tekstove i 84/84 iscrtane tabele. Za ocjenu naslova koriste se novi dokazi.
- Prolazna X11 geometrija u jednom ponavljanju dala je pet mjerenja s okvirom širine jedan piksel. Ta mjerenja su isključena iz potvrđivanja, uz naknadno mjerenje stabilnog okvira. Stvarni problemi s prikazom ostaju. Za ponovljene slike grafikona koristi se samo podudaranje piksela odgovarajućeg područja. [Usporedba grafikona](inventar/poredenje_grafikona.csv). U R2 je Calc za francuski McCabe–Markstrom iz glavnog toka još pokazivao prvi list. Taj pokušaj ostaje izdvojen. [Kontrolno otvaranje na kopiji iste radne knjige](ponavljanje/kontrola_lista_R2/snimci/kalk/tok-fr-mccabe2007-graf.png) je potvrdilo prelazak ćelije A1 s Année na Mois i isti otisak grafikona kao u glavnom krugu. Pokretač sada provjerava oba zaglavlja i prikaz prije snimanja. U R5 je [prikaz gama raspodjele na bosanskom](ponavljanje/srclet_20261212_210430_854175/snimci/kalk/raspodjele-ba-weibull_normal-gamma-graf.png) imao različite piksele u odnosu na [prvi snimak](snimci/kalk/raspodjele-ba-weibull_normal-gamma-graf.png). Zaseban vizuelni pregled oba snimka potvrđuje isti naslov, tačke i raspon do 120 %. XML listova i grafikona u knjigama bio je identičan, a razlikovala su se samo svojstva dokumenta. To poređenje ostaje izvan broja automatski podudarnih slika.
- Pri ponavljanju je ispravljen put do primjerka README-a u dokumentaciji referenci. Nakon prekida roditeljskog procesa ranija testna skripta je mogla preklopiti dvije grupe. Dodano je zaključavanje i za potproces, provjera identiteta i nova izvedba pogođenih grupa. [Kontrola nastavka](izdanje/logovi/prekid_paketa.log) uključuje namjerno prekinutog pokretača i provjeru nastavka u kopiji. Neuspjeli pokušaji izgradnje ili prekidi same skripte ne proglašavaju se padom aplikacije.

- Kod prve izvedbe R1 završni sažetak QA programa je uključenjem ranije privremene blokade pokazao 14 umjesto 13 blokada. U završnoj matrici ta blokada je već bila uklonjena. Kontrola sada čeka završetak provjere integriteta i uklanjanje starih blokada. [Namjerni kvar u kopiji i ponovni nastavak](logovi/kontrola_sazetka.jsonl) potvrdili su saglasnost sva tri zbira na 14.025 jedinstvenih provjera. Izvorni pokušaji se čuvaju zasebno.

Za **1.283/1.283** neuspjelih i blokiranih provjera osim nedostupne platforme postoji ponavljanje, uz isti ishod barem jednom za **1.283/1.283**. Kolizija oznaka zavisi od brzine i sekunde upisa. Namjenska brza serija ima zaseban dokaz. Ponovo je izveden korisnički postupak ili direktan numerički slučaj. Kod prijedloga prevoda upoređen je ponovo prikupljeni dokaz uz isti stručni kriterij. Za grafikone je jednako 79/81 poređenih područja. Kod zaglavlja se poklapa 247/252 uzoraka. Različiti ili prerano snimljeni prikazi nisu preuzeli vizuelnu ocjenu prvog kruga. [Pregled po krugovima](logovi/usporedba.json).

| Krug | Izbor | Direktorij pod ponavljanje/ | Grupe | Stanje | Isti ishod | Uporedivo |
| --- | --- | --- | --- | --- | ---: | ---: |
| R1 | sve | srclet_20261212_192045 | 262 | završeno | 1258 | 1260 |
| R2 | sve | srclet_20261212_200548 | 271 | završeno | 1281 | 1283 |
| R3 | dopunske | srclet_20261212_204815 | 30 | završeno | 85 | 85 |
| R4 | sadrzaj | srclet_20261212_205230 | 9 | završeno | 18 | 18 |
| R5 | sve | srclet_20261212_210430_854175 | 271 | završeno | 1280 | 1282 |
| R6 | dopuna_poruka | srclet_20261212_211350 | 9 | završeno | 30 | 30 |
| R7 | potvrde | srclet_20261212_212437 | 16 | završeno | 30 | 30 |
| R8 | ime | srclet_20261212_212937 | 9 | završeno | 12 | 12 |
| R9 | poruke | srclet_20261212_214836 | 6 | završeno | 3 | 3 |
| R10 | brza serija QAET | srclet_20261212_224637_qaet | 3 | završeno | 2 | 2 |

Broj grupa se mijenjao kako su u desetoj fazi dodavane kontrolne provjere. Krug R1 je raniji puni obuhvat s naknadnim dopunama. R2 uključuje praćenje redova. R5 je potpuna provjera komande iz odvojene kopije s novim virtualnim okruženjem. Kratki, nezavisni prolazi za provjeru samih komandi i oporavka nisu dodati broju pojava pojedinačnog problema.

**Brojčana ponovljivost.** U [svakom od R1, R2 i R5](logovi/usporedba_brojeva.json) podudaraju se 7.059/7.059 sažetaka, svih 12 tabela i 3.474.884/3.474.884 pojedinačna reda s poljima, jedinicama, tolerancijama i ocjenama. [Poređenje](testovi/uporedi_brojeve.py) čuva redoslijed unutar svakog ID-ja. Datoteke su dobile druga imena u 933 zapisa i u 2.509 napomena. Provjereno je da postoje odgovarajuće datoteke i da svaka od 360 provjeravanih veza na prethodni obračun odgovara sačuvanom zapisu. Ponovili su se i padovi. [Kontrola iz arhiva](testovi/provjeri_usporedbe.py) ponovo poredi sažetke i inventare. Pune tabele novih krugova ostaju dostupne lokalno.

**Zapisi i datoteke iz odvojenih pokretanja.** [Poređenje izvoza i projekata](logovi/usporedba_izvoza.json) pokazuje podudaranje svih 941/941 datoteka u svakom od tri puna kruga u odnosu na prvi. U R2 i R5 podudara se i sadržaj svih 1.245 uredno strukturiranih zapisa s ukupno 147.795 redova. R1 ima 1.239/1.239 zajedničkih zapisa. Šest zapisa iz provjere ponovne upotrebe imena projekta tada još nije postojalo. U svakom je krugu izdvojeno 48 namjerno oštećenih zapisa.

Za svaku datoteku je prvo provjeren njen otisak. [Kontrolni program](testovi/uporedi_izvoze.py) provjerava veze za svih 578 zapisa s prethodnim korakom. Oznake revizije su provjerene u 9.012 izvezenih redova, a imena prethodnih rezultata u 4.818. Pri međusobnom poređenju zanemaruje vrijeme nastanka, a nasumične identifikatore zamjenjuje sadržajem na koji upućuju. Provjerava i XML listova i grafikona. I dva izvoza istog pogrešnog rezultata mogu se podudarati. Naučnu tačnost treba čitati u odjeljku 5.

[Matrice i dnevnici ponavljanja](izdanje/ponavljanja.zip) dostupni su prema [pregledu izvedbi](inventar/izvedbe.csv) i [popisu datoteka](izdanje/ponavljanja.csv). Provjeren je [popis 271 grupe](logovi/cli_popis.txt). U čistoj instalaciji pojedinačni prolaz kroz `tok_ba` završio je sa 24/24 PASS. Posebno pozvani `prenos_ba` ima 39/44 PASS i pet ranije zabilježenih padova. Za `zastita_brisanja_metoda_ba` je prošlo 38/39 uz isti prekid testirane aplikacije pri zabranjenom upisu. Brojevi tih triju izvedbi uključuju pripremu, provjeru integriteta i sve potrebne grupe. Nisu pribrojeni glavnim rezultatima.

## 9. Redoslijed popravki i kriteriji za novu ocjenu

Ukupno je [85 grupisanih nalaza](GRESKE.md). P0 ima **22**, P1 **19**, P2 **33** i P3 **11**. Jedan nalaz može obuhvatiti mnogo ID-jeva. [Veza problema i provjera](inventar/veze_gresaka.csv) prikazuje i pojedinačne ishode svih ponavljanja. U registru su opisani minimalni postupci, dokazi, pretpostavke o uzroku, prijedlog popravke i regresijska provjera.

**Zasebne komande za P0.** Za svaki od 22 nalaza izabran je jedan stvarni korisnički postupak na bosanskom jeziku. U 18 zasebnih poziva iz nove instalacije ponovljeno je 22/22 odabranih padova. Jedna grupa može otkriti više kvarova. [Popis komandi s ID-jevima](inventar/kriticni.csv), [zasebne matrice, snimci i dnevnici](izdanje/kriticni.zip) i [otisci](izdanje/kriticni.csv) omogućavaju ponavljanje po nalazu. Zaštita izvora ISO-04 provjerena je u svakom pozivu. Ovi dodatni pokušaji prikazani su zasebno i nisu dodati učestalosti u registru ni broju provjera glavnog kruga.

| Redoslijed | Šta popraviti | Uslov prolaza |
|---|---|---|
| 1 | Identitet projekta, otvoreni prozori, verzije ulaza, brisanje i zaštita od prepisivanja. G01, G02, G06–G09, G15, G22, G70, G83 | Pokušaj upisa u drugi projekat ili zastarjeli katalog mora biti odbijen. Nastavak koristi jednu verziju mjerenja. Pitanje je vidljivo, imenuje cilj i podrazumijevano odustaje. Izvoz ne može prepisati projektne datoteke. |
| 2 | Jedinstvene oznake, porijeklo broja, spremanje potpunog izraza, koeficijenti i premještanje. G03–G05, G13, G76 | PRCP ostaje izmjeren. Korisnik zna koji ET₀ i koji koeficijent bira. Isti izraz prolazi od editora do zapisa. Nakon greške premještanja nema drugog izvora pod istim ID-jem. |
| 3 | Konvergencija, RMSE, dimenzije, mjesec, domena i rangiranje. G10–G12, G14, G16, G17, G80 | Nestabilan kvantil, neispravan mjesec, nevažeći rang ili fizički nemoguć unos ne smiju izgledati kao valjan rezultat. Jedinica odgovara veličini od ekrana do ose grafikona. |
| 4 | Oporavak, historija, rušenja, objašnjenja i dostupnost dugmadi. P1 | Oštećena datoteka ne ruši aplikaciju, prekinuti lanac se prepoznaje, a izvor i verzija se vide. Korisnik može dosegnuti sve ključne komande na podržanom ekranu. |
| 5 | Preostale funkcionalne, jezičke i prikazne greške. P2 i P3 | Ponoviti zadatke na BA, EN i FR, provjeriti oba tipa izvoza, grafikone i usklađenost uputstva. Za promjene izgleda ili toka obnoviti sva tri uputstva i pogođene slike prema AGENTS.md. |

Ponovna ocjena spremnosti traži prolaz kritičnih regresija, ponovnu nezavisnu numeričku kontrolu i pregled starih projekata na za to pripremljenim kopijama. Za tvrdnju o podršci Windowsu i Excelu potrebna je posebna izvedba na tim platformama. Tokom ovog kruga aplikacija, prevodi, uputstvo, formule i postojeći testovi ostali su neizmijenjeni.

## 10. Gdje su datoteke i kako pokrenuti provjeru

U korijenu repozitorija, nakon pripreme okruženja iz [PONOVI.md](PONOVI.md), cijeli paket se pokreće ovako.

```bash
QA_PRATI=1 .venv/bin/python -B qa/srclet_20261212_174013/testovi/paket.py sve --paralelno 2
```

Za provjeru jednog već izmjerenog podatka upotrijebi [pretragu po ID-u](testovi/nalaz.py). Komanda `python3 -I -B qa/srclet_20261212_174013/testovi/nalaz.py NR-ba-mccabe2007 --period 2000-08 --polje value` prikazuje i očekivani i izmjereni manjak iz odjeljka 2, jedinice, toleranciju, odstupanje i lokaciju zapisa.

Za jedan korisnički prolaz zamijeniti `sve --paralelno 2` sa `jedan tok_ba`. Za nastavak koristiti `nastavi "$IZLAZ" --paralelno 2`, gdje je `IZLAZ` putanja novog kruga koju prva komanda ispisuje. Skripta čuva kontrolne tačke i ne prepisuje ovaj izvještaj.

| Mjesto | Sadržaj |
|---|---|
| [testovi](testovi/) · [podaci](podaci/) · [reference](reference/) | Skripte, generator, ulazi i nezavisne kontrole |
| [inventar](inventar/) · [provjere](provjere/) | Popis iz koda, stvarni prikaz i izvorni zapisi matrice |
| [projekti](projekti/) · [izvozi](izvozi/) | Sintetički projekti, definicije i rezultati |
| [snimci](snimci/) · [oznake](snimci/oznake/) | Slike, položaji grešaka i pregledni listovi |
| [logovi](logovi/) · [napredak](logovi/napredak.jsonl) | Standardni izlaz, stderr, upozorenja, stanja i vremena |
| [Kontrola cjelovitosti](logovi/provjera.json) · [Razlike krugova](inventar/razlike_krugova.csv) | Provjera ID-jeva, detalja, datoteka i ponovljenih mjerenja |

**Lokalni i javni primjerak.** Cjelovit direktorij `qa/srclet_20261212_174013/` na računaru na kojem je obavljena provjera čuva i sve sirove dnevnike, ponavljanja, pojedinačne snimke i označene lokacije. Na GitHubu su [upute za čitanje dokaza](README.md) i [popis objavljenih datoteka](izdanje/manifest.csv). [Kazalo svih padova i blokada](izdanje/padovi.csv) za svaki ID navodi dostupnu datoteku, eventualnu arhivu i otisak. U njemu je posebno označen svaki snimak iz ponovljenog postupka. Putanje sačuvanih projekata, izvoza i tekstualnih dokaza iz matrice možeš pronaći i unutar arhiva [projekti](izdanje/projekti.zip), [izvozi](izdanje/izvozi.zip), [dnevnici](izdanje/dnevnici.zip) i [ponavljanja](izdanje/ponavljanja.zip). Arhive za [BA](izdanje/ekrani_ba.zip), [EN](izdanje/ekrani_en.zip) i [FR](izdanje/ekrani_fr.zip) sadrže sve slike iz popisa prozora, komandi, menija, kartica i poglavlja uputstva. Za pojedine snimke u javnom primjerku koristi kolonu `Snimak za javni pregled` u [PREVODI.csv](PREVODI.csv). [Popis ponovljenih snimaka](izdanje/ponovljeni.csv) navodi otiske obje verzije. Sadržaj javnog paketa provjerava [kontrolna skripta](testovi/provjeri_izdanje.py). Nova izvedba prema [PONOVI.md](PONOVI.md) pravi vlastitu zbirku s novim identifikatorima datoteka i vremenima.
