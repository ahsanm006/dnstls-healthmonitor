import socket
import ssl
from datetime import datetime, timezone

def check_cert(hostname, timeout=7):
	context = ssl.create_default_context()
	try:
		with socket.create_connection((hostname, 443), timeout=timeout) as sock:
			with context.wrap_socket(sock, server_hostname=hostname) as tls:
				cert = tls.getpeercert()
	except ssl.SSLError as e:
		if "expired" in str(e):
			return {"result": "cert_expired", "days_left": None, "error": str(e)}
		return {"result": "tls_error", "days_left": None, "error": str(e)}
	except TimeoutError as e:
		return {"result": "timeout", "days_left": None, "error": str(e)}
	except OSError as e:
		return {"result": "connection_error", "days_left": None, "error": str(e)}

	expires = datetime.fromtimestamp(ssl.cert_time_to_seconds(cert["notAfter"]), tz=timezone.utc)
	days_left = (expires - datetime.now(timezone.utc)).days
	return {"result": "ok", "days_left": days_left, "expires": expires.date().isoformat()}

if __name__ == "__main__":
	print(check_cert("example.com"))
	print(check_cert("expired.badssl.com"))
