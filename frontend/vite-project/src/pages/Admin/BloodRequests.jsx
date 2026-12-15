
import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import api from "../../services/api";

function BloodRequests() {
  const [requests, setRequests] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [searchTerm, setSearchTerm] = useState("");
  const [statusFilter, setStatusFilter] = useState("All");
  const [urgencyFilter, setUrgencyFilter] = useState("All");
  const [currentPage, setCurrentPage] = useState(1);
  const itemsPerPage = 8;
  const [selectedRequest, setSelectedRequest] = useState(null);
  const [showDetails, setShowDetails] = useState(false);
  const [bloodStock, setBloodStock] = useState([]);
  const navigate = useNavigate();


    const fetchRequests = async () => {
      try {
            setLoading(true);
            setError("");

        const response = await api.get("/blood-requests/");
        
        setRequests(
          Array.isArray(response.data)
            ? response.data
            : response.data.requests || []
        );

      } catch (err) {
        console.error("Error fetching blood requests:", err);

        setError(
          err.response?.data?.message ||
          "Unable to load blood requests."
        );

      } finally {
        setLoading(false);
      }
    };


    const fetchBloodStock = async () => {
       try {
         const response = await api.get("/blood-stock/");
         setBloodStock(response.data.blood_stock || []);
       } catch (err) {
         console.error(
           "Error fetching blood stock:",
           err.response?.data || err.message
         );
       }
     };

     useEffect(() => {
    fetchRequests();
    fetchBloodStock();

  }, []);

     const totalRequests = requests.length;

        const pendingRequests = requests.filter(
         (item) => item.status === "pending"
        ).length;

        const approvedRequests = requests.filter(
         (item) => item.status === "approved"
        ).length;

        const lowStockAlerts = bloodStock.filter(
          (item) => item.quantity <= 5
        ).length;

    
const filteredRequests = requests.filter((item) => {
  const search = searchTerm.toLowerCase();

  const matchesSearch =
    String(item.id).includes(search) ||
    item.recipient_name?.toLowerCase().includes(search) ||
    item.hospital_name?.toLowerCase().includes(search) ||
    item.blood_group?.toLowerCase().includes(search);

  const matchesStatus =
    statusFilter === "All" || item.status === statusFilter;

  const matchesUrgency =
    urgencyFilter === "All" || item.urgency === urgencyFilter;

  return matchesSearch && matchesStatus && matchesUrgency;
});

useEffect(() => {
  setCurrentPage(1);
}, [searchTerm, statusFilter, urgencyFilter]);

const totalPages = Math.max(1, Math.ceil(filteredRequests.length / itemsPerPage));
const safeCurrentPage = Math.min(currentPage, totalPages);
const paginatedRequests = filteredRequests.slice(
  (safeCurrentPage - 1) * itemsPerPage,
  safeCurrentPage * itemsPerPage
);

const handleStatusUpdate = async (requestId, newStatus) => {
  const action = newStatus === "approved" ? "approve" : "reject";

  if (!window.confirm(`Are you sure you want to ${action} this request?`)) {
    return;
  }

  try {
    const response = await api.put(
      `/blood-requests/${requestId}/status`,
      { status: newStatus }
    );

    setRequests((previousRequests) =>
      previousRequests.map((item) =>
        item.id === requestId
          ? { ...item, status: newStatus }
          : item
      )
    );

    setSelectedRequest((previous) =>
      previous && previous.id === requestId
        ? { ...previous, status: newStatus }
        : previous
    );

    await fetchBloodStock();

    alert(response.data.message);

  } catch (error) {
    console.error("Status update error:", error);

    alert(
      error.response?.data?.message ||
      "Unable to update blood request."
    );
  }
};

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

        {/* FULL-WIDTH BLOOD REQUEST MANAGEMENT BANNER */}
        <section
          className="relative flex min-h-[112px] items-center justify-between gap-4
             overflow-hidden bg-transparent px-4 py-4 text-white
             sm:min-h-[120px] sm:px-6 lg:px-8"
        >
          <div className="relative z-10">
            <h2 className="text-2xl font-extrabold tracking-tight drop-shadow-md sm:text-3xl">
              Blood Request Management
            </h2>
            <p className="mt-1 text-sm text-white drop-shadow sm:text-base">
              Monitor and manage recipient blood requests efficiently.
            </p>
          </div>
          <button
            type="button"
            onClick={async () => {
              await fetchRequests();
              await fetchBloodStock();
            }}
            disabled={loading}
            className="relative z-10 shrink-0 rounded-lg border border-white/50 bg-red-600 px-3 py-2 text-sm font-bold text-white shadow-md transition hover:bg-red-700 disabled:cursor-not-allowed disabled:opacity-50 sm:px-4"
          >
            {loading ? "Refreshing..." : "↻ Refresh"}
          </button>
        </section>

        <main className="mx-auto max-w-[1600px] space-y-3 px-4 py-4 sm:px-6 lg:px-8">
        {/* SUMMARY CARDS */}
        <section className="mb-3 grid grid-cols-1 gap-3 sm:grid-cols-2 xl:grid-cols-4">
          <div className="flex min-h-[92px] items-center gap-4 rounded-xl border border-rose-200 bg-rose-50 px-5 py-3 shadow-sm">
            <div className="flex h-14 w-14 shrink-0 items-center justify-center rounded-full bg-rose-200 text-3xl">🩸</div>
            <div>
              <p className="text-sm font-bold text-gray-900">Total Requests</p>
              <p className="text-3xl font-extrabold leading-tight text-red-800">{totalRequests}</p>
            </div>
          </div>

          <div className="flex min-h-[92px] items-center gap-4 rounded-xl border border-amber-200 bg-amber-50 px-5 py-3 shadow-sm">
            <div className="flex h-14 w-14 shrink-0 items-center justify-center rounded-full bg-amber-200 text-3xl">⌛</div>
            <div>
              <p className="text-sm font-bold text-gray-900">Pending Requests</p>
              <p className="text-3xl font-extrabold leading-tight text-amber-700">{pendingRequests}</p>
            </div>
          </div>

          <div className="flex min-h-[92px] items-center gap-4 rounded-xl border border-green-200 bg-green-50 px-5 py-3 shadow-sm">
            <div className="flex h-14 w-14 shrink-0 items-center justify-center rounded-full bg-green-200 text-3xl">✓</div>
            <div>
              <p className="text-sm font-bold text-gray-900">Approved Requests</p>
              <p className="text-3xl font-extrabold leading-tight text-green-700">{approvedRequests}</p>
            </div>
          </div>

          <div className="flex min-h-[92px] items-center gap-4 rounded-xl border border-purple-200 bg-purple-50 px-5 py-3 shadow-sm">
            <div className="flex h-14 w-14 shrink-0 items-center justify-center rounded-full bg-purple-200 text-3xl">▦</div>
            <div>
              <p className="text-sm font-bold text-gray-900">Low Stock Alerts</p>
              <p className="text-3xl font-extrabold leading-tight text-purple-800">{lowStockAlerts}</p>
              <p className="text-xs text-gray-700">Blood groups ≤ 5 units</p>
            </div>
          </div>
        </section>

        {/* LOW STOCK BLOOD GROUPS */}
        <section className="mb-3 rounded-xl border border-gray-200 bg-white px-4 py-3 shadow-sm">
          <h2 className="mb-2 flex items-center gap-2 text-lg font-extrabold text-rose-950">
            <span className="text-2xl text-red-600">♦</span>
            Low Stock Blood Groups
          </h2>
          {bloodStock.filter((item) => Number(item.quantity) <= 5).length === 0 ? (
            <p className="rounded-lg bg-green-50 px-4 py-3 text-sm font-semibold text-green-700">
              All blood groups have sufficient stock.
            </p>
          ) : (
            <div className="grid grid-cols-1 gap-2 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-5">
              {bloodStock
                .filter((item) => Number(item.quantity) <= 5)
                .map((item) => (
                  <div
                    key={item.blood_group}
                    className="flex items-center justify-between gap-3 rounded-lg border border-rose-100 bg-rose-50 px-4 py-2"
                  >
                    <p className="text-xl font-extrabold text-red-800">{item.blood_group}</p>
                    <div className="text-right">
                      <p className="text-sm font-bold text-gray-900">
                        {item.quantity} {Number(item.quantity) === 1 ? "unit" : "units"}
                      </p>
                      <span className="inline-block rounded-full bg-rose-100 px-2.5 py-0.5 text-xs font-bold text-red-700">
                        Low Stock
                      </span>
                    </div>
                  </div>
                ))}
            </div>
          )}
        </section>

        {/* ALL BLOOD REQUESTS */}
        <section className="overflow-hidden rounded-xl border border-gray-200 bg-white shadow-sm">
          <div className="flex flex-col gap-3 border-b border-gray-100 px-4 py-3 xl:flex-row xl:items-center xl:justify-between">
            <h2 className="shrink-0 text-xl font-extrabold text-gray-950">
              <span className="mr-2 text-red-700">▤</span>
              All Blood Requests ({filteredRequests.length})
            </h2>

            <div className="flex flex-col gap-2 sm:flex-row sm:flex-wrap sm:items-center xl:justify-end">
              <input
                type="text"
                placeholder="Search by ID, recipient, hospital or blood group..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="min-w-0 rounded-lg border border-gray-300 px-3 py-2 text-sm outline-none focus:border-red-500 focus:ring-2 focus:ring-red-100 sm:w-[300px] xl:w-[350px]"
              />

              <select
                value={statusFilter}
                onChange={(e) => setStatusFilter(e.target.value)}
                className="rounded-lg border border-gray-300 bg-white px-3 py-2 text-sm outline-none focus:border-red-500 focus:ring-2 focus:ring-red-100"
              >
                <option value="All">All Status</option>
                <option value="pending">Pending</option>
                <option value="approved">Approved</option>
                <option value="rejected">Rejected</option>
                <option value="completed">Fulfilled</option>
              </select>

              <select
                value={urgencyFilter}
                onChange={(e) => setUrgencyFilter(e.target.value)}
                className="rounded-lg border border-gray-300 bg-white px-3 py-2 text-sm outline-none focus:border-red-500 focus:ring-2 focus:ring-red-100"
              >
                <option value="All">All Urgency</option>
                <option value="Normal">Normal</option>
                <option value="Urgent">Urgent</option>
                <option value="Emergency">Emergency</option>
              </select>

              <button
                type="button"
                onClick={async () => {
                  await fetchRequests();
                  await fetchBloodStock();
                }}
                disabled={loading}
                className="rounded-lg bg-red-700 px-4 py-2 text-sm font-bold text-white transition hover:bg-red-800 disabled:cursor-not-allowed disabled:opacity-50"
              >
                {loading ? "Refreshing..." : "↻ Refresh"}
              </button>
            </div>
          </div>

          {loading && (
            <p className="px-4 py-5 text-sm text-gray-600">Loading requests...</p>
          )}
          {error && (
            <p className="px-4 py-4 text-sm font-semibold text-red-700">{error}</p>
          )}

          {!loading && !error && (
            <>
              <div className="overflow-x-auto">
                <table className="w-full min-w-[1250px] border-collapse text-left text-sm">
                  <thead>
                    <tr className="bg-rose-900 text-white">
                      <th className="px-3 py-2 text-center">#</th>
                      <th className="px-3 py-2">Request ID</th>
                      <th className="px-3 py-2">Recipient</th>
                      <th className="px-3 py-2">Blood Group</th>
                      <th className="px-3 py-2 text-center">Units</th>
                      <th className="px-3 py-2">Hospital</th>
                      <th className="px-3 py-2">Required Date</th>
                      <th className="px-3 py-2">Request Date</th>
                      <th className="px-3 py-2">Urgency</th>
                      <th className="px-3 py-2">Status</th>
                      <th className="px-3 py-2 text-center">Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {paginatedRequests.length === 0 ? (
                      <tr>
                        <td colSpan="11" className="px-4 py-8 text-center text-gray-500">
                          No blood requests found.
                        </td>
                      </tr>
                    ) : (
                      paginatedRequests.map((item, index) => (
                        <tr
                          key={item.id}
                          className={index % 2 === 0 ? "bg-white" : "bg-gray-50"}
                        >
                          <td className="px-3 py-2 text-center text-gray-600">
                            {(safeCurrentPage - 1) * itemsPerPage + index + 1}
                          </td>
                          <td className="px-3 py-2 font-bold text-gray-900">#{item.id}</td>
                          <td className="px-3 py-2">
                            <p className="font-bold text-gray-900">{item.recipient_name || "—"}</p>
                            <p className="text-xs text-gray-600">{item.recipient_phone || "—"}</p>
                          </td>
                          <td className="px-3 py-2">
                            <span className="inline-flex rounded-full bg-rose-100 px-3 py-1 font-bold text-red-800">
                              {item.blood_group}
                            </span>
                          </td>
                          <td className="px-3 py-2 text-center font-medium">{item.quantity}</td>
                          <td className="px-3 py-2">{item.hospital_name || "Not provided"}</td>
                          <td className="px-3 py-2">
                            {item.required_date
                              ? new Date(`${item.required_date}T00:00:00`).toLocaleDateString("en-GB")
                              : "—"}
                          </td>
                          <td className="px-3 py-2">
                            {item.created_at
                              ? new Date(item.created_at.replace(" ", "T")).toLocaleDateString("en-GB")
                              : "—"}
                          </td>
                          <td className="px-3 py-2">
                            <span className={`inline-flex items-center gap-1 rounded-full px-2.5 py-1 text-xs font-bold ${
                              item.urgency === "Emergency"
                                ? "bg-red-100 text-red-800"
                                : item.urgency === "Urgent"
                                  ? "bg-orange-100 text-orange-800"
                                  : "bg-green-100 text-green-800"
                            }`}>
                              {item.urgency === "Emergency" ? "♟" : "✚"} {item.urgency || "Normal"}
                            </span>
                          </td>
                          <td className="px-3 py-2">
                            <span className={`inline-flex items-center gap-1 rounded-full px-2.5 py-1 text-xs font-bold ${
                              item.status === "approved"
                                ? "bg-green-100 text-green-800"
                                : item.status === "rejected"
                                  ? "bg-red-100 text-red-800"
                                  : item.status === "completed"
                                    ? "bg-blue-100 text-blue-800"
                                    : "bg-amber-100 text-amber-800"
                            }`}>
                              {item.status === "approved" ? "✓" : item.status === "rejected" ? "✕" : "●"}{" "}
                              {item.status ? item.status.charAt(0).toUpperCase() + item.status.slice(1) : "Unknown"}
                            </span>
                          </td>
                          <td className="px-3 py-2 text-center">
                            <button
                              type="button"
                              onClick={() => {
                                setSelectedRequest(item);
                                setShowDetails(true);
                              }}
                              className="rounded-md border border-blue-500 px-3 py-1.5 text-xs font-bold text-blue-700 transition hover:bg-blue-50"
                            >
                              ◎ View
                            </button>
                          </td>
                        </tr>
                      ))
                    )}
                  </tbody>
                </table>
              </div>

              {/* PAGINATION */}
              <div className="flex flex-col gap-3 border-t border-gray-100 px-4 py-3 text-sm sm:flex-row sm:items-center sm:justify-between">
                <p className="text-gray-700">
                  Showing{" "}
                  <span className="font-semibold">
                    {filteredRequests.length === 0 ? 0 : (safeCurrentPage - 1) * itemsPerPage + 1}
                  </span>
                  {" – "}
                  <span className="font-semibold">
                    {Math.min(safeCurrentPage * itemsPerPage, filteredRequests.length)}
                  </span>
                  {" "}of{" "}
                  <span className="font-semibold">{filteredRequests.length}</span>
                  {" "}requests
                </p>
                <div className="flex items-center gap-2">
                  <button
                    type="button"
                    onClick={() => setCurrentPage((page) => Math.max(1, page - 1))}
                    disabled={safeCurrentPage === 1}
                    className="rounded-lg border border-gray-300 px-3 py-1.5 text-gray-700 hover:bg-gray-50 disabled:cursor-not-allowed disabled:opacity-40"
                  >
                    ‹ Previous
                  </button>
                  <span className="rounded-lg bg-red-700 px-3 py-1.5 font-bold text-white">
                    {safeCurrentPage}
                  </span>
                  <button
                    type="button"
                    onClick={() => setCurrentPage((page) => Math.min(totalPages, page + 1))}
                    disabled={safeCurrentPage === totalPages}
                    className="rounded-lg border border-gray-300 px-3 py-1.5 text-gray-700 hover:bg-gray-50 disabled:cursor-not-allowed disabled:opacity-40"
                  >
                    Next ›
                  </button>
                </div>
              </div>
            </>
          )}
        </section>

          {/* REQUEST DETAILS MODAL */}
            {showDetails && selectedRequest && (
              <div className="fixed inset-0 bg-black/60 flex items-center
                              justify-center z-50 p-4">

                <div className="bg-white rounded-2xl shadow-2xl
                                w-full max-w-2xl p-6">

                  <div className="flex justify-between items-center mb-6">
                    <h2 className="text-2xl font-bold text-gray-800">
                      Blood Request Details
                    </h2>

                    <button
                      onClick={() => setShowDetails(false)}
                      className="text-gray-500 hover:text-red-600 text-2xl"
                    >
                      &times;
                    </button>
                  </div>

                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-5">

                    <div>
                      <p className="text-gray-500 text-sm">Request ID</p>
                      <p className="font-semibold">#{selectedRequest.id}</p>
                    </div>

                    <div>
                      <p className="text-gray-500 text-sm">Recipient</p>
                      <p className="font-semibold">{selectedRequest.recipient_name}</p>
                    </div>

                    <div>
                      <p className="text-gray-500 text-sm">Contact Number</p>
                      <p className="font-semibold">{selectedRequest.recipient_phone}</p>
                    </div>

                    <div>
                      <p className="text-gray-500 text-sm">Address</p>
                      <p className="font-semibold">{selectedRequest.recipient_address}</p>
                    </div>

                    <div>
                      <p className="text-gray-500 text-sm">Hospital</p>
                      <p className="font-semibold">{selectedRequest.hospital_name}</p>
                    </div>

                    <div>
                      <p className="text-gray-500 text-sm">Blood Group</p>
                      <p className="font-semibold text-red-600">{selectedRequest.blood_group}</p>
                    </div>

                    <div>
                      <p className="text-gray-500 text-sm">Required Units</p>
                      <p className="font-semibold">{selectedRequest.quantity} units</p>
                    </div>

                    <div>
                      <p className="text-gray-500 text-sm">Urgency</p>
                      <p className="font-semibold">{selectedRequest.urgency}</p>
                    </div>

                    <div>
                      <p className="text-gray-500 text-sm">Required Date</p>
                      <p className="font-semibold">
                        {new Date(selectedRequest.required_date + "T00:00:00").toLocaleDateString("en-GB")}
                      </p>
                    </div>

                    <div>
                      <p className="text-gray-500 text-sm">Status</p>
                      <p className="font-semibold capitalize">{selectedRequest.status}</p>
                    </div>

                    <div className="sm:col-span-2">
                      <p className="text-gray-500 text-sm">Medical Reason</p>
                      <p className="font-semibold">{selectedRequest.medical_reason}</p>
                    </div>

                  </div>

                  <div className="flex justify-between items-center mt-7">

                   <div className="flex gap-3">

                     {selectedRequest.status === "pending" && (
                       <>
                         <button
                           onClick={() =>
                             handleStatusUpdate(selectedRequest.id, "approved")
                           }
                           className="px-5 py-2 bg-green-600 text-white rounded-lg
                                      hover:bg-green-700 transition"
                         >
                           Approve
                         </button>

                         <button
                           onClick={() =>
                             handleStatusUpdate(selectedRequest.id, "rejected")
                           }
                           className="px-5 py-2 bg-red-600 text-white rounded-lg
                                      hover:bg-red-700 transition"
                         >
                           Reject
                         </button>
                       </>
                     )}

                   </div>

                   <button
                     onClick={() => setShowDetails(false)}
                     className="px-6 py-2 bg-gray-700 text-white rounded-lg
                                hover:bg-gray-800"
                   >
                     Close
                   </button>

                 </div>

                </div>
              </div>
            )}
        </main>
      </div>
    </div>
  );
}

export default BloodRequests;

