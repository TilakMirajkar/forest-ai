import { useEffect, useState } from "react";
import { api } from "../api/client";
import type { WeeklyReport } from "../api/types";

export default function Week() {
  const [report, setReport] = useState<WeeklyReport | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api<WeeklyReport>("/insights/weekly-report")
      .then(setReport)
      .catch((e: Error) => setError(e.message));
  }, []);

  if (error) return <p className="mt-20 text-center text-red-700">{error}</p>;
  if (!report) return <p className="mt-20 text-center opacity-60">Reading the week…</p>;

  const s = report.stats;
  const change = s.change_vs_previous_week;

  return (
    <div className="space-y-5">
      <h1 className="font-serif text-3xl italic text-forest">This week</h1>

      <div className="grid grid-cols-2 gap-3">
        <Stat label="Average mood" value={s.average_mood !== null ? `${s.average_mood}/10` : "–"} />
        <Stat
          label="vs last week"
          value={change === null ? "–" : `${change > 0 ? "+" : ""}${change}`}
        />
        <Stat label="Pages written" value={String(s.entry_count)} />
        <Stat label="Active days" value={String(s.active_days)} />
      </div>

      {report.narrative && (
        <p className="rounded-2xl bg-white/60 p-5 font-serif text-lg leading-7">{report.narrative}</p>
      )}

      {s.top_topics.length > 0 && (
        <Section title="On your mind">{s.top_topics.join(" · ")}</Section>
      )}
      {s.things_to_keep.length > 0 && (
        <Section title="Keep doing">
          <ul className="list-disc pl-5">{s.things_to_keep.map((x) => <li key={x}>{x}</li>)}</ul>
        </Section>
      )}
      {s.suggestions_to_change.length > 0 && (
        <Section title="Try changing">
          <ul className="list-disc pl-5">{s.suggestions_to_change.map((x) => <li key={x}>{x}</li>)}</ul>
        </Section>
      )}
    </div>
  );
}

function Stat({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-2xl bg-white/60 p-4">
      <p className="text-xs uppercase tracking-wide opacity-60">{label}</p>
      <p className="mt-1 font-serif text-2xl">{value}</p>
    </div>
  );
}

function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <div>
      <h2 className="mb-2 font-medium text-forest">{title}</h2>
      <div className="text-sm leading-6">{children}</div>
    </div>
  );
}