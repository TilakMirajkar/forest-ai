import { useEffect, useState } from "react";
import { api } from "../api/client";
import type { Entry } from "../api/types";

export default function Entries() {
  const [entries, setEntries] = useState<Entry[] | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api<Entry[]>("/entries?limit=50")
      .then(setEntries)
      .catch((e: Error) => setError(e.message));
  }, []);

  if (error) return <p className="mt-20 text-center text-red-700">{error}</p>;
  if (!entries) return <p className="mt-20 text-center opacity-60">Loading your pages…</p>;
  if (entries.length === 0)
    return <p className="mt-20 text-center opacity-60">No pages yet. Start on the Write tab.</p>;

  return (
    <ul className="space-y-4">
      {entries.map((e) => (
        <li key={e.id} className="rounded-2xl bg-white/60 p-5 shadow-sm">
          <div className="flex items-center justify-between text-xs opacity-60">
            <span>
              {new Date(e.created_at).toLocaleDateString()}
              {e.page_number ? ` · Page ${e.page_number}` : ""}
            </span>
            {e.mood !== null && <span>Mood {e.mood}/10</span>}
          </div>

          <p className="mt-3 line-clamp-3 font-serif text-lg leading-7">{e.content}</p>

          {e.analysis && (
            <div className="mt-4 space-y-2 border-t border-gold/30 pt-3 text-sm">
              <p className="italic opacity-80">{e.analysis.summary}</p>
              <div className="flex flex-wrap gap-2">
                {e.analysis.emotions.map((x) => (
                  <span key={x} className="rounded-full bg-forest/10 px-2 py-0.5 text-forest">{x}</span>
                ))}
              </div>
              {e.analysis.what_to_change.length > 0 && (
                <p><span className="font-medium">To change:</span> {e.analysis.what_to_change.join(", ")}</p>
              )}
              {e.analysis.what_to_keep.length > 0 && (
                <p><span className="font-medium">To keep:</span> {e.analysis.what_to_keep.join(", ")}</p>
              )}
            </div>
          )}
        </li>
      ))}
    </ul>
  );
}