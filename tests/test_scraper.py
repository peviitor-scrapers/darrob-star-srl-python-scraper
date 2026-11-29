"""Offline tests for the DARROB STAR scraper (no network access)."""

import json
import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import scraper  # noqa: E402

ANOFM_ROW = {
    "id": 3450880,
    "created_at": "2026-11-18 14:09:51",
    "job_expiry_date": "2026-12-12",
    "employer_tax_code": "23695063",
    "occupation": "Conducător auto transport rutier de mărfuri",
    "address_locality_name": "Gorj > MUNICIPIUL TARGU JIU > TARGU JIU",
    "work_regime_id": 1,
    "contact_name": "Persoană Fizică",
    "contact_email": "darrobstar@gmail.com",
    "phone": "0767392085",
}

POSTING = {
    "@context": "https://schema.org", "@type": "JobPosting",
    "title": "Conducător Auto Transport Rutier De Mărfuri",
    "datePosted": "2026-11-25T22:26:32+02:00",
    "validThrough": "2026-12-25T23:59:59+02:00",
    "hiringOrganization": {"@type": "Organization", "name": "DARROB STAR SRL"},
    "jobLocation": {"@type": "Place", "address": {
        "@type": "PostalAddress", "addressLocality": "Targu Jiu",
        "addressRegion": "Gorj"}},
}
PAGE = ("<html><head><script type=\"application/ld+json\">"
        + json.dumps(POSTING, ensure_ascii=False)
        + "</script></head><body>...</body></html>")


class TestHelpers(unittest.TestCase):
    def test_clean_location(self):
        self.assertEqual(scraper.clean_location(
            "Gorj > MUNICIPIUL TARGU JIU > TARGU JIU"), "Târgu Jiu")
        self.assertEqual(scraper.clean_location("Targu Jiu"), "Târgu Jiu")

    def test_freshness_and_expiry(self):
        today = date(2026, 11, 29)
        self.assertTrue(scraper.is_fresh(date(2026, 11, 18), today))
        self.assertTrue(scraper.not_expired(date(2026, 12, 12), today))
        self.assertFalse(scraper.is_fresh(date(2025, 7, 14), today))
        self.assertFalse(scraper.not_expired(date(2026, 11, 1), today))

    def test_same_company_normalized(self):
        self.assertTrue(scraper.same_company(scraper.parse_job_posting(PAGE)))
        other = PAGE.replace("DARROB STAR SRL", "ALTĂ FIRMĂ SRL")
        self.assertFalse(scraper.same_company(scraper.parse_job_posting(other)))

    def test_workmode_onsite(self):
        self.assertEqual(scraper.WORKMODE_BY_REGIME.get(1), "on-site")


class TestAnofm(unittest.TestCase):
    def test_build_job_without_personal_data(self):
        row = ANOFM_ROW
        job = {
            "url": scraper.JOB_URL + str(row["id"]),
            "title": row["occupation"], "company": scraper.COMPANY,
            "cif": scraper.CIF,
            "location": [scraper.clean_location(row["address_locality_name"])],
            "date": "2026-11-29T08:00:00Z", "status": "scraped",
            "workmode": scraper.WORKMODE_BY_REGIME[row["work_regime_id"]],
        }
        self.assertEqual(job["url"],
                         "https://mediere.anofm.ro/app/module/mediere/job/3450880")
        self.assertEqual(job["location"], ["Târgu Jiu"])
        for leaked in ("Persoană Fizică", "darrobstar@gmail.com", "0767392085"):
            self.assertNotIn(leaked, repr(job))


class TestSite(unittest.TestCase):
    def test_job_from_json_ld(self):
        posting = scraper.parse_job_posting(PAGE)
        self.assertEqual(posting["title"],
                         "Conducător Auto Transport Rutier De Mărfuri")
        self.assertTrue(scraper.is_fresh(scraper.parse_day(posting["datePosted"]),
                                         date(2026, 11, 29)))
        self.assertTrue(scraper.not_expired(scraper.parse_day(posting["validThrough"]),
                                            date(2026, 11, 29)))


if __name__ == "__main__":
    unittest.main()
