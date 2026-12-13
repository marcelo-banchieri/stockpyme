const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

export function getToken() {
  return localStorage.getItem("token");
}

export function borrarToken() {
  localStorage.removeItem("token");
}

export async function login(email, password) {
  const cuerpo = new URLSearchParams({ username: email, password });

  let respuesta;
  try {
    respuesta = await fetch(`${API_URL}/auth/login`, {
      method: "POST",
      body: cuerpo,
    });
  } catch {
    throw new Error("No se pudo conectar con el servidor");
  }

  if (!respuesta.ok) {
    throw new Error("Correo o contraseña incorrectos");
  }

  const datos = await respuesta.json();
  localStorage.setItem("token", datos.access_token);
}