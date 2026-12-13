import { useState } from "react";
import Login from "./pages/Login";
import { getToken, borrarToken } from "./api";

function App() {
  const [conSesion, setConSesion] = useState(Boolean(getToken()));

  function cerrarSesion() {
    borrarToken();
    setConSesion(false);
  }

  if (!conSesion) {
    return <Login alIniciarSesion={() => setConSesion(true)} />;
  }

  return (
    <div className="min-h-screen bg-slate-100 p-8">
      <h1 className="text-2xl font-bold text-slate-800">Sesión iniciada</h1>
      <button
        onClick={cerrarSesion}
        className="mt-4 rounded-lg bg-slate-700 px-4 py-2 text-white hover:bg-slate-800"
      >
        Cerrar sesión
      </button>
    </div>
  );
}

export default App;