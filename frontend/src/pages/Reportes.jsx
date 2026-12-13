import { useEffect, useState } from "react";
import { pedir } from "../api";

const clp = new Intl.NumberFormat("es-CL", {
  style: "currency",
  currency: "CLP",
  maximumFractionDigits: 0,
});

function formatearDia(fecha) {
  if (!fecha) return "";
  return fecha.split("-").reverse().join("/");
}

export default function Reportes() {
  const [diarias, setDiarias] = useState([]);
  const [masVendidos, setMasVendidos] = useState([]);
  const [error, setError] = useState("");
  const [cargando, setCargando] = useState(true);

  useEffect(() => {
    Promise.all([
      pedir("/reportes/ventas-diarias"),
      pedir("/reportes/mas-vendidos"),
    ])
      .then(([datosDiarios, datosProductos]) => {
        setDiarias(datosDiarios);
        setMasVendidos(datosProductos);
      })
      .catch((err) => setError(err.message))
      .finally(() => setCargando(false));
  }, []);

  const maximo = Math.max(1, ...masVendidos.map((p) => p.unidades));

  if (cargando) return <p className="text-slate-500">Cargando...</p>;
  if (error) return <p className="text-red-600">{error}</p>;

  return (
    <div className="space-y-8">
      <h2 className="text-xl font-bold text-slate-800">Reportes</h2>

      <section>
        <h3 className="mb-3 font-semibold text-slate-700">Ventas por día</h3>
        <div className="overflow-hidden rounded-xl bg-white shadow">
          <table className="w-full text-left text-sm">
            <thead className="bg-slate-50 text-slate-600">
              <tr>
                <th className="px-4 py-3">Día</th>
                <th className="px-4 py-3 text-right">Ventas</th>
                <th className="px-4 py-3 text-right">Total</th>
              </tr>
            </thead>
            <tbody>
              {diarias.map((d) => (
                <tr key={d.fecha} className="border-t border-slate-100">
                  <td className="px-4 py-3">{formatearDia(d.fecha)}</td>
                  <td className="px-4 py-3 text-right">{d.cantidad_ventas}</td>
                  <td className="px-4 py-3 text-right font-medium">
                    {clp.format(d.total)}
                  </td>
                </tr>
              ))}
              {diarias.length === 0 && (
                <tr>
                  <td colSpan={3} className="px-4 py-6 text-center text-slate-500">
                    Todavía no hay ventas
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </section>

      <section>
        <h3 className="mb-3 font-semibold text-slate-700">Productos más vendidos</h3>
        <div className="space-y-3 rounded-xl bg-white p-4 shadow">
          {masVendidos.map((p) => (
            <div key={p.sku}>
              <div className="flex justify-between text-sm">
                <span className="font-medium text-slate-800">{p.nombre}</span>
                <span className="text-slate-500">
                  {p.unidades} unidades · {clp.format(p.ingresos)}
                </span>
              </div>
              <div className="mt-1 h-2 rounded-full bg-slate-100">
                <div
                  className="h-2 rounded-full bg-blue-600"
                  style={{ width: `${(p.unidades / maximo) * 100}%` }}
                />
              </div>
            </div>
          ))}
          {masVendidos.length === 0 && (
            <p className="text-center text-slate-500">Todavía no hay ventas</p>
          )}
        </div>
      </section>
    </div>
  );
}