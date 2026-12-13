# Sintetički ulazi

Generator koristi sjeme 20261212. Nijedan niz nije evidencija stvarne stanice. Bangkok i Mlinište su kontrolni primjeri. Nazivi iz tabele 16 služe odabiru koeficijenata. Manifest opisuje namjenu i format svakog fajla. Plan za izradu XLSX sadrži izvorne matrice. U starom formatu prvi red s indeksima je zaglavlje.

Kolone Year i Month predstavljaju kalendarsku godinu i mjesec. Tmin, Tmax, Tmean i offset su u °C. Φ predstavlja sjevernu širinu u stepenima, z visinu u m, u2 brzinu u m/s, RHmean vlažnost u %, Rs, Ra, Rn i G energiju u MJ/m²/dan. PRCP, ET0, FAOPM, EstimateET, Xqa i Deficit su u mm mjesečno. dailyDepth je u mm/dan. kRs ima jedinicu °C⁻⁰·⁵. n označava sate sijanja sunca dnevno, ea je u kPa. heatIndex nema dimenziju.

Tridesetogodišnje klime imaju minimum temperature zimi, maksimum ljeti i planske sušne i vlažne godine. Topla klima ima sušno ljeto, planinska više snijega. G i Rn su zadani zasebno za cjelovit prvi mjesec. Podaci za povezivanje ne sadrže ET0 i Deficit. U folderu vlastite ulaz unos.csv ima očekivane ET0 40, 80, 60, 20 i manjak 5, 50, 0, 20. Datoteka poznati.csv već sadrži te vrijednosti. U konflikt.csv su umjesto njih 999 i 111. Vidi reference za kontrolne proračune.
