# Notes
hat do A, NS, MX and TXT records each tell you?
'A' record shows where a domain is pointed to (an IP)
'NS' record shows what nameservers are used by the domain; it determines where to manage the DNS records of the domain
'MX' records shows which email service is being used by the domain; if any. They also have a priority number
'TXT' records show any text-only simple records present on the domain; usually used for verification purposes as well as additional configuration records like SPF, DKIM, DMARC
What does TTL mean, and why would you lower it before moving a website to a new server?
TTL means TimeToLive; how long a resolver is allowed to cache an answer before trying again. Lowering TTL before migration means old IP expires quicker so visitors will get routed to new server sooner after the switch.
Lower before the move because current record won’t know of the updated record and TTL until it expires.
Eg - 3600 ttl means resolver that looked up the record will keep serving old IP for about 59m after a change. 

What status did the nonexistent domain return? How is that different from a 404 and from "connection refused"?
status: NXDOMAIN
It means domain (name) doesn’t exist in dns. 404 means dns, connection, TLS all worked but the file is not found. Connection refused means timeout or nothing listening
Why might dig example.com and dig @1.1.1.1 example.com give different answers
The main difference is the server being used to check and obtain the results.
Results appear to be the same.


