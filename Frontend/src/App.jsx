import React, { useState, useEffect } from "react";
import { AppDataProvider } from "./context/AppDataContext";
import { AuthProvider, useAuth } from "./context/AuthContext";
import Login from "./pages/Login";
import Register from "./pages/Register";
import ForgotPassword from "./pages/ForgotPassword";
import Dashboard from "./pages/app/Dashboard";
import Reports from "./pages/app/Reports";
import Uploads from "./pages/app/Uploads";
import Profile from "./pages/app/Profile";
import UploadVideo from "./pages/app/UploadVideo";
import StartExercise from "./pages/app/StartExercise";

const APP_PAGES = {
  dashboard: Dashboard,
  "start-exercise": StartExercise,
  reports: Reports,
  uploads: Uploads,
  profile: Profile,
  "upload-video": UploadVideo,
};

const PAGE_STORAGE_KEY = "formsense_current_page";

function AppRouter() {
  const [page, setPage] = useState(() => {
    try {
      return localStorage.getItem(PAGE_STORAGE_KEY) || "login";
    } catch {
      return "login";
    }
  });
  const { currentUser, loading, logout } = useAuth();

  useEffect(() => {
    try {
      localStorage.setItem(PAGE_STORAGE_KEY, page);
    } catch {
      // ignore storage errors (e.g. private browsing)
    }
  }, [page]);

  const handleLogout = () => {
    logout();
    setPage("login");
  };

  if (loading) {
    return null;
  }

  if (!currentUser) {
    if (page === "register") return <Register onNavigate={setPage} />;
    if (page === "forgot-password") return <ForgotPassword onNavigate={setPage} />;
    return <Login onNavigate={setPage} />;
  }

  const user = {
    name: currentUser.full_name,
    role: "Member",
    email: currentUser.email,
    phone: currentUser.phone,
  };

  const AppPage = APP_PAGES[page] || Dashboard;
  return <AppPage onNavigate={setPage} onLogout={handleLogout} user={user} />;
}

export default function App() {
  return (
    <AuthProvider>
      <AppDataProvider>
        <AppRouter />
      </AppDataProvider>
    </AuthProvider>
  );
}