import { useEffect, useState } from "react";
import { api } from "../api/client";
import type { TreeState } from "../api/types";
import { Tree } from "../components/Tree";

const STAGE_DAYS = [0, 3, 10, 25, 60];
const NAMES = ["Seed", "Sprout", "Sapling", "Young tree", "Mature tree"];

export default function Garden() {
  const [tree, setTree] = useState<TreeState | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api<TreeState>("/tree").then(setTree).catch((e: Error) => setError(e.message));
  }, []);

  if (error) return <p className="mt-20 text-center text-red-700">{error}</p>;
  if (!tree) return <p className="mt-20 text-center opacity-60">Checking the roots…</p>;

  const next = STAGE_DAYS[tree.stage_index + 1];
  const current = STAGE_DAYS[tree.stage_index];
  const progress = next
    ? Math.min(100, ((tree.days_written - current) / (next - current)) * 100)
    : 100;

  const hint: Record<TreeState["health_label"], string> = {
    thriving: "Your tree is glowing. Keep writing.",
    healthy: "Steady and strong this week.",
    wilting: "A little droopy. Your pages may help it recover.",
    dry: "Dry this week. Be gentle with yourself and keep writing.",
    thirsty: "Your tree is waiting. Write today to water it.",
  };

  return (
    <div className="space-y-6 text-center">
      <h1 className="font-serif text-3xl italic text-forest">Your garden</h1>
      <Tree stageIndex={tree.stage_index} health={tree.health} />

      <div>
        <p className="font-serif text-2xl">{NAMES[tree.stage_index]}</p>
        <p className="mt-1 text-sm capitalize opacity-70">{tree.health_label}</p>
        <p className="mt-3 text-sm opacity-70">{hint[tree.health_label]}</p>
      </div>

      <div className="mx-auto max-w-xs">
        <div className="h-2 w-full overflow-hidden rounded-full bg-forest/15">
          <div
            className="h-full rounded-full bg-forest transition-[width] duration-700 ease-out"
            style={{ width: `${progress}%` }}
          />
        </div>
        <p className="mt-2 text-xs opacity-60">
          {next ? `${tree.days_written} of ${next} writing days to the next stage` : "Fully grown"}
        </p>
      </div>
    </div>
  );
}