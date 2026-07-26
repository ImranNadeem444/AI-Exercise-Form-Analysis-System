import React from "react";
import AppShell from "../../components/layout/AppShell";
import StatCard from "../../components/dashboard/StatCard";
import DailyProgressChart from "../../components/dashboard/DailyProgressChart";
import PerformanceBreakdown from "../../components/dashboard/PerformanceBreakdown";
import HeroCard from "../../components/dashboard/HeroCard";
import AIInsightCard from "../../components/dashboard/AIInsightCard";
import RecentActivity from "../../components/dashboard/RecentActivity";
import Button from "../../components/ui/Button";
import Card from "../../components/ui/Card";
import { DashboardIcon, ReportIcon, PlayIcon, UploadCloudIcon } from "../../components/layout/navIcons";
import { useAppData } from "../../context/AppDataContext";

export default function Dashboard({ onNavigate, onLogout, user }) {
  const { dailyProgress, dashboardStats, reports, uploads } = useAppData();
  const {
    totalSessions,
    averageScore,
    totalTime,
    totalReps,
    performanceBreakdown,
    scoreTrend,
    bestExercise,
    worstExercise,
  } = dashboardStats;

  return (
    <AppShell
      active="dashboard"
      onNavigate={onNavigate}
      onLogout={onLogout}
      user={user}
      title="Dashboard"
      subtitle="Welcome back! Here's your progress overview."
      action={
        <Button fullWidth={false} onClick={() => onNavigate("start-exercise")} className="gap-2">
          <PlayIcon className="h-4 w-4" />
          Start Exercise
        </Button>
      }
    >
      <HeroCard name={user?.name} stats={dashboardStats} />

      <div className="mt-6 grid grid-cols-1 gap-5 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard icon={<DashboardIcon className="h-5 w-5" />} label="Total Sessions" value={totalSessions} tint="primary" />
        <StatCard
          icon={<ReportIcon className="h-5 w-5" />}
          label="Average Score"
          value={`${averageScore}%`}
          tint="accent"
          trend={totalSessions ? scoreTrend : undefined}
        />
        <StatCard icon={<PlayIcon className="h-5 w-5" />} label="Total Time" value={totalTime} tint="amber" />
        <StatCard icon={<UploadCloudIcon className="h-5 w-5" />} label="Total Reps" value={totalReps} tint="violet" />
      </div>

      <div className="mt-6 grid grid-cols-1 gap-5 lg:grid-cols-2">
        <Card className="p-6">
          <h3 className="text-base font-bold text-ink">Daily Progress</h3>
          <p className="text-sm text-ink-muted">Score trend over the last 7 days</p>
          <DailyProgressChart data={dailyProgress} />
        </Card>
        <Card className="p-6">
          <h3 className="text-base font-bold text-ink">Overall Performance</h3>
          <p className="text-sm text-ink-muted">Average score by exercise</p>
          <PerformanceBreakdown data={performanceBreakdown} />
        </Card>
      </div>

      <div className="mt-6 grid grid-cols-1 gap-5 lg:grid-cols-2">
        <AIInsightCard
          bestExercise={bestExercise}
          worstExercise={worstExercise}
          scoreTrend={scoreTrend}
          totalSessions={totalSessions}
        />
        <RecentActivity reports={reports} uploads={uploads} />
      </div>
    </AppShell>
  );
}
