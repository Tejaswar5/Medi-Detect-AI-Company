import axios from "axios";

const API_BASE_URL =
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