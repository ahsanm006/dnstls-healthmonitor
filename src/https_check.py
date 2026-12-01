import ssl
import urllib.error
import urllib.request

def check_https(hostname, timeout=5):
	url = "https://" + hostname
	try:
		with urllib.request.urlopen(url, timeout=timeout) as response:
			return {"result": "ok", "status": response.status}
	except urllib.error.HTTPError as e:
	# server answers but not with 200
		return {"result": "ok", "status": e.code}
	except urllib.error.URLError as e:
		reason = e.reason
		if isinstance(reason, ssl.SSLError):
			return {"result": "tls_error", "error": str(reason)}
		if isinstance(reason, TimeoutError):
			return {"result": "timeout", "error": str(reason)}
		if isinstance(reason, ConnectionRefusedError):
			return {"result": "connection_refused", "error": str(reason)}
		return {"result": "connection_error", "error": str(reason)}
	except TimeoutError as e:
		return {"result": "timeout", "error": str(e)}

if __name__=="__main__":
	print(check_https("example.com"))
	print(check_https("expired.badssl.com"))
	print(check_https("10.255.255.1", timeout=2))
