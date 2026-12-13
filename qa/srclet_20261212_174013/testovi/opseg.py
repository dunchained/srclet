"""Veze logičkih ekrana, kartica i naredbi s provjerama. Znak # označava jezik procesa."""
# Svakoj ulozi pripada po jedan karakterističan snimak, u nekim slučajevima isti Qt tip služi u više uloga.
# Četvrto polje mjeri dostupnost ili osnovni posao, a peto pripada obaveznim negativnim i ponovljenim radnjama.
SURFACES="""glavni|Glavni prozor|MainWindow|glavni|UI-#-start UI-#-key-Ctrl+Q|UI-#-key-Ctrl+T
postavke|Postavke|SettingsWindow|postavke|UI-#-povratak UI-#-font-0 UI-#-font-1 UI-#-font-2|LIVE-#-zastala-poruka LIVE-#-history-2 VEL-velicina_1920_#-ikone-40
novi|Novi projekat i uvoz|ProjectImport|uvoz|TOK-#-03 TOK-#-04 PR-#-mapiranje|PR-#-koordinate PR-#-prazan-folder BAD-#-min_max BAD-#-neg_kisa PR-#-sirina OST-#-osnovni-kvar
lista|Postojeći projekat|OpenProjectWindow|otvori|PR-#-opis PR-#-vanjski PR-#-dva|UI-#-open-empty SUK-#-brisanje IME-#-upis IME-#-ponovo RUB-#-opis RUB-#-knjiga RUB-#-kolone RUB-#-uredeno
rucni|Ručni unos|DataEditor|rucni|PR-#-rucni RUC-#-unos RUC-#-knjiga|SUK-#-rucno-povratak PR-#-zadnji
uredi|Uređivanje podataka|DataEditor|uredi|PR-#-refresh PR-#-ponovo PR-#-ocuvano|PR-#-koordinate-uredi SUK-#-isti NAST-#-mijesanje
projekat|Projekat s odabirom i rezultatima|ProjectWindow|izbor|TOK-#-06 TOK-#-07 TOK-#-09 TOK-#-10|NAST-#-mijesanje NAST-#-raspon RUP-#-sredina-prikaz KVAR-#-revizija VID-#-formula VID-#-ulazi SAD-#-izbor-minimum PRN-#-izbor1 PRN-#-brojevi
osnovni|Osnovni parametri|ParameterCatalog|osnovni|CAT-#-kategorije-basic OWN-#-unesi-Xqa OWN-#-restart-Xqa|CATNEG-#-bez-jedinice CATNEG-#-sudar-metoda OBR-#-basic-zastita OBR-#-basic-sirina PRN-#-opis
promjenjivi|Promjenjivi parametri|ParameterCatalog|promjenjivi|CAT-#-kategorije-changable OWN-#-unesi-Kqa OWN-#-restart-Kqa|CATNEG-#-sudar-osnovni OBR-#-changable-zastita OBR-#-changable-sirina OST-#-koef-kvar
katalog|Metode|MethodCatalog|katalog|CAT-#-menija-sve CAT-#-projekta-sve OWN-#-restart-QAET|CATNEG-#-sudar-parametar KAT2-#-sukob CATNEG-#-redoslijed MJE-#-unos PRN-#-upis PRN-#-ponovo OST-#-metoda-kvar STU-#-fao56-wind_height
formula|Editor formule|FormulaEditor|formula|MATH-#-slozena VIS-#-potvrda MATH-#-ponovo|MATH-#-nedovrsen-stepen LIVE-#-simbol-1 SAD-#-formula-minimum RUB-#-formula-js RUB-#-formula-html
korak|Korak formule|QDialog|korak|MATH-#-korak MATH-#-korak-ponovo|CATNEG-#-step-sym CATNEG-#-step-txt DLG-#-korak
opcije|Koeficijenti i izbor raspodjele|QDialog|raspodjela|SEL-#-jedan-koef TOK-#-10|SEL-#-opcija-izvor SEL-#-kratko
o-programu|O programu|AboutWindow|o-programu-0|UI-#-about-0 UI-#-about-1 UI-#-about-2 UI-#-about-3|UI-#-x-Ctrl+A LIVE-#-about-2
pomoc|Uputstvo|ManualWindow|uputstvo|HELP-#-start HELP-#-results HELP-#-formula|HELP-#-video-nevaljan HELP-#-live-2 HELP-#-x SAD-#-uputstvo-minimum
slika|Uvećanje slike u uputstvu|HTML dialog|pomoc_#/formula-slika|HELP-#-formula-zoom|HELP-#-settings-zoom HELP-#-results-zoom
folder|Odredište novog projekta|QFileDialog|folder|TOK-#-02|DLG-#-folder PR-#-odustani-folder
vanjski|Odabir postojećeg foldera|QFileDialog|+vanjski|PR-#-vanjski|PR-#-odustani-vanjski PR-#-bez-json PR-#-bez-xlsx
fajl|Odabir ulaza|QFileDialog|fajl|TOK-#-03|PR-#-zamjena DLG-#-izbor
primjer|Izvoz primjera|QFileDialog|+primjer|EX-#-hs-csv EX-#-q24-csv|DLG-#-x-primjer OBR-#-primjer-zastita OBR-#-primjer-oporavak OBR-#-primjer-data.json OBR-#-primjer-data.xlsx
izvoz|Izvoz rezultata|QFileDialog|izvoz|DST-#-xlsx DST-#-csv DST-#-tsv DST-#-txt|DST-#-projekt-podaci DST-#-projekt-opis DST-#-projekt-rezultat DST-#-filter-pdf
prepisivanje|Potvrda prepisivanja|QMessageBox|+prepisivanje|DST-#-da DST-#-ne|DST-#-otkazi OBR-#-primjer-data.json OBR-#-primjer-data.xlsx
upozorenje|Otvaranje neispravnog projekta|QMessageBox|+upozorenje|PR-#-bez-oba PR-#-bez-xlsx PR-#-bez-json|PR-#-vanjski RUB-#-kolone-poruka RUB-#-knjiga-poruka RUB-#-opis-poruka RUB-#-uredeno-poruka
brisanje|Potvrda brisanja projekta|QMessageBox|brisanje|X11-#-potvrda|PR-#-brisanje-A-otkazi PR-#-brisanje-B-ok SUK-#-brisanje POT-#-enter POT-#-identitet POT-#-opis
potvrda-parametra|Potvrda brisanja parametra|QMessageBox|+potvrda-parametra|CATNEG-#-brisi CATNEG-#-ne-brisi|CATNEG-#-zavisi-param ZBR-#-osnovni ZBR-#-koef
potvrda-metode|Potvrda brisanja metode|QMessageBox|+potvrda-metode|CATNEG-#-brisi-metoda CATNEG-#-odustani-metoda|CATNEG-#-zavisi-metoda ZBR-#-metoda"""
# Dugmad zajedničkog panela računaju se samo jednom u odgovarajućem kontekstu.
# Isti tekst u drugom obrascu za drugi posao ima zasebno mjesto.
ACTIONS="""postavke|Close|TOK-#-01 UI-#-povratak
novi|Browse…|TOK-#-02 DLG-#-folder PR-#-odustani-folder
novi|Next|PR-#-ime-prazno PR-#-koordinate PR-#-duplo-ime
novi|Back|PR-#-nazad DLG-#-nazad
novi|Choose data file…|TOK-#-03 PR-#-zamjena PR-#-otkaz-fajl
novi|Enter data manually|PR-#-rucni PR-#-odustani-rucno RUC-#-unos
novi|Save and close|PR-#-mapiranje BAD-#-neg_kisa PR-#-prazan-folder
novi|Save and open|TOK-#-04 DLG-#-bez-ulaza PR-#-zamjena
novi|Cancel|PR-#-otkaz
lista|Open selected project...|PR-#-dva TOK-#-09 UI-#-open-empty
lista|Open folder…|PR-#-vanjski PR-#-bez-xlsx
lista|Delete selected project...|X11-#-potvrda PR-#-brisanje-B-ok SUK-#-brisanje POT-#-enter POT-#-identitet POT-#-opis
lista|Cancel|UI-#-open-empty-safe SUK-#-lista
rucni|Add column|PR-#-rucni RUC-#-knjiga
rucni|Add row|PR-#-rucni RUC-#-knjiga
rucni|Remove row|PR-#-ukloni-red PR-#-zadnji
rucni|Save data|PR-#-rucni PR-#-neispravan SUK-#-rucno-povratak
uredi|Add column|PR-#-refresh PR-#-ponovo
uredi|Add row|AKT-#-dupli AKT-#-dodaj AKT-#-nakon
uredi|Remove row|PR-#-zadnji
uredi|Save data|PR-#-ocuvano PR-#-koordinate-uredi PR-#-ponovo
projekat|Method catalog|CAT-#-projekta-sve CAT-#-projekta-frequency
projekat|Edit project data|PR-#-ponovo DLG-#-input
projekat|Method parameters|SEL-#-jedan-koef SEL-#-opcija-izvor SEL-#-kratko DOMGUI-#-hs DOMGUI-#-q_daily
projekat|Select method|TOK-#-05-fao56 TOK-#-05-mccabe2007 TOK-#-05-q24 SEL-#-dvoklik PRN-#-izbor1
projekat|Remove last method|SEL-#-ukloni
projekat|Calculate and save|TOK-#-06 TOK-#-07 NAST-#-mijesanje KVAR-#-lazni-izvor PRN-#-brojevi
projekat|Export…|DST-#-da DST-#-ne DST-#-projekt-podaci DST-#-projekt-rezultat
opcije|Apply|SEL-#-N1 SEL-#-N DOMGUI-#-q_daily
osnovni|New parameter|OWN-#-unesi-Xqa
osnovni|Save changes|CATNEG-#-uredi CATNEG-#-bez-jedinice CATNEG-#-sudar-metoda
osnovni|Delete selected parameter|CATNEG-#-ne-brisi CATNEG-#-brisi CATNEG-#-zavisi-param ZBR-#-osnovni
osnovni|Close|OWN-#-restart-Xqa
promjenjivi|New parameter|OWN-#-unesi-Kqa
promjenjivi|Save changes|CATNEG-#-ispravka-koef CATNEG-#-sudar-osnovni
promjenjivi|Delete selected parameter|AKT-#-novo AKT-#-obrisi-koef AKT-#-ponovo-koef ZBR-#-koef
promjenjivi|Close|OWN-#-restart-Kqa
katalog|New method|OWN-#-unesi-QAET OWN-#-unesi-QAWB
katalog|Duplicate method|OWN-#-kopija OWN-#-kopija-restart-QACOPY
katalog|Delete selected method|CATNEG-#-brisi-metoda CATNEG-#-zavisi-metoda ZBR-#-metoda
katalog|Edit formula…|MATH-#-ponovo VIS-#-otkazi RUB-#-formula-js
katalog|Add formula step|MATH-#-korak CATNEG-#-step-repair
katalog|Edit step|MATH-#-korak-ponovo CATNEG-#-step-esc AKT-#-prazni-koraci
katalog|Remove row|CATNEG-#-step-remove DLG-#-ukloni-korak AKT-#-prazni-koraci|katalog
katalog|Add row|DLG-#-koef|katalog-1
katalog|Remove row|DLG-#-koef|katalog-1
katalog|Use catalog coefficient|OWN-#-preuzmi OWN-#-restart-QAET
katalog|Add row|DLG-#-stanje|katalog-2
katalog|Remove row|DLG-#-stanje|katalog-2
katalog|Export example data…|EX-#-hs-csv EX-#-mccabe2007-csv DLG-#-x-primjer OBR-#-primjer-zastita OBR-#-primjer-oporavak OBR-#-primjer-data.json OBR-#-primjer-data.xlsx
katalog|Save changes|OWN-#-restart-QAET CATNEG-#-redoslijed CATNEG-#-sudar-parametar KAT2-#-sukob MJE-#-unos PRN-#-upis
katalog|Close|DLG-#-otkazi KAT2-#-instance
korak|Edit formula…|MATH-#-korak MATH-#-korak-ponovo
korak|Publish as a result|OWN-#-stanje-stanje OWN-#-stanje-QADOUBLE
korak|Apply|CATNEG-#-step-sym CATNEG-#-step-txt CATNEG-#-step-repair
formula|Insert symbol|MATH-#-slozena MATH-#-nedostaje
formula|Fraction|MATH-#-slozena MATH-#-prazan-razlomak
formula|Root|MATH-#-slozena MATH-#-negativan
formula|Power|MATH-#-slozena MATH-#-nedovrsen-stepen
formula|Subscript|MATH-#-indeks MATH-#-indeks-ispravka
formula|Braces|MATH-#-viticaste
formula|Cases|MATH-#-grana1 MATH-#-grana2 MATH-#-grana3
formula|Test formula|MATH-#-slozena MATH-#-nula MATH-#-negativan MATH-#-log MATH-#-nedovrsen-stepen
formula|Apply|VIS-#-potvrda MATH-#-sacuvaj-nedovrsen-stepen
formula|Cancel|VIS-#-otkazi"""
# Za svako ime kartice postoji stvarna promjena indeksa i karakteristična provjera.
TABS="""o-programu|o-programu-0|UI-#-about-0
o-programu|o-programu-1|UI-#-about-1
o-programu|o-programu-2|UI-#-about-2
o-programu|o-programu-3|UI-#-about-3
katalog|katalog|EX-#-fao56-def
katalog|katalog-1|EX-#-fao56-parameters STU-#-fao56-wind_height STU-#-dingman-snow_temp STU-#-mccabe2007-snow_temp
katalog|katalog-2|EX-#-mccabe2007-state X11-#-naslovi
katalog|katalog-3|EX-#-q24-uzorak
projekat|izbor|SEL-#-kartice PRN-#-izbor1 SAD-#-izbor-minimum
projekat|rezultati|TOK-#-pregled-q24 RUP-#-sredina-prikaz"""
MENUS=("meni-datoteka-0","meni-projekat-0","meni-osnovni-0","meni-osnovni-1","meni-metode-1","meni-pomoc-0","+meni-zatvori-0")
