import React, { createContext, useContext, useEffect, useMemo, useState } from "react";
import apiClient from "../api/client";
import { getErrorMessage } from "../api/getErrorMessage";
import { EXERCISES as LOCAL_EXERCISES } from "../data/exercises";
import { INITIAL_NOTIFICATIONS } from "../data/mockNotifications";
import { formatDuration, formatDate, formatDayLabel, formatFileSize } from "../utils/format";

const AppDataContext = createContext(null);

function mapSessionToReport(item, exerciseNameById) {
  return {
    id: item.id,
    exerciseId: item.exercise_id,
    exercise: exerciseNameById[item.exercise_id] || `Exercise #${item.exercise_id}`,
    score: Math.round(item.score || 0),
    duration: formatDuration(item.duration_seconds),
    reps: item.total_reps,
    date: formatDate(new Date(item.started_at)),
    rawDate: item.started_at,
  };
}

function mapUploadToDisplay(item, exerciseNameById) {
  return {
    id: item.session_id,
    exerciseId: item.exercise_id,
    name: item.filename,
    exercise:
      exerciseNameById[item.exercise_id] ||
      `Exercise #${item.exercise_id}`,
    size: "",
    status: item.analysis_status,
    date: formatDate(new Date(item.uploaded_at)),
    rawDate: item.uploaded_at,

    // AI results
    score: item.score,
    reps: item.total_reps ?? 0,
    correctReps: item.correct_reps ?? 0,
    incorrectReps: item.incorrect_reps ?? 0,
    feedback: item.feedback ?? "",
  };
}

