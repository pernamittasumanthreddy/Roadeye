import React, { useState } from "react";
import { Link } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { motion } from "framer-motion";
import {
  ArrowRight,
  ChevronDown,
  ClipboardCheck,
  Eye,
  Layers,
  MapPin,
  ScanEye,
  ShieldAlert,
  TrendingUp,
  Wrench,
} from "lucide-react";
import { BrandLogo } from "@/components/BrandLogo";
import { api } from "@/services/api";

const DEFECT_SHOWCASE = [
  { name: "Potholes", weight: "Critical", desc: "Bowl-shaped pavement cavities with aggregate loss causing immediate safety hazards." },
  { name: "Alligator Cracking", weight: "Critical", desc: "Interconnected polygonal fatigue cracks indicating structural sub-base distress." },
  { name: "Waterlogging", weight: "High", desc: "Standing water pockets eroding bitumen binders during Indian monsoon spells." },
  { name: "Road Edge Damage", weight: "High", desc: "Crumbling carriageway shoulders increasing drop-off risk for two-wheelers." },
  { name: "Longitudinal Cracks", weight: "Medium", desc: "Parallel stress fractures along wheel paths or paving joint seams." },
  { name: "Transverse Cracks", weight: "Medium", desc: "Perpendicular thermal or reflective cracks crossing the carriageway." },
  { name: "Surface Ravelling", weight: "Medium", desc: "Progressive weathering stripping fine binder and exposing loose gravel." },
  { name: "Damaged Markings", weight: "Low", desc: "Faded zebra crossings, stop lines, and lane dividers reducing night visibility." },
];

const WORKFLOW_STEPS = [
  { step: "01", title: "Capture & Upload", text: "Upload field photos, batch folders, or dashcam inspection footage from any municipal ward." },
  { step: "02", title: "Local Vision Analysis", text: "OpenCV baseline & modular YOLO adapters locate defects, extract masks, and flag duplicates." },
  { step: "03", title: "Transparent Severity", text: "Multi-factor scoring combines defect class, estimated area, road importance, and history." },
  { step: "04", title: "Priority & Repair", text: "Work orders route to contractors with cost estimates, material lists, and before/after proof." },
];

const FAQS = [
  {
    q: "Does RoadEye require paid cloud AI APIs?",
    a: "No. RoadEye performs image enhancement, detection, segmentation, clustering, and forecasting entirely locally using OpenCV, Scikit-learn, XGBoost, and optional local PyTorch/YOLO weights.",
  },
  {
    q: "Are image-based measurements treated as final billing dimensions?",
    a: "Never. RoadEye explicitly labels monocular image measurements as 'image-estimated' and distinguishes them from 'field-verified' dimensions captured by municipal inspectors on-site.",
  },
  {
    q: "How does the map work in low-connectivity environments?",
    a: "Geographic Road Intelligence serves road corridors and ward intelligence from local GeoJSON endpoints so core markers, clusters, and inspection records remain usable without external map dependencies.",
  },
  {
    q: "Can citizens report road hazards directly?",
    a: "Yes. The public complaint portal lets residents upload a photo, select a location, receive a tracking number (RDE-YYYY-NNNNNN), detect duplicates automatically, and rate completed repairs.",
  },
];

