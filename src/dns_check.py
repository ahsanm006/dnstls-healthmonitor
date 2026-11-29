import socket

def check_dns(hostname):
	try:
		results = socket.getaddrinfo(hostname, 443, proto=socket.IPPROTO_TCP)
	except socket.gaierror as e:
# special addn
		try:
			socket.create_connection(("1.1.1.1", 53), timeout=2).close()
		except OSError:
			return {"result": "network_unreachable", "addresses": [], "error": str(e)}
# special addn
		if e.errno == socket.EAI_NONAME:
			return {"result": "nxdomain", "addresses": [], "error": str(e)}
		return {"result": "dns_error", "addresses": [], "error": str(e)}

	addresses = sorted({r[4][0] for r in results})
	return {"result": "ok", "addresses": addresses}


if __name__== "__main__":
	print(check_dns("example.com"))
	print(check_dns("nonexistent-domain-12345.com"))
