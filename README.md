# DNS & TLS Health Monitor

![tests](https://github.com/ahsanm006/dnstls-healthmonitor/actions/workflows/tests.yml/badge.svg)

A small Python tool that checks a website three ways: does its DNS name resolve, does it answer over HTTPS, and is its certificate close to expiring? It prints a readable report, or JSON if you ask for it, and it exits with a code that scripts and CI can use.

I built it while learning DevOps. I work in web hosting, and "the site is down" almost always turns out to be one of these three things. The tool keeps them separate so it's clear which one to look at first.

It uses only Python's standard library, so there is nothing to install.

## Setup

You need Python 3.11 or newer.

```bash
git clone git@github.com:ahsanm006/dnstls-healthmonitor.git
cd dnstls-healthmonitor
python3 src/monitor.py
```

That runs the checks listed in `config/sample.toml` against live hosts. To run the tests:

```bash
python3 -m unittest discover -s tests -v
```

## The config file

```toml
[settings]
timeout_seconds = 5
cert_warning_days = 21

[[checks]]
name = "example"
hostname = "example.com"
expected_status = 200
```

- `timeout_seconds` is how long each network step waits before giving up.
- `cert_warning_days` is how many days before expiry the tool starts raising a problem.
- Each `[[checks]]` entry is one hostname. Add as many as you like.

Only add hostnames you own or manage. Don't point automated checks at other people's sites.

## How to use it

Run against a config file:

```bash
python3 src/monitor.py config/sample.toml
python3 src/monitor.py config/sample.toml --json
```

Run against the fixture files, which are fake results that never touch the internet:

```bash
python3 src/monitor.py --fixture fixtures/healthy.json
python3 src/monitor.py --fixture --json fixtures/cert_expiring.json
```

### Exit codes

| Code | Meaning |
|---|---|
| 0 | Everything is healthy |
| 1 | At least one problem was found |
| 2 | The config file wasn't found |

## What the output looks like

### A healthy run

```
healthy.test
 DNS: ok
 HTTPS: ok (status 200)
 CERT: ok (60 days left)
 All good
```

### A failing run

```
dns-failure.test
 DNS: nxdomain
 HTTPS: not_checked
 CERT: not_checked
 PROBLEMS: DNS: nxdomain

https-timeout.test
 DNS: ok
 HTTPS: timeout
 CERT: ok (60 days left)
 PROBLEMS: HTTPS: timeout

cert-expiring.test
 DNS: ok
 HTTPS: ok (status 200)
 CERT: ok (10 days left)
 PROBLEMS: CERT: expires in 10 days
```

Each failure shows up on its own line. If DNS fails, the HTTPS and certificate checks are skipped and marked `not_checked`, because there's nothing to connect to.

### JSON output

```json
[
  {
    "name": "cert-expiring.test",
    "hostname": "cert-expiring.test",
    "dns": {
      "result": "ok",
      "addresses": [
        "192.0.2.30"
      ]
    },
    "https": {
      "result": "ok",
      "status": 200
    },
    "cert": {
      "result": "ok",
      "days_left": 10
    },
    "problems": [
      "CERT: expires in 10 days"
    ]
  }
]
```

More samples are in [`docs/samples`](docs/samples).

## Tests

The tests run `find_problems`, the function that decides what counts as a problem, against the fixture files in `fixtures/`. They don't make any network requests, so they give the same result every time. That also means GitHub Actions can run them safely on every push.

They cover:

- a healthy host
- a DNS failure, and "my network is down" being kept separate from "the domain doesn't exist"
- an HTTPS timeout
- a certificate close to expiry, including the exact boundary (21 days is fine, 20 is a problem)
- a wrong status code

To check that the CI actually catches mistakes, I broke a fixture on purpose and pushed it to a throwaway branch.

| Passing run | Failing run |
|---|---|
| ![Passing run](docs/Success1.png) | ![Failing run](docs/Failure1.png) |

The failing log is here too: [`docs/testerrorlog.png`](docs/testerrorlog.png).

## Triage guide

When the report shows a problem, this is where I'd start.

### DNS problems

| Result | What it probably means | What to check |
|---|---|---|
| `nxdomain` | The name wasn't found | Is the domain spelled right and registered? Are its nameservers set up? Run `dig NS yourdomain.com +short` |
| `network_unreachable` | My own connection is down, not the domain | Check Wi-Fi or the network, then run it again |
| `dns_error` | The lookup failed some other way | Try `dig yourdomain.com` and compare with another resolver, like `dig @1.1.1.1 yourdomain.com` |

### HTTPS problems

| Result | What it probably means | What to check |
|---|---|---|
| `timeout` | Nothing answered in time | Is the server up? Is a firewall dropping the connection? |
| `connection_refused` | The machine answered, but nothing is listening on port 443 | Is the web server running? `systemctl status nginx`, then `ss -tlnp` |
| `tls_error` | The connection worked, but the certificate wasn't trusted | Look at the CERT line below it, and run `openssl s_client -connect host:443` |
| `got 503, expected 200` | The server answered with a different status | Look at the web server and application logs |

### Certificate problems

| Result | What it probably means | What to check |
|---|---|---|
| `cert_expired` | The certificate is out of date | Renew it, then reload the web server |
| `expires in N days` | It's inside the warning window | Has the automatic renewal been failing? Check the renewal logs |

A useful order when a site "is down": DNS first, then the connection, then the certificate, then the page itself. Each step only works if the one before it did.

## Limitations

I'd rather be upfront about what this tool can't do.

- **DNS errors are less precise than `dig`.** The tool asks the operating system to look up the name, so it can't see the real DNS response code. `nxdomain` here means "the system couldn't find that name". It can't tell a missing domain apart from a server failure.
- **"Network unreachable" is a best guess.** When a lookup fails, the tool tries to connect to 1.1.1.1 on port 53. If that fails too, it reports a network problem instead of blaming the domain. On a network that blocks that address, this could be wrong. I found this by testing: my first version said `nxdomain` for a real domain when my Wi-Fi was off.
- **Timeouts apply per step.** If a hostname has several addresses and each one is slow, the total time can be longer than `timeout_seconds`.
- **IPv4 and IPv6 are both returned,** so the addresses won't match `dig example.com A`, which only asks for IPv4.
- **It checks one hostname at a time, in order.** It's fine for a handful of sites, and it isn't built for hundreds.

## Project layout

```
config/       sample and failing config files
fixtures/     fake results used by the tests and the demo
src/          the checks and the monitor command
tests/        offline tests
docs/         screenshots and sample output
.github/      the GitHub Actions workflow
```

## What's next

- [ ] Run it every day from a systemd timer and save the JSON report
- [ ] Use a proper DNS library to read the real response codes

