import L from "leaflet";
import { CircleMarker, MapContainer, Popup, TileLayer } from "react-leaflet";

delete L.Icon.Default.prototype._getIconUrl;

L.Icon.Default.mergeOptions({
  iconRetinaUrl: "https://unpkg.com/leaflet@1.7.1/dist/images/marker-icon-2x.png",
  iconUrl: "https://unpkg.com/leaflet@1.7.1/dist/images/marker-icon.png",
  shadowUrl: "https://unpkg.com/leaflet@1.7.1/dist/images/marker-shadow.png",
});

const riskCases = [
  { case_id: "SAR-2024-001", customer_name: "Rahul Sharma", kyc_id: "KYC1001", risk_level: "HIGH", latitude: 19.076, longitude: 72.8777, reason: "Structuring + Cash deposits" },
  { case_id: "SAR-2024-002", customer_name: "Aditi Rao", kyc_id: "KYC1011", risk_level: "MEDIUM", latitude: 25.2854, longitude: 51.531, reason: "Cross-border luxury spending" },
  { case_id: "SAR-2024-003", customer_name: "Crypto Trader X", kyc_id: "KYC1003", risk_level: "HIGH", latitude: 25.2048, longitude: 55.2708, reason: "Structuring + Crypto" },
  { case_id: "SAR-2024-004", customer_name: "Mohit Jain", kyc_id: "KYC1004", risk_level: "MEDIUM", latitude: 28.6139, longitude: 77.209, reason: "Velocity + account deviation" },
  { case_id: "SAR-2024-005", customer_name: "Sarah Williams", kyc_id: "KYC1091", risk_level: "LOW", latitude: 40.7831, longitude: -73.9712, reason: "Low-priority monitoring" },
  { case_id: "SAR-2024-006", customer_name: "Arjun Mehta", kyc_id: "KYC1006", risk_level: "HIGH", latitude: 19.4326, longitude: -99.1332, reason: "Offshore routing pattern" },
  { case_id: "SAR-2024-007", customer_name: "Vikram Sethi", kyc_id: "KYC1012", risk_level: "HIGH", latitude: 51.5072, longitude: -0.1276, reason: "Layering + wire transfers" },
  { case_id: "SAR-2024-008", customer_name: "Ishaan Malhotra", kyc_id: "KYC1010", risk_level: "HIGH", latitude: 1.3521, longitude: 103.8198, reason: "Crypto exchange funding" },
  { case_id: "SAR-2024-009", customer_name: "Neha Kulkarni", kyc_id: "KYC1007", risk_level: "MEDIUM", latitude: 12.9716, longitude: 77.5946, reason: "Travel spend anomaly" },
  { case_id: "SAR-2024-010", customer_name: "Farhan Ali", kyc_id: "KYC1015", risk_level: "HIGH", latitude: 41.0082, longitude: 28.9784, reason: "Stablecoin purchase cluster" },
  { case_id: "SAR-2024-011", customer_name: "Pooja Saxena", kyc_id: "KYC1018", risk_level: "LOW", latitude: 26.8467, longitude: 80.9462, reason: "Routine UPI monitoring" },
  { case_id: "SAR-2024-012", customer_name: "Dev Khanna", kyc_id: "KYC1019", risk_level: "HIGH", latitude: 22.3193, longitude: 114.1694, reason: "Investment layering exposure" },
];

const riskColors = {
  HIGH: "#dc2626",
  MEDIUM: "#f59e0b",
  LOW: "#16a34a",
};

export default function RiskMap() {
  return (
    <div className="w-full overflow-hidden rounded-xl border border-border/60" style={{ height: "400px", width: "100%" }}>
      <MapContainer
        center={[20, 0]}
        zoom={2}
        minZoom={2}
        scrollWheelZoom={false}
        style={{ height: "100%", width: "100%" }}
        worldCopyJump
      >
        <TileLayer
          attribution="&copy; OpenStreetMap"
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />

        {riskCases.map((entry) => (
          <CircleMarker
            key={entry.case_id}
            center={[entry.latitude, entry.longitude]}
            radius={entry.risk_level === "HIGH" ? 10 : entry.risk_level === "MEDIUM" ? 8 : 6}
            pathOptions={{
              color: riskColors[entry.risk_level],
              fillColor: riskColors[entry.risk_level],
              fillOpacity: 0.8,
              weight: 2,
            }}
          >
            <Popup>
              <div className="space-y-1 text-sm">
                <div><strong>Case ID:</strong> {entry.case_id}</div>
                <div><strong>Customer Name:</strong> {entry.customer_name}</div>
                <div><strong>KYC ID:</strong> {entry.kyc_id}</div>
                <div><strong>Risk Level:</strong> {entry.risk_level}</div>
                <div><strong>Reason:</strong> {entry.reason}</div>
              </div>
            </Popup>
          </CircleMarker>
        ))}
      </MapContainer>
    </div>
  );
}
