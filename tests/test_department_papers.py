import unittest
from datetime import date
from unittest.mock import patch

import pandas as pd

from scripts import department_papers as papers


class DepartmentPapersTests(unittest.TestCase):
    def test_directory_names(self):
        for row, expected in [
            (["Lee,", "Ada"], "ada lee"),
            (["Lee,", "M.", "Ada"], "ada m. lee"),
            (["Lee-", "Kim,", "Ada"], "ada lee-kim"),
        ]:
            with self.subTest(row=row):
                self.assertEqual(papers.get_name(row), expected)

    @patch.object(papers, "get_department_names")
    @patch.object(papers, "scrape_papers")
    def test_first_authors_and_coauthors_are_matched_to_their_papers(
        self, scrape, names
    ):
        names.return_value = ["ada m. lee", "ben kim", "cy doe", "dan ray"]
        scrape.return_value = pd.DataFrame([
            {"title": "Stars", "authors": ["a. m. lee", "outside author", "b. kim"]},
            {"title": "Planets", "authors": ["doe, cy"]},
            {"title": "Galaxies", "authors": ["unrelated author"]},
        ])

        first, all_authors = papers.aggregate_department_papers()

        self.assertEqual(first, {"ada m. lee": "Stars", "cy doe": "Planets"})
        self.assertEqual(all_authors, {**first, "ben kim": "Stars"})

    @patch.object(papers, "get_department_names", return_value=["ada lee"])
    @patch.object(papers, "arxivscraper")
    @patch.object(papers, "date")
    def test_empty_week_across_year_boundary(self, today, arxiv, names):
        today.today.return_value = date(2025, 1, 3)
        arxiv.Scraper.return_value.scrape.return_value = []

        self.assertEqual(papers.aggregate_department_papers(), ({}, {}))
        arxiv.Scraper.assert_called_once_with(
            category="physics:astro-ph", date_from="2024-12-27", date_until="2025-01-03"
        )
