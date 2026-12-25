import socket
import ssl
ip = socket.gethostbyname("www.google.com")
context = ssl.create_default_context()
port = 443
try:
    print("Socket Created Successfully.")
    s = context.wrap_socket(socket.create_connection(("www.google.com", port)),server_hostname="www.google.com")
    request = (
        "GET /?q=cat HTTP/1.1\r\n"
        f"HOST: www.google.com\r\n"
        "Connection: close\r\n"
        "\r\n"
    )

    s.sendall(request.encode("ascii"))
    response = b""
    while chunk := s.recv(4096):
        response += chunk
    print(response.decode("utf-8"))
except socket.error as error:
    print("Socket Error %s" %(error))

