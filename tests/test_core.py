"""Unit tests for the buffett-lens Python modules (no network, no IBKR)."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "skills" / "buffett-lens" / "scripts"))

_TMP = Path(tempfile.mkdtemp(prefix="buffett-lens-test-"))
os.environ["BUFFETT_LENS_HOME"] = str(_TMP)
_LIB = _TMP / "library"
(_TMP / "config.json").write_text(json.dumps({"library_dir": str(_LIB)}), encoding="utf-8")

from buffett_lens import berkshire, library, sec, valuation, viewer  # noqa: E402


class ValuationTests(unittest.TestCase):
    def test_intrinsic_value_no_growth(self):
        self.assertAlmostEqual(valuation.intrinsic_value(1.0, 0.0, 0.05), 20.0, places=9)

    def test_implied_growth_recovers_growth(self):
        oe = 1.0
        value = valuation.intrinsic_value(oe, 0.07, 0.05)
        self.assertAlmostEqual(valuation.implied_growth(oe, value, 0.05), 0.07, places=4)

    def test_implied_growth_zero_earnings_is_none(self):
        self.assertIsNone(valuation.implied_growth(0, 10, 0.05))

    def test_summary_sensitivity_and_buy_price(self):
        s = valuation.summary(2.0, 30.0, 0.07, 0.05, 0.25)
        self.assertEqual(len(s["sensitivity"]), 40)
        self.assertAlmostEqual(
            s["buy_price"],
            valuation.intrinsic_value(2.0, 0.07, 0.05) * (1 - 0.25),
            places=2,
        )


def _companyfacts():
    years = ["2022", "2023", "2024"]
    flow = {
        "NetIncomeLoss": [100.0, 120.0, 150.0],
        "Revenues": [1000.0, 1100.0, 1200.0],
        "GrossProfit": [400.0, 450.0, 500.0],
        "OperatingIncomeLoss": [200.0, 220.0, 250.0],
        "DepreciationDepletionAndAmortization": [50.0, 55.0, 60.0],
        "PaymentsToAcquirePropertyPlantAndEquipment": [80.0, 90.0, 100.0],
        "ShareBasedCompensation": [10.0, 12.0, 15.0],
    }
    equity = [500.0, 600.0, 700.0]
    shares = [50.0, 50.0, 52.0]

    us_gaap = {}
    for tag, values in flow.items():
        us_gaap[tag] = {
            "units": {
                "USD": [
                    {"start": f"{y}-01-01", "end": f"{y}-12-31", "val": v, "form": "10-K"}
                    for y, v in zip(years, values)
                ]
            }
        }
    us_gaap["StockholdersEquity"] = {
        "units": {
            "USD": [
                {"end": f"{y}-12-31", "val": v, "form": "10-K"}
                for y, v in zip(years, equity)
            ]
        }
    }
    us_gaap["WeightedAverageNumberOfDilutedSharesOutstanding"] = {
        "units": {
            "shares": [
                {"start": f"{y}-01-01", "end": f"{y}-12-31", "val": v, "form": "10-K"}
                for y, v in zip(years, shares)
            ]
        }
    }
    return {"facts": {"us-gaap": us_gaap}}


class SecTests(unittest.TestCase):
    def test_extract_and_derive(self):
        facts = _companyfacts()
        data = sec.extract(facts)
        derived = sec.derive(data)

        self.assertEqual(data["years"], ["2022", "2023", "2024"])
        self.assertAlmostEqual(derived["2024"]["gross_margin"], round(500.0 / 1200.0, 4), places=4)

        ni = [100.0, 120.0, 150.0]
        da = [50.0, 55.0, 60.0]
        capex = [80.0, 90.0, 100.0]
        sbc = [10.0, 12.0, 15.0]
        shares = [50.0, 50.0, 52.0]
        for i, y in enumerate(data["years"]):
            expected_oe = ni[i] + da[i] - min(capex[i], da[i]) - sbc[i]
            self.assertAlmostEqual(derived[y]["owner_earnings"], expected_oe, places=9)
            self.assertAlmostEqual(derived[y]["owner_earnings_per_share"], round(expected_oe / shares[i], 4), places=4)

    def test_instant_merges_per_year_in_candidate_order(self):
        facts = _companyfacts()
        us = facts["facts"]["us-gaap"]
        us["LongTermDebtNoncurrent"] = {
            "units": {"USD": [{"end": "2022-12-31", "val": 100, "form": "10-K"}]}
        }
        us["LongTermDebtAndCapitalLeaseObligations"] = {
            "units": {"USD": [
                {"end": "2023-12-31", "val": 200, "form": "10-K"},
                {"end": "2024-12-31", "val": 220, "form": "10-K"},
            ]}
        }
        us["LongTermDebtCurrent"] = {
            "units": {"USD": [{"end": "2022-12-31", "val": 10, "form": "10-K"}]}
        }
        us["LongTermDebtAndCapitalLeaseObligationsCurrent"] = {
            "units": {"USD": [
                {"end": "2023-12-31", "val": 20, "form": "10-K"},
                {"end": "2024-12-31", "val": 22, "form": "10-K"},
            ]}
        }
        data = sec.extract(facts)
        self.assertEqual(data["series"]["debt_noncurrent"], {"2022": 100, "2023": 200, "2024": 220})
        self.assertEqual(data["series"]["debt_current"], {"2022": 10, "2023": 20, "2024": 22})

    def test_long_term_debt_total_is_not_double_counted(self):
        facts = _companyfacts()
        us = facts["facts"]["us-gaap"]
        us["LongTermDebt"] = {
            "units": {"USD": [{"end": "2024-12-31", "val": 100, "form": "10-K"}]}
        }
        us["LongTermDebtCurrent"] = {
            "units": {"USD": [{"end": "2024-12-31", "val": 20, "form": "10-K"}]}
        }
        derived = sec.derive(sec.extract(facts))
        self.assertEqual(derived["2024"]["debt_to_equity"], round(100 / 700, 2))

    def test_missing_debt_gives_none(self):
        data = sec.extract(_companyfacts())
        derived = sec.derive(data)
        for y in data["years"]:
            self.assertIsNone(derived[y]["debt_to_equity"])
            self.assertIsNone(derived[y]["roic"])


_13F_NS = "http://www.sec.gov/edgar/document/thirteenf/informationtable"


def _info_row(issuer, cls, cusip, value, shares):
    return (
        "<infoTable>"
        f"<nameOfIssuer>{issuer}</nameOfIssuer>"
        f"<titleOfClass>{cls}</titleOfClass>"
        f"<cusip>{cusip}</cusip>"
        f"<value>{value}</value>"
        "<shrsOrPrnAmt>"
        f"<sshPrnamt>{shares}</sshPrnamt>"
        "<sshPrnamtType>SH</sshPrnamtType>"
        "</shrsOrPrnAmt>"
        "</infoTable>"
    )


def _info_table_xml():
    return (
        f'<?xml version="1.0" encoding="UTF-8"?>'
        f'<informationTable xmlns="{_13F_NS}">'
        + _info_row("APPLE INC", "COM", "037833100", 1000, 5000)
        + _info_row("APPLE INC", "COM", "037833100", 2000, 3000)
        + _info_row("COCA COLA CO", "COM", "191216100", 500, 100)
        + "</informationTable>"
    )


class BerkshireTests(unittest.TestCase):
    def test_parse_info_table_sums_and_scales(self):
        xml = _info_table_xml()

        current = berkshire.parse_info_table(xml, "2024-09-30")
        self.assertEqual(len(current), 2)
        self.assertEqual(current[0]["issuer"], "APPLE INC")
        self.assertEqual(current[0]["value"], 3000.0)
        self.assertEqual(current[0]["shares"], 8000.0)
        self.assertEqual(current[1]["issuer"], "COCA COLA CO")
        self.assertEqual(current[1]["value"], 500.0)

        old = berkshire.parse_info_table(xml, "2021-09-30")
        self.assertEqual(old[0]["value"], 3000000.0)
        self.assertEqual(old[1]["value"], 500000.0)

    def test_changes_new_added_reduced_sold(self):
        previous = [
            {"issuer": "ALPHA", "class": "COM", "shares": 100.0, "value": 1000.0},
            {"issuer": "BETA", "class": "COM", "shares": 200.0, "value": 2000.0},
            {"issuer": "GAMMA", "class": "COM", "shares": 300.0, "value": 3000.0},
            {"issuer": "DELTA", "class": "COM", "shares": 400.0, "value": 4000.0},
        ]
        current = [
            {"issuer": "ALPHA", "class": "COM", "shares": 50.0, "value": 500.0},
            {"issuer": "BETA", "class": "COM", "shares": 300.0, "value": 3000.0},
            {"issuer": "EPSILON", "class": "COM", "shares": 10.0, "value": 100.0},
            {"issuer": "DELTA", "class": "COM", "shares": 400.0, "value": 4000.0},
        ]
        changes = berkshire.changes(current, previous)
        self.assertEqual([c["change"] for c in changes], ["new", "added", "reduced", "sold"])
        self.assertEqual([c["issuer"] for c in changes], ["EPSILON", "BETA", "ALPHA", "GAMMA"])
        self.assertEqual(changes[0]["shares_delta"], 10.0)
        self.assertEqual(changes[1]["shares_delta"], 100.0)
        self.assertEqual(changes[2]["shares_delta"], -50.0)
        self.assertEqual(changes[3]["shares_delta"], -300.0)


def _valid_analysis():
    return {
        "ticker": "aapl",
        "verdict": "wait",
        "summary": "hold",
        "quick_filter": [{"q": f"q{i}", "pass": True} for i in range(8)],
        "valuation": {"owner_earnings_per_share": 5.0, "growth": 0.07, "rate": 0.05},
        "assumptions": ["steady demand"],
        "wrong_signals": ["margin collapse"],
        "moats": [{"name": "brand", "trend": "stable"}],
        "sell_checks": [{"name": "check", "status": "ok"}],
    }


class LibraryTests(unittest.TestCase):
    def test_validate_analysis_valid_wait(self):
        self.assertEqual(library.validate_analysis(_valid_analysis()), [])

    def test_validate_analysis_missing_valuation(self):
        a = _valid_analysis()
        a.pop("valuation")
        errors = library.validate_analysis(a)
        self.assertTrue(any("valuation.owner_earnings_per_share" in e for e in errors))

    def test_validate_analysis_seven_quick_items(self):
        a = _valid_analysis()
        a["quick_filter"] = a["quick_filter"][:7]
        errors = library.validate_analysis(a)
        self.assertTrue(any("quick_filter must have 8 items" in e for e in errors))

    def test_validate_analysis_bad_trend(self):
        a = _valid_analysis()
        a["moats"] = [{"name": "brand", "trend": "bad"}]
        errors = library.validate_analysis(a)
        self.assertTrue(any("moats[].trend" in e for e in errors))

    def test_validate_analysis_bad_status(self):
        a = _valid_analysis()
        a["sell_checks"] = [{"name": "check", "status": "wrong"}]
        errors = library.validate_analysis(a)
        self.assertTrue(any("sell_checks[].status" in e for e in errors))

    def test_save_analysis_writes_company(self):
        a = _valid_analysis()
        a["ticker"] = "test"
        saved = library.save_analysis(a)
        path = library.company_path("TEST")
        self.assertTrue(path.exists())
        self.assertEqual(saved["ticker"], "TEST")
        self.assertIn("result", saved["valuation"])
        self.assertEqual(len(saved["history"]), 1)
        self.assertEqual(saved["history"][0]["verdict"], "wait")


class ViewerTests(unittest.TestCase):
    def test_build_embeds_data_and_app(self):
        a = _valid_analysis()
        a["ticker"] = "view"
        library.save_analysis(a)
        path = viewer.build()
        html = path.read_text(encoding="utf-8")
        self.assertIn("window.BL_DATA =", html)
        self.assertIn("VIEW", html)
        self.assertNotIn("/*DATA*/", html)
        self.assertNotIn("/*APP*/", html)


if __name__ == "__main__":
    unittest.main()


class SplitFactorTest(unittest.TestCase):
    def _facts(self, latest):
        return {"facts": {"dei": {"EntityCommonStockSharesOutstanding": {"units": {"shares": [
            {"end": "2026-02-10", "val": 31.7e6}, {"end": "2026-10-26", "val": latest}]}}}}}

    def test_detects_forward_split(self):
        self.assertEqual(sec.split_factor(self._facts(774.9e6), {"2025": 32.6e6}), 25)

    def test_no_split(self):
        self.assertEqual(sec.split_factor(self._facts(31.0e6), {"2025": 32.6e6}), 1)
