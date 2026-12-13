# SRCLET · pojedinačni nalazi

**85 nalaza** za provjereno radno stanje. P0 22 · P1 19 · P2 33 · P3 11.

Svaki nalaz grupiše jedan problem. Redovi u [vezi s testovima](inventar/veze_gresaka.csv) daju svaki povezani ID, postupak, stvarni ishod i putanje dokaza za svaki krug. Ukupan broj tih redova je 1283. Jedan problem se može vidjeti u više jezika, proračuna ili rezolucija. Blokirani Windows je ograničenje okruženja.

[Dokazi za svaki pad i blokadu](izdanje/padovi.csv) dostupni su po ID-ju provjere. Za javno preuzimanje pogledati kolone Arhiva i Javna datoteka, naročito tamo gdje se snimak razlikuje od lokalne kopije zbog prikazane korisničke putanje.

Frekvencija govori koliko je provjera ponovilo isti neuspjeh ili istu blokadu među uporedivim pokušajima. Obuhvata početni krug i samo one dodatne krugove u kojima je ista stavka izvršena. Ne predstavlja vjerovatnoću da će korisnik naići na kvar. Kod kratkih vremenskih razmaka izostanak kolizije broji se kao uspješan pokušaj samo ako je provjerena ista zbirka.

Za statičku ili jezičku ocjenu broje se ponovo prikupljeni dokazi istog teksta i mjesta, uz isti kriterij ocjene. U Calcu se druga slika računa samo uz identične piksele pregledanog područja [grafikona](inventar/poredenje_grafikona.csv) ili [zaglavlja](inventar/poredenje_zaglavlja.csv). To ne predstavlja drugo ručno čitanje. [Razlike i izuzeci](inventar/razlike_krugova.csv) uključuju neupotrebljiva mjerenja okvira iz prvog ponavljanja.

**Siguran postupak.** Pokretanje u nastavku znači pokretanje iz nove, zasebne kopije sa sintetičkim projektima kako je opisano u [PONOVI.md](PONOVI.md). Za direktne računske provjere i testove pokreće se odgovarajući testni proces. Ne pokušavati prekid upisa, brisanje ili zamjenu datoteka na stvarnom projektu.

## Pregled

