import { createContext, useContext, useState } from "react";

const AuthContext = createContext(null);

const API_URL = import.meta.env.VITE_API_BASE_URL;

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(null);
  const [usage, setUsage] = useState(null);
  const [usageLoading, setUsageLoading] = useState(false);

  // Fetch current user's translation usage
  async function getUsage(authToken = token) {
    if (!authToken) {
      throw new Error("You are not logged in.");
    }

    setUsageLoading(true);

    try {
      const response = await fetch(`${API_URL}/auth/usage`, {
        headers: {
          Authorization: `Bearer ${authToken}`,
        },
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Unable to fetch usage.");
      }

      setUsage(data);
      return data;
    } finally {
      setUsageLoading(false);
    }
  }

  // Login
  async function login(email, password) {
    const response = await fetch(`${API_URL}/auth/login`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ email, password }),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Login failed.");
    }

    setToken(data.access_token);
    setUser(data.user);

    // Load usage after login.
    try {
      await getUsage(data.access_token);
    } catch (error) {
      console.error("Usage loading failed:", error);
      setUsage(null);
    }

    return data;
  }

  // Registration
  async function register(name, email, password) {
    const response = await fetch(`${API_URL}/auth/register`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ name, email, password }),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Registration failed.");
    }

    // Automatically log in after registration.
    await login(email, password);

    return data;
  }

  // Logout
  function logout() {
    setUser(null);
    setToken(null);
    setUsage(null);
  }

  // Get current user's profile
  async function getProfile() {
    if (!token) {
      throw new Error("You are not logged in.");
    }

    const response = await fetch(`${API_URL}/auth/me`, {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    });

    const data = await response.json();

    if (!response.ok) {
      logout();
      throw new Error(data.detail || "Unable to fetch profile.");
    }

    setUser(data);
    return data;
  }

  return (
    <AuthContext.Provider
      value={{
        user,
        token,
        usage,
        usageLoading,
        login,
        register,
        logout,
        getProfile,
        getUsage,
        isAuthenticated: Boolean(token),
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);

  if (!context) {
    throw new Error("useAuth must be used inside AuthProvider.");
  }

  return context;
}