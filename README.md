# Designing a REST API for Collected Data

Demonstrates how to design a structured REST API using Python's standard library to expose collected data via clear versioned endpoints, proper HTTP methods, query filtering, and status codes.

## Language

`python`

## How to Run

python3 main.py
# Test GET: curl http://localhost:8000/api/v1/data
# Test POST: curl -X POST -H "Content-Type: application/json" -d '{"source":"iot_sensor","value":36.6}' http://localhost:8000/api/v1/data

## Original Article

This example accompanies the Turkish article: [Veri Toplama Sürecinden Sonra REST API Nasıl Tasarlanır?](https://fatihsoysal.com/blog/veri-toplama-surecinden-sonra-rest-api-nasil-tasarlanir/).

## License

MIT — see [LICENSE](LICENSE).
