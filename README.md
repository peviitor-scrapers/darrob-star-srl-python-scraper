# DARROB STAR SRL — scraper peviitor.ro

CIF **23695063**, surse publice: ANOFM (`mediere.anofm.ro`, filtrat după CIF) și
9to5.ro (`/wp-json/wp/v2/job-listings?search=DARROB%20STAR`, cu JSON-LD
`JobPosting` de pe fiecare pagină).

La 29.11.2026 ANOFM are 1 anunț proaspăt (18.11.2026, expiră 12.12.2026), iar
9to5.ro are 1 anunț `status-publish` (25.11.2026, expiră 25.12.2026). Ambele
erau absente din peviitor. Există runner general ANOFM, dar nu există runner
general 9to5.ro; de aceea scraperul dedicat acoperă ambele surse.

Snippetele Jooble/JobRapid cu salariul de 4.325 lei preiau exact anunțul ANOFM
(salariu confirmat în pagina ofertei). Contactele de pe ANOFM sunt personale
(nume de persoană, gmail, telefonul din ANAF) și nu sunt preluate.

## Rulare

```bash
python -m unittest discover -s tests -v
python scraper.py          # dry run
python scraper.py --upload # upload în API-ul peviitor
```

Scraperul verifică prospețimea (<= 180 zile), expirarea, compania din JSON-LD
și URL-urile deja încărcate pe CIF (anti-dublare). Nu citește date de contact
personale din ANOFM.
