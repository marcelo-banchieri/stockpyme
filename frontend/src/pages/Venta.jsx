import { useEffect, useState } from "react";
import { pedir } from "../api";

const clp = new Intl.NumberFormat("es-CL", {
  style: "currency",
  currency: "CLP",
  maximumFractionDigits: 0,
});

const METODOS = [
  { valor: "efectivo", etiqueta: "Efectivo" },
  { valor: "debito", etiqueta: "Débito" },
  { valor: "credito", etiqueta: "Crédito" },
  { valor: "transferencia", etiqueta: "Transferencia" },
];

export default function Venta() {
  const [productos, setProductos] = useState([]);
  const [busqueda, setBusqueda] = useState("");
  const [carrito, setCarrito] = useState([]);
  const [metodoPago, setMetodoPago] = useState("efectivo");
  const [mensaje, setMensaje] = useState(null);
  const [enviando, setEnviando] = useState(false);
  const [version, setVersion] = useState(0);

  useEffect(() => {
    pedir("/productos")
      .then(setProductos)
      .catch((err) => setMensaje({ tipo: "error", texto: err.message }));
  }, [version]);

  function agregar(producto) {
    setCarrito((actual) => {
      const existe = actual.find((l) => l.producto.id === producto.id);
      if (!existe) {
        return [...actual, { producto, cantidad: 1 }];
      }
      return actual.map((l) =>
        l.producto.id === producto.id && l.cantidad < producto.stock_actual
          ? { ...l, cantidad: l.cantidad + 1 }
          : l
      );
    });
  }

  function cambiarCantidad(id, cambio) {
    setCarrito((actual) =>
      actual
        .map((l) => {
          if (l.producto.id !== id) return l;
          const nueva = Math.min(l.cantidad + cambio, l.producto.stock_actual);
          return { ...l, cantidad: nueva };
        })
        .filter((l) => l.cantidad > 0)
    );
  }

  async function cobrar() {
    setMensaje(null);
    setEnviando(true);
    try {
      const venta = await pedir("/ventas", {
        metodo: "POST",
        cuerpo: {
          metodo_pago: metodoPago,
          items: carrito.map((l) => ({
            producto_id: l.producto.id,
            cantidad: l.cantidad,
          })),
        },
      });
      setMensaje({
        tipo: "ok",
        texto: `Venta #${venta.id} registrada por ${clp.format(venta.total)}`,
      });
      setCarrito([]);
      setVersion((v) => v + 1);
    } catch (err) {
      setMensaje({ tipo: "error", texto: err.message });
    } finally {
      setEnviando(false);
    }
  }

  const texto = busqueda.toLowerCase();
  const disponibles = productos.filter(
    (p) =>
      p.stock_actual > 0 &&
      (p.nombre.toLowerCase().includes(texto) ||
        p.sku.toLowerCase().includes(texto))
  );
  const total = carrito.reduce(
    (suma, l) => suma + l.producto.precio_venta * l.cantidad,
    0
  );

  return (
    <div>
      <h2 className="text-xl font-bold text-slate-800">Nueva venta</h2>

      {mensaje && (
        <p
          className={`mt-4 rounded-lg px-4 py-3 text-sm ${
            mensaje.tipo === "ok"
              ? "bg-green-100 text-green-800"
              : "bg-red-100 text-red-700"
          }`}
        >
          {mensaje.texto}
        </p>
      )}

      <div className="mt-4 grid gap-6 lg:grid-cols-3">
        <section className="lg:col-span-2">
          <input
            type="text"
            placeholder="Buscar por nombre o SKU"
            value={busqueda}
            onChange={(e) => setBusqueda(e.target.value)}
            className="w-full rounded-lg border border-slate-300 px-3 py-2"
          />
          <div className="mt-4 grid gap-3 sm:grid-cols-2">
            {disponibles.map((p) => (
              <button
                key={p.id}
                onClick={() => agregar(p)}
                className="rounded-xl bg-white p-4 text-left shadow hover:ring-2 hover:ring-blue-500"
              >
                <p className="font-medium text-slate-800">{p.nombre}</p>
                <p className="text-sm text-slate-500">{p.sku}</p>
                <p className="mt-2 flex justify-between text-sm">
                  <span className="font-semibold">{clp.format(p.precio_venta)}</span>
                  <span className="text-slate-500">Stock: {p.stock_actual}</span>
                </p>
              </button>
            ))}
            {disponibles.length === 0 && (
              <p className="text-slate-500">No hay productos disponibles</p>
            )}
          </div>
        </section>

        <aside className="h-fit rounded-xl bg-white p-4 shadow">
          <h3 className="font-semibold text-slate-800">Carrito</h3>

          {carrito.length === 0 && (
            <p className="mt-3 text-sm text-slate-500">
              Toca un producto para agregarlo
            </p>
          )}

          <ul className="mt-3 space-y-3">
            {carrito.map((l) => (
              <li key={l.producto.id} className="flex items-center justify-between gap-2">
                <div>
                  <p className="text-sm font-medium text-slate-800">
                    {l.producto.nombre}
                  </p>
                  <p className="text-xs text-slate-500">
                    {clp.format(l.producto.precio_venta * l.cantidad)}
                  </p>
                </div>
                <div className="flex items-center gap-2">
                  <button
                    onClick={() => cambiarCantidad(l.producto.id, -1)}
                    className="h-7 w-7 rounded bg-slate-200 hover:bg-slate-300"
                  >
                    -
                  </button>
                  <span className="w-6 text-center text-sm">{l.cantidad}</span>
                  <button
                    onClick={() => cambiarCantidad(l.producto.id, 1)}
                    className="h-7 w-7 rounded bg-slate-200 hover:bg-slate-300"
                  >
                    +
                  </button>
                </div>
              </li>
            ))}
          </ul>

          <div className="mt-4 border-t border-slate-200 pt-4">
            <label className="block text-sm font-medium text-slate-700">
              Método de pago
            </label>
            <select
              value={metodoPago}
              onChange={(e) => setMetodoPago(e.target.value)}
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2"
            >
              {METODOS.map((m) => (
                <option key={m.valor} value={m.valor}>
                  {m.etiqueta}
                </option>
              ))}
            </select>

            <p className="mt-4 flex justify-between text-lg font-bold text-slate-800">
              <span>Total</span>
              <span>{clp.format(total)}</span>
            </p>

            <button
              onClick={cobrar}
              disabled={carrito.length === 0 || enviando}
              className="mt-4 w-full rounded-lg bg-blue-600 py-2 font-medium text-white hover:bg-blue-700 disabled:opacity-50"
            >
              {enviando ? "Cobrando..." : "Cobrar"}
            </button>
          </div>
        </aside>
      </div>
    </div>
  );
}