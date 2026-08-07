import React, { createContext, useContext, useState, useEffect } from "react";
import apiClient from "../api/client";
import { getToken, setToken, clearToken } from "../api/tokenStorage";
import { getErrorMessage } from "../api/getErrorMessage";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [currentUser, setCurrentUser] = useState(null);
  const [loading, setLoading] = useState(true); // app boot check

  
  useEffect(() => {
    const bootstrap = async () => {
      const token = getToken();
      if (!token) {
        setLoading(false);
        return;
      }
      try {
        const res = await apiClient.get("/auth/profile");
        setCurrentUser(res.data);
      } catch {
        clearToken();
        setCurrentUser(null);
      } finally {
        setLoading(false);
      }
    };
    bootstrap();
  }, []);

  const login = async (email, password) => {
    try {
      const tokenRes = await apiClient.post("/auth/login", { email, password });
      setToken(tokenRes.data.access_token);

      const profileRes = await apiClient.get("/auth/profile");
      setCurrentUser(profileRes.data);

      return { success: true };
    } catch (err) {
      clearToken();
      return { success: false, message: getErrorMessage(err, "Incorrect email or password.") };
    }
  };

  const register = async ({ fullName, username, email, password, confirmPassword }) => {
    try {
      await apiClient.post("/auth/register", {
        full_name: fullName,
        username,
        email,
        password,
        confirm_password: confirmPassword,
      });

      
      return await login(email, password);
    } catch (err) {
      return { success: false, message: getErrorMessage(err, "Registration failed.") };
    }
  };

  const logout = () => {
    clearToken();
    setCurrentUser(null);
  };

  const updateProfile = async (updates) => {
    try {
      const res = await apiClient.put("/auth/profile", {
        full_name: updates.fullName,
        email: updates.email,
        phone: updates.phone,
      });
      setCurrentUser(res.data);
      return { success: true };
    } catch (err) {
      return { success: false, message: getErrorMessage(err, "Could not update profile.") };
    }
  };

  const value = { currentUser, loading, login, register, logout, updateProfile };
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within an AuthProvider");
  return ctx;
}