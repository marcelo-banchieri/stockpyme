import { useEffect, useState } from "react";
import { pedir } from "../api";

const clp = new Intl.NumberFormat("es-CL", {
  style: "currency",
  currency: "CLP",
  maximumFractionDigits: 0,
});

export default function Productos() {
  const [productos, setProductos] = useState([]);
  const [busqueda, setBusqueda] = useState("");
  const [soloBajo, setSoloBajo] = useState(false);
  const [error, setError] = useState("");
  const [cargando, setCargando] = useState(true);

  useEffect(() => {
    pedir("/productos")
      .then(setProductos)
      .catch((err) => setError(err.message))
      .finally(() => setCargando(false));
  }, []);

  const texto = busqueda.toLowerCase();
  const visibles = productos.filter(
    (p) =>
      (p.nombre.toLowerCase().includes(texto) ||
        p.sku.toLowerCase().includes(texto)) &&
      (!soloBajo || p.stock_actual <= p.stock_minimo)
  );

  return (
    <div>
      <h2 className="text-xl font-bold text-slate-800">Productos</h2>

      <div className="mt-4 flex flex-wrap items-center gap-4">
        <input
          type="text"
          placeholder="Buscar por nombre o SKU"
          value={busqueda}
          onChange={(e) => setBusqueda(e.target.value)}
          className="w-72 rounded-lg border border-slate-300 px-3 py-2"
        />
        <label className="flex items-center gap-2 text-sm text-slate-700">
          <input
            type="checkbox"
            checked={soloBajo}
            onChange={(e) => setSoloBajo(e.target.checked)}
          />
          Solo stock bajo
        </label>
      </div>

      {cargando && <p className="mt-6 text-slate-500">Cargando...</p>}
      {error && <p className="mt-6 text-red-600">{error}</p>}

      {!cargando && !error && (
        <div className="mt-6 overflow-hidden rounded-xl bg-white shadow">
          <table className="w-full text-left text-sm">
            <thead className="bg-slate-50 text-slate-600">
              <tr>
                <th className="px-4 py-3">SKU</th>
                <th className="px-4 py-3">Producto</th>
                <th className="px-4 py-3 text-right">Precio</th>
                <th className="px-4 py-3 text-right">Stock</th>
                <th className="px-4 py-3"></th>
              </tr>
            </thead>
            <tbody>
              {visibles.map((p) => (
                <tr key={p.id} className="border-t border-slate-100">
                  <td className="px-4 py-3 text-slate-500">{p.sku}</td>
                  <td className="px-4 py-3 font-medium text-slate-800">
                    {p.nombre}
                  </td>
                  <td className="px-4 py-3 text-right">
                    {clp.format(p.precio_venta)}
                  </td>
                  <td className="px-4 py-3 text-right">{p.stock_actual}</td>
                  <td className="px-4 py-3">
                    {p.stock_actual <= p.stock_minimo && (
                      <span className="rounded-full bg-red-100 px-2 py-1 text-xs font-medium text-red-700">
                        Stock bajo
                      </span>
                    )}
                  </td>
                </tr>
              ))}
              {visibles.length === 0 && (
                <tr>
                  <td colSpan={5} className="px-4 py-6 text-center text-slate-500">
                    No hay productos para mostrar
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}