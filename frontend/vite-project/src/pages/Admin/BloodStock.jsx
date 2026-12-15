import React, { useCallback, useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import api from "../../services/api";

const formatDate = (value) => {
  if (!value) return "—";

  const date = new Date(`${value}T00:00:00`);
  if (Number.isNaN(date.getTime())) return value;

  return date.toLocaleDateString("en-IN", {
    day: "2-digit",
    month: "short",
    year: "numeric",
  });
};

const getExpiryDays = (expiryDate, today) => {
  if (!expiryDate) return null;

  const date = new Date(`${expiryDate}T00:00:00`);
  if (Number.isNaN(date.getTime())) return null;

  return Math.ceil((date.getTime() - today.getTime()) / (1000 * 60 * 60 * 24));
};

function BloodStock() {
  const navigate = useNavigate();

  const [bloodBags, setBloodBags] = useState([]);
  const [bloodStock, setBloodStock] = useState([]);
  const [transactions, setTransactions] = useState([]);
  const [transfusionHistory, setTransfusionHistory] = useState([]);
  const [discardLoading, setDiscardLoading] = useState(false);
  const [discardSuccess, setDiscardSuccess] = useState("");
  const [discardError, setDiscardError] = useState("");
  const [discardForm, setDiscardForm] = useState({
    barcode: "",
    transaction_type: "discarded",
    reason: "",
  });
  const [stockSummary, setStockSummary] = useState({
    totalStock: 0,
    totalBloodGroups: 8,
    outOfStockGroups: 8,
  });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [addLoading, setAddLoading] = useState(false);
  const [success, setSuccess] = useState("");
  const [formError, setFormError] = useState("");
  const [newStock, setNewStock] = useState({
    blood_group: "",
    quantity: "1",
    collection_date: "",
    expiry_date: "",
  });

  const fetchBloodStock = useCallback(async () => {
    const response = await api.get("/blood-stock/");
    const payload = response.data;

    // The updated API returns { blood_stock: [...], total_stock, ... }.
    // The array fallback keeps this page compatible with the previous response.
    const stockRows = Array.isArray(payload)
      ? payload
      : Array.isArray(payload?.blood_stock)
        ? payload.blood_stock
        : [];

    setBloodStock(stockRows);
    setStockSummary({
      totalStock:
        typeof payload?.total_stock === "number"
          ? payload.total_stock
          : stockRows.reduce((sum, item) => sum + Number(item.quantity || 0), 0),
      totalBloodGroups:
        typeof payload?.total_blood_groups === "number"
          ? payload.total_blood_groups
          : stockRows.length,
      outOfStockGroups:
        typeof payload?.out_of_stock_groups === "number"
          ? payload.out_of_stock_groups
          : stockRows.filter((item) => Number(item.quantity) === 0).length,
    });
  }, []);

  const fetchBloodBags = useCallback(async () => {
    const response = await api.get("/blood-bags/");
    const payload = response.data;

    const bagRows = Array.isArray(payload)
      ? payload
      : Array.isArray(payload?.blood_bags)
        ? payload.blood_bags
        : [];

    setBloodBags(bagRows);
  }, []);

  const fetchTransactions = useCallback(async () => {
    const response = await api.get("/stock-transactions/");
    setTransactions(
      Array.isArray(response.data?.transactions)
        ? response.data.transactions
        : []
    );
  }, []);

  const fetchTransfusionHistory = useCallback(async () => {
    const response = await api.get("/transfusions/admin/history");
    setTransfusionHistory(
      Array.isArray(response.data?.transfusions)
        ? response.data.transfusions
        : []
    );
  }, []);

  const historyRows = useMemo(() => {
    const discardRows = transactions.map((item) => ({
      ...item,
      historyType: "stock",
      historyKey: `stock-${item.id}`,
      dateValue: item.transaction_date,
      actionLabel: item.transaction_type,
      details: item.reason || "—",
      personLabel: item.performed_by || "—",
    }));

    const transfusionRows = transfusionHistory.map((item) => ({
      ...item,
      historyType: "transfusion",
      historyKey: `transfusion-${item.transfusion_id}`,
      dateValue: item.transfusion_date,
      actionLabel: "transfused",
      details: [item.hospital_name, item.physician_name]
        .filter(Boolean)
        .join(" • ") || "—",
      personLabel: item.recipient_name || "—",
    }));

    return [...discardRows, ...transfusionRows].sort((a, b) => {
      const dateA = new Date(a.dateValue || 0).getTime();
      const dateB = new Date(b.dateValue || 0).getTime();
      return dateB - dateA;
    });
  }, [transactions, transfusionHistory]);

  const refreshData = useCallback(async () => {
    setLoading(true);
    setError("");

    const results = await Promise.allSettled([
      fetchBloodStock(),
      fetchBloodBags(),
      fetchTransactions(),
      fetchTransfusionHistory(),

    ]);

    if (results[0].status === "rejected") {
      setError("Unable to load blood stock. Please refresh the page.");
      console.error("Error fetching blood stock:", results[0].reason);
    }

    if (results[1].status === "rejected") {
      setError((current) =>
        current
          ? `${current} Blood bag records could not be loaded.`
          : "Blood bag records could not be loaded."
      );
      console.error("Error fetching blood bags:", results[1].reason);
    }

    if (results[2].status === "rejected") {
      setError((current) =>
        current
          ? `${current} Transaction history could not be loaded.`
          : "Transaction history could not be loaded."
      );
      console.error("Error fetching transactions:", results[2].reason);
    }

    if (results[3].status === "rejected") {
      setError((current) =>
        current
          ? `${current} Transfusion history could not be loaded.`
          : "Transfusion history could not be loaded."
      );
      console.error("Error fetching transfusion history:", results[3].reason);
    }

    setLoading(false);
  }, 
  [fetchBloodStock, 
  fetchBloodBags,
  fetchTransactions, 
  fetchTransfusionHistory]);

  useEffect(() => {
    refreshData();
  }, [refreshData]);

  const handleAddStockChange = (event) => {
    const { name, value } = event.target;
    setNewStock((current) => ({
      ...current,
      [name]: value,
    }));
  };

  const handleAddStock = async (event) => {
    event.preventDefault();
    setFormError("");
    setSuccess("");

    const quantity = Number(newStock.quantity);

    if (!newStock.blood_group || !newStock.collection_date || !newStock.expiry_date) {
      setFormError("Please complete all fields.");
      return;
    }

    if (!Number.isInteger(quantity) || quantity <= 0) {
      setFormError("Quantity must be a positive whole number.");
      return;
    }

    if (newStock.expiry_date <= newStock.collection_date) {
      setFormError("Expiry date must be after the collection date.");
      return;
    }

    const todayString = new Date().toISOString().slice(0, 10);
    if (newStock.collection_date > todayString) {
      setFormError("Collection date cannot be in the future.");
      return;
    }

    if (newStock.expiry_date < todayString) {
      setFormError("An expired blood bag cannot be registered as available.");
      return;
    }

    setAddLoading(true);

    try {
      const response = await api.post("/blood-bags/", {
        blood_group: newStock.blood_group,
        quantity,
        collection_date: newStock.collection_date,
        expiry_date: newStock.expiry_date,
      });

      setSuccess(
        `${response.data.created_count} blood bag(s) registered successfully. Unique barcodes were generated.`
      );

      setNewStock({
        blood_group: "",
        quantity: "1",
        collection_date: "",
        expiry_date: "",
      });

      await refreshData();
    } catch (err) {
      const message =
        err.response?.data?.message ||
        "Unable to add blood stock. Please try again.";
      setFormError(message);
      console.error("Error adding blood stock:", err);
    } finally {
      setAddLoading(false);
    }
  };

  const handleDiscardChange = (event) => {
    const { name, value } = event.target;
    setDiscardForm((current) => ({ ...current, [name]: value }));
  };

  const handleDiscardStock = async (event) => {
    event.preventDefault();
    setDiscardError("");
    setDiscardSuccess("");

    if (!discardForm.barcode || !discardForm.reason.trim()) {
      setDiscardError("Please select a blood bag and enter a reason.");
      return;
    }

    const selectedBag = bloodBags.find(
      (bag) => bag.barcode === discardForm.barcode
    );

    if (!selectedBag || selectedBag.status !== "available" || Number(selectedBag.quantity) <= 0) {
      setDiscardError("Only available blood bags with remaining quantity can be processed.");
      return;
    }

    setDiscardLoading(true);

    try {
      const response = await api.post("/stock-transactions/discard", {
        barcode: discardForm.barcode,
        transaction_type: discardForm.transaction_type,
        reason: discardForm.reason.trim(),
      });

      setDiscardSuccess(
        `${response.data.quantity_removed} unit(s) of ${response.data.blood_group} (${response.data.barcode}) marked ${response.data.transaction_type}.`
      );
      setDiscardForm({
        barcode: "",
        transaction_type: "discarded",
        reason: "",
      });
      await refreshData();
    } catch (err) {
      setDiscardError(
        err.response?.data?.message ||
          "Unable to process this blood bag. Please try again."
      );
      console.error("Error processing blood bag:", err);
    } finally {
      setDiscardLoading(false);
    }
  };

  const today = useMemo(() => {
    const date = new Date();
    date.setHours(0, 0, 0, 0);
    return date;
  }, []);

  const bagExpirySummary = useMemo(() => {
    const activeQuantityBags = bloodBags.filter(
      (bag) => bag.status === "available" && Number(bag.quantity) > 0
    );

    const expired = activeQuantityBags.filter((bag) => {
      const daysLeft = getExpiryDays(bag.expiry_date, today);
      return daysLeft !== null && daysLeft < 0;
    });

    const upcoming = activeQuantityBags.filter((bag) => {
      const daysLeft = getExpiryDays(bag.expiry_date, today);
      return daysLeft !== null && daysLeft >= 0 && daysLeft <= 30;
    });

    return { expired, upcoming };
  }, [bloodBags, today]);

  const statusBadge = (quantity) => {
    if (Number(quantity) <= 0) {
      return (
        <span className="inline-flex rounded-full bg-red-100 px-3 py-1 text-sm font-medium text-red-700">
          Out of Stock
        </span>
      );
    }

    return (
      <span className="inline-flex rounded-full bg-green-100 px-3 py-1 text-sm font-medium text-green-700">
        In Stock
      </span>
    );
  };

  const bagStatusBadge = (bag) => {
    const daysLeft = getExpiryDays(bag.expiry_date, today);

    if (bag.status === "available" && Number(bag.quantity) > 0 && daysLeft !== null && daysLeft < 0) {
      return (
        <span className="inline-flex rounded-full bg-red-3
        
        
        
        
        
        00 px-3 py-1 text-xs font-semibold text-red-700">
          Expired — Do not issue
        </span>
      );
    }

    if (bag.status === "available" && daysLeft !== null && daysLeft <= 30 && daysLeft >= 0) {
      return (
        <span className="inline-flex rounded-full bg-orange-100 px-3 py-1 text-xs font-semibold text-orange-700">
          Expiring soon
        </span>
      );
    }

    const styles = {
      available: "bg-green-100 text-green-700",
      transfused: "bg-blue-100 text-blue-700",
      discarded: "bg-gray-200 text-gray-700",
    };

    return (
      <span
        className={`inline-flex rounded-full px-3 py-1 text-xs font-semibold ${
          styles[bag.status] || "bg-gray-100 text-gray-700"
        }`}
      >
        {bag.status || "Unknown"}
      </span>
    );
  };

  const expiringWithinSevenDays = bagExpirySummary.upcoming.filter((bag) => {
    const daysLeft = getExpiryDays(bag.expiry_date, today);
    return daysLeft !== null && daysLeft <= 7;
  });

  return (
    <div
      className="min-h-screen bg-cover bg-center bg-fixed"
      style={{ backgroundImage: "url('/dashboard-card-bg.png')" }}
    >
      <div className="min-h-screen bg-slate-900/10">
        {/* ================= HEADER ================= */}
        <header className="bg-white/60 backdrop-blur-md border-b border-white/30 px-8 py-4">
          <div className="flex items-center justify-between">

            {/* Logo and title */}
            <div className="flex items-center gap-3">

              <div className="w-24 h-12 flex items-center justify-center overflow-visible">
                <img
                  src="/logo.png"
                  alt="Blood Bank Logo"
                  className="w-64 h-56 object-contain scale-180"
                />
              </div>

              <div>
                <h1 className="text-2xl font-bold text-white">
                  Revia Blood Bank
                </h1>

                <p className="text-white/80 font-medium">
                  Admin Dashboard
                </p>
              </div>

            </div>

            <button
              onClick={() => navigate("/admin")}
              className="px-5 py-2 rounded-lg bg-red-600 text-white font-semibold
                         hover:bg-red-700 transition"
            >
              Back to Dashboard
            </button>

          </div>
        </header>

        <main className="mx-auto max-w-[1500px] px-3 py-4 sm:px-5 sm:py-5">
          {/* PAGE TITLE */}
          <div className="mb-4 flex flex-wrap items-end justify-between gap-2">
            <div>
              <h2 className="text-2xl font-extrabold leading-tight text-white drop-shadow sm:text-3xl">
                Blood Stock Management
              </h2>
              <p className="mt-1 text-sm text-white/90">
                Monitor and manage blood inventory, blood bags and expiry dates.
              </p>
            </div>
            <button
              type="button"
              onClick={refreshData}
              disabled={loading}
              className="rounded-md border border-white/70 bg-red-600 px-3 py-1.5 text-xs font-semibold text-white transition hover:bg-red-700 disabled:opacity-50"
            >
              {loading ? "Refreshing..." : "↻ Refresh"}
            </button>
          </div>

          {error && (
            <div role="alert" className="mb-3 rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-800">
              {error}
            </div>
          )}

          {loading ? (
            <div className="rounded-xl bg-white/90 p-6 text-center text-sm font-semibold text-gray-700 shadow-lg">
              Loading blood stock...
            </div>
          ) : (
            <>
              {/* SUMMARY CARDS */}
              <section className="mb-3 grid grid-cols-2 gap-2.5 xl:grid-cols-4">
                <div className="flex min-h-[88px] items-center gap-3 rounded-xl border border-white/70 bg-white/90 px-3 py-3 shadow-md sm:px-4">
                  <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-full bg-red-200 text-3xl text-red-600">♧</div>
                  <div className="min-w-0">
                    <p className="text-xs font-bold text-gray-800 sm:text-sm">Total Blood Stock</p>
                    <p className="text-2xl font-extrabold leading-tight text-red-700 sm:text-3xl">
                      {stockSummary.totalStock} <span className="text-sm">Units</span>
                    </p>
                    <p className="text-[11px] text-gray-600">Total available units</p>
                  </div>
                </div>

                <div className="flex min-h-[88px] items-center gap-3 rounded-xl border border-white/70 bg-white/90 px-3 py-3 shadow-md sm:px-4">
                  <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-full bg-blue-200 text-2xl text-blue-600">▱</div>
                  <div>
                    <p className="text-xs font-bold text-gray-800 sm:text-sm">Blood Groups</p>
                    <p className="text-2xl font-extrabold leading-tight text-blue-800 sm:text-3xl">
                      {stockSummary.totalBloodGroups}
                    </p>
                    <p className="text-[11px] text-gray-600">A+, A−, B+, B−, AB+, AB−, O+, O−</p>
                  </div>
                </div>

                <div className="flex min-h-[88px] items-center gap-3 rounded-xl border border-white/70 bg-white/90 px-3 py-3 shadow-md sm:px-4">
                  <div className="flex h-14 w-14 shrink-0 items-center justify-center rounded-full bg-amber-200 text-3xl text-amber-600">⚠</div>
                  <div>
                    <p className="text-xs font-bold text-gray-800 sm:text-sm">Out of Stock Groups</p>
                    <p className="text-2xl font-extrabold leading-tight text-red-800 sm:text-3xl">
                      {stockSummary.outOfStockGroups}
                    </p>
                    <p className="text-[11px] text-gray-600">
                      {bloodStock.filter((item) => Number(item.quantity) <= 0).map((item) => item.blood_group).join(", ") || "None"}
                    </p>
                  </div>
                </div>

                <div className="flex min-h-[88px] items-center gap-3 rounded-xl border border-white/70 bg-white/90 px-3 py-3 shadow-md sm:px-4">
                  <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-full bg-purple-300 text-2xl text-purple-700">▣</div>
                  <div>
                    <p className="text-xs font-bold text-gray-800 sm:text-sm">Expiring Soon</p>
                    <p className="text-2xl font-extrabold leading-tight text-purple-900 sm:text-3xl">
                      {expiringWithinSevenDays.length} Blood Bags
                    </p>
                    <p className="text-[11px] text-gray-600">Within next 7 days</p>
                  </div>
                </div>
              </section>

              {/* BLOOD GROUP STOCK OVERVIEW */}
              <section className="mb-3 overflow-hidden rounded-xl border border-white/70 bg-white/95 shadow-md">
                <div className="flex items-center gap-2 px-4 pb-2 pt-3">
                  <span className="text-lg text-red-800">▤</span>
                  <h3 className="text-base font-extrabold text-red-950 sm:text-lg">Blood Group Stock Overview</h3>
                </div>
                <div className="overflow-x-auto px-3 pb-3">
                  <table className="w-full min-w-[650px] border-collapse text-center text-xs sm:text-sm">
                    <thead className="bg-rose-100 text-red-950">
                      <tr>
                        <th className="px-2 py-1.5 font-extrabold">Blood Group</th>
                        <th className="px-2 py-1.5 font-extrabold">Quantity (Units)</th>
                        <th className="px-2 py-1.5 font-extrabold">Received Date</th>
                        <th className="px-2 py-1.5 font-extrabold">Expiry Date</th>
                        <th className="px-2 py-1.5 font-extrabold">Status</th>
                      </tr>
                    </thead>
                    <tbody>
                      {bloodStock.map((item) => {
                        const groupBags = bloodBags
                          .filter((bag) => bag.blood_group === item.blood_group && bag.status === "available" && Number(bag.quantity) > 0)
                          .sort((a, b) => String(b.collection_date || "").localeCompare(String(a.collection_date || "")));
                        const latestBag = groupBags[0];
                        return (
                          <tr key={item.blood_group} className="border-b border-gray-200 last:border-0 hover:bg-rose-50/60">
                            <td className="px-2 py-1 font-bold text-gray-900">{item.blood_group}</td>
                            <td className="px-2 py-1 font-bold text-gray-900">{Number(item.quantity || 0)}</td>
                            <td className="px-2 py-1 text-gray-700">{latestBag ? formatDate(latestBag.collection_date) : "—"}</td>
                            <td className="px-2 py-1 text-gray-700">{latestBag ? formatDate(latestBag.expiry_date) : "—"}</td>
                            <td className="px-2 py-1">{statusBadge(item.quantity)}</td>
                          </tr>
                        );
                      })}
                      {bloodStock.length === 0 && (
                        <tr><td colSpan="5" className="px-3 py-5 text-gray-500">No blood stock records found.</td></tr>
                      )}
                    </tbody>
                  </table>
                </div>
              </section>

              {/* FORMS + EXPIRY ALERTS */}
              <section className="mb-3 grid grid-cols-1 items-stretch gap-3 xl:grid-cols-[1.1fr_1.1fr_0.95fr]">
                {/* ADD STOCK */}
                <div className="rounded-xl border border-white/70 bg-white/95 p-3 shadow-md sm:p-4">
                  <h3 className="mb-2 flex items-center gap-2 text-base font-extrabold text-red-950">
                    <span className="text-xl text-green-600">⊕</span> Add New Blood Stock
                  </h3>

                  {formError && <div role="alert" className="mb-2 rounded-md bg-red-50 px-2.5 py-2 text-xs text-red-700">{formError}</div>}
                  {success && <div role="status" className="mb-2 rounded-md bg-green-50 px-2.5 py-2 text-xs text-green-700">{success}</div>}

                  <form onSubmit={handleAddStock} className="grid grid-cols-2 gap-x-2.5 gap-y-2">
                    <label className="flex flex-col gap-1 text-[11px] font-bold text-gray-800">
                      Blood Group *
                      <select name="blood_group" value={newStock.blood_group} onChange={handleAddStockChange} required className="h-8 min-w-0 rounded-md border border-gray-300 bg-white px-2 text-xs font-normal outline-none focus:border-red-500">
                        <option value="">Select</option>
                        {["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"].map((group) => <option key={group} value={group}>{group}</option>)}
                      </select>
                    </label>
                    <label className="flex flex-col gap-1 text-[11px] font-bold text-gray-800">
                      Quantity (Units) *
                      <input type="number" name="quantity" min="1" step="1" value={newStock.quantity} onChange={handleAddStockChange} required className="h-8 min-w-0 rounded-md border border-gray-300 px-2 text-xs font-normal outline-none focus:border-red-500" />
                    </label>
                    <label className="col-span-2 flex flex-col gap-1 text-[11px] font-bold text-gray-800 sm:col-span-1">
                      Received Date *
                      <input type="date" name="collection_date" value={newStock.collection_date} onChange={handleAddStockChange} max={new Date().toISOString().slice(0, 10)} required className="h-8 min-w-0 rounded-md border border-gray-300 px-2 text-xs font-normal outline-none focus:border-red-500" />
                    </label>
                    <label className="col-span-2 flex flex-col gap-1 text-[11px] font-bold text-gray-800 sm:col-span-1">
                      Expiry Date *
                      <input type="date" name="expiry_date" value={newStock.expiry_date} onChange={handleAddStockChange} min={newStock.collection_date || new Date().toISOString().slice(0, 10)} required className="h-8 min-w-0 rounded-md border border-gray-300 px-2 text-xs font-normal outline-none focus:border-red-500" />
                    </label>
                    <button type="submit" disabled={addLoading} className="col-span-2 mt-1 rounded-md bg-green-700 px-3 py-2 text-xs font-bold text-white shadow-sm transition hover:bg-green-800 disabled:cursor-not-allowed disabled:opacity-60">
                      {addLoading ? "Adding Blood Stock..." : "＋ Add Blood Stock"}
                    </button>
                  </form>
                </div>

                {/* REMOVE / DISCARD STOCK */}
                <div className="rounded-xl border border-white/70 bg-white/95 p-3 shadow-md sm:p-4">
                  <h3 className="mb-2 flex items-center gap-2 text-base font-extrabold text-red-950">
                    <span className="text-xl text-red-600">⊖</span> Remove / Discard Blood Stock
                  </h3>

                  {discardError && <div role="alert" className="mb-2 rounded-md bg-red-50 px-2.5 py-2 text-xs text-red-700">{discardError}</div>}
                  {discardSuccess && <div role="status" className="mb-2 rounded-md bg-green-50 px-2.5 py-2 text-xs text-green-700">{discardSuccess}</div>}

                  <form onSubmit={handleDiscardStock} className="grid grid-cols-2 gap-x-2.5 gap-y-2">
                    <label className="col-span-2 flex flex-col gap-1 text-[11px] font-bold text-gray-800">
                      Blood Bag / Barcode *
                      <select name="barcode" value={discardForm.barcode} onChange={handleDiscardChange} required className="h-8 min-w-0 rounded-md border border-gray-300 bg-white px-2 text-xs font-normal outline-none focus:border-red-500">
                        <option value="">Select an available blood bag</option>
                        {bloodBags.filter((bag) => bag.status === "available" && Number(bag.quantity) > 0).map((bag) => (
                          <option key={bag.id} value={bag.barcode}>
                            {bag.barcode} — {bag.blood_group} — {bag.quantity} unit(s)
                          </option>
                        ))}
                      </select>
                    </label>
                    <label className="flex flex-col gap-1 text-[11px] font-bold text-gray-800">
                      Removal Type *
                      <select name="transaction_type" value={discardForm.transaction_type} onChange={handleDiscardChange} className="h-8 min-w-0 rounded-md border border-gray-300 bg-white px-2 text-xs font-normal outline-none focus:border-red-500">
                        <option value="discarded">Discarded</option>
                        <option value="damaged">Damaged</option>
                      </select>
                    </label>
                    <label className="flex flex-col gap-1 text-[11px] font-bold text-gray-800">
                      Reason *
                      <input name="reason" value={discardForm.reason} onChange={handleDiscardChange} maxLength="255" required placeholder="Reason for removal" className="h-8 min-w-0 rounded-md border border-gray-300 px-2 text-xs font-normal outline-none focus:border-red-500" />
                    </label>
                    <button type="submit" disabled={discardLoading || !bloodBags.some((bag) => bag.status === "available" && Number(bag.quantity) > 0)} className="col-span-2 mt-1 rounded-md bg-red-700 px-3 py-2 text-xs font-bold text-white shadow-sm transition hover:bg-red-800 disabled:cursor-not-allowed disabled:opacity-60">
                      {discardLoading ? "Processing..." : "－ Remove Blood Stock"}
                    </button>
                  </form>
                  <p className="mt-1.5 text-[10px] text-gray-500">This records the removal and updates available stock.</p>
                </div>

                {/* UPCOMING EXPIRY ALERTS */}
                <div className="rounded-xl border border-white/70 bg-white/95 p-3 shadow-md sm:p-4">
                  <h3 className="mb-2 flex items-center gap-2 text-base font-extrabold text-red-950">
                    <span className="text-lg text-purple-800">♟</span> Upcoming Expiry Alerts
                  </h3>
                  <div className="overflow-x-auto">
                    <table className="w-full min-w-[280px] text-center text-[11px]">
                      <thead className="bg-rose-100 text-red-950">
                        <tr>
                          <th className="px-1.5 py-1.5">Blood Bag ID</th>
                          <th className="px-1.5 py-1.5">Group</th>
                          <th className="px-1.5 py-1.5">Expires In</th>
                          <th className="px-1.5 py-1.5">Expiry Date</th>
                        </tr>
                      </thead>
                      <tbody>
                        {expiringWithinSevenDays.map((bag) => {
                          const daysLeft = getExpiryDays(bag.expiry_date, today);
                          return (
                            <tr key={bag.id} className="border-b border-gray-200">
                              <td className="px-1.5 py-2 font-semibold text-gray-800">{bag.barcode}</td>
                              <td className="px-1.5 py-2">{bag.blood_group}</td>
                              <td className="px-1.5 py-2">
                                <span className="rounded-full bg-amber-100 px-2 py-1 font-bold text-amber-800">{daysLeft} days</span>
                              </td>
                              <td className="px-1.5 py-2">{formatDate(bag.expiry_date)}</td>
                            </tr>
                          );
                        })}
                        {expiringWithinSevenDays.length === 0 && (
                          <tr><td colSpan="4" className="px-2 py-5 text-gray-500">No bags expiring within 7 days.</td></tr>
                        )}
                      </tbody>
                    </table>
                  </div>
                  {bagExpirySummary.expired.length > 0 && (
                    <p className="mt-2 rounded-md bg-red-50 px-2 py-1.5 text-[11px] font-semibold text-red-700">
                      {bagExpirySummary.expired.length} expired bag(s) with remaining quantity — do not issue.
                    </p>
                  )}
                </div>
              </section>

              {/* TRANSACTION HISTORY */}
              <section className="mb-3 overflow-hidden rounded-xl border border-white/70 bg-white/95 shadow-md">
                <div className="flex flex-wrap items-center justify-between gap-2 px-4 pb-2 pt-3">
                  <h3 className="text-base font-extrabold text-red-950 sm:text-lg">◷ Stock Transaction History</h3>
                  <span className="rounded-full bg-rose-100 px-3 py-1 text-[11px] font-bold text-red-800">
                    {historyRows.length} Transactions
                  </span>
                </div>
                <div className="overflow-x-auto px-3 pb-3">
                  <table className="w-full min-w-[850px] border-collapse text-left text-[11px] sm:text-xs">
                    <thead className="bg-rose-100 text-red-950">
                      <tr>
                        <th className="px-2 py-2">Date &amp; Time</th>
                        <th className="px-2 py-2">Blood Bag ID</th>
                        <th className="px-2 py-2">Blood Group</th>
                        <th className="px-2 py-2">Quantity</th>
                        <th className="px-2 py-2">Transaction Type</th>
                        <th className="px-2 py-2">Reason / Details</th>
                        <th className="px-2 py-2">Recipient / Performed By</th>
                      </tr>
                    </thead>
                    <tbody>
                      {historyRows.map((item) => (
                        <tr key={item.historyKey} className="border-b border-gray-200 last:border-0 hover:bg-rose-50/60">
                          <td className="whitespace-nowrap px-2 py-2 text-gray-700">
                            {item.dateValue
                              ? new Date(
                                  item.dateValue.includes("T")
                                    ? item.dateValue
                                    : item.dateValue.includes(" ")
                                      ? item.dateValue.replace(" ", "T")
                                      : `${item.dateValue}T00:00:00`
                                ).toLocaleString("en-IN")
                              : "—"}
                          </td>
                          <td className="px-2 py-2 font-semibold text-red-700">{item.barcode || "—"}</td>
                          <td className="px-2 py-2 font-semibold">{item.blood_group || "—"}</td>
                          <td className="px-2 py-2">{item.quantity ?? "—"}</td>
                          <td className="px-2 py-2">
                            <span className={`rounded-full px-2 py-1 text-[10px] font-bold ${
                              item.historyType === "transfusion"
                                ? "bg-blue-100 text-blue-700"
                                : item.transaction_type === "damaged"
                                  ? "bg-orange-100 text-orange-700"
                                  : "bg-gray-200 text-gray-700"
                            }`}>
                              {item.actionLabel}
                            </span>
                          </td>
                          <td className="max-w-[220px] whitespace-normal px-2 py-2 text-gray-700">{item.details}</td>
                          <td className="px-2 py-2 text-gray-700">{item.personLabel}</td>
                        </tr>
                      ))}
                      {historyRows.length === 0 && (
                        <tr><td colSpan="7" className="px-3 py-5 text-center text-gray-500">No stock or transfusion transactions recorded yet.</td></tr>
                      )}
                    </tbody>
                  </table>
                </div>
              </section>

              {/* INDIVIDUAL BLOOD BAG RECORDS - kept as an existing feature */}
              <details className="overflow-hidden rounded-xl border border-white/70 bg-white/95 shadow-md">
                <summary className="cursor-pointer px-4 py-3 text-sm font-extrabold text-red-950 hover:bg-rose-50">
                  Individual Blood Bag Records ({bloodBags.length})
                </summary>
                <div className="overflow-x-auto px-3 pb-3">
                  <table className="w-full min-w-[700px] text-left text-xs">
                    <thead className="bg-rose-100 text-red-950">
                      <tr>
                        <th className="px-2 py-2">Barcode ID</th>
                        <th className="px-2 py-2">Blood Group</th>
                        <th className="px-2 py-2">Received Date</th>
                        <th className="px-2 py-2">Expiry Date</th>
                        <th className="px-2 py-2">Quantity</th>
                        <th className="px-2 py-2">Status</th>
                      </tr>
                    </thead>
                    <tbody>
                      {bloodBags.map((bag) => (
                        <tr key={bag.id} className="border-b border-gray-200 last:border-0 hover:bg-rose-50/60">
                          <td className="px-2 py-2 font-semibold text-red-700">{bag.barcode}</td>
                          <td className="px-2 py-2">{bag.blood_group}</td>
                          <td className="px-2 py-2">{formatDate(bag.collection_date)}</td>
                          <td className="px-2 py-2">{formatDate(bag.expiry_date)}</td>
                          <td className="px-2 py-2">{bag.quantity}</td>
                          <td className="px-2 py-2">{bagStatusBadge(bag)}</td>
                        </tr>
                      ))}
                      {bloodBags.length === 0 && (
                        <tr><td colSpan="6" className="px-3 py-5 text-center text-gray-500">No blood bag records found.</td></tr>
                      )}
                    </tbody>
                  </table>
                </div>
              </details>
            </>
          )}
        </main>
      </div>
    </div>
  );
}

export default BloodStock;