| Oznaka | Prioritet | Problem | Redovi | Isti ishod / pokušaji |
|---|---|---|---:|---:|
| [G01](#g01) | P0 | Nastavak spaja dvije verzije mjerenja bez pitanja | 3 | 12/12 |
| [G02](#g02) | P0 | Dva prozora istog projekta računaju različitim ulazima | 6 | 24/24 |
| [G03](#g03) | P0 | Simbol metode može zamijeniti izmjerenu padavinu | 15 | 60/60 |
| [G04](#g04) | P0 | Nema izbora između uvezenog i upravo izračunatog ET₀ ili manjka | 3 | 12/12 |
| [G05](#g05) | P0 | Nedovršen stepen se sačuva i izračuna kao običan broj | 15 | 60/60 |
| [G06](#g06) | P0 | Stariji katalog može prepisati noviju formulu | 3 | 12/12 |
| [G07](#g07) | P0 | Izvoz može uništiti podatke i historiju projekta | 9 | 36/36 |
| [G08](#g08) | P0 | Nečitljiv prethodni rezultat ostavlja lažnu vezu s izvorom | 13 | 51/51 |
| [G09](#g09) | P0 | Izmijenjena formula i vrijednost prolaze uz stari otisak | 3 | 12/12 |
| [G10](#g10) | P0 | Weibullova raspodjela daje broj poslije neuspjele optimizacije | 42 | 168/168 |
| [G11](#g11) | P0 | Nulta procjena prikazuje prividno savršenu grešku prilagodbe | 66 | 264/264 |
| [G12](#g12) | P0 | Učestalost pripisuje pogrešnu fizičku jedinicu izvedenom nizu | 57 | 228/228 |
| [G13](#g13) | P0 | Koeficijent iz prethodnog računa prelazi u novi bez vidljive oznake | 6 | 24/24 |
| [G14](#g14) | P0 | Razlomljen mjesec u katalogu se tiho skraćuje | 12 | 48/48 |
| [G15](#g15) | P0 | Ručni unos nestane poslije greške upisa | 3 | 12/12 |
| [G16](#g16) | P0 | Dnevni hidromodul prihvata negativnu dubinu i više od 24 sata rada | 8 | 32/32 |
| [G17](#g17) | P0 | Fizički nemogući ulazi i koeficijenti stižu do sačuvanih ET i zračenja | 48 | 192/192 |
| [G22](#g22) | P0 | Zaklonjena potvrda prima Enter i briše projekat na Openboxu | 9 | 42/42 |
| [G70](#g70) | P0 | Izvoz primjera iz kataloga prepisuje izvorni Excel i opis projekta | 6 | 30/30 |
| [G76](#g76) | P0 | Neuspjelo premještanje može drugoj formuli dodijeliti izbor prve | 12 | 60/60 |
| [G80](#g80) | P0 | Nevažeće korisničko rangiranje daje sačuvan kvantil bez upozorenja | 30 | 150/150 |
| [G83](#g83) | P0 | Stari prozor može upisati rezultat u drugi projekat istog imena | 9 | 36/36 |
| [G18](#g18) | P1 | Četiri ET metode na hladnom nizu daju negativnu ET₀ bez upozorenja | 16 | 64/64 |
| [G19](#g19) | P1 | Nedostajući red sakrije objavljene izlaze ili blokira cijeli izvoz | 19 | 76/76 |
| [G20](#g20) | P1 | Jedan skraćen JSON sruši cijelu aplikaciju pri otvaranju kataloga ili projekta | 9 | 36/36 |
| [G21](#g21) | P1 | Nakon nasilnog prekida ostane neoznačen dio lanca | 3 | 12/12 |
| [G23](#g23) | P1 | Neuspjelo brisanje uklanja projekat iz liste | 3 | 12/12 |
| [G24](#g24) | P1 | Uvoz prihvata fizički nedosljedna mjerenja bez upozorenja | 18 | 72/72 |
| [G25](#g25) | P1 | Početni obrazac za stanicu zaobilazi provjeru koordinata | 3 | 12/12 |
| [G26](#g26) | P1 | Katalog dopušta dvosmislen ili neizvršiv slijed koraka | 12 | 48/48 |
| [G27](#g27) | P1 | Brisanje ne upozorava na zavisne metode | 6 | 24/24 |
| [G28](#g28) | P1 | Različita izvršenja imaju isti naziv u historiji | 5 | 16/22 |
| [G29](#g29) | P1 | Sačuvani rezultat ne prikazuje dovoljan trag ulaza, verzije i prethodnog koraka | 15 | 60/60 |
| [G31](#g31) | P1 | Nastavak užeg rezultata vraća cijeli period i skriva raspoloživi bilans | 3 | 12/12 |
| [G32](#g32) | P1 | Raniji povratni period sakrije inače upotrebljivo rangiranje | 3 | 12/12 |
| [G34](#g34) | P1 | Katalog metoda na manjim radnim površinama gubi donje komande | 90 | 366/366 |
| [G35](#g35) | P1 | Dugmad izvan ekrana pri 150 % i tokom uvoza s dužom putanjom pri 125 % | 79 | 336/336 |
| [G37](#g37) | P1 | Nakon velikih ikona otvoreni obrazac ne vraća dugmad na ekran | 6 | 30/30 |
| [G39](#g39) | P1 | Prazan izbor odredišta piše projekat u radni direktorij | 3 | 12/12 |
| [G73](#g73) | P1 | Brisanje iz zaključanog kataloga ruši aplikaciju | 9 | 45/45 |
| [G84](#g84) | P1 | Uređivanje upravo obrisanog projekta ruši aplikaciju | 3 | 12/12 |
| [G30](#g30) | P2 | Nije dostupan tablični pregled svih rangova odabranog proračuna | 3 | 12/12 |
| [G33](#g33) | P2 | Odabir ne objašnjava nedostupnost metoda | 12 | 48/48 |
| [G36](#g36) | P2 | Preveliki početni ili fiksni okviri ostalih prozora | 123 | 492/492 |
| [G38](#g38) | P2 | Duga poruka o neispravnom imenu rastegne čarobnjak | 3 | 12/12 |
| [G40](#g40) | P2 | Komanda Ostale metode otvara nefiltriran katalog | 6 | 24/24 |
| [G41](#g41) | P2 | Nedostupan sadržaj ima aktivne komande | 9 | 36/36 |
| [G42](#g42) | P2 | Zatvoreni katalozi nakupljaju se u memoriji | 3 | 12/12 |
| [G43](#g43) | P2 | Nepodudarna ekstenzija stvara lažni PDF | 3 | 12/12 |
| [G44](#g44) | P2 | Greška jednog zapisa ostane uz sljedeći ispravan rezultat | 4 | 16/16 |
| [G45](#g45) | P2 | Direktan računski ulaz može dvaput brojati isti mjesec | 11 | 44/44 |
| [G46](#g46) | P2 | Neparni korijen negativnog broja vraća grešku domene | 1 | 4/4 |
| [G48](#g48) | P2 | Postojeći test zavisi od projekta koji nije dio čistog testnog profila | 2 | 8/8 |
| [G49](#g49) | P2 | Stubičasti grafikoni statistika nemaju jedinicu na osi | 18 | 72/72 |
| [G50](#g50) | P2 | Zaglađivanje u Calcu može sugerisati nepostojeće ekstreme | 6 | 24/24 |
| [G52](#g52) | P2 | U editoru su ET₀ i Deficit pogrešno vezani za jednu metodu | 5 | 20/20 |
| [G53](#g53) | P2 | Uputstvo nudi izbor mjeseca koji aktivni editor ne dobija | 4 | 16/16 |
| [G54](#g54) | P2 | Poruke uvoza ostavljaju nejasnu lokaciju ili tehnički tekst | 15 | 60/60 |
| [G55](#g55) | P2 | Promjena jezika ostavlja dio teksta na prethodnom jeziku | 18 | 72/72 |
| [G56](#g56) | P2 | Usko zaglavlje početnog stanja skriva značenje prve kolone | 4 | 16/16 |
| [G57](#g57) | P2 | Prazna jedinica izmjerenog parametra nema razjašnjen smisao | 3 | 12/12 |
| [G58](#g58) | P2 | Naslov kolone rezultata u izvozu često ostaje na engleskom | 81 | 324/324 |
| [G60](#g60) | P2 | Validacija izraza i broja prikazuje programski izuzetak | 16 | 63/63 |
| [G61](#g61) | P2 | Greške pristupa datotekama nisu objašnjene na jeziku korisnika | 11 | 43/43 |
| [G66](#g66) | P2 | Nazivi parametara n i offset dvosmisleni su u odnosu na jedinicu | 2 | 8/8 |
| [G69](#g69) | P2 | Kategorija kiše uključuje manjak vode i dubinu navodnjavanja | 2 | 8/8 |
| [G71](#g71) | P2 | Nakon ispravnog izvoza primjera ostaje prethodna greška | 3 | 15/15 |
| [G74](#g74) | P2 | Upozorenje ne govori koji je projektni fajl oštećen | 16 | 76/76 |
| [G75](#g75) | P2 | Editor ne objašnjava zašto nedostupna skripta sprečava rad | 3 | 15/15 |
| [G77](#g77) | P2 | Prevođenje mijenja korisničke oznake u prikazu i stvarnu putanju u poruci | 6 | 27/27 |
| [G78](#g78) | P2 | Najmanja dopuštena veličina skriva sadržaj uputstva, formule i odabira | 9 | 45/45 |
| [G81](#g81) | P2 | Potvrda brisanja ne imenuje odabrani projekat, parametar ili metodu | 15 | 72/72 |
| [G82](#g82) | P2 | Opis izbrisanog projekta ostaje na praznoj listi | 12 | 60/60 |
| [G85](#g85) | P2 | Filter u Calcu zaklanja kraj naslova i jedinicu glavnog rezultata | 81 | 319/319 |
| [G47](#g47) | P3 | Bangkok ima graničnu razliku u zaokruženom međukoraku izvora | 1 | 4/4 |
| [G51](#g51) | P3 | Automatska osa vjerovatnoće ide do 120 % | 3 | 11/11 |
| [G59](#g59) | P3 | Engleske riječi u jedinicama kataloga i prikaza | 42 | 168/168 |
| [G62](#g62) | P3 | Dio standardnog dijaloga i potvrda prepisivanja ostaju na engleskom | 3 | 12/12 |
| [G63](#g63) | P3 | Engleski opisi komandi pokazuju interni prefiks Tooltip | 17 | 68/68 |
| [G64](#g64) | P3 | Engleski naziv grupe komandi je nedorečen | 1 | 4/4 |
| [G65](#g65) | P3 | Dijalog za korak formule nema naslov | 1 | 4/4 |
| [G67](#g67) | P3 | Kategorija vodnog bilansa ostaje na engleskom | 1 | 4/4 |
| [G68](#g68) | P3 | Engleski opisi temperature, datuma i stanice mogu biti jasniji | 7 | 28/28 |
| [G72](#g72) | P3 | Polje opisa prikazuje samo završetak dužeg teksta | 5 | 25/25 |
| [G79](#g79) | P3 | Prikaz koeficijenata skraćuje wind_height i snow_temp | 9 | 45/45 |

<a id="g01"></a>

## G01 · P0 · Nastavak spaja dvije verzije mjerenja bez pitanja

**Učestalost**  12/12 usporedivih pokušaja. Prvi krug ima 3 FAIL.

**Ulaz ili skripta**  [podaci/trajanje/m12.csv](podaci/trajanje/m12.csv)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Napravi projekat sa širinom 44,30°. Izračunaj HS pa Thornthwaiteov bilans. Uredi avgust na P=0, Tmax=37 i Tmean=25 te širinu na 43,90°. Ponovo otvori. Izaberi stari HS, izračunaj bilans. Zatim ponovi oba koraka iz novih podataka.

**Očekivano**  Ista verzija svih ulaza ili izričit izbor korisnika s upozorenjem i tragom izmjene.

**Dobijeno**  Avgustovski manjak prije izmjene je 0 mm. Stara ET₀ 144,5333 uz nove padavine daje 46,8219 mm. Oba nova koraka daju 117,3458 mm. Raniji fajlovi ostaju isti.

**Uticaj**  Korisnik dobija treću, uvjerljivu vrijednost za dva različita stanja stanice.

**Dokaz**  [logovi/nastavak_ba_verzije.json](logovi/nastavak_ba_verzije.json) · [snimak](snimci/nastavak_ba/nastavak.png) · [Poređenje tri načina rada](inventar/trag_verzija.csv)

**Povezani testovi**  `NAST-ba-mijesanje`, `NAST-en-mijesanje`, `NAST-fr-mijesanje` · [sve veze za G01 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/project/calculations.py:196–222 i windows/project/method_selection.py:335–354

**Osnova ocjene**  Potvrđeno u kodu i zapisu. select_input kreće od važećih base_rows i preko njih dodaje ranije izlaze. execute uzima tekuće metapodatke.

**Preporučena izmjena**  Pohraniti verziju ulaza i metapodataka, vezati slijed za nju i ponuditi potpuno ponovno računanje kada se sažetak promijeni.

**Regresijska provjera**  Promijeniti P, temperaturu i širinu pojedinačno pa zajedno. Bez izričitog izbora ne dozvoliti treću vrijednost.

**Zasebna provjera**  Iz korijena repozitorija pokreni `QA_PRATI=1 .venv/bin/python -B qa/srclet_20261212_174013/testovi/paket.py jedan nastavak_ba --parent qa/kriticni`. U novoj matrici pogledaj `NAST-ba-mijesanje`. Ishod izdvojenog pokušaja u ovoj verziji je FAIL. [Popis komandi i dokaza](inventar/kriticni.csv).

<a id="g02"></a>

## G02 · P0 · Dva prozora istog projekta računaju različitim ulazima

**Učestalost**  24/24 usporedivih pokušaja. Prvi krug ima 6 FAIL.

**Ulaz ili skripta**  [podaci/kontrola/hidro.csv](podaci/kontrola/hidro.csv)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Otvori isti projekat dvaput. U prvom pripremi q₂₄. U drugom izmijeni prvi manjak sa 24,192 na 241,92 mm i sačuvaj. Potvrdi plan u prvom pa ponovi račun u drugom.

**Očekivano**  Upozorenje na novije podatke i osvježen plan prije snimanja.

**Dobijeno**  Prvi daje 0,1 a drugi 1 L/s/ha za februar 2023. Stara aritmetika je ispravna za prethodno stanje. U trenutku potvrde na disku već stoji nova vrijednost.

**Uticaj**  Korisnik bez upozorenja sačuva proračun s deset puta manjom vrijednošću.

**Dokaz**  [projekti/konflikti_ba/inputs.json](projekti/konflikti_ba/inputs.json) · [snimak](snimci/konflikti_ba/prvi-rezultat.png)

**Povezani testovi**  `NR-ba-isti-raniji`, `NR-en-isti-raniji`, `NR-fr-isti-raniji`, `SUK-ba-isti`, `SUK-en-isti`, `SUK-fr-isti` · [sve veze za G02 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/project/method_selection.py:317–353,370–376 i windows/project/project_opened.py:17–56

**Osnova ocjene**  Potvrđeno da execute snima ranije pripremljeni plan. Promjena kroz drugi prozor ne poništava taj plan.

**Preporučena izmjena**  Slati obavijest svim prozorima istog projekta te prije upisa provjeriti verziju ulaza.

**Regresijska provjera**  Između pripreme i potvrde izmijeniti ulaze u drugom prozoru i zahtijevati osvježavanje ili označenu staru verziju.

**Zasebna provjera**  Iz korijena repozitorija pokreni `QA_PRATI=1 .venv/bin/python -B qa/srclet_20261212_174013/testovi/paket.py jedan konflikti_ba --parent qa/kriticni`. U novoj matrici pogledaj `SUK-ba-isti`. Ishod izdvojenog pokušaja u ovoj verziji je FAIL. [Popis komandi i dokaza](inventar/kriticni.csv).

<a id="g03"></a>

## G03 · P0 · Simbol metode može zamijeniti izmjerenu padavinu

**Učestalost**  60/60 usporedivih pokušaja. Prvi krug ima 15 FAIL.

**Ulaz ili skripta**  [podaci/kontrola/bilans.csv](podaci/kontrola/bilans.csv)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Prilagodi → Metode → Ostale metode → Nova metoda. Upiši oznaku PRCP, jedinicu mm, izlaz QAKisa i izraz ET0 * 0. Sačuvaj. Uvezi niz, dodaj novu metodu i McCabe–Markstrom. Pogledaj ulaze bilansa u izvozu.

**Očekivano**  Upozorenje na koliziju i očuvanje ulazne padavine, uključujući kad je ime izlaza drugačije.

**Dobijeno**  McCabe dobija šest nula umjesto [60, 80, 200, 0, 0, 350]. Izvorna radna knjiga ostaje sačuvana. Katalozi dopuštaju i druge kolizije oznaka.

**Uticaj**  Bilans, oticaj i manjak mogu biti potpuno pogrešni. Izračunati učinak dokazan je za PRCP.

**Dokaz**  [izvozi/sudar_ba/test.csv](izvozi/sudar_ba/test.csv) · [snimak](snimci/neispravno_param_ba/sudar-metoda-poruka.png)

**Povezani testovi**  `CATNEG-ba-sudar-metoda`, `CATNEG-ba-sudar-osnovni`, `CATNEG-ba-sudar-parametar`, `CATNEG-en-sudar-metoda` i još 11 · [sve veze za G03 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/methods/catalog.py:517–524, windows/parameters/catalog.py:128–145, plambas/method_series.py:195–216

**Osnova ocjene**  Potvrđeno. Provjera jedinstvenosti je lokalna. add_outputs upisuje i simbol i izlaz, a izvedena vrijednost za isti ključ ima prednost.

**Preporučena izmjena**  Razlikovati izvorne kolone, simbole definicija i izvedene veličine. Prije zamjene zahtijevati potvrdu i zapisati izbor.

**Regresijska provjera**  Provjeriti sve smjerove kolizije, posebno PRCP → QAKisa. Prije izričitog izbora očuvati šest izmjerenih vrijednosti.

**Zasebna provjera**  Iz korijena repozitorija pokreni `QA_PRATI=1 .venv/bin/python -B qa/srclet_20261212_174013/testovi/paket.py jedan sudar_ba --parent qa/kriticni`. U novoj matrici pogledaj `SUDAR-ba-kisa`. Ishod izdvojenog pokušaja u ovoj verziji je FAIL. [Popis komandi i dokaza](inventar/kriticni.csv).

<a id="g04"></a>

## G04 · P0 · Nema izbora između uvezenog i upravo izračunatog ET₀ ili manjka

**Učestalost**  12/12 usporedivih pokušaja. Prvi krug ima 3 FAIL.

**Ulaz ili skripta**  [podaci/vlastite/konflikt.csv](podaci/vlastite/konflikt.csv)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Po postupku za vlastite metode napravi QAET = 2 × Xqa i QAWB = max(0, ET0 − PRCP). Uvezi ET0=999 i Deficit=111 uz Xqa. Izračunaj QAET → QAWB → q₂₄.

**Očekivano**  Pokazati koji izvor se koristi za svaku vrijednost i potvrditi zamjenu.

**Dobijeno**  Izračunati ET₀ i manjak imaju prednost bez upozorenja. Ova prednost je razumljiva za novi lanac, ali nije vidljiva korisniku prije proračuna.

**Uticaj**  Namjerno uvezeno mjerenje može biti izostavljeno iz računa. Nije dokazana promjena izvorne datoteke.

**Dokaz**  [snimci/vlastite_ba/sudar.png](snimci/vlastite_ba/sudar.png) · [snimak](snimci/vlastite_en/sudar.png)

**Povezani testovi**  `OWN-ba-sudar`, `OWN-en-sudar`, `OWN-fr-sudar` · [sve veze za G04 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  plambas/method_series.py:195–216, windows/project/method_selection.py:317–329

**Osnova ocjene**  Potvrđeno u ulazima lanca i spajanju po imenima.

**Preporučena izmjena**  Prikazati porijeklo učitane i izvedene kolone i sačuvati odabrani izvor.

**Regresijska provjera**  Uporediti direktni uvoz, izračunati lanac i dva različita ulaza istog imena. Zahtijevati vidljiv izbor.

**Zasebna provjera**  Iz korijena repozitorija pokreni `QA_PRATI=1 .venv/bin/python -B qa/srclet_20261212_174013/testovi/paket.py jedan vlastite_ba --parent qa/kriticni`. U novoj matrici pogledaj `OWN-ba-sudar`. Ishod izdvojenog pokušaja u ovoj verziji je FAIL. [Popis komandi i dokaza](inventar/kriticni.csv).

<a id="g05"></a>

## G05 · P0 · Nedovršen stepen se sačuva i izračuna kao običan broj

**Učestalost**  60/60 usporedivih pokušaja. Prvi krug ima 15 FAIL.

**Ulaz ili skripta**  [podaci/kontrola/hidro.csv](podaci/kontrola/hidro.csv)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. U katalogu napravi QAEDGE. U editoru upiši 2, označi sve, klikni Stepen i ostavi eksponent prazan. Isprobaj, primijeni i sačuvaj. Ponovo otvori metodu, izračunaj i izvezi.

**Očekivano**  Označiti prazno mjesto i zaustaviti probu, primjenu i čuvanje.

**Dobijeno**  Prikazani LaTeX je 2^{\placeholder{}}, a računskom izrazu odgovara 2. Četiri mjeseca i izvoz sadrže 2.

**Uticaj**  Proračun koristi drugačiji izraz od vidljive formule i nema upozorenja.

**Dokaz**  [logovi/math_lose_ba_nedovrsen-stepen.json](logovi/math_lose_ba_nedovrsen-stepen.json) · [snimak](snimci/math_lose_ba/nedovrsen-stepen-disk.png)

**Povezani testovi**  `MATH-ba-disk-nedovrsen-stepen`, `MATH-ba-eksponent-ponovo`, `MATH-ba-nedovrsen-stepen`, `MATH-ba-obracun-eksponent` i još 11 · [sve veze za G05 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  srclet/formula/editor.html, widgets/formula_editor.py:137–170, windows/methods/catalog.py:388–393

**Osnova ocjene**  Potvrđen je raskorak između teksta i stabla koje se upisuje. Izostanak zabrane nepopunjenog mjesta vidljiv je u handle. Tačan interni korak normalizacije biblioteke je pretpostavka.

**Preporučena izmjena**  Prije prihvatanja provjeriti nepopunjena mjesta u prikazu i stablu te semantičku podudarnost.

**Regresijska provjera**  Prazan eksponent, brojnik, nazivnik, korijen i grana uslova moraju ostaviti prethodnu formulu netaknutom.

**Zasebna provjera**  Iz korijena repozitorija pokreni `QA_PRATI=1 .venv/bin/python -B qa/srclet_20261212_174013/testovi/paket.py jedan math_lose_ba --parent qa/kriticni`. U novoj matrici pogledaj `MATH-ba-obracun-eksponent`. Ishod izdvojenog pokušaja u ovoj verziji je FAIL. [Popis komandi i dokaza](inventar/kriticni.csv).

<a id="g06"></a>

## G06 · P0 · Stariji katalog može prepisati noviju formulu

**Učestalost**  12/12 usporedivih pokušaja. Prvi krug ima 3 FAIL.

**Ulaz ili skripta**  [methods/others/q24.json](../../methods/others/q24.json)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Otvori q₂₄ i promijeni samo opis. Ostavi katalog otvoren. Iz glavnog menija otvori drugi, promijeni formulu na 2 * D i sačuvaj. U prvom potvrdi opis.

**Očekivano**  Otkrivanje konflikta ili čuvanje opisa uz noviju formulu.

**Dobijeno**  Prvobitna formula ponovo je upisana preko 2 * D. Opis je sačuvan bez upozorenja.

**Uticaj**  Gubitak korisničkog rada i mogući kasniji proračun po neželjenoj formuli.

**Dokaz**  [logovi/katalozi_ba_promjene.json](logovi/katalozi_ba_promjene.json) · [snimak](snimci/katalozi_ba/konflikt.png)

**Povezani testovi**  `KAT2-ba-sukob`, `KAT2-en-sukob`, `KAT2-fr-sukob` · [sve veze za G06 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/methods/catalog.py:459–543 i srclet.py

**Osnova ocjene**  Potvrđeno poređenjem tri verzije. write zapisuje cijeli model iz otvorenog obrasca bez provjere izmjene na disku.

**Preporučena izmjena**  Čuvati sažetak početne verzije i pri razlici ponuditi ponovno učitavanje ili pregled razlika.

**Regresijska provjera**  Dva urednika, jedna metoda, različite izmjene i oba redoslijeda snimanja.

**Zasebna provjera**  Iz korijena repozitorija pokreni `QA_PRATI=1 .venv/bin/python -B qa/srclet_20261212_174013/testovi/paket.py jedan katalozi_ba --parent qa/kriticni`. U novoj matrici pogledaj `KAT2-ba-sukob`. Ishod izdvojenog pokušaja u ovoj verziji je FAIL. [Popis komandi i dokaza](inventar/kriticni.csv).

<a id="g07"></a>

## G07 · P0 · Izvoz može uništiti podatke i historiju projekta

**Učestalost**  36/36 usporedivih pokušaja. Prvi krug ima 9 FAIL.

**Ulaz ili skripta**  [podaci/kontrola/hidro.csv](podaci/kontrola/hidro.csv)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Uredi projektni niz, izračunaj q₂₄ i klikni Izvezi. Kao odredište u potrošnoj kopiji izaberi inputs.json, data.json ili jedan results/*.json. Potvrdi zamjenu testne datoteke.

**Očekivano**  Za ostale sastavne dijelove projekta primijeniti zaštitu koja već postoji za data.xlsx.

**Dobijeno**  Nakon standardne potvrde JSON je zamijenjen tekstom sa tabulatorima. Kopije oštećenog sadržaja imaju nastavak .dokaz.

**Uticaj**  Mogu se izgubiti naknadno uneseni podaci, metapodaci stanice i prijašnji rezultati.

**Dokaz**  [izvozi/odrediste_ba/podaci.poslije.dokaz](izvozi/odrediste_ba/podaci.poslije.dokaz) · [snimak](snimci/odrediste_ba/projekt-opis.png)

**Povezani testovi**  `DST-ba-projekt-opis`, `DST-ba-projekt-podaci`, `DST-ba-projekt-rezultat`, `DST-en-projekt-opis`, `DST-en-projekt-podaci`, `DST-en-projekt-rezultat`, `DST-fr-projekt-opis`, `DST-fr-projekt-podaci`, `DST-fr-projekt-rezultat` · [sve veze za G07 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/project/calculations.py:403–423 i plambas/monthly_results.py:164–231

**Osnova ocjene**  Potvrđeno. Zabranjena je samo tačna putanja do data.xlsx. Za ostale nastavke izvoz obavlja os.replace.

**Preporučena izmjena**  Rezervisati sve projektne i kataloške datoteke, odbiti nedopuštene putanje i nesaglasan format prije pisanja.

**Regresijska provjera**  Prije i poslije pokušaja prepisivanja uporediti SHA256 za sve obavezne datoteke. Obična zamjena zasebnog izvještaja treba ostati moguća.

**Zasebna provjera**  Iz korijena repozitorija pokreni `QA_PRATI=1 .venv/bin/python -B qa/srclet_20261212_174013/testovi/paket.py jedan odrediste_ba --parent qa/kriticni`. U novoj matrici pogledaj `DST-ba-projekt-podaci`. Ishod izdvojenog pokušaja u ovoj verziji je FAIL. [Popis komandi i dokaza](inventar/kriticni.csv).

<a id="g08"></a>

## G08 · P0 · Nečitljiv prethodni rezultat ostavlja lažnu vezu s izvorom

**Učestalost**  51/51 usporedivih pokušaja. Prvi krug ima 13 FAIL.

**Ulaz ili skripta**  [podaci/trajanje/m24.csv](podaci/trajanje/m24.csv)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Izračunaj HS → Thornthwaiteov bilans → q₂₄. Zatvori projekat. U potrošnoj kopiji prekini JSON srednjeg koraka nakon ključa method. Ponovo otvori. Odaberi q₂₄ kao izvor i izračunaj FAO-56.

**Očekivano**  Prikazati nečitljivi korak i zaustaviti nastavke tog slijeda dok korisnik ne odabere ispravan izvor.

**Dobijeno**  Nečitljivi zapis nestaje. Učitavanje potomka ostavi osnovne ulaze, grešku na drugoj kartici i aktivne metode. Novi zapis ipak navodi prethodno odabrani q₂₄ kao input_result. Kada HS upućuje na sebe, 15 metoda ostaje dostupno. Poruka Invalid result history. prikazuje se samo u rezultatima.

**Uticaj**  Historija tvrdi da je korišten sloj koji program nije mogao pročitati.

**Dokaz**  [projekti/kvar_ostecen_ba/necitljiv](projekti/kvar_ostecen_ba/necitljiv) · [snimak](snimci/kvar_ostecen_ba/pogresna-veza.png)

**Povezani testovi**  `KVAR-ba-lazni-izvor`, `KVAR-ba-prosut`, `KVAR-ba-roditelj`, `KVAR-en-lazni-izvor` i još 9 · [sve veze za G08 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/project/calculations.py:196–221,310–342 i windows/project/method_selection.py:114–134,335–355

**Osnova ocjene**  Potvrđeno pregledom datoteka. Greška isključuje skriveno dugme run, a stvarni odabir koristi dostupne osnovne redove.

**Preporučena izmjena**  Vraćati eksplicitan status čitanja svih slojeva i zahtijevati valjanu putanju do korijena prije računanja.

**Regresijska provjera**  Oštetiti srednji zapis i sačuvati mogućnost pregleda dva dobra zapisa. Potvrditi da nema novog potomka bez valjanih veza.

**Zasebna provjera**  Iz korijena repozitorija pokreni `QA_PRATI=1 .venv/bin/python -B qa/srclet_20261212_174013/testovi/paket.py jedan kvar_ostecen_ba --parent qa/kriticni`. U novoj matrici pogledaj `KVAR-ba-lazni-izvor`. Ishod izdvojenog pokušaja u ovoj verziji je FAIL. [Popis komandi i dokaza](inventar/kriticni.csv).

<a id="g09"></a>

## G09 · P0 · Izmijenjena formula i vrijednost prolaze uz stari otisak

**Učestalost**  12/12 usporedivih pokušaja. Prvi krug ima 3 FAIL.

**Ulaz ili skripta**  [podaci/trajanje/m24.csv](podaci/trajanje/m24.csv)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Izračunaj HS → bilans → q₂₄. Zatvori projekat. U kopiji promijeni prvu vrijednost na 8877,123 i LaTeX na 0 bez promjene revizije. Otvori sačuvani rezultat.

**Očekivano**  Označiti neusklađenu definiciju i spriječiti da se neprovjeren rezultat nudi kao vjerodostojan.

**Dobijeno**  Tabela prikazuje 8.877,12 L/s/ha. Izvoz je aktivan. U ovom testu je provjerena dostupnost dugmeta.

**Uticaj**  Stari otisak ostavlja pogrešan utisak o provjeri. On obuhvata samo metodu.

**Dokaz**  [projekti/kvar_ostecen_ba/izmijenjen](projekti/kvar_ostecen_ba/izmijenjen) · [snimak](snimci/kvar_ostecen_ba/neslaganje-sa-sha.png)

**Povezani testovi**  `KVAR-ba-revizija`, `KVAR-en-revizija`, `KVAR-fr-revizija` · [sve veze za G09 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  plambas/monthly_results.py:140–162 i windows/project/calculations.py:344–402

**Osnova ocjene**  Potvrđeno. Prilikom upisa postoji SHA256 metode, a pri prikazu se ne poredi ni taj otisak. Ručna izmjena je kontrolisani test oštećenja.

**Preporučena izmjena**  Provjeriti šemu i verziju metode pri svakom čitanju. Posebno zaštititi integritet ulaza i redova. Razlikovati kontrolni sažetak od potvrde autentičnosti.

**Regresijska provjera**  Zasebno promijeniti formulu, broj, roditelja i redoslijed redova. Ispravan stari zapis i dalje mora moći da se otvori.

**Zasebna provjera**  Iz korijena repozitorija pokreni `QA_PRATI=1 .venv/bin/python -B qa/srclet_20261212_174013/testovi/paket.py jedan kvar_ostecen_ba --parent qa/kriticni`. U novoj matrici pogledaj `KVAR-ba-revizija`. Ishod izdvojenog pokušaja u ovoj verziji je FAIL. [Popis komandi i dokaza](inventar/kriticni.csv).

<a id="g10"></a>

## G10 · P0 · Weibullova raspodjela daje broj poslije neuspjele optimizacije

**Učestalost**  168/168 usporedivih pokušaja. Prvi krug ima 42 FAIL.

**Ulaz ili skripta**  [podaci/ucestalost/ekstrem.csv](podaci/ucestalost/ekstrem.csv)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Uvezi 29 avgustovskih vrijednosti 1 i jednu 1200. Izaberi Deficit, rangiranje Weibull, mjesec 8, T=20 i raspodjelu Weibull. Ponovi s preostalih pet rangiranja.

**Očekivano**  Provjeriti konvergenciju. Za Weibullovo rangiranje nezavisni optimum daje oko 16,499145 mm ili treba odbiti nestabilnu procjenu.

**Dobijeno**  Prikazano je 20,9109 mm/mjesec, a u zapisu je 20,910926359889427. Računski modul je dostigao 200 evaluacija bez uspjeha. Pojava je potvrđena sa svih šest rangiranja. Za pozitivnu kontrolnu mrežu sve iteracije prolaze.

**Uticaj**  Nevaljana procjena i pripadajući hidromodul izgledaju kao uredno završen proračun.

**Dokaz**  [snimci/repovi_ba/weibull_normal-ekstrem-rezultat.png](snimci/repovi_ba/weibull_normal-ekstrem-rezultat.png) · [snimak](snimci/repovi_ba/adamowski-ekstrem-rezultat.png) · [Ponovni račun gama i Weibullove raspodjele](inventar/prilagodbe.csv) · [Sačuvani rezultat](projekti/repovi_ba/QA%20ekstrem/results/34e961c5825a49fdbe72f0ee5e43b333.json) · [CSV](izvozi/repovi_ba/weibull_normal-ekstrem.csv) · [XLSX](izvozi/repovi_ba/weibull_normal-ekstrem.xlsx)

**Povezani testovi**  `NG-ba-F-adamowski-weibull-ekstrem-08-20`, `NG-ba-F-california-weibull-ekstrem-08-20`, `NG-ba-F-cunnane-weibull-ekstrem-08-20`, `NG-ba-F-hazen-weibull-ekstrem-08-20` i još 38 · [sve veze za G10 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  plambas/frequency.py:69–92

**Osnova ocjene**  Potvrđeno praćenjem povratne vrijednosti least_squares. Kôd koristi fitted_params.x bez ispitivanja uspjeha. Referenca odvojeno minimizira po obliku i analitički računa razmjeru.

**Preporučena izmjena**  Provjeriti završni status, konačnost, granice i odstupanje. Pokušati robusniju inicijalizaciju. Pri neuspjehu zaustaviti prenos rezultata.

**Regresijska provjera**  Za ekstremni niz ponoviti šest rangiranja i provjeriti da nema prihvatanja neuspjeha, uz pozitivnu mrežu od 720 iterativnih kombinacija.

**Zasebna provjera**  Iz korijena repozitorija pokreni `QA_PRATI=1 .venv/bin/python -B qa/srclet_20261212_174013/testovi/paket.py jedan repovi_ba --parent qa/kriticni`. U novoj matrici pogledaj `REP-ba-weibull_normal-ekstrem`. Ishod izdvojenog pokušaja u ovoj verziji je FAIL. [Popis komandi i dokaza](inventar/kriticni.csv).

<a id="g11"></a>

## G11 · P0 · Nulta procjena prikazuje prividno savršenu grešku prilagodbe

**Učestalost**  264/264 usporedivih pokušaja. Prvi krug ima 66 FAIL.

**Ulaz ili skripta**  [podaci/ucestalost/pola_nula.csv](podaci/ucestalost/pola_nula.csv)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Uvezi pet avgustovskih nula i 1, 2, 3, 4, 5. Odaberi Weibullovo rangiranje, normalnu raspodjelu, mjesec 8 i period dvije godine. Pročitaj RMSE.

**Očekivano**  Za procjenu u masi nula dozvoliti nulti kvantil. Posebno izračunati prilagodbu pozitivnog dijela ili jasno označiti da nije rađena.

**Dobijeno**  Kvantilu 0 pripada prikazani RMSE 0. Nezavisna prilagodba pozitivnog dijela daje 0,06328697 mm. Odstupanje je zabilježeno i u sedam izvedenih nizova zalihe.

**Uticaj**  Korisnik može odabrati raspodjelu zbog pogrešnog pokazatelja kvaliteta.

**Dokaz**  [snimci/repovi_ba/weibull_normal-pola_nula-rezultat.png](snimci/repovi_ba/weibull_normal-pola_nula-rezultat.png) · [snimak](snimci/repovi_ba/hazen-mnogo_nula-rezultat.png) · [Ponovni račun gama i Weibullove raspodjele](inventar/prilagodbe.csv) · [Sačuvani rezultat](projekti/repovi_ba/QA%20pola_nula/results/675fee49861f452dbcdd8768ce0b6c07.json) · [CSV](izvozi/repovi_ba/weibull_normal-pola_nula.csv) · [XLSX](izvozi/repovi_ba/weibull_normal-pola_nula.xlsx)

**Povezani testovi**  `LAN-kontinentalna.fao56.palmer.california.SS`, `LAN-kontinentalna.fao56.thor_wb.adamowski.ST`, `LAN-kontinentalna.fao56.thor_wb.cunnane.ST`, `LAN-kontinentalna.fao56.thor_wb.hazen.ST` i još 62 · [sve veze za G11 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  plambas/frequency.py:46–93

**Osnova ocjene**  Potvrđeno. Kada je target ≤ zero preskače se račun prilagodbe, a početni fit_error = 0 ostaje u izlazu.

**Preporučena izmjena**  Razdvojiti procjenu kvantila i ocjenu kvaliteta. Ako nema dovoljno podataka za prilagodbu, označiti RMSE nedostupnim.

**Regresijska provjera**  Uporediti oba izlaza za 0%, 50%, više od 50% i 100% nula, uključujući sve metode rangiranja.

**Zasebna provjera**  Iz korijena repozitorija pokreni `QA_PRATI=1 .venv/bin/python -B qa/srclet_20261212_174013/testovi/paket.py jedan repovi_ba --parent qa/kriticni`. U novoj matrici pogledaj `REP-ba-weibull_normal-pola_nula`. Ishod izdvojenog pokušaja u ovoj verziji je FAIL. [Popis komandi i dokaza](inventar/kriticni.csv).

<a id="g12"></a>

## G12 · P0 · Učestalost pripisuje pogrešnu fizičku jedinicu izvedenom nizu

**Učestalost**  228/228 usporedivih pokušaja. Prvi krug ima 57 FAIL.

**Ulaz ili skripta**  [podaci/ucestalost/pozitivan.csv](podaci/ucestalost/pozitivan.csv)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Uvezi manjak. Izračunaj q₂₄, kao Niz za analizu izaberi q24, dodaj Weibull i izvezi. Ponovi s dnevnim hidromodulom i zalihama iz bilansa.

**Očekivano**  Hidromodul u L/s/ha, zalihe u mm, uključujući tabelu, zapis i izvoz.

**Dobijeno**  Aplikacija prikazuje mm/mjesec i odgovarajuće prevode. U osnovnoj kontroli jedinica 42 od 108 kombinacija ne odgovaraju fizičkoj veličini. Tmean je pozitivna kontrola.

**Uticaj**  Broj protoka može se čitati kao mjesečna visina vode. Popravka samo prijevoda ostavlja isti problem.

**Dokaz**  [izvozi/jedinice_ba/q24.xlsx](izvozi/jedinice_ba/q24.xlsx) · [snimak](snimci/jedinice_ba/ST-zapis.png)

**Povezani testovi**  `DIM-ba-ST`, `DIM-ba-q24`, `DIM-ba-qDay`, `DIM-en-ST` i još 53 · [sve veze za G12 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/project/method_selection.py:185–202, plambas/result_charts.py:8–9,62–84

**Osnova ocjene**  Potvrđeno. Jedinica se traži u poljima ulaza. Ako tamo nema izvedene oznake, ostaje početna jedinica metode rangiranja.

**Preporučena izmjena**  Prenositi metapodatke svakog izlaza kroz cijeli lanac. Kad jedinica nije poznata, upozoriti korisnika.

**Regresijska provjera**  Za sve rangove provjeriti q24, qDay, ST, SS, SU, PACK, CARRY i poznate veličine na ekranu i u sve četiri vrste izvoza.

**Zasebna provjera**  Iz korijena repozitorija pokreni `QA_PRATI=1 .venv/bin/python -B qa/srclet_20261212_174013/testovi/paket.py jedan jedinice_ba --parent qa/kriticni`. U novoj matrici pogledaj `DIM-ba-q24`. Ishod izdvojenog pokušaja u ovoj verziji je FAIL. [Popis komandi i dokaza](inventar/kriticni.csv).

<a id="g13"></a>

## G13 · P0 · Koeficijent iz prethodnog računa prelazi u novi bez vidljive oznake

**Učestalost**  24/24 usporedivih pokušaja. Prvi krug ima 6 FAIL.

**Ulaz ili skripta**  [podaci/vlastite/unos.csv](podaci/vlastite/unos.csv)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Napravi QAET s Kqa=2. U Odabiru metoda postavi Kqa na 1,25, sačuvaj i vrati se na početne podatke. Ponovo dodaj QAET bez otvaranja parametara. Za HS isto probaj s 0,13 u projektu workflow.

**Očekivano**  Vratiti početnu vrijednost ili prije potvrde prikazati da ostaje izmjena.

**Dobijeno**  Drugi QAET i dalje daje [25, 50, 37,5, 12,5] umjesto [40, 80, 60, 20]. HS se ponovo nudi sa 0,13. Definicija u katalogu se nije promijenila.

**Uticaj**  Novi proračun može nenamjerno koristiti koeficijente prethodnog izbora.

**Dokaz**  [snimci/odabir_ba/zadrzan-koef.png](snimci/odabir_ba/zadrzan-koef.png) · [snimak](snimci/vlastite_ba/rezultat-poslije-promjene-QAET.png)

**Povezani testovi**  `OWN-ba-poslije-promjene-QAET`, `OWN-en-poslije-promjene-QAET`, `OWN-fr-poslije-promjene-QAET`, `SEL-ba-opcija-izvor`, `SEL-en-opcija-izvor`, `SEL-fr-opcija-izvor` · [sve veze za G13 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/project/method_selection.py:114–138,185–215,300–315

**Osnova ocjene**  Potvrđeno. options ostaje u instanci, indeksiran samo metodom. Pri promjeni izvora briše se plan, a ne prikazuje se oznaka prethodne izmjene.

**Preporučena izmjena**  Odvojiti jednokratne vrijednosti od trajnih postavki projekta i prikazati aktivna odstupanja.

**Regresijska provjera**  Dva proračuna, promjena izvora i perioda, drugi projekat te ponovno otvaranje s provjerom vrijednosti u svakom zapisu.

**Zasebna provjera**  Iz korijena repozitorija pokreni `QA_PRATI=1 .venv/bin/python -B qa/srclet_20261212_174013/testovi/paket.py jedan odabir_ba --parent qa/kriticni`. U novoj matrici pogledaj `SEL-ba-opcija-izvor`. Ishod izdvojenog pokušaja u ovoj verziji je FAIL. [Popis komandi i dokaza](inventar/kriticni.csv).

<a id="g14"></a>

## G14 · P0 · Razlomljen mjesec u katalogu se tiho skraćuje

**Učestalost**  48/48 usporedivih pokušaja. Prvi krug ima 12 FAIL.

**Ulaz ili skripta**  [podaci/ucestalost/pozitivan.csv](podaci/ucestalost/pozitivan.csv)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Otvori katalog → Weibull → Koeficijenti metode. Postavi month na 8,75 i sačuvaj. Uvezi pozitivni niz i izračunaj bez otvaranja dodatnih opcija.

**Očekivano**  Odbiti vrijednost izvan skupa cijelih mjeseci 1–12.

**Dobijeno**  Katalog čuva 8,75. Proračun koristi mjesec 8 i daje 51,920541 mm bez upozorenja. Direktni test potvrđuje sva rangiranja. Mjesečno polje u Odabiru metoda ima nula decimala.

**Uticaj**  Obrađen je period koji korisnik nije pravilno definisao.

**Dokaz**  [logovi/mjesec_ba_weibull.json](logovi/mjesec_ba_weibull.json) · [snimak](snimci/mjesec_ba/rezultat.png)

**Povezani testovi**  `MJE-ba-obracun`, `MJE-ba-unos`, `MJE-en-obracun`, `MJE-en-unos`, `MJE-fr-obracun`, `MJE-fr-unos`, `NUM-FRAC-month-adamowski`, `NUM-FRAC-month-california`, `NUM-FRAC-month-cunnane`, `NUM-FRAC-month-hazen`, `NUM-FRAC-month-sevruk`, `NUM-FRAC-month-weibull_normal` · [sve veze za G14 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/methods/catalog.py:478–495, windows/project/method_selection.py:203–211 i plambas/frequency.py:22

**Osnova ocjene**  Potvrđeno. Katalog koristi float, a odabir i račun int bez prethodne provjere cjelobrojnosti.

**Preporučena izmjena**  Uvesti istu provjeru vrijednosti pri unosu, učitavanju i neposredno prije računanja.

**Regresijska provjera**  Odbiti 0, 8,75 i 13, prihvatiti 8 te provjeriti oporavak i ranije rezultate.

**Zasebna provjera**  Iz korijena repozitorija pokreni `QA_PRATI=1 .venv/bin/python -B qa/srclet_20261212_174013/testovi/paket.py jedan mjesec_ba --parent qa/kriticni`. U novoj matrici pogledaj `MJE-ba-obracun`. Ishod izdvojenog pokušaja u ovoj verziji je FAIL. [Popis komandi i dokaza](inventar/kriticni.csv).

<a id="g15"></a>

## G15 · P0 · Ručni unos nestane poslije greške upisa

**Učestalost**  12/12 usporedivih pokušaja. Prvi krug ima 3 FAIL.

**Ulaz ili skripta**  [podaci/kontrola/hidro.csv](podaci/kontrola/hidro.csv)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Novi projekat → odaberi privremeni folder bez prava pisanja → Ručni unos. Dodaj Deficit te unesi godinu 2025, mjesec 1 i 34 mm. Sačuvaj, vrati se na Nazad, ispravi folder i ponovo otvori ručni unos.

**Očekivano**  Sačuvan nacrt redova, mapiranje i sve ispravne vrijednosti do uspješnog upisa ili izričitog odustajanja.

**Dobijeno**  Poruka o neuspjelom upisu je prikazana. Nakon ispravke ostanu samo dva prazna polja. Kod uvoza je ponovni pokušaj uspio.

**Uticaj**  Korisnik mora iznova upisati sve podatke. CSV je korišten samo kao kontrola uvoza.

**Dokaz**  [snimci/konflikti_ba/unos-odbijen.png](snimci/konflikti_ba/unos-odbijen.png) · [snimak](snimci/konflikti_ba/oporavak-rucno.png)

**Povezani testovi**  `SUK-ba-rucno-povratak`, `SUK-en-rucno-povratak`, `SUK-fr-rucno-povratak` · [sve veze za G15 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/project/monthly_import.py:118–127 i windows/project/data_editor.py

**Osnova ocjene**  Potvrđeno otvaranjem novog obrasca poslije greške. Prije uspješnog kreiranja projekta prethodna instanca prestaje biti dostupna.

**Preporučena izmjena**  Zadržati nacrt na čarobnjaku i nakon greške ponovo prikazati iste redove.

**Regresijska provjera**  U testnom folderu odbiti upis, promijeniti odredište, sačuvati i uporediti sve ćelije.

**Zasebna provjera**  Iz korijena repozitorija pokreni `QA_PRATI=1 .venv/bin/python -B qa/srclet_20261212_174013/testovi/paket.py jedan konflikti_ba --parent qa/kriticni`. U novoj matrici pogledaj `SUK-ba-rucno-povratak`. Ishod izdvojenog pokušaja u ovoj verziji je FAIL. [Popis komandi i dokaza](inventar/kriticni.csv).

<a id="g16"></a>

## G16 · P0 · Dnevni hidromodul prihvata negativnu dubinu i više od 24 sata rada

**Učestalost**  32/32 usporedivih pokušaja. Prvi krug ima 8 FAIL.

**Ulaz ili skripta**  [podaci/domet/dnevni.csv](podaci/domet/dnevni.csv)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Uvezi dnevnu dubinu −1 mm. Odaberi dnevni hidromodul i izvezi. U novom projektu za 2,5 mm iz podaci/minimalni/q_daily.csv upiši 86401 sekundu.

**Očekivano**  Dnevna dubina ≥ 0 i radno vrijeme u intervalu (0, 86400] s/dan.

**Dobijeno**  Za −1 mm dobije se −0,115741 L/s/ha. Pri 86401 s program daje 0,289349 L/s/ha. Nulta dužina rada je zasebno odbijena.

**Uticaj**  Izvještaj sadrži fizički nemoguć protok ili raspored.

**Dokaz**  [izvozi/granice_ba/dnevni-q_daily.csv](izvozi/granice_ba/dnevni-q_daily.csv) · [snimak](snimci/jedinice_ba/q_daily-rezultat.png)

**Povezani testovi**  `DOMGUI-ba-q_daily`, `DOMGUI-en-q_daily`, `DOMGUI-fr-q_daily`, `GR-ba-dnevni-q_daily`, `GR-en-dnevni-q_daily`, `GR-fr-dnevni-q_daily`, `NUM-Q-q_daily--1`, `NUM-Q-sec-86401` · [sve veze za G16 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  plambas/method_series.py:145–190, windows/project/method_selection.py:279–306

**Osnova ocjene**  Potvrđeno u GUI-ju i u modulu. Posebna zabrana negativnog D vezana je za q24. Dnevna formula ostaje izračunljiva izvan fizičkih granica.

**Preporučena izmjena**  Dodati domenske granice za dailyDepth i seconds, navesti red i jedinicu.

**Regresijska provjera**  Dnevna dubina −1, 0, 2,5 uz 0, 3600, 43200, 86400 i 86401 s.

**Zasebna provjera**  Iz korijena repozitorija pokreni `QA_PRATI=1 .venv/bin/python -B qa/srclet_20261212_174013/testovi/paket.py jedan granice_ba --parent qa/kriticni`. U novoj matrici pogledaj `GR-ba-dnevni-q_daily`. Ishod izdvojenog pokušaja u ovoj verziji je FAIL. [Popis komandi i dokaza](inventar/kriticni.csv).

<a id="g17"></a>

## G17 · P0 · Fizički nemogući ulazi i koeficijenti stižu do sačuvanih ET i zračenja

**Učestalost**  192/192 usporedivih pokušaja. Prvi krug ima 48 FAIL.

**Ulaz ili skripta**  [podaci/domet/opis.csv](podaci/domet/opis.csv)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Uvezi podaci/domet/ra.csv s Ra=−5. Izračunaj HS i procjenu zračenja. Zasebno probaj negativni pritisak pare, Rs i kRs. Za ispravan minimalni HS upiši kRs=−0,4 u Koeficijentima metode.

**Očekivano**  Prijaviti neispravnu veličinu, red i jedinicu ili izričito obrazložiti izuzetak prije računanja.

**Dobijeno**  Ra=−5 daje HS −16,9935 mm/mjesec. kRs=−0,4 daje HS −209,468 i zračenje −38,7979 MJ/m²/dan. FAO prihvati i ea=−1 uz poznat Rn. Detalji ulaza u tabeli veza. Negativan Rn kao takav nije osuđen.

**Uticaj**  Aritmetički izračunljive vrijednosti mogu biti naučno neupotrebljive i ući u izvještaj.

**Dokaz**  [snimci/jedinice_ba/hs-rezultat.png](snimci/jedinice_ba/hs-rezultat.png) · [snimak](snimci/jedinice_ba/rs_est-rezultat.png)

**Povezani testovi**  `DOMGUI-ba-hs`, `DOMGUI-ba-rs_est`, `DOMGUI-en-hs`, `DOMGUI-en-rs_est` i još 44 · [sve veze za G17 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  plambas/hydrology.py:60–149, plambas/method_series.py:96–190

**Osnova ocjene**  Potvrđene rupe u provjeri domena. Postoje provjere drugih veličina i posebnih grana. Za negativno trajanje dnevne svjetlosti ispitivan je samo računski ulaz.

**Preporučena izmjena**  Definisati domen po fizičkoj veličini i modelu te primijeniti i na alternativne ulaze. Izričito označiti fizičku nedosljednost nultog godišnjeg indeksa uz pozitivan mjesec.

**Regresijska provjera**  Uvesti kontrolne CSV-ove iz domet i svaki put promijeniti samo sporni ulaz. Zadržati valjane slučajeve uključujući dopuštenu negativnu neto radijaciju.

**Zasebna provjera**  Iz korijena repozitorija pokreni `QA_PRATI=1 .venv/bin/python -B qa/srclet_20261212_174013/testovi/paket.py jedan granice_ba --parent qa/kriticni`. U novoj matrici pogledaj `GR-ba-para-fao56`. Ishod izdvojenog pokušaja u ovoj verziji je FAIL. [Popis komandi i dokaza](inventar/kriticni.csv).

<a id="g22"></a>

## G22 · P0 · Zaklonjena potvrda prima Enter i briše projekat na Openboxu

**Učestalost**  42/42 usporedivih pokušaja. Prvi krug ima 9 FAIL.

**Ulaz ili skripta**  [testovi/slojevi.py](testovi/slojevi.py)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Na X11 s Openboxom napravi testni projekat, zatvori ga i otvori Ctrl+O. Odaberi ga i klikni Obriši. Pokušaj mišem odustati u potvrdi. Zatim probaj Esc. Na novoj kopiji probaj Enter umjesto Esc, prema testovi/potvrde.py.

**Očekivano**  Vidljiva modalna potvrda iznad prozora s listom, oba izbora dostupna mišem.

**Dobijeno**  Lista prekriva potvrdu. Na koordinatama odustajanja nalazi se drugi prozor. Klik ne zatvara potvrdu. Esc radi. Stvarni Enter briše projekat bez vidljive potvrde na 1366 × 768 i 1920 × 1080. U i3 se ista potvrda vidi.

**Uticaj**  Korisnik koji misli da se prozor zaglavio može pritiskom na Enter nepovratno obrisati čitav projekat.

**Dokaz**  [snimci/oznake/ekran_1366_100_ba-brisanje.png](snimci/oznake/ekran_1366_100_ba-brisanje.png) · [snimak](snimci/potvrde_768_ba/stvarno.png)

**Povezani testovi**  `POT-HD-ba-enter`, `POT-HD-en-enter`, `POT-HD-fr-enter`, `POT-ba-enter`, `POT-en-enter`, `POT-fr-enter`, `X11-ba-potvrda`, `X11-en-potvrda`, `X11-fr-potvrda` · [sve veze za G22 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/project/open_project.py:23 i 122–138

**Osnova ocjene**  Potvrđeni poredak X11 prozora i pogodak miša. Lista ima WindowStaysOnTopHint, a QMessageBox nema roditelja. Na Openboxu su potvrđeni fokus i brisanje u 6/6 slučajeva. U i3 je potvrda bila vidljiva 6/6 puta. Razlika je vezana za okruženje. Detalji su u inventar/potvrde.csv.

**Preporučena izmjena**  Vezati potvrdu za dijalog liste, ukloniti nepotrebno stalno podizanje i kao sigurno zadano dugme postaviti Odustani.

**Regresijska provjera**  Na tri jezika provjeriti vidljivost, stvarni klik na Ne i Da, zadanu radnju tipke Enter, Esc te stanje na disku. Ponoviti na Windowsu.

**Zasebna provjera**  Iz korijena repozitorija pokreni `QA_PRATI=1 .venv/bin/python -B qa/srclet_20261212_174013/testovi/paket.py jedan potvrde_ba --parent qa/kriticni`. U novoj matrici pogledaj `POT-ba-enter`. Ishod izdvojenog pokušaja u ovoj verziji je FAIL. [Popis komandi i dokaza](inventar/kriticni.csv).

<a id="g70"></a>

## G70 · P0 · Izvoz primjera iz kataloga prepisuje izvorni Excel i opis projekta

**Učestalost**  30/30 usporedivih pokušaja. Prvi krug ima 6 FAIL.

**Ulaz ili skripta**  [podaci/kontrola/hidro.csv](podaci/kontrola/hidro.csv)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. U potrošnoj kopiji uvezi niz i zatvori projekat. Otvori Ctrl+T, izaberi q₂₄ i Izvezi primjer podataka. Kao cilj upiši punu putanju do data.xlsx i potvrdi zamjenu. Ponovi na svježem data.json.

**Očekivano**  Zaštita obje projektne datoteke, uz prijedlog drugog mjesta i CSV nastavka.

**Dobijeno**  Obje mete nakon standardne potvrde imaju SHA-256 izvornog q24.csv. Izvorni Excel gubi format i podatke, a JSON više nije čitljiv. Kopije su vraćene za provjeru oporavka.

**Uticaj**  Korisnik može uništiti izvorni projekat čak i ako inače poštuje zaštitu pri izvozu rezultata.

**Dokaz**  [izvozi/obrasci_ba/data.xlsx.poslije.dokaz](izvozi/obrasci_ba/data.xlsx.poslije.dokaz) · [snimak](snimci/obrasci_ba/primjer-data.json.png)

**Povezani testovi**  `OBR-ba-primjer-data.json`, `OBR-ba-primjer-data.xlsx`, `OBR-en-primjer-data.json`, `OBR-en-primjer-data.xlsx`, `OBR-fr-primjer-data.json`, `OBR-fr-primjer-data.xlsx` · [sve veze za G70 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/methods/catalog.py:545–558

**Osnova ocjene**  Potvrđeno bajtovima i kodom. export_example odbija samo zamjenu vlastitog primjera. Izostaje provjera odredišta.

**Preporučena izmjena**  Uvesti zajedničku zaštitu projektnih i aplikacijskih fajlova za sve vrste izvoza. Ograničiti primjere na CSV.

**Regresijska provjera**  Pokušati potvrditi zamjenu data.xlsx, data.json, inputs.json i sačuvanog rezultata. Provjeriti sažetke i otvaranje bez obnove.

**Zasebna provjera**  Iz korijena repozitorija pokreni `QA_PRATI=1 .venv/bin/python -B qa/srclet_20261212_174013/testovi/paket.py jedan obrasci_ba --parent qa/kriticni`. U novoj matrici pogledaj `OBR-ba-primjer-data.xlsx`. Ishod izdvojenog pokušaja u ovoj verziji je FAIL. [Popis komandi i dokaza](inventar/kriticni.csv).

<a id="g76"></a>

## G76 · P0 · Neuspjelo premještanje može drugoj formuli dodijeliti izbor prve

**Učestalost**  60/60 usporedivih pokušaja. Prvi krug ima 12 FAIL.

**Ulaz ili skripta**  [podaci/kontrola/hidro.csv](podaci/kontrola/hidro.csv)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. U kopiji u Ctrl+T napravi QA1 u grupi ET, oznaka QAMOVE, izlaz QAizlaz, mm, izraz D. Sačuvaj. Preimenuj u QA2, premjesti u ostale i upiši 2 * D. Zabrani upis u prvobitnu mapu methods/eto pa sačuvaj. Nakon poruke vrati dozvole, zatvori katalog, uvezi hidro.csv i označi QA1. Dodaj u plan i izračunaj.

**Očekivano**  Pri grešci ostaje jedna ranija definicija. QA1 daje 24,192, 25,056, 25,920 i 26,784 mm.

**Dobijeno**  Dva fajla imaju isti ID, različita imena i formule. Klik na QA1 dodaje QA2 u plan i snima 48,384, 50,112, 51,840 i 53,568 mm. Novo ime se može uočiti u planu, bez upozorenja o promjeni metode.

**Uticaj**  Dvostruke vrijednosti uprkos izboru prvobitne metode. Upis je prijavio grešku, ali se djelimična izmjena ipak koristi.

**Dokaz**  [projekti/prenos_ba](projekti/prenos_ba) · [snimak](snimci/prenos_ba/brojevi.png)

**Povezani testovi**  `PRN-ba-brojevi`, `PRN-ba-izbor1`, `PRN-ba-ponovo`, `PRN-ba-upis`, `PRN-en-brojevi`, `PRN-en-izbor1`, `PRN-en-ponovo`, `PRN-en-upis`, `PRN-fr-brojevi`, `PRN-fr-izbor1`, `PRN-fr-ponovo`, `PRN-fr-upis` · [sve veze za G76 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/methods/catalog.py:534–543, plambas/monthly_results.py:26–42 te windows/project/method_selection.py:217–232 i 317–321

**Osnova ocjene**  Potvrđeno datotekama, snimkom odabira, planom i rezultatom. Novi zapis nastaje prije brisanja starog. U pregledu je ključ samo ID.

**Preporučena izmjena**  Učiniti premještanje nedjeljivim uz povrat prethodnog stanja. Pri učitavanju zaustaviti izbor dvosmislenih ID-jeva i navesti sukobljene fajlove.

**Regresijska provjera**  Prisiliti odbijanje brisanja tek nakon novog upisa. Ponovo otvoriti katalog, provjeriti jedinstvenost ID-ja i porediti klik, formulu, plan i niz.

**Zasebna provjera**  Iz korijena repozitorija pokreni `QA_PRATI=1 .venv/bin/python -B qa/srclet_20261212_174013/testovi/paket.py jedan prenos_ba --parent qa/kriticni`. U novoj matrici pogledaj `PRN-ba-brojevi`. Ishod izdvojenog pokušaja u ovoj verziji je FAIL. [Popis komandi i dokaza](inventar/kriticni.csv).

<a id="g80"></a>

## G80 · P0 · Nevažeće korisničko rangiranje daje sačuvan kvantil bez upozorenja

**Učestalost**  150/150 usporedivih pokušaja. Prvi krug ima 30 FAIL.

**Ulaz ili skripta**  [podaci/ucestalost/pet.csv](podaci/ucestalost/pet.csv)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Prilagodi → Metode → Učestalost. Dodaj metodu QAREV s formulom 1 − r / (n + 1) i QAFLAT s formulom 0.4. Izaberi normalnu raspodjelu. Uvezi niz 10, 20, 30, 40, 50 za avgust, odaberi manjak i pokreni svaku metodu za 2 i 5 godina. Za kontrolu ponovi s r / (n + 1).

**Očekivano**  Kod različitih vrijednosti složenih silazno vjerovatnoće prevazilaženja moraju strogo rasti. Tražiti ispravku ako su obrnute ili jednake. Kontrolna normalna prava daje 30 i 47,7533455460 mm.

**Dobijeno**  Obrnuti smjer daje 30 i 12,2466544540 mm. Stalna vjerovatnoća 0,4 daje oko 15 i 64,8301277075 mm uz RankWarning samo u konzoli. Obje metode su dostupne i zapisi ostaju na disku.

**Uticaj**  Korisnik može zamijeniti vjerovatnoću prevazilaženja i neprevazilaženja ili prilagoditi neodređenu pravu i usvojiti nereprezentativan manjak. Vidljivo je i pogrešno izračunato q₂₄. Šest ugrađenih rangiranja ovdje nije predmet nalaza.

**Dokaz**  [izdanje/logovi/dijagnostika_ba.log](izdanje/logovi/dijagnostika_ba.log) · [snimak](snimci/dijagnostika_ba/izbor.png)

**Povezani testovi**  `DIJ-ba-izbor-QAFLAT`, `DIJ-ba-izbor-QAREV`, `DIJ-ba-rezultat-QAFLAT2`, `DIJ-ba-rezultat-QAFLAT5` i još 26 · [sve veze za G80 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  plambas/frequency.py:43–46,54–68 i windows/methods/catalog.py:483–493

**Osnova ocjene**  Potvrđena provjera granica [0,1]. Nema provjere smjera i različitosti pozicija. Ovdje je greška validacije korisničke formule. Kvantil za nevažeće rangove nije određen.

**Preporučena izmjena**  Pri snimanju provjeriti probne rangove, pri izvršenju stvarne rangove i podskup pozitivnih mjerenja. Zaustaviti račun kada prilagodba nema dovoljan rang.

**Regresijska provjera**  Za sva tri jezika zadržati kontrolu 30 i 47,7533455460 mm te spriječiti obračun pogrešnih formula s jasnom porukom. Provjeriti i slučaj izvan [0,1].

**Zasebna provjera**  Iz korijena repozitorija pokreni `QA_PRATI=1 .venv/bin/python -B qa/srclet_20261212_174013/testovi/paket.py jedan dijagnostika_ba --parent qa/kriticni`. U novoj matrici pogledaj `DIJ-ba-rezultat-QAREV5`. Ishod izdvojenog pokušaja u ovoj verziji je FAIL. [Popis komandi i dokaza](inventar/kriticni.csv).

<a id="g83"></a>

## G83 · P0 · Stari prozor može upisati rezultat u drugi projekat istog imena

**Učestalost**  36/36 usporedivih pokušaja. Prvi krug ima 9 FAIL.

**Ulaz ili skripta**  [podaci/kontrola/hidro.csv](podaci/kontrola/hidro.csv)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Na kopiji uvezi hidro.csv za stanicu A, pripremi q₂₄. Ostavi otvoreno. Kroz Ctrl+O obriši samo ovaj testni projekat. Probaj upis, zatim pod istim nazivom napravi stanicu B iz podaci/ucestalost/pet.csv. Sačuvaj i zatvori. U prozoru A potvrdi stari plan i poslije otvori B.

**Očekivano**  Blokirati brisanje aktivnog projekta ili zatvoriti vezane prozore. Stanica B nakon prve izrade ima pet ulaza i praznu historiju.

**Dobijeno**  Prozor A ostaje aktivan. Dok nema mape prijavi grešku. Čim se napravi B, isti klik upiše u B četiri rezultata za A iz perioda februar 2023 – juli 2024, prvi 0,1 L/s/ha. B ima pet avgusta iz 1995–1999. Ponovno otvaranje prikazuje tuđi račun. Zaseban novi proračun B koristi pet ispravnih mjerenja.

**Uticaj**  Rezultati jedne stanice prelaze u historiju druge stanice. Izvorna radna knjiga B ostaje ispravna.

**Dokaz**  [snimci/ime_opet_ba/B.png](snimci/ime_opet_ba/B.png) · [snimak](snimci/ime_opet_ba/otvoren.png)

**Povezani testovi**  `IME-ba-aktivan`, `IME-ba-ponovo`, `IME-ba-upis`, `IME-en-aktivan`, `IME-en-ponovo`, `IME-en-upis`, `IME-fr-aktivan`, `IME-fr-ponovo`, `IME-fr-upis` · [sve veze za G83 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/project/open_project.py:140–151, windows/project/method_selection.py:335–356, plambas/monthly_results.py:156–161

**Osnova ocjene**  Potvrđeno u zapisima poslije ponovnog otvaranja. Identitet mape u starom prozoru svodi se na putanju. Prilikom upisa nema provjere identiteta nove stanice.

**Preporučena izmjena**  Vezati prozor i plan za trajni identifikator i reviziju projekta. Provjeriti ih prije upisa i obavijestiti sve prozore pri brisanju.

**Regresijska provjera**  Stanice A i B na istoj putanji moraju imati različite identifikatore, a B ne smije sadržavati podatke ili historiju A.

**Zasebna provjera**  Iz korijena repozitorija pokreni `QA_PRATI=1 .venv/bin/python -B qa/srclet_20261212_174013/testovi/paket.py jedan ime_opet_ba --parent qa/kriticni`. U novoj matrici pogledaj `IME-ba-upis`. Ishod izdvojenog pokušaja u ovoj verziji je FAIL. [Popis komandi i dokaza](inventar/kriticni.csv).

<a id="g18"></a>

## G18 · P1 · Četiri ET metode na hladnom nizu daju negativnu ET₀ bez upozorenja

**Učestalost**  64/64 usporedivih pokušaja. Prvi krug ima 16 FAIL.

**Ulaz ili skripta**  [podaci/domet/hladno.csv](podaci/domet/hladno.csv)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Uvezi red s Tmin=−30, Tmean=−24, Tmax=−18 °C i Ra=28. Odvojeno izaberi HS, AHS, Trajković i ATRAJ. Sačuvaj svaki izračun.

**Očekivano**  Navesti da je ulaz izvan područja pouzdane primjene i spriječiti nekritično prosljeđivanje u bilans.

**Dobijeno**  HS i AHS daju −17,4560 mm za mjesec, Trajković i ATRAJ −14,4835 mm. Nema upozorenja.

**Uticaj**  Daljnji bilans iz toga može zaključiti da postoji dodatna voda.

**Dokaz**  [reference/brojevi_kontrole.csv.gz](reference/brojevi_kontrole.csv.gz) · [snimak](snimci/granice_ba/hladno-ahs.png)

**Povezani testovi**  `DOM-HLAD-ahs`, `DOM-HLAD-atraj`, `DOM-HLAD-hs`, `DOM-HLAD-traj` i još 12 · [sve veze za G18 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  plambas/method_series.py:96–193 i odgovarajuće definicije u methods/eto/

**Osnova ocjene**  Potvrđen rezultat direktnog izraza i GUI-ja. Ovo je pitanje područja primjene empirijske relacije. Nije utvrđena greška u prepisu jednačine.

**Preporučena izmjena**  Dokumentovati granice svake metode i postupak izvan njih. Prije eventualnog ograničavanja na nulu tražiti naučnu odluku.

**Regresijska provjera**  Testirati temperature ispod, na i iznad nule izraza za temperaturu, uključujući lokalne koeficijente.

<a id="g19"></a>

## G19 · P1 · Nedostajući red sakrije objavljene izlaze ili blokira cijeli izvoz

**Učestalost**  76/76 usporedivih pokušaja. Prvi krug ima 12 BLOCKED, 7 FAIL.

**Ulaz ili skripta**  [podaci/praznine/sredina.csv](podaci/praznine/sredina.csv)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. U Prilagodi → Metode napravi QAMISS s objavljenim korakom QAprvi=2*D i formulom QAprvi+1 u mm. Uvezi sredina.csv i izračunaj. Ponovi s prvi.csv i potpun.csv.

**Očekivano**  Sačuvati prazninu, prikazati sve kasnije rezultate i QAprvi te izvesti tabelu u četiri formata.

**Dobijeno**  Prazna prva vrijednost uklanja cijelu kolonu s ekrana. Vrijednost −999 usred niza daje poruku 'outputs', nedovršenu tabelu i ugašen izvoz. Podaci na disku su ispravni. Blokirano 12 pokušaja izvoza na tri jezika.

**Uticaj**  Korisnik ne može dobiti izvještaj iako su vrijednosti izračunate.

**Dokaz**  [logovi/praznine_ba_sredina_tabela.json](logovi/praznine_ba_sredina_tabela.json) · [snimak](snimci/praznine_ba/sredina-rezultat.png)

**Povezani testovi**  `PRE-52`, `RUP-ba-prvi-prikaz`, `RUP-ba-sredina-csv`, `RUP-ba-sredina-prikaz` i još 15 · [sve veze za G19 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/project/calculations.py:344–402

**Osnova ocjene**  Potvrđeno. Popis dodatnih ključeva se čita samo iz prvog reda. Kasniji redovi se indeksiraju bez provjere postoji li outputs.

**Preporučena izmjena**  Uzeti uređenu uniju svih izlaza, praznine prikazati crticom i omogućiti izvoz sa statusom po mjesecu.

**Regresijska provjera**  Pomjeriti prazno i −999 s početka na sredinu i kraj. Provjeriti ponovni odabir, sve ćelije i četiri formata te pravu nulu.

<a id="g20"></a>

## G20 · P1 · Jedan skraćen JSON sruši cijelu aplikaciju pri otvaranju kataloga ili projekta

**Učestalost**  36/36 usporedivih pokušaja. Prvi krug ima 9 FAIL.

**Ulaz ili skripta**  [testovi/katalog_kvar.py](testovi/katalog_kvar.py)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. U zasebnoj potrošnoj kopiji prije pokretanja ostavi samo {"name": u methods/others/q24.json. Pokreni i pritisni Ctrl+T. Ponovi od čiste kopije za parameters/basic/Deficit.json uz Ctrl+N te parameters/changable/as.json uz Ctrl+R.

**Očekivano**  Prepoznati neispravnu definiciju, navesti datoteku i dopustiti siguran nastavak ili oporavak.

**Dobijeno**  Glavni prozor se otvori. Komanda završava proces signalom SIGABRT (−6) uz JSONDecodeError. Poslije vraćanja datoteke ista komanda radi.

**Uticaj**  Jedna oštećena definicija može prekinuti rad i u drugim otvorenim projektima.

**Dokaz**  [logovi/ostecen_metoda_ba_kvar.log](logovi/ostecen_metoda_ba_kvar.log)

**Povezani testovi**  `OST-ba-koef-kvar`, `OST-ba-metoda-kvar`, `OST-ba-osnovni-kvar`, `OST-en-koef-kvar`, `OST-en-metoda-kvar`, `OST-en-osnovni-kvar`, `OST-fr-koef-kvar`, `OST-fr-metoda-kvar`, `OST-fr-osnovni-kvar` · [sve veze za G20 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  plambas/monthly_results.py:26–66, plambas/monthly_data.py:18–28, windows/parameters/catalog.py:89–106

**Osnova ocjene**  Potvrđeno kroz neizmijenjeni srclet.py i sačuvane tragove izuzetaka. Oštećenje je namjerno izazvano izvan aplikacije.

**Preporučena izmjena**  Validirati svaku definiciju na ulazu u katalog. Prikazati zbirni spisak problema, sačuvati oštećenu datoteku i onemogućiti pogođene zavisnosti.

**Regresijska provjera**  Pokrenuti tri procesa s neispravnim datotekama na svakom jeziku, zatim vratiti svaku i potvrditi ponovni rad.

<a id="g21"></a>

## G21 · P1 · Nakon nasilnog prekida ostane neoznačen dio lanca

**Učestalost**  12/12 usporedivih pokušaja. Prvi krug ima 3 FAIL.

**Ulaz ili skripta**  [podaci/trajanje/m24.csv](podaci/trajanje/m24.csv)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. U kopiji odaberi HS → Thornthwaiteov bilans → q₂₄ → Weibull. Prekini samo testni proces nakon prvog objavljenog rezultata, kao u testovi/prekid.py. Otvori isti projekat pa ponovi račun.

**Očekivano**  Objaviti cijeli lanac zajedno ili jasno ponuditi oporavak nepotpunog računa.

**Dobijeno**  Poslije SIGKILL vidljiv je jedan od četiri koraka, HS s 24 čitljiva reda, bez upozorenja. Ponovni račun ostavlja pet zapisa.

**Uticaj**  Moguće je nastaviti iz pogrešnog pokušaja ili propustiti završni izvještaj.

**Dokaz**  [snimci/prekid_ba/stanje-nakon-prekida.png](snimci/prekid_ba/stanje-nakon-prekida.png) · [snimak](snimci/prekid_en/stanje-nakon-prekida.png)

**Povezani testovi**  `KILL-ba-lanac`, `KILL-en-lanac`, `KILL-fr-lanac` · [sve veze za G21 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/project/method_selection.py:335–363 i plambas/monthly_results.py:156–163

**Osnova ocjene**  Potvrđeno stvarnim prekidom. Upis je atomski za pojedinačni JSON. Obrada OSError može vratiti uredno stanje samo dok proces još radi.

**Preporučena izmjena**  Dodati identifikator i trajnu oznaku završenog lanca ili pripremiti sve u posebnom direktoriju i objaviti ih jednom operacijom.

**Regresijska provjera**  Prekinuti proces poslije prvog, srednjeg i posljednjeg preimenovanja. Provjeriti ponovni ulazak i broj završenih lanaca.

<a id="g23"></a>

## G23 · P1 · Neuspjelo brisanje uklanja projekat iz liste

**Učestalost**  12/12 usporedivih pokušaja. Prvi krug ima 3 FAIL.

**Ulaz ili skripta**  [testovi/konflikti.py](testovi/konflikti.py)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Kreiraj testni projekat u potrošnoj kopiji. Oduzmi dozvolu upisa u roditeljski direktorij kao u scenariju konflikata. U Ctrl+O potvrdi brisanje. Provjeri listu i disk.

**Očekivano**  U slučaju greške zadržati projekat na listi i obrazložiti neuspjeh.

**Dobijeno**  Projekat je ostao na disku, uklonjen je iz trenutne liste i nema poruke.

**Uticaj**  Korisnik se može pogrešno pouzdati u brisanje, uključujući brisanje osjetljivih podataka.

**Dokaz**  [snimci/konflikti_ba/poslije-brisanja.png](snimci/konflikti_ba/poslije-brisanja.png) · [snimak](snimci/konflikti_en/poslije-brisanja.png)

**Povezani testovi**  `SUK-ba-brisanje`, `SUK-en-brisanje`, `SUK-fr-brisanje` · [sve veze za G23 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/project/open_project.py:140–154

**Osnova ocjene**  Potvrđeno. Poziv rmtree koristi ignore_errors=True nakon čega se uklanja izabrana stavka.

**Preporučena izmjena**  Prijaviti OSError, ponovo očitati direktorij i upozoriti na eventualno djelimično brisanje.

**Regresijska provjera**  Testirati zabranu upisa roditelju i jednoj podmapi, zatim uspješno brisanje nakon povratka ovlasti.

<a id="g24"></a>

## G24 · P1 · Uvoz prihvata fizički nedosljedna mjerenja bez upozorenja

**Učestalost**  72/72 usporedivih pokušaja. Prvi krug ima 18 FAIL.

**Ulaz ili skripta**  [podaci/greske/min_max.csv](podaci/greske/min_max.csv)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. U novom projektu uvezi min_max.csv i sačuvaj. Ponovi za kriva_sirina, minus_deficit, neg_kisa, vlaga0 i vlaga100 iz istog direktorija.

**Očekivano**  Prije upisa prepoznati domenu konkretne veličine i navesti sporni red, kolonu i vrijednost.

**Dobijeno**  Prihvaćeni su Tmin>Tmax, Φ=100°, relativna vlažnost ispod 0 ili iznad 100 %, negativna padavina i negativan manjak.

**Uticaj**  Korisnik nema priliku na vrijeme prepoznati krivu kolonu, jedinicu ili mjerenje. Ponašanje kasnije zavisi od metode.

**Dokaz**  [snimci/lose_ba/kriva_sirina-pregled.png (ponovljeni snimak)](izdanje/ponovljeno/snimci/lose_ba/kriva_sirina-pregled.png) · [snimak (ponovljeni snimak)](izdanje/ponovljeno/snimci/lose_ba/min_max-pregled.png)

**Povezani testovi**  `BAD-ba-kriva_sirina`, `BAD-ba-min_max`, `BAD-ba-minus_deficit`, `BAD-ba-neg_kisa` i još 14 · [sve veze za G24 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  plambas/monthly_data.py:75–111, windows/project/monthly_import.py:180–197

**Osnova ocjene**  Potvrđeno u GUI-ju i zapisima. Provjeravaju se broj, kalendar, duplikati i mapiranje. Nisu provedene sve fizičke provjere.

**Preporučena izmjena**  Dodati provjere po parametru, povezane granice i pregled s povratkom na sporni red. Ostaviti dopuštene negativne temperature.

**Regresijska provjera**  Za svaki parametar uvesti dvije granične i dvije neispravne vrijednosti, uključujući red izvan pregleda i −999.

<a id="g25"></a>

## G25 · P1 · Početni obrazac za stanicu zaobilazi provjeru koordinata

**Učestalost**  12/12 usporedivih pokušaja. Prvi krug ima 3 FAIL.

**Ulaz ili skripta**  [testovi/projekat.py](testovi/projekat.py)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Izaberi Novi projekat, unesi naziv i širinu 99°, dužinu −199° i visinu 99.999 m. Klikni Dalje. Uporedi s provjerama u Uredi podatke projekta.

**Očekivano**  Ista kontrola dopuštenih vrijednosti pri stvaranju i pri uređivanju.

**Dobijeno**  Prvi obrazac prelazi na uvoz bez upozorenja. Naknadni editor odbija neispravne koordinate.

**Uticaj**  Pogrešan položaj stanice može uticati na zračenje i godišnji račun.

**Dokaz**  [snimci/wizard_ba/koordinate.png](snimci/wizard_ba/koordinate.png) · [snimak](snimci/wizard_en/koordinate.png)

**Povezani testovi**  `PR-ba-koordinate`, `PR-en-koordinate`, `PR-fr-koordinate` · [sve veze za G25 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/project/monthly_import.py:109–128, windows/project/data_editor.py

**Osnova ocjene**  Potvrđena razlika u provjeri. Ovaj slučaj mjeri prelazak stranice. Nije dokaz da je svaka metoda prihvatila iste koordinate.

**Preporučena izmjena**  Dijeliti funkciju provjere širine, dužine, visine i decimalnog znaka između obrazaca.

**Regresijska provjera**  Iste koordinate na granici i izvan nje upisati u oba obrasca, za ručni unos i za uvoz.

<a id="g26"></a>

## G26 · P1 · Katalog dopušta dvosmislen ili neizvršiv slijed koraka

**Učestalost**  48/48 usporedivih pokušaja. Prvi krug ima 12 FAIL.

**Ulaz ili skripta**  [testovi/odbijanja.py](testovi/odbijanja.py)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. U Prilagodi → Metode unesi Prviqa=Drugiqa+1 prije Drugiqa=D*2, s glavnim izrazom Prviqa. Sačuvaj. Zasebno probaj dva Oqa, Xsljed=Xsljed+D bez stanja te izlaz Deficit uz Deficit+1.

**Očekivano**  Zahtijevati definiciju prije upotrebe i upozoriti na dvosmisleno ponovno korištenje oznake. Eksplicitno stanje prethodnog mjeseca mora ostati moguće.

**Dobijeno**  Sva četiri obrasca mogu se sačuvati bez upozorenja. Korištenje ranije uvezenog Deficit može biti namjerno pa zahtijeva jasan izvor.

**Uticaj**  Korisnik dobija neupotrebljivu ili drukčije protumačenu definiciju i tek poslije mora tražiti uzrok.

**Dokaz**  [snimci/neispravno_step_ba/dvaput-poruka.png](snimci/neispravno_step_ba/dvaput-poruka.png) · [snimak](snimci/neispravno_step_ba/redoslijed-poruka.png)

**Povezani testovi**  `CATNEG-ba-dvaput`, `CATNEG-ba-redoslijed`, `CATNEG-ba-rekurzija`, `CATNEG-ba-samosvoj`, `CATNEG-en-dvaput`, `CATNEG-en-redoslijed`, `CATNEG-en-rekurzija`, `CATNEG-en-samosvoj`, `CATNEG-fr-dvaput`, `CATNEG-fr-redoslijed`, `CATNEG-fr-rekurzija`, `CATNEG-fr-samosvoj` · [sve veze za G26 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/methods/catalog.py:334–378 i 504–521, plambas/method_series.py:48–61

**Osnova ocjene**  Potvrđena dozvola upisa. Provjera koraka koristi zajednički popis simbola. Ne tvrdimo da svaki namjerni ponovni upis predstavlja pogrešan broj.

**Preporučena izmjena**  Provjeriti zavisnosti redom. Razlikovati ulaz, prijenos stanja i privremenu varijablu. Prije upisa imenovati sporan korak.

**Regresijska provjera**  Četiri sporna obrasca i važeći QASTATE probati i preko uređivanja postojećeg zapisa. Stari fajl mora ostati čitljiv.

<a id="g27"></a>

## G27 · P1 · Brisanje ne upozorava na zavisne metode

**Učestalost**  24/24 usporedivih pokušaja. Prvi krug ima 6 FAIL.

**Ulaz ili skripta**  [testovi/odbijanja.py](testovi/odbijanja.py)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Dodaj QATestX, pa QAPRODUCE s izlazom PodQA=QATestX+1 te QACONSUME s izrazom PodQA+1. Potvrdi brisanje parametra pa prve metode.

**Očekivano**  Prije brisanja navesti pogođene metode, ponuditi prekid ili zamjenu izvora.

**Dobijeno**  Oba zapisa nestanu bez spiska zavisnosti. Naknadna provjera potrošača prepoznaje izgubljenu vezu.

**Uticaj**  Definicije koje su ranije radile mogu prestati biti dostupne.

**Dokaz**  [logovi/neispravno_dependency_ba_odnosi.json](logovi/neispravno_dependency_ba_odnosi.json) · [snimak](snimci/neispravno_dependency_ba/poslije-metoda.png)

**Povezani testovi**  `CATNEG-ba-zavisi-metoda`, `CATNEG-ba-zavisi-param`, `CATNEG-en-zavisi-metoda`, `CATNEG-en-zavisi-param`, `CATNEG-fr-zavisi-metoda`, `CATNEG-fr-zavisi-param` · [sve veze za G27 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/parameters/catalog.py:150 i windows/methods/catalog.py:560

**Osnova ocjene**  Potvrđeno. Postoji opšta potvrda brisanja, bez analize zavisnosti.

**Preporučena izmjena**  Izgraditi obrnuti indeks zavisnosti i prikazati direktno i posredno pogođene definicije prije brisanja.

**Regresijska provjera**  Pokušati brisanje u lancu dužine tri, odustati, zatim eksplicitno zamijeniti izvor i ponovo otvoriti definicije.

<a id="g28"></a>

## G28 · P1 · Različita izvršenja imaju isti naziv u historiji

**Učestalost**  16/22 usporedivih pokušaja. Prvi krug ima 5 FAIL.

**Ulaz ili skripta**  [podaci/minimalni/q24.csv](podaci/minimalni/q24.csv)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Izračunaj q₂₄ više puta u kratkom razmaku. U Sačuvanim rezultatima otvori padajući spisak. Uporedi ga s imenima fajlova. Napravi QAET s izrazom Kqa * Xqa i koeficijentom 2. Uvezi podaci/vlastite/unos.csv, postavi Kqa = 1,25 za prvo izvršenje i izračunaj osam puta u kratkom razmaku.

**Očekivano**  Iz samog izbora prepoznati svako izvršenje i njegovo porijeklo.

**Dobijeno**  Šest zasebnih datoteka može imati samo dva različita natpisa. U izdvojenoj seriji QAET, osam datoteka ima pet različitih natpisa na BA i po šest na EN i FR. Broj zavisi od prelaska granice sekunde.

**Uticaj**  Moguće je izvesti ili nastaviti pogrešan račun i kada su svi fajlovi neoštećeni.

**Dokaz**  [logovi/nastavak_ba_sekunda.json](logovi/nastavak_ba_sekunda.json) · [snimak](snimci/nastavak_ba/ista-sekunda.png) · [Brza serija QAET](inventar/brza_serija.csv) · [Ponovi QAET](testovi/ponovi_qaet.py)

**Povezani testovi**  `DUP-vlastite_ba`, `DUP-vlastite_en`, `NAST-ba-sekunda`, `NAST-en-sekunda`, `NAST-fr-sekunda` · [sve veze za G28 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  plambas/monthly_results.py:149–163, windows/project/calculations.py:310–342

**Osnova ocjene**  Potvrđeno da natpis koristi vrijeme u sekundama i naziv. Jedinstveni ID datoteke nije prikazan.

**Preporučena izmjena**  Prikazati kratak ID izvršenja uz period, niz, važan koeficijent i vrijeme. Zadržati identitet izbora poslije prevođenja.

**Regresijska provjera**  Izvršiti šest proračuna u istoj sekundi s različitim parametrima i otvoriti svaki po natpisu.

<a id="g29"></a>

## G29 · P1 · Sačuvani rezultat ne prikazuje dovoljan trag ulaza, verzije i prethodnog koraka

**Učestalost**  60/60 usporedivih pokušaja. Prvi krug ima 15 FAIL.

**Ulaz ili skripta**  [examples/methods/workflow.csv](../../examples/methods/workflow.csv)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Uvezi workflow.csv, izračunaj FAO-56 → McCabe–Markstrom → q₂₄ i otvori svaki zapis. Pokušaj na ekranu potkrijepiti vrijednost iz avgusta 2000. izvornim ulazima i tačnom formulom tog izvršenja.

**Očekivano**  Uz rezultat omogućiti uvid u korištenu formulu, ulaze, reviziju, period, stanicu i vezu s prethodnim zapisom. README.md posebno navodi formulu i ulaze.

**Dobijeno**  Glavna tabela daje datum, rezultat, nedostajuće podatke i dio izlaza. Detalji sadrže naziv, jedinicu, parametre, izvor i zavisno od metode niz i raspodjelu. Nema odgovarajućeg punog prikaza ulaza, formule, revizije i oznake perioda u 96 pregledanih stanja, niti veze za 9 pregleda lanaca. Mjesece je moguće čitati iz redova.

**Uticaj**  Korisnik ne može sam provjeriti verziju nakon izmjene metode ili podataka.

**Dokaz**  [inventar/vidljivost.csv](inventar/vidljivost.csv)

**Povezani testovi**  `VID-ba-formula`, `VID-ba-period`, `VID-ba-revizija`, `VID-ba-ulazi` i još 11 · [sve veze za G29 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/project/calculations.py:344–402, README.md red 17

**Osnova ocjene**  Potvrđeno poređenjem vidljivih kontrola i podataka iz snimljenih stanja. Zapis na disku ima više detalja od ekrana.

**Preporučena izmjena**  Dodati detalje odabranog izvršenja i vezu prema izvoru, uz verzije ulaza, nepromjenljivu formulu, jedinice i mogućnost izvoza cijelog traga.

**Regresijska provjera**  Poslije izmjene formule, stanice i jednog ulaza iz starog zapisa obnoviti prvobitni avgustovski račun bez otvaranja JSON-a.

<a id="g31"></a>

## G31 · P1 · Nastavak užeg rezultata vraća cijeli period i skriva raspoloživi bilans

**Učestalost**  12/12 usporedivih pokušaja. Prvi krug ima 3 FAIL.

**Ulaz ili skripta**  [podaci/trajanje/m12.csv](podaci/trajanje/m12.csv)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Izaberi april do avgusta 1995. i sačuvaj HS. Vrati se na Odabir metoda i za izvor odaberi taj zapis.

**Očekivano**  Ponuditi prethodnih pet mjeseci ili prikazati jasan razlog za promjenu perioda.

**Dobijeno**  Odabrano je januar–decembar bez objašnjenja. Thornthwaiteov bilans nije ponuđen. Ručni povratak na april–avgust daje traženih pet redova.

**Uticaj**  Početnik se zaustavlja nakon uspješnog prvog koraka.

**Dokaz**  [snimci/nastavak_ba/period.png](snimci/nastavak_ba/period.png) · [snimak](snimci/nastavak_en/period.png)

**Povezani testovi**  `NAST-ba-raspon`, `NAST-en-raspon`, `NAST-fr-raspon` · [sve veze za G31 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/project/method_selection.py:114–138 i windows/project/calculations.py:196–222

**Osnova ocjene**  Potvrđeno. Pri promjeni izvora liste perioda pune se iz svih raspoloživih redova i biraju se krajnji članovi.

**Preporučena izmjena**  Koristiti presjek dostupnog raspona s input_period izvora, prikazati ga i objasniti nedostajuće mjesece.

**Regresijska provjera**  Sačuvati pet mjeseci, otvoriti u novom procesu i nastaviti bilans bez ručnog podešavanja perioda.

<a id="g32"></a>

## G32 · P1 · Raniji povratni period sakrije inače upotrebljivo rangiranje

**Učestalost**  12/12 usporedivih pokušaja. Prvi krug ima 3 FAIL.

**Ulaz ili skripta**  [examples/methods/workflow.csv](../../examples/methods/workflow.csv)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Izračunaj FAO-56 i McCabe pa Weibull s avgustom, T=12. Vrati izvor na početne podatke i skrati kraj na 60. mjesec. Uporedi sa zatvaranjem i otvaranjem projekta pod istim uslovima.

**Očekivano**  Ponuditi vidljivu izmjenu predugog perioda i omogućiti odabir do pet godina.

**Dobijeno**  Weibull nestane dok Hazen ostane dostupan. Poslije ponovnog otvaranja pojavljuje se i Weibull s pet godina.

**Uticaj**  Korisnik mora zatvoriti projekat ili vratiti širi raspon da bi našao metodu i promijenio opcije.

**Dokaz**  [snimci/odabir_ba/skrivena-metoda.png](snimci/odabir_ba/skrivena-metoda.png) · [snimak](snimci/odabir_en/skrivena-metoda.png)

**Povezani testovi**  `SEL-ba-kratko`, `SEL-en-kratko`, `SEL-fr-kratko` · [sve veze za G32 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/project/method_selection.py:138–253 i 271–316

**Osnova ocjene**  Potvrđena razlika pod istim podacima. Uzrok po kodu je ponovna primjena lokalnih opcija pri provjeri kandidata.

**Preporučena izmjena**  Prikazati neprimjenjive opcije, dozvoliti ponovno podešavanje i razlikovati nepodržan model od predugog T.

**Regresijska provjera**  Nakon T=12 smanjiti niz na pet godina, promijeniti T na 5 i uporediti s hladnim pokretanjem.

<a id="g34"></a>

## G34 · P1 · Katalog metoda na manjim radnim površinama gubi donje komande

**Učestalost**  366/366 usporedivih pokušaja. Prvi krug ima 90 FAIL.

**Ulaz ili skripta**  [testovi/prikaz.py](testovi/prikaz.py)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Na 1280 × 720 uz 100 % pokreni Ctrl+T, otvori sve četiri kartice i probaj mišem sačuvati. Ponovi na 1366 × 768 uz 125 % i na 1920 × 1080 uz 150 %.

**Očekivano**  Cijeli obrazac ili traka za skrolanje, sa stalno dostupnim komandama.

**Dobijeno**  Donje dugme za čuvanje i druge komande često su izvan ekrana. Na 72 prikaza kartica barem je jedan centar dugmeta fizički izvan radne površine. Preostala prekoračenja okvira su blaža.

**Uticaj**  Bez pomjeranja prozora, promjene skale ili korištenja tipkovnice može izostati ključna radnja.

**Dokaz**  [snimci/oznake/ekran_1280_100_ba-katalog.png](snimci/oznake/ekran_1280_100_ba-katalog.png) · [snimak](snimci/ekran_1280_100_ba/katalog.png)

**Povezani testovi**  `GEOM-ekran_1280_100_ba-katalog`, `GEOM-ekran_1280_100_ba-katalog-1`, `GEOM-ekran_1280_100_ba-katalog-2`, `GEOM-ekran_1280_100_ba-katalog-3` i još 86 · [sve veze za G34 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/methods/catalog.py:82–198

**Osnova ocjene**  Potvrđeno X11 geometrijom i pregledom snimaka. Sadržaj dijaloga nameće minimalnu visinu. QTest može poslati događaj i nevidljivom dijelu, što ne dokazuje fizičku dostupnost.

**Preporučena izmjena**  Uvesti prilagodljiv raspored sa skrolanjem sadržaja i fiksnom trakom komandi u radnoj površini.

**Regresijska provjera**  Na devet kombinacija rezolucije i skale, za sva tri jezika, provjeriti sva četiri lista i fizički pogodak dugmeta Sačuvaj.

<a id="g35"></a>

## G35 · P1 · Dugmad izvan ekrana pri 150 % i tokom uvoza s dužom putanjom pri 125 %

**Učestalost**  336/336 usporedivih pokušaja. Prvi krug ima 79 FAIL.

**Ulaz ili skripta**  [examples/methods/workflow.csv](../../examples/methods/workflow.csv)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Na 1280 × 720 ili 1366 × 768 i 150 % pokušaj napraviti projekat, unijeti podatke, izabrati metodu i sačuvati. Zasebno otvori editor formule. Na 1366 × 768 i 125 % ponovi uvoz istog CSV-a iz kratke putanje i iz mape s 90 slova W.

**Očekivano**  Moguć klik na Dalje, Sačuvaj podatke, Izračunaj i sačuvaj i Primijeni bez promjene okruženja.

**Dobijeno**  U sedam stanja na obje rezolucije i tri jezika barem jedan centar dugmeta je izvan radne površine. Na 125 % u dodatnih šest proba s putanjom od 285 znakova oba dugmeta Sačuvaj i otvori i Odustani su izvan ekrana. Kratka putanja istog CSV-a ima sve komande na ekranu u 6/6 proba.

**Uticaj**  Tok na laptopu može biti praktično blokiran za korisnika miša.

**Dokaz**  [snimci/oznake/ekran_1280_150_fr-formula.png](snimci/oznake/ekran_1280_150_fr-formula.png) · [snimak](snimci/ekran_1280_125_ba/novi.png) · [Mjerenja pri uvozu](putanje/inventar/putanje.csv) · [Vidljivi ekran](putanje/snimci/putanja_1_ba/projekat.png) · [Označena granica ekrana](putanje/snimci/putanja_1_ba/projekat-raspored.png)

**Povezani testovi**  `GEOM-ekran_1280_125_ba-novi`, `GEOM-ekran_1280_125_ba-uvoz`, `GEOM-ekran_1280_125_en-novi`, `GEOM-ekran_1280_125_en-uvoz` i još 75 · [sve veze za G35 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/project/monthly_import.py:18–103 i 158, windows/project/data_editor.py, windows/project/method_selection.py:39–103, widgets/formula_editor.py:33

**Osnova ocjene**  Potvrđene granice Qt i X11. U uvozu puna putanja u QLabel bez prelamanja određuje minimum dijaloga kad pređe uobičajenu širinu. U 18/18 dužih proba minimum je bio tačno širina oznake uvećana za 40 logičkih piksela.

**Preporučena izmjena**  Ograničiti osnovni sadržaj na raspoloživu veličinu, uvesti skrolanje i lom dugačkih oznaka. Primarne komande držati u vidljivom dijelu.

**Regresijska provjera**  Ponoviti kompletan tok mišem na efektivnih 853 × 480 i 911 × 512 i uvećati francuske natpise. Provjeriti duga imena s uskim i širokim slovima, sačuvati i otvoriti svih 144 mjeseca.

<a id="g37"></a>

## G37 · P1 · Nakon velikih ikona otvoreni obrazac ne vraća dugmad na ekran

**Učestalost**  30/30 usporedivih pokušaja. Prvi krug ima 6 FAIL.

**Ulaz ili skripta**  [testovi/velicina.py](testovi/velicina.py)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Na 1920 × 1080 otvori Postavke pa Novi projekat. Upiši naziv. Mijenjaj sve tri veličine slova i ikone redom od 12 px i malih slova do 96 px i velikih pa na 40 px i srednja slova.

**Očekivano**  Uneseni tekst sačuvan i obje komande dostupne u svakoj postavci.

**Dobijeno**  Naziv ostaje. U BA prozoru na 96 px visina s okvirom raste na 1.045 s početkom na y=223. Poslije vraćanja na 40 px centri oba dugmeta ostaju na y=1.234, ispod 1.080.

**Uticaj**  Korisnik može izgubiti pristup nastavku i odustajanju i poslije smanjenja ikona.

**Dokaz**  [snimci/velicina_1920_ba/ikone-40.png](snimci/velicina_1920_ba/ikone-40.png) · [snimak](snimci/velicina_1920_ba/ikone-96.png)

**Povezani testovi**  `VEL-velicina_1920_ba-ikone-40`, `VEL-velicina_1920_ba-ikone-96`, `VEL-velicina_1920_en-ikone-40`, `VEL-velicina_1920_en-ikone-96`, `VEL-velicina_1920_fr-ikone-40`, `VEL-velicina_1920_fr-ikone-96` · [sve veze za G37 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  mortys/font_morty.py, srclet.py MyProxyStyle, windows/project/monthly_import.py:18–96

**Osnova ocjene**  Potvrđeno za istovremeno povećanje fontova i ikona. Uticaj samo jedne pojedinačne opcije ovim slučajem nije izolovan.

**Preporučena izmjena**  Poslije promjene stila ponovo odmjeriti, ograničiti i po potrebi premjestiti postojeće forme bez gubitka unosa.

**Regresijska provjera**  Ponoviti 12 → 96 → 40 px te svaku opciju zasebno, kliknuti Dalje pa Nazad uz isti sadržaj.

<a id="g39"></a>

## G39 · P1 · Prazan izbor odredišta piše projekat u radni direktorij

**Učestalost**  12/12 usporedivih pokušaja. Prvi krug ima 3 FAIL.

**Ulaz ili skripta**  [testovi/projekat.py](testovi/projekat.py)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Napravi Novi projekat naziva QA bez foldera, izbriši sadržaj polja Folder, završi uvoz i čuvanje. Provjeri podrazumijevanu listu i radni direktorij.

**Očekivano**  Tražiti odredište ili jasno prikazati stvarni podrazumijevani folder prije čuvanja.

**Dobijeno**  Aplikacija bez poruke napravi QA bez foldera u radnom direktoriju aplikacije.

**Uticaj**  Projekat se lako izgubi iz spiska ili se podaci nenamjerno smjeste uz izvorni kod.

**Dokaz**  [snimci/wizard_ba/prazan-folder.png](snimci/wizard_ba/prazan-folder.png) · [snimak](snimci/wizard_en/prazan-folder.png)

**Povezani testovi**  `PR-ba-prazan-folder`, `PR-en-prazan-folder`, `PR-fr-prazan-folder` · [sve veze za G39 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/project/monthly_import.py:109–128 i 180–193, plambas/monthly_data.py:127–151

**Osnova ocjene**  Potvrđeno u izolovanoj kopiji. Prazan niz prolazi kroz Path kao trenutni direktorij.

**Preporučena izmjena**  Ne prosljeđivati prazan tekst. Popuniti i prikazati sigurnu zadanu putanju ili sačekati odabir.

**Regresijska provjera**  Provjeriti prazno, samo razmake i izabrani folder za obje varijante čuvanja.

<a id="g73"></a>

## G73 · P1 · Brisanje iz zaključanog kataloga ruši aplikaciju

**Učestalost**  45/45 usporedivih pokušaja. Prvi krug ima 9 FAIL.

**Ulaz ili skripta**  [testovi/zastita_brisanja.py](testovi/zastita_brisanja.py)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. U kopiji aplikacije unesi i sačuvaj QASIG u Ctrl+B. Učini samo roditeljski direktorij probne definicije dostupnim za čitanje bez pisanja. Odaberi QASIG i potvrdi brisanje. Ponovi u Ctrl+R i Ctrl+T u odvojenim kopijama.

**Očekivano**  Neizmijenjen zapis, lokalizovana poruka, aplikacija dostupna za nastavak.

**Dobijeno**  Nakon potvrde proces završava sa SIGABRT (−6). Posljednji izuzetak je PermissionError iz unlink. Izvorni fajl ostaje sačuvan.

**Uticaj**  Prekid rada i rizik gubitka nesnimljenih izmjena u drugim prozorima.

**Dokaz**  [logovi/zastita_brisanja_metoda_ba_proces.log](logovi/zastita_brisanja_metoda_ba_proces.log)

**Povezani testovi**  `ZBR-ba-koef`, `ZBR-ba-metoda`, `ZBR-ba-osnovni`, `ZBR-en-koef`, `ZBR-en-metoda`, `ZBR-en-osnovni`, `ZBR-fr-koef`, `ZBR-fr-metoda`, `ZBR-fr-osnovni` · [sve veze za G73 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/parameters/catalog.py:150–163 i windows/methods/catalog.py:560–572

**Osnova ocjene**  Potvrđen pad izdvojenog PyQt procesa uz standardni obrađivač izuzetaka. Poziv unlink nema lokalnu obradu greške.

**Preporučena izmjena**  Obraditi grešku brisanja, prikazati smislenu poruku i zadržati ispravan odabir.

**Regresijska provjera**  U sva tri kataloga provjeriti odbijanje, povrat dozvole i naredno uspješno brisanje uz očuvanje drugih prozora.

<a id="g84"></a>

## G84 · P1 · Uređivanje upravo obrisanog projekta ruši aplikaciju

**Učestalost**  12/12 usporedivih pokušaja. Prvi krug ima 3 FAIL.

**Ulaz ili skripta**  [podaci/kontrola/hidro.csv](podaci/kontrola/hidro.csv)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. U izolovanoj kopiji uvezi hidro.csv, ostavi projekat otvoren. Kroz Ctrl+O potvrdi brisanje testnog projekta. U još otvorenom prvom prozoru odaberi Uredi podatke projekta.

**Očekivano**  Radnja je onemogućena ili je prijavljeno da projekat više ne postoji, bez prekida procesa.

**Dobijeno**  Nakon brisanja ostaje dostupno uređivanje, čitanje data.json završava izuzetkom FileNotFoundError i prekidom procesa signalom SIGABRT.

**Uticaj**  Prekida se rad u cijeloj aplikaciji uz rizik za druge nezavršene izmjene.

**Dokaz**  [logovi/ime_uredi_ba_proces.log](logovi/ime_uredi_ba_proces.log)

**Povezani testovi**  `IME-ba-uredi`, `IME-en-uredi`, `IME-fr-uredi` · [sve veze za G84 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/project/method_selection.py:370–375, windows/project/data_editor.py:23–25 i plambas/monthly_data.py:155–158

**Osnova ocjene**  Potvrđeno zapisom izdvojenog procesa sa standardnim sys.excepthook. Učitavanje datoteke u konstruktoru editora nema obradu ovog izuzetka.

**Preporučena izmjena**  Provjeriti identitet otvorenog projekta i obraditi grešku pri učitavanju prije izmjene.

**Regresijska provjera**  Nakon uklanjanja projekta testirati Uredi podatke i rad drugog otvorenog projekta. Proces mora ostati aktivan.

<a id="g30"></a>

## G30 · P2 · Nije dostupan tablični pregled svih rangova odabranog proračuna

**Učestalost**  12/12 usporedivih pokušaja. Prvi krug ima 3 FAIL.

**Ulaz ili skripta**  [podaci/ucestalost/pozitivan.csv](podaci/ucestalost/pozitivan.csv)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Izaberi Weibullovo rangiranje i normalnu raspodjelu manjka, avgust i 10 godina. U sačuvanom rezultatu potraži rangove i vjerovatnoće svake vrijednosti.

**Očekivano**  Za stručnu provjeru omogućiti pregled vrijednosti, ranga, vjerovatnoće i procjene.

**Dobijeno**  Ni u jednom od 21 pregledanog stanja nema pune tabele rangova. Tačke se mogu naći u podacima izvezenog grafikona.

**Uticaj**  Otežana provjera prilagodbe. Ovo je nedostatak mogućnosti pregleda.

**Dokaz**  [inventar/vidljivost.csv](inventar/vidljivost.csv)

**Povezani testovi**  `VID-ba-rangovi`, `VID-en-rangovi`, `VID-fr-rangovi` · [sve veze za G30 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/project/calculations.py:344–399 i plambas/result_charts.py:46–85

**Osnova ocjene**  Potvrđeno da ekran nema tabelu plotting_positions. Nije riječ o grešci samog rangiranja.

**Preporučena izmjena**  U detalje učestalosti dodati uređenu tabelu uz jasno razdvajanje rangiranja od modela raspodjele.

**Regresijska provjera**  Za pet poznatih vrijednosti ručno pročitati svih pet vjerovatnoća i uporediti s izvozom.

<a id="g33"></a>

## G33 · P2 · Odabir ne objašnjava nedostupnost metoda

**Učestalost**  48/48 usporedivih pokušaja. Prvi krug ima 12 FAIL.

**Ulaz ili skripta**  [podaci/greske/nepoklapanje.csv](podaci/greske/nepoklapanje.csv)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Otvori projekat s padavinama i ET₀ u različitim mjesecima. Odvojeno otvori podaci/trajanje/rupa.csv i probaj obrnuti raspon u workflow.csv. U QASTATE izostavi januar.

**Očekivano**  Navesti razlog, prvi nedostajući mjesec ili nepodudarne kolone i mogućnost ispravke.

**Dobijeno**  Spisak je prazan ili nepotpun uz opštu poruku ili bez teksta. Nevažeći plan se ne izračuna, a objašnjenje nedostaje.

**Uticaj**  Korisnik može zaključiti da željena metoda nije isporučena ili da mu trebaju druge kolone.

**Dokaz**  [snimci/vlastite_ba/praznina.png](snimci/vlastite_ba/praznina.png) · [snimak](snimci/vlastite_en/praznina.png)

**Povezani testovi**  `OWN-ba-prekid-razlog`, `OWN-en-prekid-razlog`, `OWN-fr-prekid-razlog`, `SEL-ba-obrnut-poruka`, `SEL-ba-razlog-Bez podudaranja`, `SEL-ba-razlog-Pauza`, `SEL-en-obrnut-poruka`, `SEL-en-razlog-Bez podudaranja`, `SEL-en-razlog-Pauza`, `SEL-fr-obrnut-poruka`, `SEL-fr-razlog-Bez podudaranja`, `SEL-fr-razlog-Pauza` · [sve veze za G33 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/project/method_selection.py:138–253

**Osnova ocjene**  Potvrđeno poređenjem spiska i poruke. Za niz s prekidom pravilno izostavljanje samo po sebi nije kvar.

**Preporučena izmjena**  Uz listu dati pregled odbijenih metoda, razloga i broja preklopljenih mjeseci. Posebno označiti obrnute datume.

**Regresijska provjera**  Na tri jezika izazvati svaku prepreku i provjeriti da se poruka povuče nakon ispravke.

<a id="g36"></a>

## G36 · P2 · Preveliki početni ili fiksni okviri ostalih prozora

**Učestalost**  492/492 usporedivih pokušaja. Prvi krug ima 123 FAIL.

**Ulaz ili skripta**  [testovi/prikaz.py](testovi/prikaz.py)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Na 1280 × 720 provjeri glavni prozor i F1. Na 150 % otvori i Ctrl+A, Ctrl+O, parametre, izbor datoteke, koeficijente i rezultate.

**Očekivano**  Sadržaj čitljiv u granicama ekrana, uključujući vezu za video, zaglavlja i trake za skrolanje.

**Dobijeno**  Otisak prozora izlazi preko donjeg, a nekad i bočnog ili gornjeg ruba. Kod uputstva veza ispod teksta može ostati ispod vidljivog dijela. Ovdje se ne zaključuje da je svaki prelazak ruba blokada.

**Uticaj**  Korisnik mora pomicati ili preuređivati prozore i smanjivati skalu.

**Dokaz**  [snimci/oznake/ekran_1366_125_en-uputstvo.png](snimci/oznake/ekran_1366_125_en-uputstvo.png) · [snimak](snimci/ekran_1280_100_ba/glavni.png)

**Povezani testovi**  `GEOM-ekran_1280_100_ba-glavni`, `GEOM-ekran_1280_100_ba-uputstvo`, `GEOM-ekran_1280_100_en-glavni`, `GEOM-ekran_1280_100_en-uputstvo` i još 119 · [sve veze za G36 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  srclet.py:44, windows/manual/manual.py:17, windows/about/about.py:17 i windows/project/open_project.py:27

**Osnova ocjene**  Izmjerene pozicije i fiksne dimenzije. Za standardne dijaloge dio ponašanja određuju Qt i upravitelj prozora.

**Preporučena izmjena**  Po otvaranju prilagoditi se availableGeometry, zadržati dostupan naslov i omogućiti skrolanje velikih sadržaja.

**Regresijska provjera**  Ponoviti svih 27 fizičkih konfiguracija i potvrditi dohvat veze na dnu uputstva.

<a id="g38"></a>

## G38 · P2 · Duga poruka o neispravnom imenu rastegne čarobnjak

**Učestalost**  12/12 usporedivih pokušaja. Prvi krug ima 3 FAIL.

**Ulaz ili skripta**  [testovi/projekat.py](testovi/projekat.py)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. U Novi projekat upiši 260 slova a. Nastavi i, ako se prikaže uvoz, izaberi examples/mliniste.csv i pokušaj sačuvati.

**Očekivano**  Odbiti predugo ime s čitljivom porukom unutar prozora.

**Dobijeno**  Ime je odbijeno. Prozor BA zauzima 3.088 px širine na 1.920 px širokom ekranu.

**Uticaj**  Dio poruke i put do ispravke ostaju izvan vidljive površine.

**Dokaz**  [snimci/oznake/dugo-ime-ba.png](snimci/oznake/dugo-ime-ba.png) · [snimak](snimci/wizard_ba/ime-izvan-ekrana.png)

**Povezani testovi**  `PR-ba-sirina`, `PR-en-sirina`, `PR-fr-sirina` · [sve veze za G38 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/project/monthly_import.py:96–127 i 180–197

**Osnova ocjene**  Potvrđena širina. Vjerovatno je oblikovanje dugog neprekinutog niza uzrok širenja.

**Preporučena izmjena**  Provjeriti ime prije prelaska stranice i dopustiti lom ili skraćenje teksta s detaljima na zahtjev.

**Regresijska provjera**  Probati 260 ASCII slova i duge nazive s dijakritikom, nakon greške unijeti valjan naziv i sačuvati.

<a id="g40"></a>

## G40 · P2 · Komanda Ostale metode otvara nefiltriran katalog

**Učestalost**  24/24 usporedivih pokušaja. Prvi krug ima 6 FAIL.

**Ulaz ili skripta**  [testovi/katalog.py](testovi/katalog.py)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Iz glavnog menija izaberi Prilagodi → Metode → Ostale metode. Uporedi s Ctrl+T i ručnim izborom filtra.

**Očekivano**  Prikaz grupe ostalih metoda ili komanda s nazivom Sve metode.

**Dobijeno**  Meni i prečica prikazuju Sve metode. Ručni filter za ostale je dostupan.

**Uticaj**  Korisnik dobija drugi popis od očekivanog.

**Dokaz**  [snimci/katalog_ba/ulaz-others.png](snimci/katalog_ba/ulaz-others.png) · [snimak](snimci/katalog_en/ulaz-others.png)

**Povezani testovi**  `CAT-ba-meni-others`, `CAT-en-meni-others`, `CAT-fr-meni-others`, `UI-ba-key-Ctrl+T`, `UI-en-key-Ctrl+T`, `UI-fr-key-Ctrl+T` · [sve veze za G40 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  srclet.py:232–241 i windows/methods/catalog.py:82–93

**Osnova ocjene**  Potvrđeno. Za treću komandu konstruktor dobija prazan ključ, što odgovara svim metodama.

**Preporučena izmjena**  Uskladiti vrijednost filtra i namjeru naziva kroz tri prevoda. Osigurati poseban izlaz na sve metode.

**Regresijska provjera**  Za Ctrl+E, Ctrl+W i Ctrl+T uporediti vidljivi filter, skup ID-jeva i tekst menija.

<a id="g41"></a>

## G41 · P2 · Nedostupan sadržaj ima aktivne komande

**Učestalost**  36/36 usporedivih pokušaja. Prvi krug ima 9 FAIL.

**Ulaz ili skripta**  [testovi/radnje.py](testovi/radnje.py)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Otvori Ctrl+O kad je spisak prazan, zatim stvaranje parametra i novu metodu bez koraka. Provjeri Otvori, Obriši, Uredi korak i Ukloni red.

**Očekivano**  Bez izbora ne nuditi radnju ili objasniti kako se omogućava.

**Dobijeno**  Otvaranje i brisanje su aktivni na praznoj listi. Nova definicija zadržava dugme brisanja. Uređivanje i uklanjanje na praznoj listi koraka nema vidljiv učinak.

**Uticaj**  Korisnik gubi vrijeme i sumnja da program nije prihvatio komandu.

**Dokaz**  [snimci/radnje_ba/novi.png](snimci/radnje_ba/novi.png) · [snimak](snimci/radnje_ba/prazni-koraci.png)

**Povezani testovi**  `AKT-ba-novo`, `AKT-ba-prazni-koraci`, `AKT-en-novo`, `AKT-en-prazni-koraci`, `AKT-fr-novo`, `AKT-fr-prazni-koraci`, `UI-ba-open-empty`, `UI-en-open-empty`, `UI-fr-open-empty` · [sve veze za G41 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/project/open_project.py:82–106, windows/parameters/catalog.py:120–127, windows/methods/catalog.py:136–151 i 449–453

**Osnova ocjene**  Potvrđena stanja dugmadi. Nije utvrđen gubitak zapisa u ovim praznim stanjima.

**Preporučena izmjena**  Pratiti promjenu izbora i broj stavki, onemogućiti neprimjenjive akcije i objasniti prazan spisak.

**Regresijska provjera**  Provjeriti početno stanje, jedan izbor i ponovno prazno stanje nakon brisanja.

<a id="g42"></a>

## G42 · P2 · Zatvoreni katalozi nakupljaju se u memoriji

**Učestalost**  12/12 usporedivih pokušaja. Prvi krug ima 3 FAIL.

**Ulaz ili skripta**  [testovi/katalozi.py](testovi/katalozi.py)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. U istom procesu otvori i zatvori katalog 24 puta. Promijeni jezik. Izmjeri broj živih prozora, vidljivih dijaloga i RSS.

**Očekivano**  Poslije zagrijavanja aplikacije broj primjeraka treba se stabilizovati.

**Dobijeno**  U BA broj objekata raste od 2 do 26, vidljivih ostaje 0. RSS raste približno sa 148 na 268 MiB. Vrijednosti zavise od radnog okruženja.

**Uticaj**  Dugotrajna sesija drži nepotrebne prozore i može sporije reagovati na globalne promjene.

**Dokaz**  [logovi/katalozi_ba_instance.csv](logovi/katalozi_ba_instance.csv)

**Povezani testovi**  `KAT2-ba-instance`, `KAT2-en-instance`, `KAT2-fr-instance` · [sve veze za G42 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  srclet.py:232–241, windows/project/method_selection.py:364–369, windows/methods/catalog.py:82–198

**Osnova ocjene**  Potvrđeni broj objekata i RSS. Vjerovatna veza s roditeljstvom, sakrivanjem pri zatvaranju i vezama događaja. Povećanje RSS nije cijelo pripisano samo jednom uzroku.

**Preporučena izmjena**  Ponovo koristiti postojeći prozor ili ga po zatvaranju uredno uništiti i odvojiti veze.

**Regresijska provjera**  Provjeriti broj živih kataloga, pozive osvježavanja i RSS kroz najmanje 100 ciklusa.

<a id="g43"></a>

## G43 · P2 · Nepodudarna ekstenzija stvara lažni PDF

**Učestalost**  12/12 usporedivih pokušaja. Prvi krug ima 3 FAIL.

**Ulaz ili skripta**  [podaci/kontrola/hidro.csv](podaci/kontrola/hidro.csv)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Izračunaj q₂₄ i otvori Izvezi. Izaberi filter Excel i ručno upiši nepodudaranje.pdf.

**Očekivano**  Tražiti ispravnu ekstenziju ili ponuditi jasan izbor s promjenom naziva.

**Dobijeno**  Kreirana je datoteka s nastavkom .pdf koja u stvari sadrži tabulatorski tekst.

**Uticaj**  Primalac dobija dokument koji očekivani čitač ne može otvoriti.

**Dokaz**  [snimci/odrediste_ba/filter-pdf.png](snimci/odrediste_ba/filter-pdf.png) · [snimak](snimci/odrediste_en/filter-pdf.png)

**Povezani testovi**  `DST-ba-filter-pdf`, `DST-en-filter-pdf`, `DST-fr-filter-pdf` · [sve veze za G43 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/project/calculations.py:403–427, plambas/monthly_results.py:164 nadalje

**Osnova ocjene**  Potvrđeno ponovnim čitanjem. Filter određuje samo nedostajući nastavak, a pisac ne odbija nepoznat nastavak.

**Preporučena izmjena**  Uvesti jedinstveni izbor formata i provjeru nastavka prije potvrde prepisivanja.

**Regresijska provjera**  Uporediti potpis i sadržaj kod .pdf, .xlsx, .CSV, bez nastavka i nepodudaranja svih ponuđenih filtera.

<a id="g44"></a>

## G44 · P2 · Greška jednog zapisa ostane uz sljedeći ispravan rezultat

**Učestalost**  16/16 usporedivih pokušaja. Prvi krug ima 4 FAIL.

**Ulaz ili skripta**  [podaci/trajanje/m24.csv](podaci/trajanje/m24.csv)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. U potrošnoj kopiji izračunaj više rezultata, zatvori projekat i jednom JSON-u ukloni value iz reda. Otvori ga u historiji i zatim odaberi neoštećeni račun.

**Očekivano**  Objasniti koji zapis i red su oštećeni, ukloniti staru grešku pri uspješnom izboru.

**Dobijeno**  Poruka o 'value' ostaje i kad je učitana ispravna tabela od 24 reda i izvoz radi.

**Uticaj**  Korisnik pogrešno procjenjuje ispravnost drugog računa.

**Dokaz**  [snimci/kvar_ostecen_ba/nakon-greske.png](snimci/kvar_ostecen_ba/nakon-greske.png) · [snimak](snimci/kvar_ostecen_en/nakon-greske.png)

**Povezani testovi**  `KVAR-ba-drugi`, `KVAR-en-drugi`, `KVAR-fr-drugi`, `PRE-51` · [sve veze za G44 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/project/calculations.py:344–402

**Osnova ocjene**  Potvrđeno. view_saved resetuje tabelu i izvoz, ali status popunjen u grani izuzetka ostaje.

**Preporučena izmjena**  Prije svakog prikaza očistiti status i detalje, vezati lokalizovanu poruku za konkretan rezultat i red.

**Regresijska provjera**  Naizmjenično birati oštećeni i ispravni rezultat, zatim izvesti samo ispravni.

<a id="g45"></a>

## G45 · P2 · Direktan računski ulaz može dvaput brojati isti mjesec

**Učestalost**  44/44 usporedivih pokušaja. Prvi krug ima 11 FAIL.

**Ulaz ili skripta**  [podaci/trajanje/dupli.csv](podaci/trajanje/dupli.csv)

**Ponavljanje**  U GUI-ju prvo uvezi dupli.csv i potvrdi odbijanje. Zatim u zasebnoj kopiji pokreni grupu racun iz PONOVI.md. Slučajevi DUP i PAIR-dupli iz podaci/slucajevi.json prosljeđuju duplikate računskom sloju.

**Očekivano**  Odbiti dvosmislen mjesec i kod direktnog poziva ili propisati i provjeriti preduslov jedinstvenog perioda.

**Dobijeno**  Šest pojedinačnih metoda i pet statistika daju broj. MBE s ponovljenim mjesecom postaje 0,25. U redovnom GUI uvozu duplikat je odbijen.

**Uticaj**  Rizik za integracije s direktnim pozivom ili neprovjerenim starim projektima. Nije potvrđen pogrešan obračun putem redovnog uvoza.

**Dokaz**  [reference/brojevi_osnovni.csv.gz](reference/brojevi_osnovni.csv.gz)

**Povezani testovi**  `NUM-DUP-ea_tmin`, `NUM-DUP-hs`, `NUM-DUP-q24`, `NUM-DUP-q_daily`, `NUM-DUP-thor`, `NUM-DUP-thor_printed`, `NUM-PAIR-dupli-mae`, `NUM-PAIR-dupli-mbe`, `NUM-PAIR-dupli-r2`, `NUM-PAIR-dupli-rmse`, `NUM-PAIR-dupli-sd2` · [sve veze za G45 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  plambas/method_series.py:62–95 i 145–194, plambas/monthly_data.py:88–111

**Osnova ocjene**  Potvrđena razlika provjere između slojeva. Ispitane su konkretne metode iz ID-jeva.

**Preporučena izmjena**  Centralizovati provjeru jedinstvenih perioda na granici računanja i kod učitavanja projekta.

**Regresijska provjera**  Isti niz s duplim parom proslijediti svim javnim ulazima i uporediti odgovor s urednim nizom.

<a id="g46"></a>

## G46 · P2 · Neparni korijen negativnog broja vraća grešku domene

**Učestalost**  4/4 usporedivih pokušaja. Prvi krug ima 1 FAIL.

**Ulaz ili skripta**  [podaci/izrazi.json](podaci/izrazi.json)

**Ponavljanje**  Pokreni izdvojenu grupu izrazi prema PONOVI.md i pronađi Root s argumentima −8 i 3. Ovo je direktna proba evaluatora, bez tvrdnje o dostupnosti te operacije u editoru.

**Očekivano**  Za realni kubni korijen rezultat je −2. Ako je domen ograničen, treba ga jasno navesti.

**Dobijeno**  Dobija se ValueError uz Root i math domain error.

**Uticaj**  Jedan matematički ispravan izraz se odbija. Negativan kvadratni korijen je zaseban opravdan razlog za odbijanje.

**Dokaz**  [reference/brojevi_izrazi.csv.gz](reference/brojevi_izrazi.csv.gz)

**Povezani testovi**  `IZ-root-neparan` · [sve veze za G46 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  plambas/formulas.py:17

**Osnova ocjene**  Potvrđeno korištenje math.pow(x, 1/n) nad negativnom osnovom. Obim podrške za opšti korijen treba definisati.

**Preporučena izmjena**  Za neparni cjelobrojni indeks podržati realni predznak ili dokumentovati uži domen. Za nulu i parni korijen negativnog argumenta dati jasnu poruku.

**Regresijska provjera**  Provjeriti −8 i 3, −8 i 2, 8 i 3, indeks nula i negativan neparni indeks.

<a id="g48"></a>

## G48 · P2 · Postojeći test zavisi od projekta koji nije dio čistog testnog profila

**Učestalost**  8/8 usporedivih pokušaja. Prvi krug ima 2 FAIL.

**Ulaz ili skripta**  [testovi/izvrsi.py](testovi/izvrsi.py)

**Ponavljanje**  U svježoj radnoj kopiji s praznim projects/ pokreni python -m unittest discover -s tests -v. Zatim u narednu kopiju postavi isključivo generisani podaci/projekt_legacy kao projects/project_test i ponovi.

**Očekivano**  Cijeli skup treba biti prenosiv bez privatnih projekata.

**Dobijeno**  Test test_legacy_two_header_sheet traži projects/project_test. U praznoj kopiji 16 od 17 prolazi, jedna greška. Sa sintetičkim dvostrukim zaglavljem prolazi 17 od 17.

**Uticaj**  Osnovni testovi ne mogu sami provjeriti stariji format u izolovanoj kopiji. Ovo je zavisnost testa, bez dokaza o kvaru čitača.

**Dokaz**  [logovi/pocetak.log](logovi/pocetak.log)

**Povezani testovi**  `UT-kraj`, `UT-pocetak` · [sve veze za G48 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  tests/test_monthly.py:54, test_legacy_two_header_sheet

**Osnova ocjene**  Potvrđeno u tragu. Izvorni testovi nisu mijenjani i stvarni korisnički projekti nisu kopirani.

**Preporučena izmjena**  U budućem krugu izmjena testa stvarati mali, poznati primjer unutar privremenog direktorija.

**Regresijska provjera**  Ponoviti oba profila i provjeriti da zeleni testovi pri praznom projects/ zaista obiđu barem jedan sintetički projekat.

<a id="g49"></a>

## G49 · P2 · Stubičasti grafikoni statistika nemaju jedinicu na osi

**Učestalost**  72/72 usporedivih pokušaja. Prvi krug ima 18 FAIL.

**Ulaz ili skripta**  [izvozi/metode_ba/rmse.xlsx](izvozi/metode_ba/rmse.xlsx)

**Ponavljanje**  Uvezi primjer za RMSE, izračunaj i izvezi kao Excel. Otvori list Grafikoni u Calcu. Uporedi s MBE, MAE, sd² i vlastitim QACOMP.

**Očekivano**  Uz vrijednost prikazati jedinicu statistike, npr. mm po danu, odnosno kvadrat te jedinice za sd².

**Dobijeno**  Vidi se naziv statistike i stub. Jedinica iz zapisa se ne prenosi na osu. Nedostatak je evidentiran u 15 struktura i vizuelno za RMSE.

**Uticaj**  Pri kopiranju grafikona lako je zamijeniti dnevnu i mjesečnu vrijednost.

**Dokaz**  [snimci/oznake/GLED-ba-metode-rmse.png](snimci/oznake/GLED-ba-metode-rmse.png) · [snimak](snimci/kalk/metode-ba-rmse-graf.png)

**Povezani testovi**  `GLED-ba-metode-rmse`, `GLED-en-metode-rmse`, `GLED-fr-metode-rmse`, `OS-metode-ba-mae` i još 14 · [sve veze za G49 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  plambas/result_charts.py:47–61

**Osnova ocjene**  Potvrđeno kroz XML i Calc. Grana BarChart ne postavlja y_axis.title.

**Preporučena izmjena**  Postaviti lokalizovanu jedinicu i za poređenja. Jasno naznačiti bezdimenzijske rezultate.

**Regresijska provjera**  Otvoriti grafikon svake statistike u Calcu i Excelu te pročitati oznaku ose iz XML-a.

<a id="g50"></a>

## G50 · P2 · Zaglađivanje u Calcu može sugerisati nepostojeće ekstreme

**Učestalost**  24/24 usporedivih pokušaja. Prvi krug ima 6 FAIL.

**Ulaz ili skripta**  [izvozi/metode_ba/mccabe2007.xlsx](izvozi/metode_ba/mccabe2007.xlsx)

**Ponavljanje**  Izvezi ugrađeni primjer McCabe–Markstrom. U Calcu uvećaj gornji dio linije ST za novembar i decembar. Uporedi s nulama QASTATE u vlastitom projektu.

**Očekivano**  Vizuelno vjerno povezati mjesečne vrijednosti bez umjetnog prekoračenja kapaciteta.

**Dobijeno**  Linija između zadnje dvije oznake ST od 100 ide iznad 100. U QASTATE ne vidi se jasna spojnica između posljednje dvije nule. Izvori tačaka se slažu s tabelom.

**Uticaj**  Pri čitanju linije između mjeseci moguće je pogrešno zaključiti da je skladište bilo iznad kapaciteta.

**Dokaz**  [snimci/oznake/GLED-ba-metode-mccabe2007.png](snimci/oznake/GLED-ba-metode-mccabe2007.png) · [snimak](snimci/kalk/metode-ba-mccabe2007-graf.png)

**Povezani testovi**  `GLED-ba-metode-mccabe2007`, `GLED-ba-vlastite-stanje-QASTATE`, `GLED-en-metode-mccabe2007`, `GLED-en-vlastite-stanje-QASTATE`, `GLED-fr-metode-mccabe2007`, `GLED-fr-vlastite-stanje-QASTATE` · [sve veze za G50 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  plambas/result_charts.py:9–46 i način iscrtavanja LineChart u LibreOffice Calcu

**Osnova ocjene**  Uočeno u stvarnom prikazu u Calcu. Vizuelna interpolacija je vjerovatno objašnjenje. U Excelu nije provjereno.

**Preporučena izmjena**  Izričito isključiti izglađivanje serija, koristiti ravne segmente ili samo oznake posmatranih vrijednosti i provjeriti prenosivost.

**Regresijska provjera**  Na poznatom ograničenom nizu uporediti krivu s tačkama u dva programa, posebno na platoima 0 i 100.

<a id="g52"></a>

## G52 · P2 · U editoru su ET₀ i Deficit pogrešno vezani za jednu metodu

**Učestalost**  20/20 usporedivih pokušaja. Prvi krug ima 5 FAIL.

**Ulaz ili skripta**  [testovi/dijalozi.py](testovi/dijalozi.py)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Otvori Prilagodi → Metode i Uredi formulu. Pregledaj ponuđene simbole ET0 i Deficit u listi.

**Očekivano**  Za zajedničku veličinu prikazati naziv parametra, stvarni izvor ili popis mogućih izvora.

**Dobijeno**  Uz ET0 stoji Turc (1961), a uz Deficit Thornthwaite (1948), bez obzira na odabir drugih proizvođača tih veličina.

**Uticaj**  Korisnik može pogrešno protumačiti izvor pri sastavljanju vlastite metode.

**Dokaz**  [snimci/oznake/detalj-formula-ba.png](snimci/oznake/detalj-formula-ba.png) · [snimak](snimci/dijalozi_ba/oznaka-ET0.png)

**Povezani testovi**  `DLG-ba-et0`, `DLG-en-et0`, `DLG-fr-et0`, `PRE-12`, `PRE-13` · [sve veze za G52 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/methods/catalog.py:334–349

**Osnova ocjene**  Potvrđeno. Opis u rječniku istog simbola zamjenjuje se pri prolasku kroz više metoda s istim izlazom.

**Preporučena izmjena**  Dati prednost opisu parametra i po potrebi odvojeno prikazati skup proizvođača.

**Regresijska provjera**  Promijeniti poredak kataloga i dodati vlastiti ET0. Opis veličine mora ostati stabilan.

<a id="g53"></a>

## G53 · P2 · Uputstvo nudi izbor mjeseca koji aktivni editor ne dobija

**Učestalost**  16/16 usporedivih pokušaja. Prvi krug ima 4 FAIL.

**Ulaz ili skripta**  [examples/mliniste.csv](../../examples/mliniste.csv)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Uvezi Mlinište. U projektu otvori Katalog metoda → Hidromodul → q₂₄ → Uredi formulu i potraži mjesec s podacima. Zatim ručno upiši D=34 i d=31.

**Očekivano**  Odabrati raspoloživi mjesec prema poglavlju o formuli ili dobiti tačnu uputu kada je potreban ručni unos.

**Dobijeno**  Lista uzoraka je prazna i izbor skriven. Ručna zamjena daje 0,126941457586619 L/s/ha. Primjena, čuvanje, ponovno otvaranje i račun rade.

**Uticaj**  Novi korisnik uzalud traži automatsko preuzimanje postojećih ulaza.

**Dokaz**  [snimci/prirucnik_ba/izbor-mjeseca.png](snimci/prirucnik_ba/izbor-mjeseca.png) · [snimak](snimci/prirucnik_en/izbor-mjeseca.png) · [Iz projekta](uzorak/snimci/uzorak_ba/mliniste-aktivni-editor.png) · [Zasebno pozvana komponenta](uzorak/snimci/uzorak_ba/mliniste-08.png) · [Provjere svih mjeseci](uzorak/inventar/uzorak.csv)

**Povezani testovi**  `DOC-ba-mjesec`, `DOC-en-mjesec`, `DOC-fr-mjesec`, `PRE-126` · [sve veze za G53 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/methods/catalog.py:379–394, windows/project/calculations.py:259–296, widgets/formula_editor.py:31–118 i srclet/manual/*/index.html

**Osnova ocjene**  Potvrđen raskorak. Katalog ne prosljeđuje uzorke, a raniji direktni put kroz panel izračuna je skriven u results_only.

**Preporučena izmjena**  Iz projekta proslijediti pripremljene uzorke ili u sva tri uputstva opisati dostupan ručni postupak i njegove granice.

**Regresijska provjera**  Iz projekta provjeriti izbor avgusta, a bez projekta dokumentovanu zamjenu D=34 i d=31.

<a id="g54"></a>

## G54 · P2 · Poruke uvoza ostavljaju nejasnu lokaciju ili tehnički tekst

**Učestalost**  60/60 usporedivih pokušaja. Prvi krug ima 15 FAIL.

**Ulaz ili skripta**  [podaci/greske/dug.csv](podaci/greske/dug.csv)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Uvezi dug.csv pa kratak.csv, duple_kolone.csv, navodnik.csv, kodiranje.csv, neispravan.xlsx i bez_godine.csv iz podaci/greske.

**Očekivano**  Na jeziku korisnika dati vrstu greške, lokaciju kad je poznata i prijedlog popravke.

**Dobijeno**  Primjer je Row 37 uz 8 / 7 columns bez označene kolone. Kod duplih kolona ne navodi se par. U drugim porukama su None i izuzeci CSV, kodiranja ili ZIP-a.

**Uticaj**  Odbijanje je uglavnom ispravno, no teško je pronaći šta treba ispraviti.

**Dokaz**  [PREVODI.csv](PREVODI.csv) · [snimak (ponovljeni snimak)](izdanje/ponovljeno/snimci/lose_ba/dug-pregled.png)

**Povezani testovi**  `BAD-ba-dug-lokacija`, `BAD-ba-duple_kolone-lokacija`, `BAD-ba-kratak-lokacija`, `BAD-en-dug-lokacija` i još 11 · [sve veze za G54 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  plambas/monthly_data.py:42–111, windows/project/monthly_import.py:151–194

**Osnova ocjene**  Potvrđeno prosljeđivanje slobodnog teksta greške kroz prevodilac. Za potpuno oštećen fajl red i kolona nisu uvijek odredivi.

**Preporučena izmjena**  Vraćati strukturiranu grešku s parametrima i lokalizovanom porukom. Ako nema lokacije, dati jasan razlog i moguću zamjenu formata.

**Regresijska provjera**  Na svim jezicima provjeriti svaki primjer pa zamijeniti datoteku ispravnom bez gubitka metapodataka.

<a id="g55"></a>

## G55 · P2 · Promjena jezika ostavlja dio teksta na prethodnom jeziku

**Učestalost**  72/72 usporedivih pokušaja. Prvi krug ima 18 FAIL.

**Ulaz ili skripta**  [testovi/uzivo.py](testovi/uzivo.py)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Izazovi pogrešan naziv projekta i promijeni jezik. Zatim uz otvoreni editor i uz odabrani sačuvani rezultat ponovi BA → EN → FR → BA.

**Očekivano**  Sve poruke, opisi simbola i prevedivi nazivi osvježavaju se odmah bez promjene korisničkog unosa i odabira.

**Dobijeno**  Dugmad se mijenjaju, ali prethodna poruka, prikaz Tmax i određeni nazivi u historiji ostaju na ranijem jeziku.

**Uticaj**  Korisnik dobija mješovito sučelje i može pomisliti da je izbor promijenjen. U ovim probama podaci su očuvani.

**Dokaz**  [PREVODI.csv](PREVODI.csv) · [snimak](snimci/uzivo_ba/historija-1.png)

**Povezani testovi**  `LIVE-ba-history-1`, `LIVE-ba-history-2`, `LIVE-ba-simbol-1`, `LIVE-ba-simbol-2` i još 14 · [sve veze za G55 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/project/monthly_import.py:135–150, widgets/formula_editor.py:106–112, windows/project/calculations.py:121–140 i 310–342

**Osnova ocjene**  Potvrđeni zadržani tekstovi. Dinamičke stavke ne obnavljaju se istim putem kao vezani tekstovi.

**Preporučena izmjena**  Čuvati ključ i argumente poruke, obnavljati stavke po stabilnom ID-ju i zadržati doslovni korisnički naziv gdje je zaista unesen ručno.

**Regresijska provjera**  Na svim početnim jezicima ponoviti ciklus s pogrešnim unosom, odabranim Tmax i otvorenim rezultatom. Provjeriti i broj signala.

<a id="g56"></a>

## G56 · P2 · Usko zaglavlje početnog stanja skriva značenje prve kolone

**Učestalost**  16/16 usporedivih pokušaja. Prvi krug ima 4 FAIL.

**Ulaz ili skripta**  [testovi/slojevi.py](testovi/slojevi.py)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Otvori katalog, izaberi Prethodni mjesec i pročitaj prvi naslov bez ručnog širenja kolone.

**Očekivano**  Čitljiv puni naslov ili prelomljen tekst.

**Dobijeno**  Prva kolona je široka 100 px. Potrebno je približno 238 px u BA, 115 px u EN i 283 px u FR.

**Uticaj**  Prilikom unosa stanja nije dovoljno jasno u koju kolonu ide simbol.

**Dokaz**  [snimci/oznake/detalj-katalog-2-fr.png](snimci/oznake/detalj-katalog-2-fr.png) · [snimak](snimci/slojevi_ba/tabela.png)

**Povezani testovi**  `PRE-17`, `X11-ba-naslovi`, `X11-en-naslovi`, `X11-fr-naslovi` · [sve veze za G56 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/methods/catalog.py:41–66

**Osnova ocjene**  Potvrđeno metrikom aktivnog fonta i u prikazu.

**Preporučena izmjena**  Prilagoditi prvu kolonu sadržaju i ponovo je odmjeriti pri promjeni jezika i veličine slova.

**Regresijska provjera**  Promijeniti jezik i font dok je tabela otvorena. Puna oba naslova moraju ostati čitljiva.

<a id="g57"></a>

## G57 · P2 · Prazna jedinica izmjerenog parametra nema razjašnjen smisao

**Učestalost**  12/12 usporedivih pokušaja. Prvi krug ima 3 FAIL.

**Ulaz ili skripta**  [testovi/odbijanja.py](testovi/odbijanja.py)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. U Osnovnim parametrima unesi naziv Bez jedinice i oznaku QAB. Ostavi jedinicu praznom i sačuvaj.

**Očekivano**  Tražiti jedinicu ili izričit izbor bezdimenzijske vrijednosti.

**Dobijeno**  Prazna jedinica prolazi i parametar je upisan. Za samu metodu prazna jedinica se odbija.

**Uticaj**  Nije moguće razlikovati propust od namjernog unosa bez dimenzije.

**Dokaz**  [snimci/neispravno_param_ba/bez-jedinice-poruka.png](snimci/neispravno_param_ba/bez-jedinice-poruka.png) · [snimak](snimci/neispravno_param_en/bez-jedinice-poruka.png)

**Povezani testovi**  `CATNEG-ba-bez-jedinice`, `CATNEG-en-bez-jedinice`, `CATNEG-fr-bez-jedinice` · [sve veze za G57 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/parameters/catalog.py:128–149

**Osnova ocjene**  Potvrđeno ponašanje, otvorena odluka o pravilima proizvoda. To nije dokaz brojčane greške.

**Preporučena izmjena**  Dati jasan izbor bez dimenzije uz dozvoljeni simbol 1. Za mjerene parametre označiti obaveznost.

**Regresijska provjera**  Upisati mjerenje bez jedinice, bezdimenzijski koeficijent i mm. Ponovo otvoriti i uporediti.

<a id="g58"></a>

## G58 · P2 · Naslov kolone rezultata u izvozu često ostaje na engleskom

**Učestalost**  324/324 usporedivih pokušaja. Prvi krug ima 81 FAIL.

**Ulaz ili skripta**  [izvozi/metode_ba/fao56.xlsx](izvozi/metode_ba/fao56.xlsx)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. U jeziku BA ili FR izvezi ugrađeni primjer, otvori prvu tabelu u Calcu i uporedi ime s jedinicom prema prikazu na ekranu. Provjeri i tekstualne formate.

**Očekivano**  Lokalizovan naziv i razumljiva jedinica, uz stabilne identifikatore i korisnički tekst.

**Dobijeno**  Za 27 od 28 ugrađenih metoda u BA i 27 od 28 u FR naslov odstupa od lokalizovanog naziva i jedinice. Primjer je FAO-56 Penman–Monteith [mm/month].

**Uticaj**  Dostavljeni izvještaji sadrže mješovite naslove. Ovaj nalaz nije sam po sebi greška broja.

**Dokaz**  [inventar/naslovi_izvoza.csv](inventar/naslovi_izvoza.csv) · [snimak](snimci/naslovi_ba/adamowski.png)

**Povezani testovi**  `NAS-ba-adamowski`, `NAS-ba-ahs`, `NAS-ba-alley`, `NAS-ba-atraj` i još 77 · [sve veze za G58 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  plambas/monthly_results.py:164–188, mortys/language_morty.py:102–119

**Osnova ocjene**  Potvrđeno čitanjem tabela u Calcu. Prevod se primjenjuje na već spojeni tekst naziva i jedinice, za koji obično nema ključa.

**Preporučena izmjena**  Prevesti zasebno ime i jedinicu pa ih spojiti, uz očuvanje identifikatora i naslova koje je upisao korisnik.

**Regresijska provjera**  Otvoriti svih 84 primjera u Calcu i provjeriti naslove u XLSX, CSV, TSV i TXT te doslovan tekst vlastitih metoda.

<a id="g60"></a>

## G60 · P2 · Validacija izraza i broja prikazuje programski izuzetak

**Učestalost**  63/63 usporedivih pokušaja. Prvi krug ima 16 FAIL.

**Ulaz ili skripta**  [testovi/matematika.py](testovi/matematika.py)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. U editoru probaj 1/0, kvadratni korijen od −1, logaritam nule i nedovršen izraz. U parametru probaj ali i NaN, a u metodi neispravan koeficijent.

**Očekivano**  Poruka na odabranom jeziku s nazivom polja, jednostavnim uzrokom i načinom oporavka.

**Dobijeno**  Prikazuju se Divide, Nothing, Sequence, invalid syntax, vrijednosti inf i NaN bez objašnjenja ili tekst greške pretvaranja i upisa u JSON.

**Uticaj**  Dio problema se teško može samostalno ispraviti iako je operacija odbijena.

**Dokaz**  [PREVODI.csv](PREVODI.csv) · [snimak](snimci/skrivene_poruke_ba/veliko.png)

**Povezani testovi**  `PRE-152`, `PRE-30`, `PRE-31`, `PRE-32` i još 12 · [sve veze za G60 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  widgets/formula_editor.py:146–173, plambas/formulas.py, windows/methods/catalog.py:425–445 i 459–544, windows/parameters/catalog.py:128–149

**Osnova ocjene**  Potvrđen prikaz tehničkog teksta. Izuzetak se prevodi kao cijeli niz ili se samo njegov prvi dio prevodi.

**Preporučena izmjena**  Uvesti stabilne vrste grešaka, parametre za simbol i vrijednost te lokalizovane savjete. Izuzetak zadržati u dnevniku.

**Regresijska provjera**  Ponoviti svih 15 primjera u tri jezika i potvrditi ispravljeni izraz i očuvan prethodni zapis.

<a id="g61"></a>

## G61 · P2 · Greške pristupa datotekama nisu objašnjene na jeziku korisnika

**Učestalost**  43/43 usporedivih pokušaja. Prvi krug ima 11 FAIL.

**Ulaz ili skripta**  [testovi/konflikti.py](testovi/konflikti.py)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Iz Otvori folder izaberi prazan folder. Zatim u kopiji zabrani upis na odredište pri čuvanju projekta i izvozu. Probaj i predugo ime, upis u oba kataloga i izvoz primjera.

**Očekivano**  Navesti koji fajl nedostaje ili koji direktorij ne dozvoljava upis i ponuditi oporavak.

**Dobijeno**  Poruke počinju s Errno, No such file or directory, Permission denied ili File name too long. Često uključuju dugu apsolutnu putanju.

**Uticaj**  Teže je razlikovati neispravan projekat od nedostatka prava pristupa.

**Dokaz**  [PREVODI.csv](PREVODI.csv) · [snimak](snimci/obrasci_ba/basic-zastita.png) · [Dodatno provjerene poruke](poruke/PREVODI.csv) · [Zasebna provjera poruke](poruke/prvi/snimci/poruke_rub_ba/status.png)

**Povezani testovi**  `PRE-144`, `PRE-145`, `PRE-146`, `PRE-147`, `PRE-151`, `PRE-45`, `PRE-46`, `PRE-47`, `PRE-48`, `PRE-49`, `PRE-50` · [sve veze za G61 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/project/open_project.py:113–119, windows/project/monthly_import.py:118–127 i 180–193, windows/project/calculations.py:403–427, windows/methods/catalog.py:541–558 i windows/parameters/catalog.py:146–149

**Osnova ocjene**  Potvrđen prikaz sistemskog teksta. Oštećenja i gubitak unosa imaju odvojene zapise. Dodatak DP-status pokazuje i zaostalu grešku nakon novog uspješnog upisa u ranijem panelu (calculations.py, 296–309). Taj panel je provjeren direktno i ne ulazi u broj provjera aktivnog toka.

**Preporučena izmjena**  Prevesti najčešće vrste OSError uz naziv cilja i korak oporavka. Pune detalje izdvojiti u sklopivu poruku.

**Regresijska provjera**  Izazvati sva navedena stanja iz tabele prevoda i potvrditi oporavak po povratku prava.

<a id="g66"></a>

## G66 · P2 · Nazivi parametara n i offset dvosmisleni su u odnosu na jedinicu

**Učestalost**  8/8 usporedivih pokušaja. Prvi krug ima 2 FAIL.

**Ulaz ili skripta**  [testovi/dodatni_prikaz.py](testovi/dodatni_prikaz.py)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Otvori osnovne parametre i odaberi n na EN te offset na BA i FR. Uporedi naziv, jedinicu i svrhu.

**Očekivano**  Razlikovati sate sijanja sunca od energije zračenja i aditivni pomak od množitelja.

**Dobijeno**  Za n na EN piše Insolation. Za offset na BA i FR stoji temperaturni koeficijent stanice.

**Uticaj**  Pri ručnom izboru kolone korisnik može povezati pogrešnu fizičku veličinu.

**Dokaz**  [PREVODI.csv](PREVODI.csv) · [snimak](snimci/dodatni_1920_en/parametar-basic-n.png)

**Povezani testovi**  `PRE-124`, `PRE-125` · [sve veze za G66 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  parameters/basic/ i srclet/languages/interface.json

**Osnova ocjene**  Utvrđena terminološka dvosmislenost prema jedinici i upotrebi. Nije utvrđen pogrešan obračun samo zbog natpisa.

**Preporučena izmjena**  Koristiti Sunshine duration za n i Temperaturni pomak stanice odnosno Décalage de température de la station za offset.

**Regresijska provjera**  Pratiti isti naziv pri uvozu, u oba kataloga, u izboru simbola i poslije promjene jezika.

<a id="g69"></a>

## G69 · P2 · Kategorija kiše uključuje manjak vode i dubinu navodnjavanja

**Učestalost**  8/8 usporedivih pokušaja. Prvi krug ima 2 FAIL.

**Ulaz ili skripta**  [testovi/dodatni_prikaz.py](testovi/dodatni_prikaz.py)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Otvori Ctrl+B. Izaberi Deficit, zatim dailyDepth i pročitaj kategoriju pored opisa.

**Očekivano**  Jasno razlikovanje izlaza bilansa i zahtjeva navodnjavanja od mjerenja padavina.

**Dobijeno**  Oba polja pripadaju kategoriji Kiša, Rain ili Pluie.

**Uticaj**  Moguća zamjena pri pripremi ulaza. U ovoj provjeri nije dokazana numerička greška uzrokovana kategorijom.

**Dokaz**  [PREVODI.csv](PREVODI.csv) · [snimak](snimci/dodatni_1920_ba/parametar-basic-Deficit.png)

**Povezani testovi**  `PRE-135`, `PRE-136` · [sve veze za G69 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  parameters/basic/Deficit.json, parameters/basic/dailyDepth.json i windows/parameters/catalog.py:106–121

**Osnova ocjene**  Potvrđena kategorija pohranjena uz definiciju i prikazana u sva tri jezika.

**Preporučena izmjena**  Uvesti prikladne kategorije za vodni bilans i navodnjavanje uz očuvanje postojećih simbola.

**Regresijska provjera**  Oba parametra vratiti kroz sva tri prikaza i provjeriti da PRCP ostaje u kategoriji za padavine.

<a id="g71"></a>

## G71 · P2 · Nakon ispravnog izvoza primjera ostaje prethodna greška

**Učestalost**  15/15 usporedivih pokušaja. Prvi krug ima 3 FAIL.

**Ulaz ili skripta**  [examples/methods/q24.csv](../../examples/methods/q24.csv)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Iz kataloga izvezi primjer q₂₄ u mapu bez prava upisa, zatim ponovi u odredište s pravom pisanja.

**Očekivano**  Uklonjena poruka o zabrani upisa, vidljiva potvrda uspjeha ili naziv datoteke.

**Dobijeno**  Novi fajl identičan je uzorku. Katalog i dalje prikazuje raniji Permission denied.

**Uticaj**  Korisnik ponavlja uspjeli izvoz ili traži nepostojeću grešku novog fajla.

**Dokaz**  [snimci/obrasci_ba/primjer-oporavak.png](snimci/obrasci_ba/primjer-oporavak.png) · [snimak](snimci/obrasci_en/primjer-oporavak.png)

**Povezani testovi**  `OBR-ba-primjer-oporavak`, `OBR-en-primjer-oporavak`, `OBR-fr-primjer-oporavak` · [sve veze za G71 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/methods/catalog.py:545–558

**Osnova ocjene**  Potvrđen uspješan zapis i nepromijenjen status. Metoda postavlja status samo u slučaju izuzetka.

**Preporučena izmjena**  Po uspjehu ukloniti raniju grešku i prikazati novu putanju.

**Regresijska provjera**  Odbijen pa uspješan izvoz istog uzorka bez zatvaranja dijaloga.

<a id="g74"></a>

## G74 · P2 · Upozorenje ne govori koji je projektni fajl oštećen

**Učestalost**  76/76 usporedivih pokušaja. Prvi krug ima 16 FAIL.

**Ulaz ili skripta**  [testovi/rubovi.py](testovi/rubovi.py)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Uvezi hidro.csv i zatvori projekat. U zasebnim kopijama skrati data.json, zamijeni data.xlsx nevažećim sadržajem ili ostavi samo {} u inputs.json. Odaberi projekat i pritisni Otvori.

**Očekivano**  Jasna lokacija neispravne datoteke, uzrok i prijedlog oporavka na jeziku prikaza.

**Dobijeno**  Zaglavlje je prevedeno. Tijelo je npr. Expecting value, File is not a zip file ili samo 'columns'. Klikom miša upozorenje se zatvara. Nakon vraćanja izvornika račun radi.

**Uticaj**  Korisnik teško utvrđuje koji fajl treba obnoviti. Ovo opravdano odbijanje oštećenog ulaza razlikuje se od pada u G20.

**Dokaz**  [snimci/rubovi_ba/kolone.png](snimci/rubovi_ba/kolone.png) · [snimak](snimci/rubovi_ba/opis.png)

**Povezani testovi**  `PRE-137`, `PRE-138`, `PRE-139`, `PRE-140` i još 12 · [sve veze za G74 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/project/open_project.py:57–69, 113–120 i plambas/monthly_data.py:155–166

**Osnova ocjene**  Potvrđen prikaz str(error) bez naziva cilja u tim slučajevima.

**Preporučena izmjena**  Dodati kontekst pri čitanju svake datoteke i prevesti osnovne vrste oštećenja.

**Regresijska provjera**  Pojedinačno zamijeniti sve tri datoteke, provjeriti poruku i otvaranje nakon oporavka.

<a id="g75"></a>

## G75 · P2 · Editor ne objašnjava zašto nedostupna skripta sprečava rad

**Učestalost**  15/15 usporedivih pokušaja. Prvi krug ima 3 FAIL.

**Ulaz ili skripta**  [testovi/rubovi.py](testovi/rubovi.py)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. U potrošnoj kopiji privremeno izostavi srclet/formula/editor.js. Otvori q₂₄ iz Ctrl+T, odaberi uređivanje pa isprobaj formulu.

**Očekivano**  Objašnjen nedostupan dio editora. Odustajanje čuva prethodni zapis.

**Dobijeno**  HTML završi učitavanje bez funkcija openFormula i readFormula. Isprobaj formulu nema učinka i poruka ostaje prazna. Za odsutan HTML dobije se poruka. U dodatku DP poslije izostavljanja samo vendor/latex-syntax.min.js i unosa 5+7 dobijen je tekst `ReferenceError: LatexSyntax is not defined` u dva odvojena pokušaja po jeziku. Poslije vraćanja biblioteke rezultat je 12.

**Uticaj**  Nepotpuna instalacija može izgledati kao greška korisnika ili neispravna formula.

**Dokaz**  [snimci/rubovi_ba/formula-js.png](snimci/rubovi_ba/formula-js.png) · [snimak](snimci/rubovi_en/formula-js.png) · [Dodatno provjerene poruke](poruke/PREVODI.csv) · [Zasebna provjera poruke](poruke/prvi/snimci/poruke_rub_ba/objasnjenje.png)

**Povezani testovi**  `RUB-ba-formula-js`, `RUB-en-formula-js`, `RUB-fr-formula-js` · [sve veze za G75 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  widgets/formula_editor.py:120–135 i 143–174, srclet/formula/editor.js:18–25

**Osnova ocjene**  Potvrđena odsutnost funkcija u dokumentu. initialize ne postavlja poruku kada je available netačno.

**Preporučena izmjena**  Provjeriti nužne resurse i pri neuspjehu prikazati poruku te onemogućiti nedjelotvorne akcije.

**Regresijska provjera**  Odvojeno izostaviti HTML, editor.js i biblioteku latex-syntax, provjeriti odziv, odustajanje, sažetak formule i oporavak.

<a id="g77"></a>

## G77 · P2 · Prevođenje mijenja korisničke oznake u prikazu i stvarnu putanju u poruci

**Učestalost**  27/27 usporedivih pokušaja. Prvi krug ima 6 FAIL.

**Ulaz ili skripta**  [testovi/prenos.py](testovi/prenos.py)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Napravi QATEXT s nazivom Rain i opisom QA čćžšđ · changable/2024. Ponovo otvori. Na EN pri zaključanoj mapi probaj i izmjenu direct u Ctrl+R.

**Očekivano**  Korisnički sadržaj i stvarne putanje prikazani doslovno nezavisno od jezika.

**Dobijeno**  Naziv se prikazuje kao Kiša ili Pluie. Engleski opis mijenja changable u adjustable. Engleska dijagnostika tako nudi i nepostojeću mapu parameters/adjustable. Ponovni upis bez uređivanja čuva izvorne podatke.

**Uticaj**  Prikaz otežava identifikaciju vlastite definicije i pronalazak direktorija za oporavak.

**Dokaz**  [snimci/obrasci_en/changable-zastita.png](snimci/obrasci_en/changable-zastita.png) · [snimak](snimci/prenos_ba/opis.png)

**Povezani testovi**  `PRE-141`, `PRE-142`, `PRE-143`, `PRN-ba-opis`, `PRN-en-opis`, `PRN-fr-opis` · [sve veze za G77 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/parameters/catalog.py:78–119 i 145–149 te mortys/language_morty.py:81–111

**Osnova ocjene**  Potvrđeno kroz GUI i provjerom sačuvanog JSON-a. Tekst se prosljeđuje funkciji tr koja vrši i zamjene unutar rečenice.

**Preporučena izmjena**  Razlikovati oznake isporučenog rječnika od unesenog teksta. Prvo prevesti šablon, zatim umetnuti putanju.

**Regresijska provjera**  Porediti početni unos i prikaz u tri jezika poslije restarta, s neizmijenjenim i izmijenjenim poljima.

<a id="g78"></a>

## G78 · P2 · Najmanja dopuštena veličina skriva sadržaj uputstva, formule i odabira

**Učestalost**  45/45 usporedivih pokušaja. Prvi krug ima 9 FAIL.

**Ulaz ili skripta**  [testovi/sadrzaj.py](testovi/sadrzaj.py)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Na 1366 × 768 otvori F1, zatim iz kataloga editor formule, a iz workflow.csv prozor projekta. Smanji svaki do najmanje dopuštene veličine i zatim dvoklikom na naslov maksimiziraj.

**Očekivano**  Čak i na minimumu ostaje bar jedna čitljiva linija osnovnog sadržaja.

**Dobijeno**  Uputstvo i formula dobijaju 0 px visine za WebEngine. Listi metoda ostaje 19 px za red od 26 px. Maksimiziranje ponovo pokazuje sadržaj u svih devet provjera.

**Uticaj**  Prozor i dugmad postoje, ali sadržaj se ne može pročitati bez ponovne promjene veličine.

**Dokaz**  [snimci/sadrzaj_ba/formula-minimum.png](snimci/sadrzaj_ba/formula-minimum.png) · [snimak](snimci/sadrzaj_ba/izbor-minimum.png)

**Povezani testovi**  `SAD-ba-formula-minimum`, `SAD-ba-izbor-minimum`, `SAD-ba-uputstvo-minimum`, `SAD-en-formula-minimum`, `SAD-en-izbor-minimum`, `SAD-en-uputstvo-minimum`, `SAD-fr-formula-minimum`, `SAD-fr-izbor-minimum`, `SAD-fr-uputstvo-minimum` · [sve veze za G78 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/manual/manual.py:23–33, widgets/formula_editor.py:62–65 i windows/project/method_selection.py

**Osnova ocjene**  Visine potvrđene na stvarnom prikazu. Veličina je smanjena zahtjevom X11 upravitelju prozora. Vjerovatan uzrok je nedovoljan minimum za promjenjivi dio rasporeda.

**Preporučena izmjena**  Zadati korisnu minimalnu visinu stvarnog sadržaja. Za manje ekrane dodati skrolanje cijele forme.

**Regresijska provjera**  Izmjeriti dostupnu visinu nakon smanjivanja, maksimiziranja i promjene jezika uz očuvanu formulu i izbor.

<a id="g81"></a>

## G81 · P2 · Potvrda brisanja ne imenuje odabrani projekat, parametar ili metodu

**Učestalost**  72/72 usporedivih pokušaja. Prvi krug ima 15 FAIL.

**Ulaz ili skripta**  [testovi/potvrde.py](testovi/potvrde.py)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Napravi projekat QA Brisanje 729 č, zatvori ga i odaberi u Ctrl+O pa zatraži brisanje. Pogledaj dijalog na i3 i odustani. Isto ponovi s QAbox i QAsnimak u katalozima na potrošnim kopijama.

**Očekivano**  Prije brisanja navesti tačan naziv ili jedinstvenu oznaku i opseg brisanja na jeziku korisnika.

**Dobijeno**  Nema naziva u tijelu ni naslovu. Engleska poruka za projekat završava dvotačkom. Potvrde za parametar i metodu upućuju samo na odabranu stavku.

**Uticaj**  Korisnik se ne može uvjeriti da se potvrda odnosi na pravi predmet. Zaklanjanje je odvojeno pod G22.

**Dokaz**  [snimci/i3_potvrde_en/stvarno.png](snimci/i3_potvrde_en/stvarno.png) · [snimak](snimci/i3_potvrde_1080_ba/sadrzaj.png)

**Povezani testovi**  `I3-HD-ba-identitet`, `I3-HD-en-identitet`, `I3-HD-fr-identitet`, `I3-ba-identitet` i još 11 · [sve veze za G81 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/project/open_project.py:122–136, windows/parameters/catalog.py:153–157, windows/methods/catalog.py:562–566

**Osnova ocjene**  Potvrđeno u prikazanom tekstu i statičkim porukama bez zamjenskog polja.

**Preporučena izmjena**  Navesti cilj i posljedice radnje. Jezički prijedlozi su u PREVODI.csv.

**Regresijska provjera**  Porediti prikazane identitete s nazivom i simbolom nakon promjene jezika, odustajanja i ponovnog izbora.

<a id="g82"></a>

## G82 · P2 · Opis izbrisanog projekta ostaje na praznoj listi

**Učestalost**  60/60 usporedivih pokušaja. Prvi krug ima 12 FAIL.

**Ulaz ili skripta**  [testovi/potvrde.py](testovi/potvrde.py)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Kreiraj jedan probni projekat s opisom. Zatvori ga, izaberi u Ctrl+O i potvrdi brisanje. Posmatraj opis, zatvori listu i ponovo otvori.

**Očekivano**  Nakon uklanjanja posljednje stavke prazna lista ima prazan opis.

**Dobijeno**  U folderu i na listi je nula projekata. Opis ostaje do ponovnog otvaranja prozora.

**Uticaj**  Korisnik dobija zbunjujuću povratnu informaciju o uspjehu brisanja.

**Dokaz**  [snimci/potvrde_ba/poslije.png](snimci/potvrde_ba/poslije.png) · [snimak](snimci/i3_potvrde_1080_ba/poslije.png)

**Povezani testovi**  `I3-HD-ba-opis`, `I3-HD-en-opis`, `I3-HD-fr-opis`, `I3-ba-opis`, `I3-en-opis`, `I3-fr-opis`, `POT-HD-ba-opis`, `POT-HD-en-opis`, `POT-HD-fr-opis`, `POT-ba-opis`, `POT-en-opis`, `POT-fr-opis` · [sve veze za G82 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/project/open_project.py:60–70,148–154

**Osnova ocjene**  Potvrđeno da index_changed pri praznom izboru odmah izlazi. Ostaju stari tekst i svojstva.

**Preporučena izmjena**  Poništiti opis i stanje izbora kada lista više nema aktivnu stavku.

**Regresijska provjera**  Obrisati posljednji projekat s nepraznim opisom i provjeriti i zatvaranje i ponovno otvaranje.

<a id="g85"></a>

## G85 · P2 · Filter u Calcu zaklanja kraj naslova i jedinicu glavnog rezultata

**Učestalost**  319/319 usporedivih pokušaja. Prvi krug ima 81 FAIL.

**Ulaz ili skripta**  [examples/methods/sd2.csv](../../examples/methods/sd2.csv)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Uvezi primjer sd², izračunaj poređenje i izvezi XLSX. Otvori u LibreOffice Calcu uz početnu širinu kolona. Usporedi zaglavlje D1 i puni sadržaj ćelije. Ponovi za ostale primjere.

**Očekivano**  Zaglavlje glavnog rezultata i jedinica, uključujući eksponent, vidljivi su bez ručne promjene širine.

**Dobijeno**  U 27 od 28 knjiga na svakom jeziku kraj je zaklonjen. Kod sd² se iz jedinice ne vidi završni kvadrat, a kod pritiska pare nema vidljive jedinice kPa. R² [1] je vidljiv u cijelosti. Čitanje ćelije potvrđuje puni pohranjeni tekst.

**Uticaj**  Pri prvom čitanju skraćeni naslov može promijeniti tumačenje rezultata. Puni sadržaj se može pročitati iz same ćelije ili proširenjem kolone. Za Microsoft Excel nema mjerenja.

**Dokaz**  [snimci/oznake/CIT-ba-sd2.png](snimci/oznake/CIT-ba-sd2.png) · [snimak](snimci/naslovi_ba/adamowski.png)

**Povezani testovi**  `CIT-ba-adamowski`, `CIT-ba-ahs`, `CIT-ba-alley`, `CIT-ba-atraj` i još 77 · [sve veze za G85 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  plambas/result_charts.py:86–94

**Osnova ocjene**  Potvrđeno na izvornom prikazu u Calcu. Izvoz uključuje filter, podebljana slova i širinu po broju znakova s dva znaka rezerve, najviše 45. Uticaj pojedinih fontova na drugim sistemima ostaje pretpostavka.

**Preporučena izmjena**  Ostaviti prostor za filter i stvarnu širinu podebljanog naslova. Prelomiti duge naslove uz dovoljnu visinu reda.

**Regresijska provjera**  Otvoriti svih 28 knjiga na tri jezika, provjeriti prikaz bez širenja te posebno jedinice sd², pritiska pare i zračenja.

<a id="g47"></a>

## G47 · P3 · Bangkok ima graničnu razliku u zaokruženom međukoraku izvora

**Učestalost**  4/4 usporedivih pokušaja. Prvi krug ima 1 FAIL.

**Ulaz ili skripta**  [podaci/kontrola/bangkok.csv](podaci/kontrola/bangkok.csv)

**Ponavljanje**  Uvezi kontrolu iz Bangkoka, izračunaj FAO-56 za april i uporedi pritisak i psihrometrijsku konstantu s FAO 56, poglavlje 4, primjer 17. Ponovi preko grupe racun i ocjena.

**Očekivano**  Za tabelarnu vrijednost 0,0674 kPa/°C bilo je unaprijed dozvoljeno odstupanje 0,00005.

**Dobijeno**  Iz punog pritiska 101,27636096 dobija se 0,06734878004, odstupanje 0,00005122. Završnih 5,7161246 mm/dan se zaokružuje na tačnih 5,72.

**Uticaj**  Neuspjelo poređenje sa zaokruženom tabelom može se pogrešno protumačiti kao neispravna metoda.

**Dokaz**  [reference/IZVORI.md](reference/IZVORI.md)

**Povezani testovi**  `TAB-Bangkok-ulazi` · [sve veze za G47 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  reference/IZVORI.md, reference/TOLERANCIJE.md i plambas/hydrology.py

**Osnova ocjene**  Razlika prema izvoru. Tabelarnih 101,3 kPa prije množenja objašnjava razliku. Nije ustanovljena potreba za promjenom formule.

**Preporučena izmjena**  Zadržati punu preciznost i navesti korak ranog zaokruživanja u reprodukciji primjera. Zatečena tolerancija ostaje nepromijenjena.

**Regresijska provjera**  Odvojeno provjeravati kontinuirani model, zaokruženu tabelu i konačni ET₀.

<a id="g51"></a>

## G51 · P3 · Automatska osa vjerovatnoće ide do 120 %

**Učestalost**  11/11 usporedivih pokušaja. Prvi krug ima 3 FAIL.

**Ulaz ili skripta**  [izvozi/raspodjele_ba/weibull_normal-gamma.xlsx](izvozi/raspodjele_ba/weibull_normal-gamma.xlsx)

**Ponavljanje**  Za Weibullovo rangiranje izaberi gama raspodjelu, izvezi Excel i u Calcu pogledaj oznake na desnom kraju horizontalne ose.

**Očekivano**  Jasno označene empirijske tačke i skala vjerovatnoće između 0 i 100 %.

**Dobijeno**  Prikazana osa doseže 120 %. Naslov navodi rangiranje. Sama gama raspodjela nije prikazana kao kriva. Sve empirijske tačke su u dopuštenom rasponu.

**Uticaj**  Osa može zbuniti čitaoca. Slična pojava na grafikonu q₂₄ obrađena je i uz njegov ozbiljniji problem jedinice.

**Dokaz**  [snimci/oznake/GLED-ba-raspodjele-weibull_normal-gamma.png](snimci/oznake/GLED-ba-raspodjele-weibull_normal-gamma.png) · [snimak](snimci/kalk/raspodjele-ba-weibull_normal-gamma-graf.png)

**Povezani testovi**  `GLED-ba-raspodjele-weibull_normal-gamma`, `GLED-en-raspodjele-weibull_normal-gamma`, `GLED-fr-raspodjele-weibull_normal-gamma` · [sve veze za G51 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  plambas/result_charts.py:62–85

**Osnova ocjene**  Potvrđen prikaz u Calcu. Aplikacija ne postavlja granice x ose. Nije utvrđena vjerovatnoća iznad 100 % u proračunu.

**Preporučena izmjena**  Ograničiti osu na 0–100 i u naslovu razdvojiti empirijsko rangiranje od izabrane raspodjele.

**Regresijska provjera**  Za nizove različite dužine provjeriti maksimum ose i raspon svih tačaka, uključujući nule.

<a id="g59"></a>

## G59 · P3 · Engleske riječi u jedinicama kataloga i prikaza

**Učestalost**  168/168 usporedivih pokušaja. Prvi krug ima 42 FAIL.

**Ulaz ili skripta**  [testovi/prevodi.py](testovi/prevodi.py)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. U BA i FR otvori osnovne parametre, ručni unos, kartice metoda te rezultate metoda rs_est, MAE, MBE, RMSE i sd².

**Očekivano**  Prikaz mjeseca, dana i stepena na odabranom jeziku uz neizmijenjene međunarodne simbole i identifikatore.

**Dobijeno**  Na više mjesta ostaju month, day ili drugi engleski dijelovi koda jedinice. Tačne stavke i prijedlozi su u PREVODI.csv.

**Uticaj**  Manja smetnja u čitanju i poređenju. Stvarna fizička zamjena jedinice je zasebno pod G12.

**Dokaz**  [PREVODI.csv](PREVODI.csv) · [snimak](snimci/ekran_1366_100_fr/rucni.png)

**Povezani testovi**  `PRE-10`, `PRE-100`, `PRE-101`, `PRE-102` i još 38 · [sve veze za G59 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/parameters/catalog.py:107–120, windows/methods/catalog.py:272–305, windows/project/data_editor.py, mortys/language_morty.py:102–119

**Osnova ocjene**  Potvrđeni tekstovi. Standardni kod u zapisima treba ostati stabilan. Problem se odnosi na krajnji prikaz.

**Preporučena izmjena**  Razdvojiti tehnički kod i njegovu lokalizovanu oznaku. Izbjeći prepisivanje prevedene oznake u izvornu definiciju.

**Regresijska provjera**  Proći sve jedinice u oba kataloga, promijeniti jezik dva puta i potvrditi isti JSON prije i poslije pregleda.

<a id="g62"></a>

## G62 · P3 · Dio standardnog dijaloga i potvrda prepisivanja ostaju na engleskom

**Učestalost**  12/12 usporedivih pokušaja. Prvi krug ima 3 FAIL.

**Ulaz ili skripta**  [testovi/dodatni_prikaz.py](testovi/dodatni_prikaz.py)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Na BA otvori odabir foldera i pregledaj bočnu traku i filter. Pri izvozu izaberi postojeći probni CSV i odustani.

**Očekivano**  Cijeli dijalog na BA, uključujući izričitu potvrdu zamjene.

**Dobijeno**  Nazivi poput Computer i Directories te pitanje o prepisivanju su na EN uz lokalizovana dugmad Da i Ne.

**Uticaj**  Odluka o zamjeni fajla je manje jasna iako se na nju može odgovoriti.

**Dokaz**  [snimci/dodatni_1366_ba/detalj-prepisivanje.png](snimci/dodatni_1366_ba/detalj-prepisivanje.png) · [snimak](snimci/ekran_1366_100_ba/folder.png)

**Povezani testovi**  `PRE-07`, `PRE-08`, `PRE-88` · [sve veze za G62 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  mortys/language_morty.py:33–66 i standardni Qt dijalozi

**Osnova ocjene**  Potvrđeno pod Qt xcb. BA prevodilac pokriva samo dio standardnih poruka.

**Preporučena izmjena**  Dodati preostale Qt ključeve s parametrima i upitom za prepisivanje.

**Regresijska provjera**  Odabrati postojeći testni fajl, provjeriti prijevod cijelog pitanja pa provjeriti obje odluke i disk.

<a id="g63"></a>

## G63 · P3 · Engleski opisi komandi pokazuju interni prefiks Tooltip

**Učestalost**  68/68 usporedivih pokušaja. Prvi krug ima 17 FAIL.

**Ulaz ili skripta**  [testovi/podmeniji.py](testovi/podmeniji.py)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Pokreni na EN i otvori menije i podmenije. Zadrži pokazivač na komandama, uključujući Settings i grupe metoda.

**Očekivano**  Prirodan naziv ili koristan opis radnje bez internog prefiksa.

**Dobijeno**  Svojstva akcija sadrže Tooltip Settings i srodne tekstove. Za pet komandi podmenija potvrđen je i stvarni prikaz mišem.

**Uticaj**  Sitna smetnja pri upoznavanju komandi.

**Dokaz**  [PREVODI.csv](PREVODI.csv) · [snimak](snimci/jezik/opis-en-Ctrl%2BS.png)

**Povezani testovi**  `L10N-en-naslovi`, `PRE-19`, `PRE-20`, `PRE-21` i još 13 · [sve veze za G63 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  mortys/language_morty.py:102–119, srclet/languages/en/

**Osnova ocjene**  Potvrđeno u engleskoj grani. Funkcija tr vraća engleski izvorni niz prije uklanjanja prefiksa.

**Preporučena izmjena**  Ukloniti interni prefiks iz prikaza i ponuditi kratak opis šta korisnik dobiva.

**Regresijska provjera**  Provjeriti svih 11 tekstova i njihov prikaz na menijima koji omogućavaju lebdeću pomoć.

<a id="g64"></a>

## G64 · P3 · Engleski naziv grupe komandi je nedorečen

**Učestalost**  4/4 usporedivih pokušaja. Prvi krug ima 1 FAIL.

**Ulaz ili skripta**  [testovi/prozori.py](testovi/prozori.py)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Na EN otvori Ctrl+O i pročitaj natpis iznad komandi projekta.

**Očekivano**  Kratko Project actions ili jednako precizan opis.

**Dobijeno**  Prikazuje se Do something with selected project...

**Uticaj**  Početniku natpis ne objašnjava raspoložive akcije.

**Dokaz**  [snimci/ekran_1366_100_en/otvori.png](snimci/ekran_1366_100_en/otvori.png)

**Povezani testovi**  `PRE-09` · [sve veze za G64 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/project/open_project.py:82–103 i srclet/languages/en/

**Osnova ocjene**  Potvrđeno u dijalogu. Ovo je urednička preporuka.

**Preporučena izmjena**  Koristiti kratak naziv koji odgovara postojećim BA i FR naslovima.

**Regresijska provjera**  Otvoriti s praznom i popunjenom listom i promijeniti jezik.

<a id="g65"></a>

## G65 · P3 · Dijalog za korak formule nema naslov

**Učestalost**  4/4 usporedivih pokušaja. Prvi krug ima 1 FAIL.

**Ulaz ili skripta**  [testovi/prikaz.py](testovi/prikaz.py)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. U katalogu otvori Dodaj korak formule i pročitaj naslov prozora.

**Očekivano**  Prepoznatljiv naslov za unos koraka.

**Dobijeno**  Traka naslova nema naziv dijaloga na sva tri jezika.

**Uticaj**  Teže je razlikovati prozore editora i unos pojedinačnog koraka.

**Dokaz**  [snimci/ekran_1366_100_fr/korak.png](snimci/ekran_1366_100_fr/korak.png)

**Povezani testovi**  `PRE-18` · [sve veze za G65 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/methods/catalog.py:395–410

**Osnova ocjene**  Potvrđeno u naslovu prozora i snimku.

**Preporučena izmjena**  Vezati naslov Korak formule za prevod i razlikovati dodavanje i izmjenu ako je potrebno.

**Regresijska provjera**  Provjeriti novi i postojeći korak na BA, EN i FR.

<a id="g67"></a>

## G67 · P3 · Kategorija vodnog bilansa ostaje na engleskom

**Učestalost**  4/4 usporedivih pokušaja. Prvi krug ima 1 FAIL.

**Ulaz ili skripta**  [testovi/dodatni_prikaz.py](testovi/dodatni_prikaz.py)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Otvori Ctrl+R na BA ili FR i izaberi capacity, zatim direct. Otvori listu kategorija.

**Očekivano**  Vodni bilans na BA i Bilan hydrique na FR.

**Dobijeno**  U devet popunjenih obrazaca i među opcijama prikazuje se Water balance.

**Uticaj**  Teže pronalaženje koeficijenata na jeziku korisnika.

**Dokaz**  [snimci/dodatni_1920_fr/parametar-changable-capacity.png](snimci/dodatni_1920_fr/parametar-changable-capacity.png) · [snimak](snimci/dodatni_1920_ba/parametar-changable-capacity.png)

**Povezani testovi**  `PRE-127` · [sve veze za G67 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/parameters/catalog.py:23–35, 60–63 i srclet/languages/en/changable_parameter_types.json

**Osnova ocjene**  Prikaz potvrđen čitanjem teksta kontrole. Vjerovatan uzrok je nepodudarnost ključa s rječnikom.

**Preporučena izmjena**  Ujednačiti ključ kategorije i prevod za svaku lokalizaciju.

**Regresijska provjera**  Provjeriti svih devet stavki pri pokretanju i promjeni jezika.

<a id="g68"></a>

## G68 · P3 · Engleski opisi temperature, datuma i stanice mogu biti jasniji

**Učestalost**  28/28 usporedivih pokušaja. Prvi krug ima 7 FAIL.

**Ulaz ili skripta**  [testovi/dodatni_prikaz.py](testovi/dodatni_prikaz.py)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Otvori Ctrl+B na EN. Pregledaj opise za Tmax, Tmean, Tmin, M, Y, uz i Φ. Pomjeri kursor na početak i kraj.

**Očekivano**  Kratak opis veličine, jedinice, predznaka i potrebnog raspona.

**Dobijeno**  Temperature koriste jedninu degree uz višestruke stepene. Godina je opisana kao redni broj, a visina mjerenja i smjer širine zahtijevaju tumačenje.

**Uticaj**  Neprecizan opis povećava mogućnost zabune pri pripremi niza.

**Dokaz**  [PREVODI.csv](PREVODI.csv) · [snimak](snimci/dodatni_1920_en/parametar-basic-Tmax.png)

**Povezani testovi**  `PRE-128`, `PRE-129`, `PRE-130`, `PRE-131`, `PRE-132`, `PRE-133`, `PRE-134` · [sve veze za G68 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  parameters/basic/ i srclet/languages/interface.json

**Osnova ocjene**  Tekst potvrđen u popunjenim poljima. Ocjena jasnoće je urednička.

**Preporučena izmjena**  Primijeniti pojedinačne prijedloge PRE-128 do PRE-134.

**Regresijska provjera**  Uporediti katalog i izbor oznake za svih sedam polja.

<a id="g72"></a>

## G72 · P3 · Polje opisa prikazuje samo završetak dužeg teksta

**Učestalost**  25/25 usporedivih pokušaja. Prvi krug ima 5 FAIL.

**Ulaz ili skripta**  [inventar/sirine_ba.csv](inventar/sirine_ba.csv)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. Na 1920 × 1080 pri 100 % otvori Ctrl+B i izaberi Φ. Zatim u Ctrl+R izaberi direct. Posmatraj polje bez klika, pa probaj Home i End.

**Očekivano**  Vidljiv razumljiv opis ili neposredan pregled cijelog teksta.

**Dobijeno**  Opis Φ na BA zauzima oko 745 px u polju od 278 px. Kursor je na kraju i nema opisa pri prelasku mišem. Za direct se problem javlja na BA i FR. Home i End rade.

**Uticaj**  Prvi dio opisa je teško pronaći. Sačuvani tekst je potpun.

**Dokaz**  [snimci/obrasci_ba/basic-sirina.png](snimci/obrasci_ba/basic-sirina.png) · [snimak](snimci/obrasci_ba/changable-sirina.png)

**Povezani testovi**  `OBR-ba-basic-sirina`, `OBR-ba-changable-sirina`, `OBR-en-basic-sirina`, `OBR-fr-basic-sirina`, `OBR-fr-changable-sirina` · [sve veze za G72 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/parameters/catalog.py:42–59 i 106–120

**Osnova ocjene**  Potvrđeno položajem kursora, širinom teksta, odsustvom savjeta i prikazom. Mjerenje ostalih širina je procjena.

**Preporučena izmjena**  Ponuditi višeredni opis ili savjet s punim tekstom i vratiti početak prikaza pri izboru.

**Regresijska provjera**  Provjeriti svako polje u oba kataloga pri početnoj veličini i nakon promjene jezika.

<a id="g79"></a>

## G79 · P3 · Prikaz koeficijenata skraćuje wind_height i snow_temp

**Učestalost**  45/45 usporedivih pokušaja. Prvi krug ima 9 FAIL.

**Ulaz ili skripta**  [testovi/stupci.py](testovi/stupci.py)

**Ponavljanje**  Pokreni SRCLET u zasebnoj kopiji. U Ctrl+T otvori FAO-56, Dingman pa McCabe–Markstrom. Pregledaj karticu koeficijenata i pređi mišem preko dužih oznaka.

**Očekivano**  Vidljiv simbol koji se može doslovno prepisati u formulu ili prikazati u savjetu.

**Dobijeno**  Vidi se wind_he… ili snow_te… bez savjeta. Tekst traži oko 109 ili 102 px u ćeliji širine 99 px. Vrijednosti na disku su potpune.

**Uticaj**  Korisnik mora širiti kolonu ili započeti uređivanje da pročita cijelu oznaku.

**Dokaz**  [snimci/stupci_ba/fao56-wind_height.png](snimci/stupci_ba/fao56-wind_height.png) · [snimak](snimci/stupci_ba/dingman-snow_temp.png)

**Povezani testovi**  `STU-ba-dingman-snow_temp`, `STU-ba-fao56-wind_height`, `STU-ba-mccabe2007-snow_temp`, `STU-en-dingman-snow_temp`, `STU-en-fao56-wind_height`, `STU-en-mccabe2007-snow_temp`, `STU-fr-dingman-snow_temp`, `STU-fr-fao56-wind_height`, `STU-fr-mccabe2007-snow_temp` · [sve veze za G79 u koloni Problem](inventar/veze_gresaka.csv)

**Mjesto u kodu ili podacima**  windows/methods/catalog.py:40–78

**Osnova ocjene**  Potvrđeno mjerenjem fonta, prikazom popunjenih ćelija i prelaskom miša. Rasteže se posljednja kolona.

**Preporučena izmjena**  Prilagoditi prvu kolonu najdužoj stavci i dodati puni naziv u savjet.

**Regresijska provjera**  Na sva tri jezika provjeriti 39 upisanih oznaka po jeziku i potvrditi vidljivost bez uređivanja.
