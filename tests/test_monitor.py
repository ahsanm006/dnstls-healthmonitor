import json
import os
import sys
import unittest

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "src"))

from monitor import find_problems

WARN_DAYS = 21
EXPECTED_STATUS = 200


def load_fixture(name):
    with open(os.path.join(HERE, "..", "fixtures", name + ".json")) as f:
        return json.load(f)


def problems_for(fixture):
    return find_problems(
        fixture["dns"], fixture["https"], fixture["cert"],
        EXPECTED_STATUS, WARN_DAYS,
    )


class TestFindProblems(unittest.TestCase):
    def test_healthy_has_no_problems(self):
        self.assertEqual(problems_for(load_fixture("healthy")), [])

    def test_dns_failure_reports_only_dns(self):
        self.assertEqual(problems_for(load_fixture("dns_failure")), ["DNS: nxdomain"])

    def test_network_down_is_not_blamed_on_the_domain(self):
        self.assertEqual(problems_for(load_fixture("network_down")), ["DNS: network_unreachable"])

    def test_https_timeout_reports_only_https(self):
        self.assertEqual(problems_for(load_fixture("https_timeout")), ["HTTPS: timeout"])

    def test_cert_expiring_reports_only_cert(self):
        self.assertEqual(problems_for(load_fixture("cert_expiring")), ["CERT: expires in 10 days"])

    def test_cert_exactly_at_threshold_is_fine(self):
        fixture = load_fixture("healthy")
        fixture["cert"]["days_left"] = 21
        self.assertEqual(problems_for(fixture), [])

    def test_cert_one_day_below_threshold_is_a_problem(self):
        fixture = load_fixture("healthy")
        fixture["cert"]["days_left"] = 20
        self.assertEqual(problems_for(fixture), ["CERT: expires in 20 days"])

    def test_wrong_status_code_is_a_problem(self):
        fixture = load_fixture("healthy")
        fixture["https"]["status"] = 503
        self.assertEqual(problems_for(fixture), ["HTTPS: got 503, expected 200"])


if __name__ == "__main__":
    unittest.main()
