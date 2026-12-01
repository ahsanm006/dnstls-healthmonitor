import json
import sys

from config import load_config
from dns_check import check_dns
from https_check import check_https
from cert_check import check_cert

def find_problems(dns, https, cert, expected_status, warn_days):
	problems = []
	if dns["result"] != "ok":
		problems.append("DNS: " + dns["result"])
	if https["result"] not in ("ok", "not_checked"):
		problems.append("HTTPS: " + https["result"])
	elif https["result"] == "ok" and https["status"] != expected_status:
		problems.append("HTTPS: got " + str(https["status"]) + ", expected " + str(expected_status))
	if cert["result"] not in ("ok", "not_checked"):
		problems.append("CERT: " + cert["result"])
	elif cert["result"] == "ok" and cert["days_left"] < warn_days:
		problems.append("CERT: expires in " + str(cert["days_left"]) + " days")
	return problems

def run_checks(config):
	timeout = config["settings"]["timeout_seconds"]
	warn_days = config["settings"]["cert_warning_days"]
	reports = []
	for check in config["checks"]:
		host = check["hostname"]
		dns = check_dns(host)
		if dns["result"] == "ok":
			https = check_https(host, timeout)
			cert = check_cert(host, timeout)
		else:
			https = {"result": "not_checked"}
			cert = {"result": "not_checked", "days_left": None}
		problems = find_problems(dns, https, cert, check["expected_status"], warn_days)
		reports.append({
			"name": check["name"],
			"hostname": host,
			"dns": dns,
			"https": https,
			"cert": cert,
			"problems": problems,
		})
	return reports

def print_report(reports):
	for r in reports:
		print(r["hostname"])
		print(" DNS: " + r["dns"]["result"])
		print(" HTTPS: " + r["https"]["result"] + (" (status " + str(r["https"]["status"]) + ")" if "status" in r["https"] else ""))
		print(" CERT: " + r["cert"]["result"] + (" (" +  str(r["cert"]["days_left"]) + " days left)" if r["cert"]["days_left"] is not None else ""))
		if r["problems"]:
			print(" PROBLEMS: " + "; ".join(r["problems"]))
		else:
			print(" All good")
		print()

def report_from_fixture(path, expected_status, warn_days):
	with open(path) as f:
		data = json.load(f)
	problems = find_problems(data["dns"], data["https"], data["cert"], expected_status, warn_days)
	return {
		"name": data["hostname"],
		"hostname": data["hostname"],
		"dns": data["dns"],
		"https": data["https"],
		"cert": data["cert"],
		"problems": problems,
		}

if __name__ == "__main__":
	args = sys.argv[1:]
	as_json = "--json" in args
	use_fixtures = "--fixture" in args
	paths = [a for a in args if not a.startswith("--")]

	if use_fixtures:
		reports = [report_from_fixture(p, 200, 21) for p in paths]
	else:
		path = paths[0] if paths else "config/sample.toml"
		try:
			config = load_config(path)
		except FileNotFoundError:
			print("Config file not found: " + path)
			sys.exit(2)
		reports = run_checks(config)

	if as_json:
		print(json.dumps(reports, indent=2))
	else:
		print_report(reports)

	if any(r["problems"] for r in reports):
		sys.exit(1)
