import React, { useState } from "react";
import { Link } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { CheckCircle2, MapPin, Search, Star, Upload } from "lucide-react";
import { BrandLogo } from "@/components/BrandLogo";
import { Badge } from "@/components/ui/Primitives";
import { api, extractList } from "@/services/api";
import type { Ward } from "@/types";
import { humanize } from "@/utilities/cn";

export const PublicReportPage: React.FC = () => {
  const { data: wardsData } = useQuery({
    queryKey: ["public-wards"],
    queryFn: async () => extractList<Ward>((await api.get("/wards/")).data),
  });

  const [form, setForm] = useState({
    reporter_name: "",
    reporter_email: "",
    reporter_phone: "",
    ward: "",
    category_label: "Pothole",
    title: "",
    description: "",
    landmark: "",
    latitude: "17.4312",
    longitude: "78.4071",
  });
  const [photo, setPhoto] = useState<File | null>(null);
  const [result, setResult] = useState<{ tracking_number: string; duplicate_notice?: string } | null>(null);
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const onSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitting(true);
    setError("");
    try {
      const fd = new FormData();
      Object.entries(form).forEach(([k, v]) => {
        if (v) fd.append(k, v);
      });
      if (photo) fd.append("photo", photo);
      const res = await api.post("/public/complaints/", fd, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      setResult(res.data);
    } catch (err: any) {
      setError(err?.response?.data?.detail || "Please complete all required fields.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#F5F2E9] text-[#272B27]">
      <header className="bg-[#FAF8F2] border-b border-[#DED8C9]">
        <div className="max-w-5xl mx-auto px-5 h-16 flex items-center justify-between">
          <Link to="/"><BrandLogo /></Link>
          <div className="flex items-center gap-4 text-xs font-semibold">
            <Link to="/track" className="text-[#102B20] hover:text-[#C8794B]">Track Complaint</Link>
            <Link to="/login" className="px-3.5 py-1.5 rounded-full bg-[#102B20] text-[#F5F2E9]">Staff Portal</Link>
          </div>
        </div>
      </header>

      <div className="max-w-3xl mx-auto px-5 py-12">
        <div className="text-[11px] uppercase tracking-[0.22em] text-[#C8794B] font-semibold">Citizen Reporting Portal</div>
        <h1 className="font-editorial text-4xl md:text-5xl font-semibold text-[#102B20] mt-1">Report a Road Hazard</h1>
        <p className="text-sm text-[#5C635C] mt-2">
          Submit a pothole, fatigue crack, or waterlogging hazard directly to the municipal engineering queue. No admin
          information is exposed publicly.
        </p>

        {result ? (
          <div className="re-card p-8 mt-8 text-center space-y-3">
            <CheckCircle2 className="w-12 h-12 text-[#17392B] mx-auto" />
            <h2 className="font-editorial text-3xl text-[#102B20]">Complaint Registered</h2>
            <p className="text-sm text-[#5C635C]">Save your tracking ID to check repair progress anytime:</p>
            <div className="inline-block px-5 py-2.5 rounded-xl bg-[#102B20] text-[#F5F2E9] font-mono text-lg tracking-wider">
              {result.tracking_number}
            </div>
            {result.duplicate_notice && (
              <p className="text-xs text-[#934D24] bg-[#C8794B]/15 p-3 rounded-xl max-w-md mx-auto">
                {result.duplicate_notice}
              </p>
            )}
            <div className="pt-3 flex justify-center gap-3">
              <Link to={`/track?id=${result.tracking_number}`} className="px-5 py-2.5 rounded-full bg-[#C8794B] text-white text-xs font-semibold">
                Track Status
              </Link>
              <button onClick={() => setResult(null)} className="px-5 py-2.5 rounded-full border border-[#D8D1C1] text-xs font-semibold">
                Submit Another
              </button>
            </div>
          </div>
        ) : (
          <form onSubmit={onSubmit} className="re-card p-6 md:p-8 mt-8 space-y-4">
            {error && <div className="p-3 rounded-xl bg-[#A64B2A]/12 text-xs text-[#8E3516]">{error}</div>}
            <div className="grid sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-semibold mb-1">Your Name *</label>
                <input required value={form.reporter_name} onChange={(e) => setForm({ ...form, reporter_name: e.target.value })} className="w-full h-10 px-3 rounded-xl border border-[#D8D1C1] text-sm" />
              </div>
              <div>
                <label className="block text-xs font-semibold mb-1">Ward</label>
                <select value={form.ward} onChange={(e) => setForm({ ...form, ward: e.target.value })} className="w-full h-10 px-3 rounded-xl border border-[#D8D1C1] text-sm bg-white">
                  <option value="">Select nearest ward...</option>
                  {wardsData?.map((w) => (
                    <option key={w.id} value={w.id}>Ward {w.ward_number} — {w.name}</option>
                  ))}
                </select>
              </div>
            </div>
            <div className="grid sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-semibold mb-1">Email (private)</label>
                <input type="email" value={form.reporter_email} onChange={(e) => setForm({ ...form, reporter_email: e.target.value })} className="w-full h-10 px-3 rounded-xl border border-[#D8D1C1] text-sm" />
              </div>
              <div>
                <label className="block text-xs font-semibold mb-1">Issue Category</label>
                <select value={form.category_label} onChange={(e) => setForm({ ...form, category_label: e.target.value })} className="w-full h-10 px-3 rounded-xl border border-[#D8D1C1] text-sm bg-white">
                  {["Pothole", "Alligator Crack", "Longitudinal Crack", "Waterlogging", "Edge Damage", "Damaged Marking", "Uneven Surface"].map((c) => (
                    <option key={c} value={c}>{c}</option>
                  ))}
                </select>
              </div>
            </div>
            <div>
              <label className="block text-xs font-semibold mb-1">Headline *</label>
              <input required value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} placeholder="e.g., Deep pothole opposite metro pillar" className="w-full h-10 px-3 rounded-xl border border-[#D8D1C1] text-sm" />
            </div>
            <div>
              <label className="block text-xs font-semibold mb-1">Landmark *</label>
              <input required value={form.landmark} onChange={(e) => setForm({ ...form, landmark: e.target.value })} placeholder="Nearest junction, hospital, or bus stop" className="w-full h-10 px-3 rounded-xl border border-[#D8D1C1] text-sm" />
            </div>
            <div>
              <label className="block text-xs font-semibold mb-1">Description *</label>
              <textarea required rows={3} value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} className="w-full p-3 rounded-xl border border-[#D8D1C1] text-sm" />
            </div>
            <div className="grid sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-semibold mb-1 flex items-center gap-1"><MapPin className="w-3.5 h-3.5 text-[#C8794B]" /> Latitude</label>
                <input value={form.latitude} onChange={(e) => setForm({ ...form, latitude: e.target.value })} className="w-full h-10 px-3 rounded-xl border border-[#D8D1C1] text-sm font-mono" />
              </div>
              <div>
                <label className="block text-xs font-semibold mb-1">Longitude</label>
                <input value={form.longitude} onChange={(e) => setForm({ ...form, longitude: e.target.value })} className="w-full h-10 px-3 rounded-xl border border-[#D8D1C1] text-sm font-mono" />
              </div>
            </div>
            <label className="flex flex-col items-center justify-center border-2 border-dashed border-[#CFC8B6] rounded-xl p-5 cursor-pointer hover:border-[#C8794B] bg-[#FAF8F2]">
              <Upload className="w-5 h-5 text-[#C8794B]" />
              <span className="text-xs font-medium mt-1.5">{photo ? photo.name : "Upload photograph (optional, JPG/PNG/WEBP)"}</span>
              <input type="file" accept="image/*" className="hidden" onChange={(e) => setPhoto(e.target.files?.[0] || null)} />
            </label>
            <button type="submit" disabled={submitting} className="w-full h-11 rounded-full bg-[#102B20] hover:bg-[#17392B] text-[#F5F2E9] text-sm font-semibold">
              {submitting ? "Submitting Report..." : "Submit Public Complaint"}
            </button>
          </form>
        )}
      </div>
    </div>
  );
};

