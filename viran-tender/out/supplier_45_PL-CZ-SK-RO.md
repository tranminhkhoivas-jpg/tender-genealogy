# Supplier brief: CPV 45 in PL, CZ, SK, RO

Built from the Viran dataset by `src/supplier_brief.py`. Every row links to its notice.

## 1. Re-tenders to prepare for (3 contracts, 0 windows open now)

Window = contract end minus 12 to 3 months, when the buyer usually publishes the new call.

| status | window | buyer | contract | incumbent | bids | end |
|---|---|---|---|---|---|---|
| upcoming | 2027-06-30 to 2028-03-30 | Zámek Obříství s.r.o. (CZ) | [Renovace kulturní památky Zámek Obříství](https://ted.europa.eu/en/notice/-/detail/572876-2026) | nan |  | 2028-06-30 |
| upcoming | 2027-06-30 to 2028-03-30 | Zámek Obříství s.r.o. (CZ) | [Renovace kulturní památky Zámek Obříství - znovu vyhlášení](https://ted.europa.eu/en/notice/-/detail/813565-2026) | nan |  | 2028-06-30 |
| upcoming | 2027-04-30 to 2028-01-30 | Karlovarský kraj (CZ) | [Rozšíření a modernizace urgentního příjmu Karlovarské krajské nemocnice - stavební práce](https://ted.europa.eu/en/notice/-/detail/321466-2026) | GEOSAN GROUP a.s. | 5 | 2028-04-30 |

## 2. Signals that came before tenders in these CPVs (these countries)

| signal (rule card) | past tenders | median lead (days) | where to watch |
|---|---|---|---|
| M6 Building permit or zoning decision | 3.0 | 883 | Building permits, zoning or structure plan adoption, and permit registers published by municipal or voivodeship authorities |
| M2 EU grant agreement signed | 3.0 | 569 | Signed grant or co-financing agreements on EU fund portals (ERDF, CEF, INTERREG, RRF/PNRR, EAFRD) and the beneficiary's website or press rel |
| M14 Earlier tender failed or cancelled | 1.0 | 242 | Earlier tender notices and cancellation or non-award notices on national or EU procurement portals (TED, national e-procurement platforms) |

## 3. Dated examples

- 2026-02-16: "Budowa realizowana będzie na podstawie decyzji pozwolenia na budowę nr 474/26 z dnia 16.02.2026 r." -> [Budowa przyłącza elektroenergetycznego średniego napięcia SN-15kV wraz z kontenerową stacj](https://ezamowienia.gov.pl/mo-client-board/bzp/notice-details/08dee30d-47d3-7449-ebd1-650001e0a40c) (Gmina Suchy Las, PL, tender 2026-07-16, lead 150 days)
- 2021-03-31: "Nr 29/SPEC/2021 z dnia 31.03.2021 r. o zezwoleniu na realizację inwestycji w zakresie lotniska użytku publicznego – budowa PPS-5C" -> [Polska – Roboty budowlane w zakresie lotnisk, pasów startowych i placów manewrowych – Rozb](https://ted.europa.eu/en/notice/-/detail/456733-2026) (Polskie Porty Lotnicze Spółka Akcyjna, PL, tender 2026-07-02, lead 1919 days)
- 2025: "Europejskiego Funduszu Rolnego na rzecz Rozwoju Obszarów Wiejskich na podstawie umowy Nr 00129.UM14.65721.00492.2025" -> [Lipowy zakątek - Zagospodarowanie terenu przy ul. Leśnej w Orzyszu](https://ezamowienia.gov.pl/mo-client-board/bzp/notice-details/08dee963-eacc-be20-ebd1-650001da8f41) (Gmina Orzysz, PL, tender 2026-07-24, lead 569 days)
- 2024-03-12: "Dla przedmiotowej lokalizacji obowiązuje miejscowy plan zagospodarowania przestrzennego – Uchwała Nr 58.386.2024 Rady Gminy Panki z dnia 12 marca 2024 r." -> [Budowa Punktu Selektywnej Zbiórki Odpadów Komunalnych na terenie Gminy Panki](https://ezamowienia.gov.pl/mo-client-board/bzp/notice-details/08def87e-f11c-1459-962b-1200015fe5e2) (Gmina Panki, PL, tender 2026-08-12, lead 883 days)
- 2025-09-23: "Associated with document Ref. Ares(2025)7960915 - 23/09/2025 Project: 101233303 — 24-PL-TC-Wide Fairway — CEF-T-2024-CORECOEN CEF MGA — Multi & Mono: v1.0" -> [Polska – Roboty w zakresie budowy dróg wodnych – Zaprojektowanie i wykonanie robót budowla](https://ted.europa.eu/en/notice/-/detail/327958-2026) (Dyrektor Urzędu Morskiego w Szczecinie, PL, tender 2026-05-13, lead 232 days)
- 2025-11-06: "w dotychczas prowadzonych dwóch postępowaniach o udzielenie zamówienia publicznego, ogłoszonych począwszy od dnia 6 listopada 2025 r., w których dopuszczona był" -> [Polska – Roboty budowlane – Przebudowa z nadbudową oraz z rozbudową budynku nr 2 wraz z łą](https://ted.europa.eu/en/notice/-/detail/460734-2026) (5 Wojskowy Szpital Kliniczny z Poliklinika SP ZOZ w Krakowie, PL, tender 2026-07-06, lead 242 days)