export function AppDataProvider({ children }) {
  const [exercises, setExercises] = useState(LOCAL_EXERCISES); // merged with real dbId once loaded
  const [reports, setReports] = useState([]);
  const [uploads, setUploads] = useState([]);
  const [summary, setSummary] = useState(null);
  const [notifications, setNotifications] = useState(INITIAL_NOTIFICATIONS);
  const [loadingData, setLoadingData] = useState(true);

  const addNotification = ({ type, title, message }) => {
    const newNotification = {
      id: `${Date.now()}-${Math.random().toString(36).slice(2, 7)}`,
      type,
      title,
      message,
      read: false,
      timestamp: Date.now(),
    };
    setNotifications((prev) => [newNotification, ...prev]);
    return newNotification;
  };

  const markNotificationRead = (id) =>
    setNotifications((prev) => prev.map((n) => (n.id === id ? { ...n, read: true } : n)));

  const markAllNotificationsRead = () =>
    setNotifications((prev) => prev.map((n) => ({ ...n, read: true })));

  const clearNotifications = () => setNotifications([]);

  // ---- Load real data from backend ----
  const refreshExercises = async () => {
    try {
      const res = await apiClient.get("/exercises/");
      const byName = {};
      res.data.forEach((ex) => {
        byName[ex.name.toLowerCase()] = ex.id;
      });
      const merged = LOCAL_EXERCISES.map((ex) => ({
        ...ex,
        dbId: byName[ex.name.toLowerCase()] ?? null,
      }));
      setExercises(merged);
    } catch (err) {
      console.error("Could not load exercises:", getErrorMessage(err));
    }
  };

  const refreshReports = async () => {
    try {
      const [historyRes, exercisesRes] = await Promise.all([
        apiClient.get("/reports/history"),
        apiClient.get("/exercises/"),
      ]);
      const exerciseNameById = {};
      exercisesRes.data.forEach((ex) => {
        exerciseNameById[ex.id] = ex.name;
      });
      const mapped = historyRes.data.map((item) => mapSessionToReport(item, exerciseNameById));
      setReports(mapped);
    } catch (err) {
      console.error("Could not load reports:", getErrorMessage(err));
    }
  };

  const refreshSummary = async () => {
    try {
      const res = await apiClient.get("/dashboard/summary");
      setSummary(res.data);
    } catch (err) {
      console.error("Could not load dashboard summary:", getErrorMessage(err));
    }
  };

  const refreshUploads = async () => {
    try {
      const [uploadsRes, exercisesRes] = await Promise.all([
        apiClient.get("/upload/"),
        apiClient.get("/exercises/"),
      ]);
      const exerciseNameById = {};
      exercisesRes.data.forEach((ex) => {
        exerciseNameById[ex.id] = ex.name;
      });
      const mapped = uploadsRes.data.map((item) => mapUploadToDisplay(item, exerciseNameById));
      setUploads(mapped);
    } catch (err) {
      console.error("Could not load uploads:", getErrorMessage(err));
    }
  };

  useEffect(() => {
    const loadAll = async () => {
      setLoadingData(true);
      await Promise.all([refreshExercises(), refreshReports(), refreshSummary(), refreshUploads()]);
      setLoadingData(false);
    };
    loadAll();
  }, []);

  // ---- Session lifecycle ----
  const startSession = async (exercise) => {
    if (!exercise?.dbId) {
      throw new Error(`No backend exercise found matching "${exercise?.name}".`);
    }
    const res = await apiClient.post("/exercise-sessions/", { exercise_id: exercise.dbId });
    return res.data;
  };

  const finishSession = async (sessionId, exercise, result) => {
    const isTimeBased = exercise.type === "time";
    const correctReps = isTimeBased ? 0 : Math.round(result.count * (result.score / 100));
    const incorrectReps = isTimeBased ? 0 : Math.max(0, result.count - correctReps);

    const payload = {
      ended_at: new Date().toISOString(),
      duration_seconds: isTimeBased ? result.count : Math.round(result.count * 2.2),
      total_reps: isTimeBased ? 0 : result.count,
      correct_reps: correctReps,
      incorrect_reps: incorrectReps,
      score: result.score,
      calories_burned: Math.round((isTimeBased ? result.count : result.count * 2.2) * 0.08 * 10) / 10,
      status: "completed",
    };

    const res = await apiClient.put(`/exercise-sessions/${sessionId}`, payload);

    await Promise.all([refreshReports(), refreshSummary()]);

    addNotification({
      type: "session",
      title: "Session complete",
      message: `${exercise.name} session logged — ${result.score}% form score.`,
    });

    return res.data;
  };

  const deleteReport = async (id) => {
    try {
      await apiClient.delete(`/exercise-sessions/${id}`);
      setReports((prev) => prev.filter((r) => r.id !== id));
    } catch (err) {
      console.error("Could not delete report:", getErrorMessage(err));
    }
  };

  // ---- Uploads (real backend) ----
  const uploadVideo = async (exercise, file) => {
    if (!exercise?.dbId) {
      throw new Error(`No backend exercise found matching "${exercise?.name}".`);
    }

    // Step 1: create an exercise session first
    const sessionRes = await apiClient.post("/exercise-sessions/", { exercise_id: exercise.dbId });
    const sessionId = sessionRes.data.id;

    // Step 2: upload the file against that session
    const formData = new FormData();
    formData.append("file", file);

    const res = await apiClient.post(`/upload/${sessionId}`, formData, {
      headers: { "Content-Type": "multipart/form-data" },
    });

    await refreshUploads();

    addNotification({
      type: "upload",
      title: "Video received",
      message: `${file.name} was uploaded and is queued for analysis.`,
    });

    return res.data;
  };

  const deleteUpload = async (id) => {
    try {
      await apiClient.delete(`/upload/${id}`);
      setUploads((prev) => prev.filter((u) => u.id !== id));
    } catch (err) {
      console.error("Could not delete upload:", getErrorMessage(err));
    }
  };

  // ---- Derived dashboard stats ----
  const dashboardStats = useMemo(() => {
    const byExercise = {};
    reports.forEach((r) => {
      if (!byExercise[r.exercise]) byExercise[r.exercise] = [];
      byExercise[r.exercise].push(r.score);
    });
    const performanceBreakdown = Object.entries(byExercise).map(([label, scores]) => ({
      label,
      score: Math.round(scores.reduce((a, b) => a + b, 0) / scores.length),
    }));

    const sortedByDate = [...reports].sort((a, b) => new Date(a.rawDate) - new Date(b.rawDate));
    const half = Math.floor(sortedByDate.length / 2) || 1;
    const earlier = sortedByDate.slice(0, half);
    const recent = sortedByDate.slice(half);
    const avg = (arr) => (arr.length ? arr.reduce((s, r) => s + r.score, 0) / arr.length : 0);
    const scoreDelta = Math.round(avg(recent) - avg(earlier));
    const scoreTrend = {
      direction: scoreDelta > 0 ? "up" : scoreDelta < 0 ? "down" : "flat",
      label: `${scoreDelta > 0 ? "+" : ""}${scoreDelta}% this week`,
    };

    const now = new Date();
    const weeklySessions = reports.filter((r) => {
      const d = new Date(r.rawDate);
      if (Number.isNaN(d.getTime())) return false;
      return (now - d) / (1000 * 60 * 60 * 24) <= 7;
    }).length;

    const ranked = [...performanceBreakdown].sort((a, b) => b.score - a.score);
    const bestExercise = ranked[0] || null;
    const worstExercise = ranked[ranked.length - 1] || null;

    const dailyMap = {};
    reports.forEach((r) => {
      const label = formatDayLabel(new Date(r.rawDate));
      if (!dailyMap[label]) dailyMap[label] = [];
      dailyMap[label].push(r.score);
    });
    const dayOrder = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];
    const dailyProgress = dayOrder.map((label) => {
      const scores = dailyMap[label] || [];
      return {
        label,
        score: scores.length ? Math.round(scores.reduce((a, b) => a + b, 0) / scores.length) : 0,
      };
    });

    return {
      totalSessions: summary?.total_sessions ?? reports.length,
      averageScore: Math.round(summary?.average_score ?? 0),
      totalTime: formatDuration(summary?.total_duration_seconds ?? 0),
      totalReps: (summary?.total_correct_reps ?? 0) + (summary?.total_incorrect_reps ?? 0),
      performanceBreakdown,
      scoreTrend,
      weeklySessions,
      weeklyGoal: 5,
      bestExercise,
      worstExercise,
      dailyProgress,
    };
  }, [reports, summary]);

  const unreadCount = useMemo(
    () => notifications.filter((n) => !n.read).length,
    [notifications]
  );

  const value = {
    exercises,
    reports,
    uploads,
    dailyProgress: dashboardStats.dailyProgress,
    dashboardStats,
    notifications,
    unreadCount,
    loadingData,
    startSession,
    finishSession,
    deleteReport,
    uploadVideo,
    deleteUpload,
    refreshUploads,
    markNotificationRead,
    markAllNotificationsRead,
    clearNotifications,
  };

  return <AppDataContext.Provider value={value}>{children}</AppDataContext.Provider>;
}

export function useAppData() {
  const ctx = useContext(AppDataContext);
  if (!ctx) throw new Error("useAppData must be used within an AppDataProvider");
  return ctx;
}