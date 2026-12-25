import socket
import json

HOST, PORT = "127.0.0.1", 8001
MAX_HEADER = 16 * 1024

stat = {
    200: "OK",
    201: "CREATED",
    404: "NOT FOUND",
    500: "ERROR"
}

def insert_data(context: dict, content:str):
    key = ""
    for char in content:
        if char == "{":
            for j in content.index(char):
                while content[j] != "}":
                    key += content[j]

    print(key)



class HTTPError(Exception):
    def __init__(self, status):
        self.status = status

def read_request(conn):
    data = b""
    while b"\r\n\r\n" not in data:
        chunk = conn.recv(4096)
        if not chunk:
            return None
        data += chunk
        if len(data) > MAX_HEADER:
            raise HTTPError(413)

    head, body = data.split(b"\r\n\r\n", 1)
    lines = head.decode("iso-8859-1").split("\r\n")
    try:
        method, path, version = lines[0].split(" ")
        query_params = path.split("?")[-1]
        headers = {}
        for line in lines[1:]:
            name, value = line.split(":", 1)
            headers[name.strip().lower()] = value.strip()
        length = int(headers.get("content-length", 0))
    except ValueError:
        raise HTTPError(400)
    
    while len(body) < length:               # keep reading until body is complete
        chunk = conn.recv(4096)
        if not chunk:
            raise HTTPError(400)
        body += chunk
 
    return {"method": method, "path": path,
            "headers": headers, "body": body[:length]}
import os
def handle_method(request):
    print(request)
    if request.get("method") == "GET":
        query_params = request.get("path").split("?")[-1]
        params = query_params.split("&")
        print(query_params)
        with open("src/templates/index.html", "r", encoding="utf-8") as file:
            contents = file.read()
            res = (200, contents)
            print(f"Got a get request.")
            return res
        
def handle_client(conn):
    with conn:
        conn.settimeout(5)
        try:
            request = read_request(conn)
            if request is None:
                return
            response = handle_method(request)
            if response is None:
                raise HTTPError(404)
            res = build_response(*response)
            conn.sendall(res)
        except Exception as error:
            print(error)
                


def build_response(status, body, content_type="application/json"):
    try:
        print("building Response")
        head = (f"HTTP/1.1 500 {stat[status]}\r\n"
                f"Content-Type: {content_type}\r\n"
                f"Content-Length: 24\r\n"
                "Connection: close\r\n"
                "\r\n")
        print(f"Respoinse BUILT: {head}")
        return head.encode("ascii") + b'{"title":"Hello"}'
    except Exception as error:
        print(error)


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((HOST, PORT))
        server.listen()
        print(f"Server on http://{HOST}:{PORT}")
        while True:
            conn, addr = server.accept()
            handle_client(conn)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nSTOPPED")