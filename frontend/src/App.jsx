import { useEffect, useState } from "react";
import Login from "./pages/Login";
import Productos from "./pages/Productos";
import Venta from "./pages/Venta";
import Reportes from "./pages/Reportes";
import { getToken, borrarToken, pedir } from "./api";

function App() {
  const [conSesion, setConSesion] = useState(Boolean(getToken()));
  const [usuario, setUsuario] = useState(null);
  const [pagina, setPagina] = useState("venta");

  useEffect(() => {
    if (!conSesion) return;
    pedir("/auth/me")
      .then(setUsuario)
      .catch(() => {});
  }, [conSesion]);

  function cerrarSesion() {
    borrarToken();
    setUsuario(null);
    setPagina("venta");
    setConSesion(false);
  }

  if (!conSesion) {
    return <Login alIniciarSesion={() => setConSesion(true)} />;
  }

  const paginas = [
    { id: "venta", etiqueta: "Venta" },
    { id: "productos", etiqueta: "Productos" },
  ];
  if (usuario?.rol === "admin") {
    paginas.push({ id: "reportes", etiqueta: "Reportes" });
  }

  return (
    <div className="min-h-screen bg-slate-100">
      <header className="flex items-center justify-between bg-white px-8 py-4 shadow">
        <div className="flex items-center gap-8">
          <h1 className="text-xl font-bold text-slate-800">StockPyme</h1>
          <nav className="flex gap-2">
            {paginas.map((p) => (
              <button
                key={p.id}
                onClick={() => setPagina(p.id)}
                className={`rounded-lg px-3 py-1 text-sm font-medium ${
                  pagina === p.id
                    ? "bg-blue-600 text-white"
                    : "text-slate-600 hover:bg-slate-100"
                }`}
              >
                {p.etiqueta}
              </button>
            ))}
          </nav>
        </div>
        <div className="flex items-center gap-4">
          {usuario && (
            <span className="text-sm text-slate-600">
              {usuario.nombre} · {usuario.rol}
            </span>
          )}
          <button
            onClick={cerrarSesion}
            className="rounded-lg bg-slate-700 px-4 py-2 text-sm text-white hover:bg-slate-800"
          >
            Cerrar sesión
          </button>
        </div>
      </header>
      <main className="mx-auto max-w-5xl p-8">
        {pagina === "venta" && <Venta />}
        {pagina === "productos" && <Productos />}
        {pagina === "reportes" && usuario?.rol === "admin" && <Reportes />}
      </main>
    </div>
  );
}

export default App;