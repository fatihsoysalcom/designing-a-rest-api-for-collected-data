import json
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

# In-memory database representing collected data (e.g., IoT sensors or scraped prices)
COLLECTED_DATA = [
    {"id": 1, "source": "sensor_alpha", "value": 23.5, "timestamp": "2023-10-01T10:00:00Z"},
    {"id": 2, "source": "sensor_beta", "value": 41.2, "timestamp": "2023-10-01T10:05:00Z"},
    {"id": 3, "source": "sensor_alpha", "value": 24.0, "timestamp": "2023-10-01T10:10:00Z"},
]

class RESTApiHandler(BaseHTTPRequestHandler):
    def send_json(self, data, status=200):
        # Proper HTTP status codes and headers for REST API
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(json.dumps(data, indent=2).encode("utf-8"))

    def do_GET(self):
        parsed_path = urlparse(self.path)
        path_parts = parsed_path.path.strip("/").split("/")
        query_params = parse_qs(parsed_path.query)

        # Endpoint: /api/v1/data
        if len(path_parts) >= 3 and path_parts[0] == "api" and path_parts[1] == "v1" and path_parts[2] == "data":
            
            # Single resource retrieval: /api/v1/data/{id}
            if len(path_parts) == 4:
                try:
                    item_id = int(path_parts[3])
                    item = next((d for d in COLLECTED_DATA if d["id"] == item_id), None)
                    if item:
                        self.send_json(item)
                    else:
                        self.send_json({"error": "Resource not found"}, status=404)
                except ValueError:
                    self.send_json({"error": "Invalid resource ID"}, status=400)
                return

            # Collection retrieval with optional filtering: /api/v1/data?source=sensor_alpha
            results = COLLECTED_DATA
            if "source" in query_params:
                source_filter = query_params["source"][0]
                results = [d for d in results if d["source"] == source_filter]
            
            self.send_json({
                "count": len(results),
                "results": results
            })
            return

        # Fallback for undefined endpoints
        self.send_json({"error": "Endpoint not found"}, status=404)

    def do_POST(self):
        parsed_path = urlparse(self.path)
        path_parts = parsed_path.path.strip("/").split("/")

        # Endpoint: /api/v1/data (Ingesting newly collected data)
        if len(path_parts) == 3 and path_parts[0] == "api" and path_parts[1] == "v1" and path_parts[2] == "data":
            content_length = int(self.headers.get('Content-Length', 0))
            if content_length == 0:
                self.send_json({"error": "Empty request body"}, status=400)
                return

            try:
                body = json.loads(self.rfile.read(content_length).decode('utf-8'))
                
                # Basic validation
                if "source" not in body or "value" not in body:
                    self.send_json({"error": "Missing required fields: source, value"}, status=400)
                    return

                new_id = max(d["id"] for d in COLLECTED_DATA) + 1 if COLLECTED_DATA else 1
                new_entry = {
                    "id": new_id,
                    "source": body["source"],
                    "value": body["value"],
                    "timestamp": body.get("timestamp", "2023-10-01T12:00:00Z")
                }
                
                COLLECTED_DATA.append(new_entry)
                self.send_json(new_entry, status=201)
            except json.JSONDecodeError:
                self.send_json({"error": "Malformed JSON"}, status=400)
            return

        self.send_json({"error": "Endpoint not found"}, status=404)

def run(server_class=HTTPServer, handler_class=RESTApiHandler, port=8000):
    server_address = ('', port)
    httpd = server_class(server_address, handler_class)
    print(f"Server running on port {port}...")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    httpd.server_close()

if __name__ == '__main__':
    run()