export const LandingPage: React.FC = () => {
  const [openFaq, setOpenFaq] = useState<number | null>(0);
  const { data: stats } = useQuery({
    queryKey: ["public-stats"],
    queryFn: async () =>
      (
        await api.get<{
          registered_roads: number;
          total_inspections: number;
          defects_cataloged: number;
          repairs_completed: number;
          avg_health_index: number;
          defect_categories: number;
        }>("/public/stats/")
      ).data,
  });

  return (
    <div className="min-h-screen bg-[#F5F2E9] text-[#272B27] overflow-x-hidden">
      {/* Public Nav */}
      <header className="sticky top-0 z-40 bg-[#F5F2E9]/90 backdrop-blur border-b border-[#DED8C9]">
        <div className="max-w-7xl mx-auto px-5 md:px-10 h-18 flex items-center justify-between">
          <BrandLogo />
          <nav className="hidden md:flex items-center gap-7 text-xs font-medium tracking-wide text-[#3F463F]">
            <a href="#problem" className="hover:text-[#102B20]">The Challenge</a>
            <a href="#workflow" className="hover:text-[#102B20]">How It Works</a>
            <a href="#capabilities" className="hover:text-[#102B20]">Capabilities</a>
            <a href="#faq" className="hover:text-[#102B20]">FAQ</a>
            <Link to="/report" className="hover:text-[#C8794B]">Report Damage</Link>
            <Link to="/track" className="hover:text-[#C8794B]">Track Complaint</Link>
          </nav>
          <div className="flex items-center gap-2.5">
            <Link
              to="/login"
              className="text-xs font-semibold px-4 py-2 rounded-full border border-[#102B20]/25 text-[#102B20] hover:bg-[#102B20]/5 transition-colors"
            >
              Sign In
            </Link>
            <Link
              to="/app"
              className="text-xs font-semibold px-4 py-2 rounded-full bg-[#102B20] text-[#F5F2E9] hover:bg-[#17392B] transition-colors inline-flex items-center gap-1.5"
            >
              Launch Console <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>
        </div>
      </header>

      {/* 1. Hero Section */}
      <section className="relative bg-[#102B20] text-[#F5F2E9] overflow-hidden">
        <motion.img
          initial={{ scale: 1.06, opacity: 0.5 }}
          animate={{ scale: 1, opacity: 0.52 }}
          transition={{ duration: 1.1, ease: "easeOut" }}
          src="/images/hero-road-inspection.jpg"
          alt="Indian asphalt road showing potholes and fatigue cracking"
          className="absolute inset-0 w-full h-full object-cover object-center"
        />
        <div className="absolute inset-0 bg-gradient-to-r from-[#102B20] via-[#102B20]/82 to-[#102B20]/35" />
        <div className="relative max-w-7xl mx-auto px-5 md:px-10 py-24 md:py-32 grid lg:grid-cols-12 gap-10 items-center">
          <div className="lg:col-span-8">
            <motion.div
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-[#17392B]/90 border border-[#C8794B]/45 text-[11px] uppercase tracking-[0.2em] text-[#E6B89A] mb-6"
            >
              Municipal Computer Vision Platform
            </motion.div>
            <motion.h1
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.1, duration: 0.65 }}
              className="font-editorial text-5xl sm:text-6xl lg:text-7xl font-semibold leading-[1.03] tracking-tight"
            >
              Building Safer Roads Through Intelligence.
            </motion.h1>
            <motion.p
              initial={{ opacity: 0, y: 18 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.22, duration: 0.65 }}
              className="mt-6 text-base md:text-lg text-[#D7DFD3] max-w-2xl leading-relaxed"
            >
              Detect road damage, understand infrastructure risks, and transform maintenance decisions with intelligent
              local monitoring built for Indian municipal corridors.
            </motion.p>
            <motion.div
              initial={{ opacity: 0, y: 14 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.34 }}
              className="mt-8 flex flex-wrap gap-3.5"
            >
              <Link
                to="/app"
                className="px-6 py-3 rounded-full bg-[#C8794B] hover:bg-[#B76D45] text-white text-sm font-semibold inline-flex items-center gap-2 transition-colors shadow-lg shadow-[#102B20]/40"
              >
                Explore RoadEye <ArrowRight className="w-4 h-4" />
              </Link>
              <Link
                to="/report"
                className="px-6 py-3 rounded-full border border-[#F5F2E9]/35 hover:bg-[#F5F2E9]/10 text-[#F5F2E9] text-sm font-semibold transition-colors"
              >
                Report a Road Hazard
              </Link>
            </motion.div>
          </div>

          <motion.div
            initial={{ opacity: 0, y: 24 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.4 }}
            className="lg:col-span-4 rounded-2xl bg-[#102B20]/85 border border-[#A8B7A3]/25 p-5 backdrop-blur-sm"
          >
            <div className="text-[10px] uppercase tracking-[0.2em] text-[#C8794B] font-semibold">Live Sample Scan</div>
            <div className="mt-3 relative rounded-xl overflow-hidden border border-[#A8B7A3]/25">
              <img src="/images/sample-pothole.jpg" alt="Sample road pothole inspection" className="w-full h-44 object-cover" />
              <div className="absolute inset-4 border-2 border-[#C8794B] rounded-md pointer-events-none">
                <span className="absolute -top-5 left-0 bg-[#102B20] text-[#F5F2E9] text-[10px] font-semibold px-2 py-0.5 border border-[#C8794B]">
                  Pothole • CV Baseline
                </span>
              </div>
            </div>
            <p className="mt-3 text-xs text-[#C7D1C4] leading-relaxed">
              Every automated bounding box carries transparent engine provenance and clearly separates image-estimated
              areas from field-verified civil measurements.
            </p>
          </motion.div>
        </div>
      </section>

      {/* 8. Live Platform Statistics */}
      <section className="bg-[#17392B] text-[#F5F2E9] border-t border-[#26503E]">
        <div className="max-w-7xl mx-auto px-5 md:px-10 py-10 grid grid-cols-2 md:grid-cols-4 gap-6">
          {[
            { label: "Registered Corridors", value: stats?.registered_roads ?? 10 },
            { label: "Cataloged Defects", value: stats?.defects_cataloged ?? 18 },
            { label: "Defect Taxonomies", value: stats?.defect_categories ?? 10 },
            { label: "Avg. Health Index", value: `${stats?.avg_health_index ?? 68.5}` },
          ].map((s) => (
            <div key={s.label}>
              <div className="font-editorial text-4xl md:text-5xl font-semibold text-[#F5F2E9]">{s.value}</div>
              <div className="text-[11px] uppercase tracking-[0.18em] text-[#A8B7A3] mt-1">{s.label}</div>
            </div>
          ))}
        </div>
      </section>

      {/* 2. Problem Statement */}
      <section id="problem" className="max-w-7xl mx-auto px-5 md:px-10 py-20">
        <div className="grid lg:grid-cols-12 gap-12 items-center">
          <div className="lg:col-span-6">
            <div className="text-[11px] uppercase tracking-[0.22em] text-[#C8794B] font-semibold">The Challenge</div>
            <h2 className="font-editorial text-4xl md:text-5xl font-semibold text-[#102B20] mt-2 leading-tight">
              Reactive patching drains municipal budgets while hazards compound.
            </h2>
            <p className="mt-4 text-sm md:text-base text-[#525A52] leading-relaxed">
              Urban road agencies manage thousands of kilometers of bituminous and concrete corridors under severe
              monsoon stress and heavy traffic. Manual spreadsheets delay detection, duplicate citizen complaints go
              unlinked, and urgent defects near hospitals or schools compete blindly with minor surface wear.
            </p>
            <div className="mt-6 grid sm:grid-cols-2 gap-4">
              {[
                { icon: ShieldAlert, title: "Delayed Triage", text: "Critical potholes remain unverified for weeks without visual evidence." },
                { icon: Layers, title: "Siloed Field Data", text: "Inspections, GIS maps, and contractor bills sit disconnected across teams." },
              ].map((item) => (
                <div key={item.title} className="re-card p-4">
                  <item.icon className="w-5 h-5 text-[#C8794B]" />
                  <div className="font-semibold text-sm text-[#102B20] mt-2">{item.title}</div>
                  <p className="text-xs text-[#5C635C] mt-1">{item.text}</p>
                </div>
              ))}
            </div>
          </div>
          <div className="lg:col-span-6">
            <div className="rounded-2xl overflow-hidden border border-[#D8D1C1] shadow-xl">
              <img
                src="/images/sample-alligator-crack.jpg"
                alt="Alligator fatigue cracking on asphalt"
                className="w-full h-[380px] object-cover"
              />
              <div className="bg-[#102B20] text-[#F5F2E9] px-5 py-3 text-xs flex items-center justify-between">
                <span>Structural Fatigue Cracking • Field Evidence Frame</span>
                <span className="text-[#C8794B] font-semibold">Priority Triage</span>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* 3. How RoadEye Works */}
      <section id="workflow" className="bg-[#FAF8F2] border-y border-[#E3DDD0] py-20">
        <div className="max-w-7xl mx-auto px-5 md:px-10">
          <div className="max-w-2xl">
            <div className="text-[11px] uppercase tracking-[0.22em] text-[#C8794B] font-semibold">End-to-End Flow</div>
            <h2 className="font-editorial text-4xl md:text-5xl font-semibold text-[#102B20] mt-2">
              From inspection frame to verified road repair.
            </h2>
          </div>
          <div className="mt-10 grid sm:grid-cols-2 lg:grid-cols-4 gap-5">
            {WORKFLOW_STEPS.map((w, idx) => (
              <motion.div
                key={w.step}
                initial={{ opacity: 0, y: 18 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ delay: idx * 0.08 }}
                className="re-card p-6 relative"
              >
                <div className="font-editorial text-4xl text-[#C8794B] font-semibold">{w.step}</div>
                <h3 className="text-base font-semibold text-[#102B20] mt-2">{w.title}</h3>
                <p className="text-xs text-[#5C635C] mt-2 leading-relaxed">{w.text}</p>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* 4 & 5. AI Capabilities & Damage Classification Showcase */}
      <section id="capabilities" className="max-w-7xl mx-auto px-5 md:px-10 py-20">
        <div className="flex flex-col md:flex-row md:items-end justify-between gap-4 mb-10">
          <div>
            <div className="text-[11px] uppercase tracking-[0.22em] text-[#C8794B] font-semibold">Defect Taxonomy</div>
            <h2 className="font-editorial text-4xl md:text-5xl font-semibold text-[#102B20] mt-2">
              Ten configurable road defect classes.
            </h2>
          </div>
          <Link to="/app/detection" className="text-xs font-semibold text-[#102B20] hover:text-[#C8794B] inline-flex items-center gap-1.5">
            Open Detection Studio <ArrowRight className="w-3.5 h-3.5" />
          </Link>
        </div>
        <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {DEFECT_SHOWCASE.map((d) => (
            <div key={d.name} className="re-card p-5 hover:border-[#C8794B]/60 transition-colors">
              <div className="flex items-center justify-between">
                <ScanEye className="w-4 h-4 text-[#17392B]" />
                <span className="text-[10px] font-semibold uppercase tracking-wider px-2 py-0.5 rounded-full bg-[#EAE5D8] text-[#102B20]">
                  {d.weight}
                </span>
              </div>
              <h3 className="text-sm font-semibold text-[#102B20] mt-3">{d.name}</h3>
              <p className="text-xs text-[#5C635C] mt-1.5 leading-relaxed">{d.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* 6 & 9. Role Benefits Dark Editorial Band */}
      <section className="bg-[#102B20] text-[#F5F2E9] py-20">
        <div className="max-w-7xl mx-auto px-5 md:px-10 grid md:grid-cols-3 gap-6">
          {[
            { icon: Eye, title: "Commissioners & Officers", text: "Ward-level health indices, expenditure analytics, and downloadable PDF/CSV/Excel statutory briefings." },
            { icon: ClipboardCheck, title: "Engineers & Field Inspectors", text: "Verify AI detections, submit mobile-friendly field checklists, and lock field-verified repair areas." },
            { icon: TrendingUp, title: "Maintenance & Forecasting", text: "Explainable priority scoring, DBSCAN spatial hotspot clusters, and Random Forest vs XGBoost baselines." },
          ].map((b) => (
            <div key={b.title} className="rounded-2xl bg-[#17392B] border border-[#A8B7A3]/20 p-6">
              <b.icon className="w-6 h-6 text-[#C8794B]" />
              <h3 className="font-editorial text-2xl font-semibold mt-3">{b.title}</h3>
              <p className="text-xs text-[#C7D1C4] mt-2 leading-relaxed">{b.text}</p>
            </div>
          ))}
        </div>
      </section>

      {/* 10. FAQ */}
      <section id="faq" className="max-w-4xl mx-auto px-5 md:px-10 py-20">
        <div className="text-center mb-10">
          <div className="text-[11px] uppercase tracking-[0.22em] text-[#C8794B] font-semibold">Transparency</div>
          <h2 className="font-editorial text-4xl font-semibold text-[#102B20] mt-2">Frequently Asked Questions</h2>
        </div>
        <div className="space-y-3">
          {FAQS.map((f, i) => (
            <div key={f.q} className="re-card overflow-hidden">
              <button
                onClick={() => setOpenFaq(openFaq === i ? null : i)}
                className="w-full flex items-center justify-between px-5 py-4 text-left text-sm font-semibold text-[#102B20]"
              >
                {f.q}
                <ChevronDown className={`w-4 h-4 text-[#C8794B] transition-transform ${openFaq === i ? "rotate-180" : ""}`} />
              </button>
              {openFaq === i && (
                <div className="px-5 pb-4 text-xs text-[#5C635C] leading-relaxed border-t border-[#EEE9DC] pt-3">
                  {f.a}
                </div>
              )}
            </div>
          ))}
        </div>
      </section>

      {/* 11. Final CTA */}
      <section className="max-w-7xl mx-auto px-5 md:px-10 pb-20">
        <div className="rounded-3xl bg-[#102B20] text-[#F5F2E9] p-10 md:p-14 flex flex-col md:flex-row items-start md:items-center justify-between gap-6 border border-[#C8794B]/30">
          <div>
            <h2 className="font-editorial text-4xl md:text-5xl font-semibold">See Every Road. Predict Every Risk.</h2>
            <p className="text-sm text-[#A8B7A3] mt-2 max-w-xl">
              Explore the live RoadEye municipal console, run OpenCV road damage detection, or submit a citizen report.
            </p>
          </div>
          <div className="flex flex-wrap gap-3">
            <Link to="/app" className="px-6 py-3 rounded-full bg-[#C8794B] hover:bg-[#B76D45] text-white text-sm font-semibold">
              Get Started
            </Link>
            <Link to="/track" className="px-6 py-3 rounded-full border border-[#F5F2E9]/35 text-sm font-semibold hover:bg-[#F5F2E9]/10">
              Track a Complaint
            </Link>
          </div>
        </div>
      </section>

      {/* 12. Footer */}
      <footer className="bg-[#0B1E16] text-[#A8B7A3] border-t border-[#1D4031]">
        <div className="max-w-7xl mx-auto px-5 md:px-10 py-10 flex flex-col md:flex-row items-center justify-between gap-4 text-xs">
          <BrandLogo light />
          <div className="flex flex-wrap gap-5">
            <Link to="/report" className="hover:text-[#F5F2E9] inline-flex items-center gap-1"><MapPin className="w-3.5 h-3.5" /> Public Reporting</Link>
            <Link to="/track" className="hover:text-[#F5F2E9] inline-flex items-center gap-1"><Wrench className="w-3.5 h-3.5" /> Status Tracker</Link>
            <Link to="/login" className="hover:text-[#F5F2E9]">Staff Sign In</Link>
          </div>
          <div>© 2026 RoadEye Platform • MIT Licensed Open Architecture</div>
        </div>
      </footer>
    </div>
  );
};
