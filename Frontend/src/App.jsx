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
import AnalysisDetails from "./pages/app/AnalysisDetails";


const APP_PAGES = {
  dashboard: Dashboard,
  "start-exercise": StartExercise,
  reports: Reports,
  uploads: Uploads,
  profile: Profile,
  "upload-video": UploadVideo,
  "analysis-details": AnalysisDetails,
};


const PAGE_STORAGE_KEY = "formsense_current_page";


function AppRouter() {
  const [page, setPage] = useState(() => {
    try {
      return (
        localStorage.getItem(PAGE_STORAGE_KEY) ||
        "login"
      );
    } catch {
      return "login";
    }
  });


  /*
   * Stores the upload selected from My Uploads.
   *
   * Example:
   * {
   *   id: 20,
   *   score: 95.5,
   *   reps: 1,
   *   correctReps: 1,
   *   incorrectReps: 0,
   *   feedback: "Incomplete repetition"
   * }
   */
  const [selectedAnalysis, setSelectedAnalysis] =
    useState(null);


  const {
    currentUser,
    loading,
    logout,
  } = useAuth();


  /*
   * Save current page.
   */
  useEffect(() => {
    try {
      localStorage.setItem(
        PAGE_STORAGE_KEY,
        page
      );
    } catch {
      // Ignore storage errors.
    }
  }, [page]);


  /*
   * Logout.
   */
  const handleLogout = () => {
    logout();

    setSelectedAnalysis(null);

    setPage("login");
  };


  /*
   * Called when user clicks View
   * from the My Uploads page.
   */
  const handleViewAnalysis = (upload) => {
    console.log(
      "Selected analysis:",
      upload
    );

    setSelectedAnalysis(upload);

    setPage("analysis-details");
  };


  /*
   * Authentication is still loading.
   */
  if (loading) {
    return null;
  }


  /*
   * User is not logged in.
   */
  if (!currentUser) {
    if (page === "register") {
      return (
        <Register
          onNavigate={setPage}
        />
      );
    }

    if (page === "forgot-password") {
      return (
        <ForgotPassword
          onNavigate={setPage}
        />
      );
    }

    return (
      <Login
        onNavigate={setPage}
      />
    );
  }


  /*
   * Logged-in user information.
   */
  const user = {
    name: currentUser.full_name,
    role: "Member",
    email: currentUser.email,
    phone: currentUser.phone,
  };


  /*
   * Special handling for Uploads.
   *
   * We need to give Uploads the
   * onViewAnalysis function.
   */
  if (page === "uploads") {
    return (
      <Uploads
        onNavigate={setPage}
        onLogout={handleLogout}
        user={user}
        onViewAnalysis={handleViewAnalysis}
      />
    );
  }


  /*
   * Special handling for
   * Analysis Details.
   *
   * Give the selected upload to
   * AnalysisDetails.
   */
  if (page === "analysis-details") {
    return (
      <AnalysisDetails
        onNavigate={setPage}
        onLogout={handleLogout}
        user={user}
        analysis={selectedAnalysis}
      />
    );
  }


  /*
   * All other application pages.
   */
  const AppPage =
    APP_PAGES[page] ||
    Dashboard;


  return (
    <AppPage
      onNavigate={setPage}
      onLogout={handleLogout}
      user={user}
    />
  );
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