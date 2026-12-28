import React, { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Circle, CircleMarker, MapContainer, Polyline, Popup, TileLayer } from "react-leaflet";
import { Layers, WifiOff } from "lucide-react";
import { Badge, LoadingSkeleton, SectionHeader, severityVariant } from "@/components/ui/Primitives";
import { api, extractList } from "@/services/api";
import type { DamageDetection } from "@/types";
import { humanize } from "@/utilities/cn";

const SEV_COLOR: Record<string, string> = {
  critical: "#A64B2A",
  high: "#C8794B",
  medium: "#C8A06A",
  low: "#5B7562",
};

export const MapIntelligencePage: React.FC = () => {
  const [offlineMode, setOfflineMode] = useState(false);
  const [showHotspots, setShowHotspots] = useState(true);
  const [sevFilter, setSevFilter] = useState("");

  const { data: geojson, isLoading: loadingGeo } = useQuery({
    queryKey: ["roads-geojson"],
    queryFn: async () => (await api.get("/roads/geojson/")).data,
  });

  const { data: detections } = useQuery({
    queryKey: ["map-detections"],
    queryFn: async () => extractList<DamageDetection>((await api.get("/detection/detections/")).data),
  });

  const { data: predictive } = useQuery({
    queryKey: ["predictive-clusters"],
    queryFn: async () => (await api.get("/analytics/predictive/")).data,
  });

  const filteredDetections = (detections || []).filter(
    (d) =>
      d.latitude != null &&
      d.longitude != null &&
      (!sevFilter || d.severity?.level === sevFilter)
  );

  if (loadingGeo) return <LoadingSkeleton rows={6} />;

  return (
    <div className="space-y-5">
      <SectionHeader
        eyebrow="Module 05 • Local GeoJSON Intelligence"
        title="Geographic Road Intelligence"
        subtitle="Interactive corridor map serving locally stored road geometries, severity markers, and DBSCAN spatial hotspot clusters."
        actions={
          <div className="flex flex-wrap items-center gap-2">
            <select
              value={sevFilter}
              onChange={(e) => setSevFilter(e.target.value)}
              className="h-9 px-3 rounded-full bg-white dark:bg-[#162E23] border border-[var(--re-border)] text-xs"
            >
              <option value="">All Severities</option>
              {["critical", "high", "medium", "low"].map((l) => (
                <option key={l} value={l}>{humanize(l)}</option>
              ))}
            </select>
            <button
              onClick={() => setShowHotspots((v) => !v)}
              className={`h-9 px-3.5 rounded-full text-xs font-semibold inline-flex items-center gap-1.5 border ${
                showHotspots ? "bg-[#C8794B] text-white border-[#C8794B]" : "bg-white border-[var(--re-border)]"
              }`}
            >
              <Layers className="w-3.5 h-3.5" /> DBSCAN Clusters
            </button>
            <button
              onClick={() => setOfflineMode((v) => !v)}
              className={`h-9 px-3.5 rounded-full text-xs font-semibold inline-flex items-center gap-1.5 border ${
                offlineMode ? "bg-[#102B20] text-[#F5F2E9] border-[#102B20]" : "bg-white border-[var(--re-border)]"
              }`}
            >
              <WifiOff className="w-3.5 h-3.5" /> {offlineMode ? "Offline Base: ON" : "Offline Mode"}
            </button>
          </div>
        }
      />

      <div className="grid lg:grid-cols-12 gap-5">
        <div className="lg:col-span-9 re-card p-2 overflow-hidden">
          <div className="h-[540px] w-full relative">
            <MapContainer
              center={[17.432, 78.415]}
              zoom={12}
              className="h-full w-full z-0"
              scrollWheelZoom
            >
              {!offlineMode && (
                <TileLayer
                  attribution="&copy; OpenStreetMap contributors"
                  url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                />
              )}

              {/* Local GeoJSON Road Corridors */}
              {(geojson?.features || []).map((f: any) => {
                const coords = (f.geometry?.coordinates || []).map((c: number[]) => [c[1], c[0]] as [number, number]);
                const h = f.properties.health_index;
                const color = h >= 75 ? "#17392B" : h >= 58 ? "#C8794B" : "#A64B2A";
                return (
                  <Polyline key={f.properties.id} positions={coords} pathOptions={{ color, weight: 5, opacity: 0.85 }}>
                    <Popup>
                      <div className="text-xs space-y-1">
                        <div className="font-bold">{f.properties.road_code}</div>
                        <div>{f.properties.name}</div>
                        <div>Ward {f.properties.ward_number}: {f.properties.ward_name}</div>
                        <div>Health Index: <strong>{h}</strong> • Defects: <strong>{f.properties.damage_count}</strong></div>
                      </div>
                    </Popup>
                  </Polyline>
                );
              })}

              {/* DBSCAN Hotspots */}
              {showHotspots &&
                (predictive?.hotspot_clusters || []).map((cl: any) => (
                  <Circle
                    key={cl.cluster_id}
                    center={[cl.center_lat, cl.center_lng]}
                    radius={450 + cl.damage_count * 120}
                    pathOptions={{
                      color: cl.risk_tier === "critical" ? "#A64B2A" : "#C8794B",
                      fillColor: cl.risk_tier === "critical" ? "#A64B2A" : "#C8794B",
                      fillOpacity: 0.16,
                      dashArray: "6 5",
                    }}
                  >
                    <Popup>
                      <div className="text-xs">
                        <div className="font-bold">Hotspot {cl.cluster_id}</div>
                        <div>Defects clustered: {cl.damage_count}</div>
                        <div>Avg severity: {cl.avg_severity_score}</div>
                      </div>
                    </Popup>
                  </Circle>
                ))}

              {/* Severity-coded Defect Markers */}
              {filteredDetections.map((d) => {
                const lvl = d.severity?.level || "medium";
                return (
                  <CircleMarker
                    key={d.id}
                    center={[d.latitude!, d.longitude!]}
                    radius={lvl === "critical" ? 9 : 7}
                    pathOptions={{ color: "#102B20", weight: 1.5, fillColor: SEV_COLOR[lvl] || "#C8794B", fillOpacity: 0.92 }}
                  >
                    <Popup>
                      <div className="text-xs space-y-1">
                        <div className="font-bold">{d.category_name}</div>
                        <div>{d.road_name || "Unassigned corridor"}</div>
                        <div>Severity: {humanize(lvl)} ({Math.round(d.severity?.score || 0)})</div>
                        <div>Source: {d.measurement_source === "field_verified" ? "Field-verified" : "Image-estimated"}</div>
                      </div>
                    </Popup>
                  </CircleMarker>
                );
              })}
            </MapContainer>
          </div>
        </div>

        <div className="lg:col-span-3 space-y-4">
          <div className="re-card-dark p-4 space-y-3">
            <div className="text-[10px] uppercase tracking-[0.2em] text-[#C8794B] font-semibold">Spatial Summary</div>
            <div className="text-xs text-[#D7DFD3]">
              Displaying <strong>{geojson?.features?.length || 0}</strong> local road corridors and{" "}
              <strong>{filteredDetections.length}</strong> geocoded damage markers.
            </div>
            <div className="space-y-1.5 pt-2 border-t border-[#285140] text-[11px]">
              {[
                { label: "Critical / Failing (<58)", color: "#A64B2A" },
                { label: "High Risk / Watch (58–74)", color: "#C8794B" },
                { label: "Healthy Corridor (≥75)", color: "#5B7562" },
              ].map((l) => (
                <div key={l.label} className="flex items-center gap-2">
                  <span className="w-3 h-3 rounded-full" style={{ background: l.color }} />
                  {l.label}
                </div>
              ))}
            </div>
          </div>

          <div className="re-card p-4 space-y-2.5">
            <h3 className="font-editorial text-xl font-semibold">DBSCAN Hotspots</h3>
            {(predictive?.hotspot_clusters || []).length === 0 ? (
              <p className="text-xs text-[#5C635C]">Not enough tightly clustered defects yet.</p>
            ) : (
              (predictive?.hotspot_clusters || []).map((cl: any) => (
                <div key={cl.cluster_id} className="p-2.5 rounded-xl bg-[#FAF8F2] dark:bg-[#102B20] border border-[var(--re-border)] text-xs">
                  <div className="flex items-center justify-between">
                    <span className="font-mono font-bold">{cl.cluster_id}</span>
                    <Badge variant={severityVariant(cl.risk_tier)}>{humanize(cl.risk_tier)}</Badge>
                  </div>
                  <div className="text-[11px] text-[#5C635C] mt-1">
                    {cl.damage_count} defects • Avg severity {cl.avg_severity_score}
                  </div>
                </div>
              ))
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
