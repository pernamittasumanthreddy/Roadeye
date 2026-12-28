import React, { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Brain, Play, RotateCcw } from "lucide-react";
import { Badge, LoadingSkeleton, SectionHeader } from "@/components/ui/Primitives";
import { api, extractList } from "@/services/api";
import { humanize } from "@/utilities/cn";

export const ModelStudioPage: React.FC = () => {
  const qc = useQueryClient();
  const [benchMsg, setBenchMsg] = useState("");

  const { data: models, isLoading } = useQuery({
    queryKey: ["ai-models"],
    queryFn: async () => extractList<any>((await api.get("/ai-models/")).data),
  });

  const { data: datasets } = useQuery({
    queryKey: ["datasets"],
    queryFn: async () => extractList<any>((await api.get("/datasets/")).data),
  });

  const activate = useMutation({
    mutationFn: (versionId: string) => api.post(`/model-versions/${versionId}/activate/`),
    onSuccess: () => void qc.invalidateQueries({ queryKey: ["ai-models"] }),
  });

  const benchmark = useMutation({
    mutationFn: (versionId: string) => api.post(`/model-versions/${versionId}/run_baseline_benchmark/`),
    onSuccess: (res) => {
      setBenchMsg(`Benchmark executed (${res.data.comparison.data_source}): recommended ${res.data.comparison.recommended_model}.`);
      void qc.invalidateQueries({ queryKey: ["ai-models"] });
    },
  });

  if (isLoading) return <LoadingSkeleton rows={5} />;

  return (
    <div className="space-y-6">
      <SectionHeader
        eyebrow="Module 12"
        title="AI Model Management Studio"
        subtitle="Model registry, version lifecycle, datasets, real CPU baseline benchmarks, activation, and rollback controls."
      />

      {benchMsg && (
        <div className="p-3.5 rounded-xl bg-[#102B20] text-[#F5F2E9] text-xs">{benchMsg}</div>
      )}

      <div className="space-y-4">
        {models?.map((m: any) => (
          <div key={m.id} className="re-card p-5 space-y-4">
            <div className="flex flex-wrap items-start justify-between gap-2">
              <div>
                <div className="flex items-center gap-2">
                  <Brain className="w-5 h-5 text-[#C8794B]" />
                  <h2 className="font-editorial text-2xl font-semibold">{m.name}</h2>
                  <Badge variant="sage">{humanize(m.task_type)}</Badge>
                </div>
                <p className="text-xs text-[#5C635C] mt-1">{m.description}</p>
              </div>
              <span className="text-[11px] font-mono text-[#6F766F]">{m.framework}</span>
            </div>

            <div className="space-y-2">
              {(m.versions || []).map((v: any) => (
                <div key={v.id} className="p-3.5 rounded-xl bg-[#FAF8F2] dark:bg-[#102B20] border border-[var(--re-border)] flex flex-wrap items-center justify-between gap-3 text-xs">
                  <div>
                    <div className="flex items-center gap-2">
                      <span className="font-mono font-bold">{v.version_tag}</span>
                      <Badge variant={v.status === "active" ? "low" : v.status === "draft" ? "neutral" : "high"}>{humanize(v.status)}</Badge>
                    </div>
                    <div className="text-[11px] text-[#6F766F] mt-0.5">{v.notes}</div>
                    {(v.evaluations || []).slice(0, 1).map((ev: any) => (
                      <div key={ev.id} className="mt-1.5 flex flex-wrap gap-3 text-[11px]">
                        <span>Dataset: <strong>{ev.dataset_label}</strong></span>
                        {ev.mae != null && <span>MAE: <strong>{ev.mae}</strong></span>}
                        {ev.rmse != null && <span>RMSE: <strong>{ev.rmse}</strong></span>}
                        {ev.r2_score != null && <span>R²: <strong>{ev.r2_score}</strong></span>}
                      </div>
                    ))}
                  </div>
                  <div className="flex gap-2">
                    {m.task_type === "prediction" && (
                      <button
                        onClick={() => benchmark.mutate(v.id)}
                        disabled={benchmark.isPending}
                        className="px-3 py-1.5 rounded-full bg-[#C8794B] text-white text-[11px] font-semibold inline-flex items-center gap-1"
                      >
                        <Play className="w-3 h-3" /> Run Benchmark
                      </button>
                    )}
                    {v.status !== "active" && (
                      <button
                        onClick={() => activate.mutate(v.id)}
                        className="px-3 py-1.5 rounded-full border border-[#102B20] text-[#102B20] dark:text-[#F5F2E9] dark:border-[#A8B7A3] text-[11px] font-semibold inline-flex items-center gap-1"
                      >
                        <RotateCcw className="w-3 h-3" /> Activate
                      </button>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>

      <div className="re-card p-5">
        <h3 className="font-editorial text-2xl font-semibold mb-3">Registered Datasets</h3>
        <div className="grid md:grid-cols-2 gap-3">
          {datasets?.map((ds: any) => (
            <div key={ds.id} className="p-4 rounded-xl bg-[#FAF8F2] dark:bg-[#102B20] border border-[var(--re-border)] text-xs space-y-1">
              <div className="flex items-center justify-between">
                <strong>{ds.name} v{ds.version}</strong>
                {ds.is_synthetic_baseline && <Badge variant="high">Synthetic Baseline</Badge>}
              </div>
              <p className="text-[#5C635C] text-[11px]">{ds.description}</p>
              <div className="text-[11px]">Records: <strong>{ds.annotation_count}</strong> • Images: <strong>{ds.image_count}</strong></div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
