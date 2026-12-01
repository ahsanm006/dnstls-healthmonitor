# Notes
What do A, NS, MX and TXT records each tell you?
-'A' record shows where a domain is pointed to (an IP)
'NS' record shows what nameservers are used by the domain; it determines where to manage the DNS records of the domain
'MX' records shows which email service is being used by the domain; if any. They also have a priority number
'TXT' records show any text-only simple records present on the domain; usually used for verification purposes as well as additional configuration records like SPF, DKIM, DMARC

What does TTL mean, and why would you lower it before moving a website to a new server?
-TTL means TimeToLive; how long a resolver is allowed to cache an answer before trying again. Lowering TTL before migration means old IP expires quicker so visitors will get routed to new server sooner after the switch.
Lower before the move because current record won’t know of the updated record and TTL until it expires.
Eg - 3600 ttl means resolver that looked up the record will keep serving old IP for about 59m after a change. 

What status did the nonexistent domain return? How is that different from a 404 and from "connection refused"?
-status: NXDOMAIN
It means domain (name) doesn’t exist in dns. 404 means dns, connection, TLS all worked but the file is not found. Connection refused means timeout or nothing listening

Why might dig example.com and dig @1.1.1.1 example.com give different answers
-The main difference is the server being used to check and obtain the results.
Results appear to be the same.

Why have a cert_warning_days threshold at all, rather than only checking whether the certificate has expired?
-Expired cert will cause warning on websites and browsers for visitors and they may leave; threshold gives user time to renew or setup new SSL for their site; it can also catch broken automation

Name the three ways a check can fail. Why must the report keep them separate? Use the fault-finding chain from my last message (DNS, then connection, then TLS, then HTTP).
-DNS - NXDOMAIN, DNS timeout = check records , ns , dn registration
-HTTPS - connection refused, timeout, wrong status code = check webserver, service, firewall
-Certificate - expired, expiring soon, wrong name = check renewal setup and cert installation
Needs to be separate because each has diff cause and fix; if report only says site down, we wont know where to look on time

Why do the tests use fixtures instead of real websites?
-gives same result everytime. Live site may fail due to network, IP change, SSL expiry and breaks test. Tests on real or others’s websites are slow and may not be reliable for the result we expect


stage 3 done.
