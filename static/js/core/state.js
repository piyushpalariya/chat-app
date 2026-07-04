export let token = localStorage.getItem("token");
export let currentUser = null;
export let currentRoom = null;
export let socket = null;
export let reconnectTimer = null;
export let isLogin = true;
export let typingTimer = null;

export const setToken = (v) => (token = v);
export const setCurrentUser = (v) => (currentUser = v);
export const setCurrentRoom = (v) => (currentRoom = v);
export const setSocket = (v) => (socket = v);
export const setReconnectTimer = (v) => (reconnectTimer = v);
export const setIsLogin = (v) => (isLogin = v);
export const setTypingTimer = (v) => (typingTimer = v);
