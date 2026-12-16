import axios from "axios";

export const getApiErrorMessage = (error, fallback) => {
  const detail = error?.response?.data?.detail;

  if (typeof detail === "string" && detail.trim()) {
    return detail;
  }

  if (Array.isArray(detail)) {
    const messages = detail
      .map((issue) => {
        if (typeof issue === "string") {
          return issue;
        }

        if (!issue || typeof issue.msg !== "string") {
          return "";
        }

        const field =
          Array.isArray(issue.loc) && issue.loc.length > 0
            ? issue.loc[issue.loc.length - 1]
            : null;
        return `${field ? `${field}: ` : ""}${issue.msg}`;
      })
      .filter(Boolean);

    if (messages.length > 0) {
      return messages.join(" ");
    }
  }

  return fallback;
};

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ||
  "http://127.0.0.1:8000/api/v1";

const api = axios.create({
  baseURL: API_BASE_URL,
});


// ==================================================
// ADD JWT TO EVERY REQUEST
// ==================================================

api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem("medidetect_token");

    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }

    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);


// ==================================================
// HANDLE EXPIRED / INVALID JWT
// ==================================================

api.interceptors.response.use(
  (response) => {
    return response;
  },
  (error) => {

    if (error.response?.status === 401) {

      localStorage.removeItem("medidetect_token");
      localStorage.removeItem("medidetect_user");

      window.location.reload();
    }

    return Promise.reject(error);
  }
);


export default api;