# Exchange Endpoint Guide

This guide explains how to send a device JSON to the server and receive the generated medical report JSON.

## 1. Start the server

Run this from the project root:

```powershell
C:/Users/Arnab/AppData/Local/Programs/Python/Python38/python.exe -m uvicorn medical_api_server:app --host 0.0.0.0 --port 8000 --app-dir Hacktonix
```

Why this matters:
- `0.0.0.0` allows other devices on the same network to connect.
- Port `8000` is the API port.

## 2. Base URL

Use your server machine IP + port:

- Base URL: `http://192.168.0.224:8000`
- Exchange POST: `http://192.168.0.224:8000/api/v1/exchange`
- Exchange GET: `http://192.168.0.224:8000/api/v1/exchange/{request_id}`

Replace `192.168.0.224` with your current local IP if it changes.

## 3. Send JSON and get immediate report (POST)

### Example request body

```json
{
  "deviceName": "Spectru",
  "patient": {
    "id": "41635717-96b9-4829-8088-f422be814dad",
    "name": "Saaraswata Roy",
    "age": 20,
    "sex": "Male"
  },
  "timestamp": "2026-04-18T14:05:20.521Z",
  "biomarkers": {
    "spo2": 99.6927375793457,
    "heartRate": 74.14809341430664,
    "perfusionIndex": 1.4834918191035589,
    "signalQuality": 72,
    "sdnn": 297.6422718048096,
    "rmssd": 435.37211151123046,
    "hemoglobin": 12.9627366065979,
    "bilirubin": 0.67591566046079,
    "systolicBP": null,
    "diastolicBP": null,
    "pulseRate": null,
    "respirationRate": null
  }
}
```

### cURL example

```bash
curl -X POST "http://192.168.0.224:8000/api/v1/exchange" \
  -H "Content-Type: application/json" \
  -d "{\"deviceName\":\"Spectru\",\"patient\":{\"id\":\"41635717-96b9-4829-8088-f422be814dad\",\"name\":\"Saaraswata Roy\",\"age\":20,\"sex\":\"Male\"},\"timestamp\":\"2026-04-18T14:05:20.521Z\",\"biomarkers\":{\"spo2\":99.6927375793457,\"heartRate\":74.14809341430664,\"perfusionIndex\":1.4834918191035589,\"signalQuality\":72,\"sdnn\":297.6422718048096,\"rmssd\":435.37211151123046,\"hemoglobin\":12.9627366065979,\"bilirubin\":0.67591566046079,\"systolicBP\":null,\"diastolicBP\":null,\"pulseRate\":null,\"respirationRate\":null}}"
```

### What you get back

The response is immediate and includes:
- `request_id`
- `status`
- `website_message`
- `full_clinical_text`
- `medical_report` (full report JSON)

## 4. Fetch stored result later (GET)

Use the `request_id` from the POST response.

### cURL example

```bash
curl "http://192.168.0.224:8000/api/v1/exchange/YOUR_REQUEST_ID"
```

The response contains:
- `request_id`
- `created_at`
- `input_json`
- `output_json`

## 5. Using the helper script

You can also use the local helper program:

```powershell
C:/Users/Arnab/AppData/Local/Programs/Python/Python38/python.exe Hacktonix/post_json_to_server.py "C:/path/to/input.json" --url "http://192.168.0.224:8000/api/v1/exchange"
```

## 6. Network checklist

If another device cannot connect:
- Ensure server is started with `--host 0.0.0.0`.
- Ensure Windows Firewall allows inbound TCP on port `8000`.
- Ensure both devices are on the same LAN/Wi-Fi.
- Confirm API is reachable from remote device at `http://SERVER_IP:8000/`.
