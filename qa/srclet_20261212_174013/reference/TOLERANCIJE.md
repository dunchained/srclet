# Pravila prije numeričkog poređenja

Vrijede od provjere poznatih brojeva u vlastitim metodama, zatim za nezavisnu serijsku provjeru i izvoz. Funkcionalni prolazi prije toga provjeravali su izvršenje, veze i poneki ručni primjer. Ova pravila se ne mijenjaju nakon uvida u greške.

Za očekivanu konačnu vrijednost E i dobijenu vrijednost A prolaz traži |A − E| ≤ atol + rtol × |E|. Jedinica apsolutne granice je jedinica izlaza. Relativna greška za E = 0 ostaje prazna. Neuspjele provjere prisustva ili domene imaju tekstualno očekivanje. Prazno, nula i neodređeno su odvojeni slučajevi. Tačni parametri se čitaju iz `tolerancije.json`.

| Oznaka | atol | rtol | Zašto |
| --- | ---: | ---: | --- |
| prosto | 1e−11 | 1e−11 | Aritmetika dvostruke preciznosti, osnovni izrazi, q i poređenja |
| zadatak | 5e−11 | 1e−11 | Ručni primjeri označeni kao približni na 10 do 11 decimala. Paralelno se provjerava puni razlomak |
| eto i bilans | 1e−8 | 1e−10 | Akumulacija po mjesecima, redoslijed sume i transcendentne funkcije |
| masa | 1e−8 | 0 | Apsolutni ostatak zatvorenog mjesečnog bilansa u mm |
| rang | 1e−12 | 1e−12 | Racionalne pozicije i vjerovatnoće |
| regresija | 1e−9 | 1e−10 | Razlike numeričke linearne algebre i kvantila pri izravnoj regresiji |
| optimum | 2e−6 | 1e−5 | Dvije nelinearne raspodjele. Različite parametrizacije i kriteriji završetka optimizacije. Obavezna je zasebna provjera konvergencije |
| csv | 0 | 0 | Pythonov decimalni zapis istog broja mora se vratiti u isti float. Vrijedi i za TSV i TXT |
| xlsx | 1e−13 | 2e−14 | Ograničen broj značajnih cifara pri zapisu OOXML. Identitet, znak i nenulta vrijednost ostaju obavezni |
| koef | 5e−10 | 0 | Prepis koeficijenata pri istoj objavljenoj preciznosti |
| korijen | 1e−10 | 1e−11 | Račun prostih funkcija i potencija |

Za objavljenu tablicu koristi se pola jedinice posljednje navedene decimale. Kad su i međuveličine u izvoru zaokružene, njihov uticaj se obrazlaže posebno. Za prikaz n značajnih cifara granica je polovica posljednjeg mjesta na skali prikazanog broja, uz dodatak 1e−14 relativno za binarno zaokruživanje. Datum, položaj retka, metod, jezik, revizija, broj mjeseci, broj parova i veze traže potpuno slaganje. Različite naučne pretpostavke imaju zasebne oznake.
