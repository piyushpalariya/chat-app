import * as state from "../core/state.js";
import { apiFetch } from "../core/api.js";
import * as dom from "../core/dom-cache.js";
import { loadRooms } from "../rooms/room-service.js?v=5";
import { connectWebSocket } from "../socket/connection.js";

function getErrorMessage(detail, fallback) {
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail)) {
    return detail
      .map((item) => item?.msg || item?.message || JSON.stringify(item))
      .join("\n");
  }
  if (detail && typeof detail === "object") {
    return detail.msg || detail.message || JSON.stringify(detail);
  }
  return fallback;
}

function updateAuthUI() {
  dom.authTitle.innerText = state.isLogin
    ? "Welcome to Nexus"
    : "Create Account";
  dom.authButton.innerText = state.isLogin ? "Login" : "Register";
  dom.toggleAuth.innerText = state.isLogin
    ? "Don't have an account? Register"
    : "Already have an account? Login";
}

dom.toggleAuth.onclick = () => {
  state.setIsLogin(!state.isLogin);
  updateAuthUI();
};

dom.authForm.onsubmit = async (event) => {
  event.preventDefault();
  const username = document.getElementById("username").value.trim();
  const password = document.getElementById("password").value;

  try {
    if (state.isLogin) {
      const formData = new FormData();
      formData.append("username", username);
      formData.append("password", password);
      const response = await fetch("/token", {
        method: "POST",
        body: formData,
      });
      if (!response.ok) throw new Error("Login failed");
      const { access_token } = await response.json();
      state.setToken(access_token);
      localStorage.setItem("token", access_token);
      await initApp();
    } else {
      const response = await fetch("/register", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username, password }),
      });
      if (!response.ok) {
        const { detail } = await response.json().catch(() => ({}));
        throw new Error(getErrorMessage(detail, "Registration failed"));
      }
      alert("Registered successfully. Please login.");
      state.setIsLogin(true);
      updateAuthUI();
    }
  } catch (error) {
    alert(error.message);
  }
};

dom.settingsLogoutBtn.onclick = () => {
  state.setToken(null);
  localStorage.clear();
  state.socket?.close();
  location.reload();
};

export async function initApp() {
  try {
    const meResponse = await apiFetch("/me");
    const user = await meResponse.json();
    state.setCurrentUser(user);
    localStorage.setItem("user", JSON.stringify(user));
    dom.authOverlay.style.opacity = "0";
    setTimeout(() => (dom.authOverlay.style.display = "none"), 500);
    await loadRooms();
    connectWebSocket();
  } catch (error) {
    if (error.message === "Session expired") localStorage.clear();
    alert(error.message);
  }
}
