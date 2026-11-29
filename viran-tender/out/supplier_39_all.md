# Supplier brief: CPV 39 in all countries

Built from the Viran dataset by `src/supplier_brief.py`. Every row links to its notice.

## 1. Re-tenders to prepare for (10 contracts, 3 windows open now)

Window = contract end minus 12 to 3 months, when the buyer usually publishes the new call. "live on TED" = the buyer already published a call in the same CPV class since the window opened (checked 2026-11-28).

| status | window | buyer | contract | incumbent | bids | end | live on TED |
|---|---|---|---|---|---|---|---|
| open now | 2026-05-20 to 2027-02-04 | RESAH (FR) | [SOLUTION GLOBALE DE STOCKAGE AUTOMATISÉ ET D ASSISTANCE AU PRÉLÈVEMENT](https://ted.europa.eu/en/notice/-/detail/346115-2026) | KARDEX FRANCE | 1 (single bid) | 2027-05-04 | call out 2026-06-25: [TED](https://ted.europa.eu/en/notice/-/detail/434865-2026) |
| upcoming | 2026-12-31 to 2027-09-30 | Moravskoslezská Technologická Akademie, z. s. (CZ) | [TPA – Inovační centrum pro transformaci vzdělávání, Výukové pracoviště s robotem pro kolab](https://ted.europa.eu/en/notice/-/detail/527094-2026) | ABB Robotics Czech Republic s.r.o. | 1 (single bid) | 2027-12-31 |  |
| upcoming | 2026-12-31 to 2027-09-30 | Kansaneläkelaitos (FI) | [Toimistokalusteet](https://ted.europa.eu/en/notice/-/detail/838471-2025) | Martela Oyj | 1 (single bid) | 2027-12-31 |  |
| upcoming | 2027-12-21 to 2028-09-21 | Commune d'Hyères (FR) | [Lot 1 : Fontaines à eau](https://ted.europa.eu/en/notice/-/detail/766927-2026) | SAS WATER LOVER | 1 (single bid) | 2028-12-21 |  |
| open now | 2026-10-08 to 2027-06-13 | Közbeszerzési és Ellátási Főigazgatóság (HU) | [Egészségügyi szekrények](https://ted.europa.eu/en/notice/-/detail/694208-2026) | AVA-MED HUNGARY Korlátolt Felelősségű Társaság; Garzon Bútor Kereskedelmi Kft.; REX-SAN Orvostechnikai Eszközöket Gyártó, Forgalmazó és Javító Korlátolt Felelősségű Társaság | 3 | 2027-09-13 |  |
| open now | 2026-06-02 to 2027-02-04 | DEPARTEMENT DE LA MARNE (FR) | [Produits d'entretien et d'hygiène](https://ted.europa.eu/en/notice/-/detail/376814-2026) | PLG | 5 | 2027-05-04 |  |
| upcoming | 2026-12-31 to 2027-09-30 | Ministerstvo vnitra (CZ) | [Rámcová dohoda na dodávky kancelářského, sedacího a lehacího nábytku 2026-2027](https://ted.europa.eu/en/notice/-/detail/365200-2026) | INTERIER TECH s.r.o.; Interier Říčany a.s.; Mias OC spol. s r.o. | 3 | 2027-12-31 |  |
| upcoming | 2027-03-31 to 2027-12-31 | Turun kaupunki (FI) | [Oppimistilojen kalusteet](https://ted.europa.eu/en/notice/-/detail/294854-2026) | Lekolar-Printel Oy |  | 2028-03-31 |  |
| upcoming | 2027-04-30 to 2028-01-30 | Helsingin kaupunki, kasvatuksen ja koulutuksen toimiala (FI) | [Valotuslaite](https://ted.europa.eu/en/notice/-/detail/438475-2026) | Step Systems Oy |  | 2028-04-30 |  |
| upcoming | 2027-09-30 to 2028-06-30 | Land Berlin – Sondervermögen Immobilien des Landes Berlin (SILB) c/o BIM Berliner Immobilienmanagement GmbH (DE) | [Los_1_Materialbeschaffung_HeizungSanitaer](https://ted.europa.eu/en/notice/-/detail/768780-2026) | Bär & Ollenroth KG Berlin | 2 | 2028-09-30 |  |

## 2. Signals that came before tenders in these CPVs (these countries)

| signal (rule card) | past tenders | median lead (days) | where to watch |
|---|---|---|---|
| M1 Funding award or approval | 3 | 617 | Award lists, approved project registers, and board or agency decisions granting subsidies or grants, often in minutes or official gazettes |

## 3. Dated examples

- 2026: "Programu wieloletniego na rzecz Osób Starszych "Aktywni Seniorzy – ASY" na lata 2026 – 2030 Priorytet V Rozwój dziennych form wsparcia – edycja 2026" -> [Postępowanie o udzielenie zamówienia publicznego na wykonanie materiałów/gadżetów informac](https://ezamowienia.gov.pl/mo-client-board/bzp/notice-details/08dee7e8-e3d9-5d95-ebd1-65000108debb) (Małopolski Urząd Wojewódzki w Krakowie, PL, tender 2026-07-22, lead 202 days)
- 2025: "Reformtámogató program ... (2021/2027) ... RRF-1.2.4-25-2025-00025 ... Ajánlatkérő a beszerzését pályázati forrásból finanszírozza, mely Támogatási jogviszonyba" -> [Eszközbeszerzés SNI tanulók számára II.](https://ekr.gov.hu/portal/kozbeszerzes/eljarasok/EKR001556502026/reszletek) (Kelet-Pesti Tankerületi Központ, HU, tender 2026-09-10, lead 617 days)
- 2022: "program Aktywny Maluch 2022-2029" -> [Zakup wyposażenia w ramach projektu pn: „Utworzenie samorządowego klubu dziecięcego na ter](https://ezamowienia.gov.pl/mo-client-board/bzp/notice-details/08def788-92b4-0742-962b-120001071f53) (Gmina Golina, PL, tender 2026-08-11, lead 1683 days)

## 4. Failed tenders: the buyer still needs it (251 in the last 60 days, newest 100 checked, 85 not relaunched yet)

Procedures in these CPVs that ended with no winner (TED result notices, winner-selection-status clos-nw / open-nw, no lot awarded). On TED history 48% of such procedures were followed by the same buyer's call for the same object within 180 days (vs 28% after a successful award, 0% placebo; `evidence/m14_failed_backtest.json`). "relaunched" = that call is already out (same 4-digit CPV class, 2+ title words).

| failed (no winner) | buyer | procedure | relaunched |
|---|---|---|---|
| 2026-11-27 | Politechnika Poznańska (POL) | [Instytut Energetyki Cieplnej](https://ted.europa.eu/en/notice/-/detail/825643-2026) | not yet |
| 2026-11-27 | Ålesund kommune (NOR) | [Procurement - Workwear technical, 2026](https://ted.europa.eu/en/notice/-/detail/827599-2026) | not yet |
| 2026-11-27 | Państwowe Gospodarstwo Wodne Wody Polskie (POL) | [Dynamiczny Systemu Zakupów (DSZ) na dostawę materiałów budowlanych dla jednostek organizac](https://ted.europa.eu/en/notice/-/detail/827538-2026) | not yet |
| 2026-11-27 | Žilinský samosprávny kraj (SVK,SVK) | [CEOVP PRIEMYSEL 4.0- materiálno-technické vybavenie - Vybavenie pre dielne elektrotechniky](https://ted.europa.eu/en/notice/-/detail/826984-2026) | not yet |
| 2026-11-26 | Mazowiecki Szpital Specjalistyczny Sp. z o. o. (POL) | [KOMPLEKSOWE ŚWIADCZENIE USŁUG PRALNICZYCH I DEZYNFEKCYJNYCH WRAZ Z WYNAJMEM BIELIZNY ORAZ ](https://ted.europa.eu/en/notice/-/detail/820509-2026) | not yet |
| 2026-11-26 | Verpflegungsamt der Bundeswehr (DEU) | [VPB/2KGG/DN0006 Lieferung Kochkessel 6003098091-VpflABw](https://ted.europa.eu/en/notice/-/detail/822216-2026) | not yet |
| 2026-11-26 | Rīgas Stradiņa universitāte (LVA) | [Ergonomikas klases aprīkojuma iegāde Eiropas Sociālā fonda Plus projekta “Atbalsts labākam](https://ted.europa.eu/en/notice/-/detail/823705-2026) | not yet |
| 2026-11-26 | Akademia Marynarki Wojennej im. Bohaterów Westerplatte (POL) | [Zakup i dostawa mebli do Akademii Marynarki Wojennej AMW-KANC.SZP.2712.62.2026](https://ted.europa.eu/en/notice/-/detail/824328-2026) | not yet |
| 2026-11-26 | Fjársýsla ríkisins (ISL) | [Workstations and furniture for Breiðholt Comprehensive School](https://ted.europa.eu/en/notice/-/detail/823268-2026) | not yet |
| 2026-11-25 | Uniwersytet Rzeszowski (POL) | [Sprzedaż wraz z dostarczeniem i montażem zabudowy meblowej na potrzeby Dwujęzycznego Liceu](https://ted.europa.eu/en/notice/-/detail/818319-2026) | not yet |
| 2026-11-25 | Landeskrankenanstalten-Betriebsgesellschaft - KABEG (AUT) | [Lieferung von Garderobenspinden für das LKH Villach](https://ted.europa.eu/en/notice/-/detail/819593-2026) | not yet |
| 2026-11-25 | Universitätsmedizin Greifswald KöR (DEU) | [Medientechnik für Digitales Bildungszentrum](https://ted.europa.eu/en/notice/-/detail/820402-2026) | not yet |
| 2026-11-25 | VRT (BEL,BEL) | [Opleveren decor extern atelier](https://ted.europa.eu/en/notice/-/detail/819962-2026) | not yet |
| 2026-11-25 | Министерство на вътрешните работи (BGR) | [Доставка на оборудване за осигуряване на необходимата работна среда за служителите, работе](https://ted.europa.eu/en/notice/-/detail/820072-2026) | not yet |
| 2026-11-25 | UNIVERSITATEA DUNAREA DE JOS (ROU) | [Echipamente și aparate de laborator pentru Facultatea de Inginerie și Agronomie din Brăila](https://ted.europa.eu/en/notice/-/detail/818318-2026) | not yet |
| 2026-11-24 | Powiat Staszowski (POL) | [wyposażenie pracowni elektrycznych”](https://ted.europa.eu/en/notice/-/detail/817012-2026) | not yet |
| 2026-11-24 | Municipiul Cluj-Napoca (ROU) | [Foisoare din lemn, pergole din lemn si cosuri de gunoi metalice, cilindrice, pe picior pen](https://ted.europa.eu/en/notice/-/detail/817485-2026) | not yet |
| 2026-11-24 | Land Hessen, vertreten durch das Hessische Competence Center -Zentrale Beschaffung- (DEU) | [RV Reinigungsmittel und Sanitärverbrauchsmaterial LBIH](https://ted.europa.eu/en/notice/-/detail/814848-2026) | not yet |
| 2026-11-24 | Indre Østfold kommune (NOR) | [Framework agreement, sound and picture, white goods and small electronics.](https://ted.europa.eu/en/notice/-/detail/814967-2026) | not yet |
| 2026-11-24 | Région Ile de France (FRA) | [Achat, livraison et installation d’équipements de restauration collective et prestations a](https://ted.europa.eu/en/notice/-/detail/816190-2026) | not yet |
| 2026-11-24 | ОБЩИНА БУРГАС (BGR) | [„Доставка на санитарно - хигиенни консумативи, почистващи и дезинфекционни препарати за ну](https://ted.europa.eu/en/notice/-/detail/815510-2026) | not yet |
| 2026-11-23 | Stichting Koraal (NLD) | [Leermiddelen VSO Stichting Koraal Groep](https://ted.europa.eu/en/notice/-/detail/814115-2026) | not yet |
| 2026-11-23 | Unitatea de Logistică și Achiziții Centralizate a Poliției Penitenciare (ROU) | [Saltele cu placă din spumă poliuretanică ignifugă - pentru penitenciare, centre educative,](https://ted.europa.eu/en/notice/-/detail/812385-2026) | not yet |
| 2026-11-23 | Centrum Kultury 105 w Koszalinie (POL) | [wymiana foteli, wykładzin i oświetlenia przeszkodowego](https://ted.europa.eu/en/notice/-/detail/812818-2026) | not yet |
| 2026-11-23 | Município de Santa Maria da Feira (PRT) | [Locação de Equipamento Audiovisual para Espetáculo dos Quatro e Meia](https://ted.europa.eu/en/notice/-/detail/813996-2026) | not yet |
