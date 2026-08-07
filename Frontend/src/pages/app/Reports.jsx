import React, { useMemo, useState } from "react";
import AppShell from "../../components/layout/AppShell";
import Card from "../../components/ui/Card";
import Button from "../../components/ui/Button";
import Badge from "../../components/ui/Badge";
import Input from "../../components/ui/Input";
import EmptyState from "../../components/ui/EmptyState";
import { ReportIcon, PlayIcon } from "../../components/layout/navIcons";
import { EyeIcon, TrashIcon, CalendarIcon, SearchIcon, ChevronDownIcon } from "../../components/icons";
import { useAppData } from "../../context/AppDataContext";

function scoreTint(score) {
  if (score >= 85) return "accent";
  if (score >= 65) return "amber";
  return "rose";
}

const SORT_OPTIONS = [
  { key: "date", label: "Date (newest)" },
  { key: "score", label: "Score (highest)" },
  { key: "exercise", label: "Exercise (A–Z)" },
];

export default function Reports({ onNavigate, onLogout, user }) {
  const { reports, deleteReport } = useAppData();
  const [query, setQuery] = useState("");
  const [sortKey, setSortKey] = useState("date");

  const handleDelete = (id) => deleteReport(id);

  const visibleReports = useMemo(() => {
    const filtered = query.trim()
      ? reports.filter((r) => r.exercise.toLowerCase().includes(query.trim().toLowerCase()))
      : reports;

    const sorted = [...filtered];
    if (sortKey === "score") sorted.sort((a, b) => b.score - a.score);
    else if (sortKey === "exercise") sorted.sort((a, b) => a.exercise.localeCompare(b.exercise));
    else sorted.sort((a, b) => new Date(b.date) - new Date(a.date));
    return sorted;
  }, [reports, query, sortKey]);

  return (
    <AppShell
      active="reports"
      onNavigate={onNavigate}
      onLogout={onLogout}
      user={user}
      title="My Reports"
      subtitle="View all your exercise session reports."
      action={
        <Button fullWidth={false} onClick={() => onNavigate("start-exercise")} className="gap-2">
          <PlayIcon className="h-4 w-4" />
          Start Exercise
        </Button>
      }
    >
      {reports.length === 0 ? (
        <EmptyState
          icon={<ReportIcon className="h-6 w-6" />}
          title="No reports yet"
          description="Complete an exercise session and your form analysis reports will show up here."
          actionLabel="Start Exercise"
          onAction={() => onNavigate("start-exercise")}
        />
      ) : (
        <>
          <div className="mb-4 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
            <div className="w-full max-w-xs">
              <Input
                placeholder="Search by exercise"
                icon={<SearchIcon className="h-4 w-4" />}
                value={query}
                onChange={(e) => setQuery(e.target.value)}
              />
            </div>
            <div className="relative w-full sm:w-56">
              <select
                value={sortKey}
                onChange={(e) => setSortKey(e.target.value)}
                aria-label="Sort reports"
                className="w-full appearance-none rounded-xl border border-line bg-white py-3 pl-4 pr-10 text-[15px] text-ink outline-none transition-all duration-200 focus:border-brand-primary focus:ring-4 focus:ring-brand-primary/10"
              >
                {SORT_OPTIONS.map((opt) => (
                  <option key={opt.key} value={opt.key}>
                    Sort: {opt.label}
                  </option>
                ))}
              </select>
              <ChevronDownIcon className="pointer-events-none absolute right-4 top-1/2 h-4 w-4 -translate-y-1/2 text-ink-muted" />
            </div>
          </div>

          {visibleReports.length === 0 ? (
            <Card className="p-8 text-center text-sm text-ink-muted">
              No reports match "{query}".
            </Card>
          ) : (
        <Card className="overflow-hidden p-0">
          <div className="overflow-x-auto">
            <table className="w-full min-w-[640px] text-left">
              <thead>
                <tr className="border-b border-line/70 text-xs font-semibold uppercase tracking-wider text-ink-muted">
                  <th className="px-6 py-4">Exercise</th>
                  <th className="px-6 py-4">Score</th>
                  <th className="px-6 py-4">Duration</th>
                  <th className="px-6 py-4">Reps</th>
                  <th className="px-6 py-4">Date</th>
                  <th className="px-6 py-4 text-right">Actions</th>
                </tr>
              </thead>
              <tbody>
                {visibleReports.map((r) => (
                  <tr key={r.id} className="border-b border-line/50 text-sm last:border-0 hover:bg-ink/[0.02]">
                    <td className="px-6 py-4 font-semibold text-ink">{r.exercise}</td>
                    <td className="px-6 py-4">
                      <Badge tint={scoreTint(r.score)}>{r.score}%</Badge>
                    </td>
                    <td className="px-6 py-4 text-ink-muted">{r.duration}</td>
                    <td className="px-6 py-4 text-ink-muted">{r.reps}</td>
                    <td className="px-6 py-4 text-ink-muted">
                      <span className="flex items-center gap-1.5">
                        <CalendarIcon className="h-3.5 w-3.5" />
                        {r.date}
                      </span>
                    </td>
                    <td className="px-6 py-4">
                      <div className="flex items-center justify-end gap-1.5">
                        <button
                          type="button"
                          aria-label={`View report for ${r.exercise}`}
                          className="focus-ring rounded-lg p-2 text-ink-muted transition-colors hover:bg-brand-primary/8 hover:text-brand-primary"
                        >
                          <EyeIcon className="h-4 w-4" />
                        </button>
                        <button
                          type="button"
                          aria-label={`Delete report for ${r.exercise}`}
                          onClick={() => handleDelete(r.id)}
                          className="focus-ring rounded-lg p-2 text-ink-muted transition-colors hover:bg-rose-50 hover:text-rose-500"
                        >
                          <TrashIcon className="h-4 w-4" />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Card>
          )}
        </>
      )}
    </AppShell>
  );
}