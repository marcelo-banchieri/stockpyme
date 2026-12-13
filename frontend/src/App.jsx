import { useState } from "react";
import Login from "./pages/Login";
import Productos from "./pages/Productos";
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
    <div className="min-h-screen bg-slate-100">
      <header className="flex items-center justify-between bg-white px-8 py-4 shadow">
        <h1 className="text-xl font-bold text-slate-800">StockPyme</h1>
        <button
          onClick={cerrarSesion}
          className="rounded-lg bg-slate-700 px-4 py-2 text-sm text-white hover:bg-slate-800"
        >
          Cerrar sesión
        </button>
      </header>
      <main className="mx-auto max-w-5xl p-8">
        <Productos />
      </main>
    </div>
  );
}

export default App;