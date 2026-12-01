import { useEffect, useState, type FormEvent } from "react";
import { api, ApiError } from "../api/client";
import type { Journal } from "../api/types";
import { OpenBook } from "../components/OpenBook";

type State = Journal | null | "loading";

export default function Write() {
  const [journal, setJournal] = useState<State>("loading");
  const [loadError, setLoadError] = useState<string | null>(null);
  const [version, setVersion] = useState(0);

  // Bumping the version reloads the journal after a save or a new book.
  const reload = () => setVersion((v) => v + 1);

  useEffect(() => {
    let cancelled = false;

    api<Journal>("/journals/current")
      .then((j) => {
        if (!cancelled) setJournal(j);
      })
      .catch((err: unknown) => {
        if (cancelled) return;
        if (err instanceof ApiError && err.status === 404) setJournal(null);
        else setLoadError("Could not open the shelf");
      });

    return () => {
      cancelled = true;
    };
  }, [version]);

  if (loadError) return <p className="mt-20 text-center text-red-700">{loadError}</p>;
  if (journal === "loading") return <p className="mt-20 text-center opacity-60">Opening the shelf…</p>;
  if (journal === null) return <NewBook onCreated={reload} />;

  return <Writing key={journal.pages_written} journal={journal} onSaved={reload} />;
}

function NewBook({ onCreated }: { onCreated: () => void }) {
  const [name, setName] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const create = async (e: FormEvent) => {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      await api("/journals", { method: "POST", body: JSON.stringify({ name }) });
      onCreated();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong");
    } finally {
      setBusy(false);
    }
  };

  return (
    <form onSubmit={create} className="mx-auto mt-16 max-w-sm space-y-6 text-center">
      <p className="font-serif text-3xl italic text-forest">Name your book</p>
      <p className="text-sm opacity-60">Every book holds 30 pages. Fill it, then start the next.</p>
      <input
        autoFocus required maxLength={80} value={name}
        onChange={(e) => setName(e.target.value)}
        placeholder="e.g. Winter 2026"
        className="w-full rounded-2xl border border-gold/40 bg-white/70 px-4 py-3 text-center font-serif text-xl outline-none focus:border-forest"
      />
      {error && <p className="text-sm text-red-700">{error}</p>}
      <button
        disabled={busy || !name.trim()}
        className="w-full rounded-full bg-forest py-3 text-parchment disabled:opacity-40"
      >
        Open the book
      </button>
    </form>
  );
}

function Writing({ journal, onSaved }: { journal: Journal; onSaved: () => void }) {
  const [text, setText] = useState("");
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const page = journal.pages_written + 1;

  const turnPage = async () => {
    if (!text.trim()) return;
    setSaving(true);
    setError(null);
    try {
      await api("/entries", { method: "POST", body: JSON.stringify({ content: text }) });
      onSaved(); // reloads the journal; the component remounts on the next page
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not save");
      setSaving(false);
    }
  };

  return (
    <div className="mx-auto max-w-md space-y-4 pt-4">
      <p className="text-center text-sm opacity-60">
        {journal.name} · Page {page} of {journal.page_limit}
      </p>

      <OpenBook title={journal.name} initiallyOpen={journal.pages_written > 0}>
        <textarea
          autoFocus
          value={text}
          onChange={(e) => setText(e.target.value)}
          placeholder="Begin writing…"
          className="h-full w-full resize-none bg-transparent font-serif text-lg leading-8 outline-none placeholder:italic placeholder:opacity-40"
        />
      </OpenBook>

      {error && <p className="text-center text-sm text-red-700">{error}</p>}

      <button
        onClick={turnPage}
        disabled={saving || !text.trim()}
        className="w-full rounded-full bg-forest py-3 font-medium text-parchment transition active:scale-[0.98] disabled:opacity-40"
      >
        {saving ? "Reading your page…" : "Turn the page"}
      </button>
    </div>
  );
}