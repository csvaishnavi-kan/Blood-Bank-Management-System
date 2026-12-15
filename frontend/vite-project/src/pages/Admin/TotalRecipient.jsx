
import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import api from "../../services/api";

function TotalRecipient() {
  const navigate = useNavigate();

  const [recipients, setRecipients] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const [search, setSearch] = useState("");
  const [selectedRecipient, setSelectedRecipient] = useState(null);
  const [editingRecipient, setEditingRecipient] = useState(null);

  const [editForm, setEditForm] = useState({
    name: "",
    age: "",
    gender: "",
    blood_group: "",
    phone: "",
    address: "",
    date_of_birth: ""
  });

  // FETCH RECIPIENTS AND SEARCH
  const fetchRecipients = async (searchText = "") => {
    try {
      setLoading(true);

      const response = await api.get("/recipients/", {
        params: { search: searchText }
      });

      setRecipients(response.data);
      setError("");
    } catch (err) {
      console.error(err);

      setError(
        err.response?.data?.message ||
        "Failed to load recipient information"
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchRecipients(search);
  }, [search]);

  // SUMMARY COUNTS
  const totalRecipients = recipients.length;

  const activeRecipients = recipients.filter(
    (recipient) => recipient.is_active === true
  ).length;

  const inactiveRecipients = recipients.filter(
    (recipient) => recipient.is_active === false
  ).length;

  // OPEN EDIT MODAL
  const handleEdit = (recipient) => {
    setEditingRecipient(recipient);

    setEditForm({
      name: recipient.name || "",
      age: recipient.age || "",
      gender: recipient.gender || "",
      blood_group: recipient.blood_group || "",
      phone: recipient.phone || "",
      address: recipient.address || "",
      date_of_birth: recipient.date_of_birth || ""
    });
  };

  // HANDLE FORM INPUT
  const handleEditChange = (e) => {
    const { name, value } = e.target;

    setEditForm((previous) => ({
      ...previous,
      [name]: value
    }));
  };

  // UPDATE RECIPIENT
  const handleUpdate = async (e) => {
    e.preventDefault();

    try {
      await api.put(
        `/recipients/${editingRecipient.id}`,
        {
          ...editForm,
          age: Number(editForm.age)
        }
      );

      alert("Recipient information updated successfully.");

      setEditingRecipient(null);
      setSelectedRecipient(null);

      fetchRecipients(search);
    } catch (err) {
      console.error(err);

      alert(
        err.response?.data?.message ||
        "Failed to update recipient information."
      );
    }
  };


  // ACTIVATE / DEACTIVATE
  const handleStatusChange = async (recipient) => {
    const currentlyActive = recipient.is_active;

    const action = currentlyActive ? "deactivate" : "activate";

    const confirmed = window.confirm(
      `Are you sure you want to ${action} ${recipient.name}?`
    );

    if (!confirmed) return;

    try {
      await api.put(`/recipients/${recipient.id}/status`, {
        is_active: !currentlyActive
      });

      fetchRecipients(search);
    } catch (err) {
      console.error(err);

      alert(
        err.response?.data?.message ||
        `Failed to ${action} recipient.`
      );
    }
  };

  // DELETE RECIPIENT
  const handleDelete = async (recipient) => {
    const confirmed = window.confirm(
      `Are you sure you want to permanently delete ${recipient.name}? This will also delete their user account.`
    );

    if (!confirmed) return;

    try {
      await api.delete(`/recipients/${recipient.id}`);

      alert("Recipient account deleted successfully.");

      setSelectedRecipient(null);
      setEditingRecipient(null);

      fetchRecipients(search);
    } catch (err) {
      console.error(err);

      alert(
        err.response?.data?.message ||
        "Failed to delete recipient account."
      );
    }
  };


  return (
    <div
      className="min-h-screen bg-cover bg-center bg-fixed"
      style={{
        backgroundImage: "url('/dashboard-card-bg.png')"
      }}
    >
      <div className="min-h-screen bg-black/10">

        {/* HEADER */}
        <header className="bg-white/60 backdrop-blur-md border-b border-white/30 px-8 py-4">

          <div className="flex items-center justify-between">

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
              className="px-5 py-2 rounded-lg bg-red-600 text-white font-semibold hover:bg-red-700 transition"
            >
              Back to Dashboard
            </button>

          </div>
        </header>

        {/* MAIN */}
        <main className="max-w-7xl mx-auto px-6 py-8">

          {/* PAGE TITLE */}
          <div className="mb-8">
            <h2 className="text-3xl font-bold text-white">
              Recipient Management
            </h2>

            <p className="text-white/80 mt-2">
              View, search, edit, activate and deactivate registered recipients.
            </p>
          </div>

          {/* SUMMARY CARDS */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6 mb-8">

            <div className="bg-white/85 backdrop-blur-md rounded-2xl p-6 shadow-xl border border-white/50">
              <p className=" text-black font-medium">
                Total Recipients
              </p>

              <h3 className="text-4xl font-bold text-red-600 mt-2">
                {loading ? "..." : totalRecipients}
              </h3>

              <p className="text-sm text-gray-500 mt-2">
                Registered recipients
              </p>
            </div>

            <div className="bg-white/85 backdrop-blur-md rounded-2xl p-6 shadow-xl border border-white/50">
              <p className="text-black font-medium">
                Active Recipients
              </p>

              <h3 className="text-4xl font-bold text-green-600 mt-2">
                {loading ? "..." : activeRecipients}
              </h3>

              <p className="text-sm text-gray-500 mt-2">
                Currently active
              </p>
            </div>

            <div className="bg-white/85 backdrop-blur-md rounded-2xl p-6 shadow-xl border border-white/50">
              <p className="text-black font-medium">
                Inactive Recipients
              </p>

              <h3 className="text-4xl font-bold text-gray-600 mt-2">
                {loading ? "..." : inactiveRecipients}
              </h3>

              <p className="text-sm text-gray-500 mt-2">
                Deactivated accounts
              </p>
            </div>

          </div>

          {/* SEARCH */}
          <div className="bg-white/85 backdrop-blur-md rounded-2xl shadow-xl p-5 mb-6">

            <input
              type="text"
              placeholder="Search by recipient name or username..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="w-full px-4 py-3 rounded-lg border border-gray-300 outline-none focus:ring-2 focus:ring-red-400"
            />

          </div>

          {/* ERROR */}
          {error && (
            <div className="bg-red-100 text-red-700 p-4 rounded-lg mb-6">
              {error}
            </div>
          )}

          {/* RECIPIENT TABLE */}
          <div className="bg-white/90 backdrop-blur-md rounded-2xl shadow-xl overflow-hidden">

            <div className="p-6 border-b">
              <h3 className="text-xl font-bold text-red-950">
                Recipient Information
              </h3>

              <p className="text-gray-500 mt-1">
                {recipients.length} recipient(s) displayed
              </p>
            </div>

            {loading ? (
              <div className="p-10 text-center text-gray-500">
                Loading recipients...
              </div>
            ) : recipients.length === 0 ? (
              <div className="p-10 text-center text-gray-500">
                No recipients found.
              </div>
            ) : (

              <div className="overflow-x-auto">

                <table className="w-full text-left">

                  <thead className="bg-red-100">
                    <tr>
                      <th className="px-5 py-4">ID</th>
                      <th className="px-5 py-4">User ID</th>
                      <th className="px-5 py-4">Username</th>
                      <th className="px-5 py-4">Name</th>
                      <th className="px-5 py-4">Age</th>
                      <th className="px-5 py-4">Gender</th>
                      <th className="px-5 py-4">Blood Group</th>
                      <th className="px-5 py-4">Phone</th>
                      <th className="px-5 py-4">Status</th>
                      <th className="px-5 py-4">Actions</th>
                    </tr>
                  </thead>

                  <tbody>

                    {recipients.map((recipient) => (

                      <tr
                        key={recipient.id}
                        onClick={() => setSelectedRecipient(recipient)}
                        className={`border-t cursor-pointer transition ${
                          selectedRecipient?.id === recipient.id
                            ? "bg-red-100"
                            : "hover:bg-gray-50"
                        }`}
                      >

                        <td className="px-5 py-4">
                          {recipient.id}
                        </td>

                        <td className="px-5 py-4">
                          {recipient.user_id}
                        </td>

                        <td className="px-5 py-4">
                          {recipient.username}
                        </td>

                        <td className="px-5 py-4 font-semibold">
                          {recipient.name}
                        </td>

                        <td className="px-5 py-4">
                          {recipient.age}
                        </td>

                        <td className="px-5 py-4">
                          {recipient.gender}
                        </td>

                        <td className="px-5 py-4">
                          <span className="px-3 py-1 rounded-full bg-red-100 text-red-700 font-semibold">
                            {recipient.blood_group}
                          </span>
                        </td>

                        <td className="px-5 py-4">
                          {recipient.phone}
                        </td>

                        <td className="px-5 py-4">

                          {recipient.is_active ? (
                            <span className="px-3 py-1 rounded-full bg-green-100 text-green-700 font-semibold">
                              Active
                            </span>
                          ) : (
                            <span className="px-3 py-1 rounded-full bg-gray-200 text-gray-700 font-semibold">
                              Inactive
                            </span>
                          )}

                        </td>

                        <td className="px-5 py-4">

                          
                    <div className="flex items-center justify-center gap-3">

                        {/* VIEW ICON */}
                        <button
                          type="button"
                          title="View"
                          onClick={(e) => {
                            e.stopPropagation();
                            setSelectedRecipient(recipient);
                          }}
                          className="text-gray-600 hover:text-gray-900"
                        >
                          <svg
                            xmlns="http://www.w3.org/2000/svg"
                            className="w-5 h-5"
                            fill="none"
                            viewBox="0 0 24 24"
                            stroke="currentColor"
                            strokeWidth="2"
                          >
                            <path
                              strokeLinecap="round"
                              strokeLinejoin="round"
                              d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12Z"
                            />
                            <circle cx="12" cy="12" r="3" />
                          </svg>
                        </button>

                        {/* EDIT ICON */}
                        <button
                          type="button"
                          title="Edit"
                          onClick={(e) => {
                            e.stopPropagation();
                            handleEdit(recipient);
                          }}
                          className="text-blue-600 hover:text-blue-800"
                        >
                          <svg
                            xmlns="http://www.w3.org/2000/svg"
                            className="w-5 h-5"
                            fill="none"
                            viewBox="0 0 24 24"
                            stroke="currentColor"
                            strokeWidth="2"
                            strokeLinecap="round"
                            strokeLinejoin="round"
                          >
                            <path d="m15 5 4 4M4 20l4.5-1 11-11a2.1 2.1 0 0 0-3-3l-11 11L4 20Z" />
                          </svg>
                        </button>

                        {/* THREE DOT MENU */}
                        <details className="relative">
                          <summary
                            onClick={(e) => e.stopPropagation()}
                            className="list-none cursor-pointer text-xl font-bold text-gray-600 hover:text-black"
                            title="More actions"
                          >
                            ⋯
                          </summary>

                          <div className="absolute right-0 top-7 z-50 w-40 bg-white rounded-lg shadow-lg border py-2">

                            <button
                              type="button"
                              onClick={(e) => {
                                e.stopPropagation();
                                handleStatusChange(recipient);
                                e.currentTarget.closest("details").open = false;
                              }}
                              className="w-full text-left px-4 py-2 text-sm text-gray-700 hover:bg-gray-100"
                            >
                              {recipient.is_active ? "Deactivate" : "Activate"}
                            </button>

                            <button
                              type="button"
                              onClick={(e) => {
                                e.stopPropagation();
                                e.currentTarget.closest("details").open = false;
                                handleDelete(recipient);
                              }}
                              className="w-full text-left px-4 py-2 text-sm text-red-600 hover:bg-red-50"
                            >
                              Delete
                            </button>

                          </div>
                        </details>

                      </div>


                        </td>

                      </tr>

                    ))}

                  </tbody>
                </table>

              </div>
            )}

          </div>

        </main>

        {/* VIEW RECIPIENT MODAL */}
        {selectedRecipient && !editingRecipient && (

          <div className="fixed inset-0 z-50 bg-black/50 flex items-center justify-center p-4">

            <div className="bg-white rounded-2xl shadow-2xl w-full max-w-2xl p-6">

              <div className="flex justify-between items-center mb-6">
                <h2 className="text-2xl font-bold text-gray-800">
                  Recipient Details
                </h2>

                <button
                  onClick={() => setSelectedRecipient(null)}
                  className="text-2xl text-gray-500 hover:text-red-600"
                >
                  ✕
                </button>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-5">

                <p><strong>Recipient ID:</strong> {selectedRecipient.id}</p>
                <p><strong>User ID:</strong> {selectedRecipient.user_id}</p>
                <p><strong>Username:</strong> {selectedRecipient.username}</p>
                <p><strong>Email:</strong> {selectedRecipient.email}</p>
                <p><strong>Name:</strong> {selectedRecipient.name}</p>
                <p><strong>Age:</strong> {selectedRecipient.age}</p>
                <p><strong>Gender:</strong> {selectedRecipient.gender}</p>
                <p><strong>Blood Group:</strong> {selectedRecipient.blood_group}</p>
                <p><strong>Phone:</strong> {selectedRecipient.phone}</p>
                <p><strong>Date of Birth:</strong> {selectedRecipient.date_of_birth || "Not provided"}</p>

                <div className="md:col-span-2">
                  <strong>Address:</strong>
                  <p className="mt-1">{selectedRecipient.address}</p>
                </div>

                <p>
                  <strong>Account Status:</strong>{" "}
                  {selectedRecipient.is_active ? "Active" : "Inactive"}
                </p>

              </div>

              <div className="flex justify-end mt-8">
                <button
                  onClick={() => setSelectedRecipient(null)}
                  className="px-6 py-3 rounded-lg bg-gray-200 text-gray-700 font-semibold hover:bg-gray-300"
                >
                  Close
                </button>
              </div>

            </div>
          </div>
        )}

        {/* EDIT MODAL */}
        {editingRecipient && (

          <div className="fixed inset-0 z-50 bg-black/50 flex items-center justify-center p-4">

            <div className="bg-white rounded-2xl shadow-2xl w-full max-w-3xl max-h-[90vh] overflow-y-auto">

              <div className="flex items-center justify-between p-6 border-b">

                <div>
                  <h2 className="text-2xl font-bold text-gray-800">
                    Edit Recipient
                  </h2>

                  <p className="text-gray-500 mt-1">
                    Recipient ID: {editingRecipient.id}
                  </p>
                </div>

                <button
                  onClick={() => setEditingRecipient(null)}
                  className="text-2xl text-gray-500 hover:text-red-600"
                >
                  ✕
                </button>

              </div>

              <form onSubmit={handleUpdate} className="p-6">

                <div className="grid grid-cols-1 md:grid-cols-2 gap-5">

                  <div>
                    <label className="block font-semibold mb-2">Name</label>
                    <input
                      type="text"
                      name="name"
                      value={editForm.name}
                      onChange={handleEditChange}
                      className="w-full px-4 py-3 border rounded-lg outline-none"
                      required
                    />
                  </div>

                  <div>
                    <label className="block font-semibold mb-2">Age</label>
                    <input
                      type="number"
                      name="age"
                      value={editForm.age}
                      onChange={handleEditChange}
                      className="w-full px-4 py-3 border rounded-lg outline-none"
                      required
                    />
                  </div>

                  <div>
                    <label className="block font-semibold mb-2">Gender</label>
                    <select
                      name="gender"
                      value={editForm.gender}
                      onChange={handleEditChange}
                      className="w-full px-4 py-3 border rounded-lg outline-none"
                      required
                    >
                      <option value="">Select Gender</option>
                      <option value="Male">Male</option>
                      <option value="Female">Female</option>
                      <option value="Other">Other</option>
                    </select>
                  </div>

                  <div>
                    <label className="block font-semibold mb-2">Blood Group</label>
                    <select
                      name="blood_group"
                      value={editForm.blood_group}
                      onChange={handleEditChange}
                      className="w-full px-4 py-3 border rounded-lg outline-none"
                      required
                    >
                      <option value="">Select Blood Group</option>
                      <option value="A+">A+</option>
                      <option value="A-">A-</option>
                      <option value="B+">B+</option>
                      <option value="B-">B-</option>
                      <option value="AB+">AB+</option>
                      <option value="AB-">AB-</option>
                      <option value="O+">O+</option>
                      <option value="O-">O-</option>
                    </select>
                  </div>

                  <div>
                    <label className="block font-semibold mb-2">Phone</label>
                    <input
                      type="text"
                      name="phone"
                      value={editForm.phone}
                      onChange={handleEditChange}
                      className="w-full px-4 py-3 border rounded-lg outline-none"
                      required
                    />
                  </div>

                  <div>
                    <label className="block font-semibold mb-2">Date of Birth</label>
                    <input
                      type="date"
                      name="date_of_birth"
                      value={editForm.date_of_birth}
                      onChange={handleEditChange}
                      className="w-full px-4 py-3 border rounded-lg outline-none"
                    />
                  </div>

                  <div className="md:col-span-2">
                    <label className="block font-semibold mb-2">Address</label>
                    <textarea
                      name="address"
                      value={editForm.address}
                      onChange={handleEditChange}
                      rows="3"
                      className="w-full px-4 py-3 border rounded-lg outline-none"
                      required
                    />
                  </div>

                </div>

                <div className="flex justify-end gap-4 mt-8">

                  <button
                    type="button"
                    onClick={() => setEditingRecipient(null)}
                    className="px-6 py-3 rounded-lg bg-gray-200 text-gray-700 font-semibold hover:bg-gray-300"
                  >
                    Cancel
                  </button>

                  <button
                    type="submit"
                    className="px-6 py-3 rounded-lg bg-red-600 text-white font-semibold hover:bg-red-700"
                  >
                    Save Changes
                  </button>

                </div>

              </form>

            </div>
          </div>
        )}

      </div>
    </div>
  );
}

export default TotalRecipient;
