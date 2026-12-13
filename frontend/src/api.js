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

export async function pedir(ruta, { metodo = "GET", cuerpo } = {}) {
  const encabezados = { Authorization: `Bearer ${getToken()}` };
  if (cuerpo) {
    encabezados["Content-Type"] = "application/json";
  }

  let respuesta;
  try {
    respuesta = await fetch(`${API_URL}${ruta}`, {
      method: metodo,
      headers: encabezados,
      body: cuerpo ? JSON.stringify(cuerpo) : undefined,
    });
  } catch {
    throw new Error("No se pudo conectar con el servidor");
  }

  if (respuesta.status === 401) {
    borrarToken();
    window.location.reload();
    throw new Error("La sesión venció");
  }

  if (!respuesta.ok) {
    const datos = await respuesta.json().catch(() => ({}));
    throw new Error(
      typeof datos.detail === "string" ? datos.detail : "Error en la solicitud"
    );
  }

  if (respuesta.status === 204) {
    return null;
  }
  return respuesta.json();
}