export const PublicTrackPage: React.FC = () => {
  const initialId = new URLSearchParams(window.location.search).get("id") || "";
  const [trackingId, setTrackingId] = useState(initialId);
  const [record, setRecord] = useState<any>(null);
  const [error, setError] = useState("");
  const [rating, setRating] = useState(5);
  const [comment, setComment] = useState("");
  const [feedbackSent, setFeedbackSent] = useState(false);

  const lookup = async (e?: React.FormEvent) => {
    e?.preventDefault();
    setError("");
    setFeedbackSent(false);
    try {
      const res = await api.get(`/public/complaints/track/${encodeURIComponent(trackingId.trim())}/`);
      setRecord(res.data);
    } catch {
      setRecord(null);
      setError("No complaint matched that tracking number.");
    }
  };

  const sendFeedback = async () => {
    const res = await api.post(`/public/complaints/track/${encodeURIComponent(record.tracking_number)}/`, { rating, comment });
    setRecord(res.data);
    setFeedbackSent(true);
  };

  return (
    <div className="min-h-screen bg-[#F5F2E9] text-[#272B27]">
      <header className="bg-[#FAF8F2] border-b border-[#DED8C9]">
        <div className="max-w-5xl mx-auto px-5 h-16 flex items-center justify-between">
          <Link to="/"><BrandLogo /></Link>
          <div className="flex items-center gap-4 text-xs font-semibold">
            <Link to="/report" className="text-[#102B20] hover:text-[#C8794B]">Report Hazard</Link>
            <Link to="/login" className="px-3.5 py-1.5 rounded-full bg-[#102B20] text-[#F5F2E9]">Staff Portal</Link>
          </div>
        </div>
      </header>

      <div className="max-w-2xl mx-auto px-5 py-14">
        <div className="text-[11px] uppercase tracking-[0.22em] text-[#C8794B] font-semibold">Status Lookup</div>
        <h1 className="font-editorial text-4xl font-semibold text-[#102B20] mt-1">Track Complaint Progress</h1>
        <form onSubmit={lookup} className="mt-6 flex gap-2">
          <div className="relative flex-1">
            <Search className="w-4 h-4 text-[#7B827B] absolute left-3.5 top-1/2 -translate-y-1/2" />
            <input
              value={trackingId}
              onChange={(e) => setTrackingId(e.target.value)}
              placeholder="Enter RDE-2026-841201"
              className="w-full h-11 pl-10 pr-4 rounded-full bg-white border border-[#D8D1C1] text-sm font-mono"
            />
          </div>
          <button type="submit" className="px-6 h-11 rounded-full bg-[#102B20] text-[#F5F2E9] text-sm font-semibold">Track</button>
        </form>
        {error && <p className="text-xs text-[#A64B2A] mt-3">{error}</p>}

        {record && (
          <div className="re-card p-6 mt-6 space-y-4">
            <div className="flex flex-wrap items-start justify-between gap-2">
              <div>
                <div className="font-mono text-xs text-[#C8794B]">{record.tracking_number}</div>
                <h2 className="font-editorial text-2xl font-semibold text-[#102B20]">{record.title}</h2>
              </div>
              <Badge variant={record.status === "resolved" || record.status === "closed" ? "low" : "high"}>
                {humanize(record.status)}
              </Badge>
            </div>
            <div className="text-xs text-[#5C635C] grid sm:grid-cols-2 gap-2">
              <div>Category: <strong className="text-[#102B20]">{record.category_label}</strong></div>
              <div>Ward: <strong className="text-[#102B20]">{record.ward_name || "Pending assignment"}</strong></div>
              <div>Landmark: <strong className="text-[#102B20]">{record.landmark || "—"}</strong></div>
              <div>Road: <strong className="text-[#102B20]">{record.road_name || "Under triage"}</strong></div>
            </div>
            {record.public_response_note && (
              <div className="p-3.5 rounded-xl bg-[#FAF8F2] border border-[#E3DDD0] text-xs">
                <span className="font-semibold text-[#102B20]">Municipal Note:</span> {record.public_response_note}
              </div>
            )}
            <div className="pt-4 border-t border-[#E3DDD0]">
              <div className="text-xs font-semibold text-[#102B20] mb-2">Citizen Feedback</div>
              <div className="flex items-center gap-1 mb-2">
                {[1, 2, 3, 4, 5].map((n) => (
                  <button key={n} type="button" onClick={() => setRating(n)}>
                    <Star className={`w-5 h-5 ${n <= rating ? "fill-[#C8794B] text-[#C8794B]" : "text-[#CFC8B6]"}`} />
                  </button>
                ))}
              </div>
              <textarea rows={2} value={comment} onChange={(e) => setComment(e.target.value)} placeholder="Share feedback on repair quality..." className="w-full p-2.5 rounded-xl border border-[#D8D1C1] text-xs" />
              <button onClick={sendFeedback} className="mt-2 px-4 py-2 rounded-full bg-[#C8794B] text-white text-xs font-semibold">
                {feedbackSent ? "Feedback Saved!" : "Submit Feedback"}
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
