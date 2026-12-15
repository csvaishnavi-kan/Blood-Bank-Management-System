import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import api from "../../services/api";

function TotalDonor() {
  const navigate = useNavigate();

  const [donors, setDonors] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const [search, setSearch] = useState("");
  const [selectedDonor, setSelectedDonor] = useState(null);

  const [editingDonor, setEditingDonor] = useState(null);

  const [editForm, setEditForm] = useState({
    name: "",
    age: "",
    gender: "",
    blood_group: "",
    phone: "",
    address: "",
    date_of_birth: "",
    emergency_contact: "",
    communication_preferences: "",
  });

  // -----------------------------
  // FETCH ALL DONORS
  // -----------------------------

  const fetchDonors = async () => {
    try {
      setLoading(true);

      const response = await api.get("/donors/");

      setDonors(response.data);
      setError("");
    } catch (err) {
      console.error(err);

      setError(
        err.response?.data?.message ||
          "Failed to load donor information"
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDonors();
  }, []);

  // -----------------------------
  // CALCULATE COUNTS
  // -----------------------------

  const totalDonors = donors.length;

  const activeDonors = donors.filter(
    (donor) => donor.status === "Active"
  ).length;

  const inactiveDonors = donors.filter(
    (donor) => donor.status === "Inactive"
  ).length;

  /*
    This is currently calculated from donors.

    Later, if your system has a specific
    "persons supported" calculation from
    blood requests/transfusions, we can
    connect this card to that backend data.
  */
  const totalPersonsSupported = donors.length;

  // -----------------------------
  // SEARCH
  // -----------------------------

  const filteredDonors = donors.filter((donor) => {
    const searchText = search.toLowerCase();

    return (
      String(donor.id).includes(searchText) ||
      String(donor.user_id).includes(searchText) ||
      donor.name?.toLowerCase().includes(searchText) ||
      donor.blood_group?.toLowerCase().includes(searchText) ||
      donor.phone?.toLowerCase().includes(searchText) ||
      donor.address?.toLowerCase().includes(searchText)
    );
  });

  // -----------------------------
  // OPEN EDIT
  // -----------------------------

  const handleEdit = (donor) => {
    setEditingDonor(donor);

    setEditForm({
      name: donor.name || "",
      age: donor.age || "",
      gender: donor.gender || "",
      blood_group: donor.blood_group || "",
      phone: donor.phone || "",
      address: donor.address || "",
      date_of_birth: donor.date_of_birth || "",
      emergency_contact: donor.emergency_contact || "",
      communication_preferences:
        donor.communication_preferences || "",
    });
  };

  // -----------------------------
  // HANDLE EDIT INPUT
  // -----------------------------

  const handleEditChange = (e) => {
    const { name, value } = e.target;

    setEditForm((previous) => ({
      ...previous,
      [name]: value,
    }));
  };

  // -----------------------------
  // UPDATE DONOR
  // -----------------------------

  const handleUpdate = async (e) => {
    e.preventDefault();

    try {
      await api.put(
        `/donors/${editingDonor.id}`,
        editForm
      );

      alert("Donor information updated successfully.");

      setEditingDonor(null);

      fetchDonors();
    } catch (err) {
      console.error(err);

      alert(
        err.response?.data?.message ||
          "Failed to update donor information."
      );
    }
  };

  // -----------------------------
  // ACTIVATE / DEACTIVATE
  // -----------------------------

  const handleStatusChange = async (donor) => {
    const currentlyActive = donor.status === "Active";

    const action = currentlyActive
      ? "deactivate"
      : "activate";

    const confirmed = window.confirm(
      `Are you sure you want to ${action} ${donor.name}?`
    );

    if (!confirmed) {
      return;
    }

    try {
      await api.put(
        `/donors/${donor.id}/status`,
        {
          is_active: !currentlyActive,
        }
      );

      fetchDonors();
    } catch (err) {
      console.error(err);

      alert(
        err.response?.data?.message ||
          `Failed to ${action} donor.`
      );
    }
  };

  // -----------------------------
  // REPORT
  // -----------------------------

  const handleReport = async () => {
  if (!selectedDonor) {
    alert("Please select a donor before generating the report.");
    return;
  }

  try {
    const response = await api.get(
      `/donors/${selectedDonor.id}/report`,
      {
        responseType: "blob",
      }
    );

    const pdfBlob = new Blob([response.data], {
      type: "application/pdf",
    });

    const downloadUrl = window.URL.createObjectURL(pdfBlob);

    const link = document.createElement("a");
    link.href = downloadUrl;
    link.download = `REIVA_Donor_${selectedDonor.id}_Report.pdf`;

    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);

    // Revoke the URL after the browser starts downloading
    setTimeout(() => {
      window.URL.revokeObjectURL(downloadUrl);
    }, 1000);

  } catch (err) {
    console.error("Report download error:", err);
    alert("Failed to generate donor report. Please try again.");
  }
};

  return (
    <div
      className="min-h-screen bg-cover bg-center bg-fixed"
      style={{
        backgroundImage:
          "url('/dashboard-card-bg.png')",
      }}
    >
      {/* DARK OVERLAY */}
      <div className="min-h-screen bg-black/10">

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

        {/* ================= MAIN ================= */}

        <main className="max-w-7xl mx-auto px-6 py-8">

          {/* PAGE TITLE */}

          <div className="mb-8">
            <h2 className="text-3xl font-bold text-white">
              Donor Management
            </h2>

            <p className="text-white/80 mt-2">
              View, edit, activate and deactivate registered donors.
            </p>
          </div>

          {/* ================= SUMMARY CARDS ================= */}

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">

            {/* TOTAL DONORS */}

            <div
              className="bg-white/85 backdrop-blur-md rounded-2xl p-6
                         shadow-xl border border-white/50"
            >
              <p className="text-black font-medium">
                Total Donors
              </p>

              <h3 className="text-4xl font-bold text-red-600 mt-2">
                {loading ? "..." : totalDonors}
              </h3>

              <p className="text-sm text-gray-500 mt-2">
                Registered donors
              </p>
            </div>

            {/* ACTIVE DONORS */}

            <div
              className="bg-white/85 backdrop-blur-md rounded-2xl p-6
                         shadow-xl border border-white/50"
            >
              <p className="text-black font-medium">
                Active Donors
              </p>

              <h3 className="text-4xl font-bold text-green-600 mt-2">
                {loading ? "..." : activeDonors}
              </h3>

              <p className="text-sm text-gray-500 mt-2">
                Currently active
              </p>
            </div>

            {/* INACTIVE DONORS */}

            <div
              className="bg-white/85 backdrop-blur-md rounded-2xl p-6
                         shadow-xl border border-white/50"
            >
              <p className="text-black font-medium">
                Inactive Donors
              </p>

              <h3 className="text-4xl font-bold text-gray-600 mt-2">
                {loading ? "..." : inactiveDonors}
              </h3>

              <p className="text-sm text-gray-500 mt-2">
                Deactivated accounts
              </p>
            </div>

            {/* PERSONS SUPPORTED */}

            <div
              className="bg-white/85 backdrop-blur-md rounded-2xl p-6
                         shadow-xl border border-white/50"
            >
              <p className="text-black font-medium">
                Total Persons Supported
              </p>

              <h3 className="text-4xl font-bold text-blue-600 mt-2">
                {loading ? "..." : totalPersonsSupported}
              </h3>

              <p className="text-sm text-gray-500 mt-2">
                Donor records
              </p>
            </div>

          </div>

          {/* ================= SEARCH + REPORT ================= */}

          <div
            className="bg-white/85 backdrop-blur-md rounded-2xl
                       shadow-xl p-5 mb-6"
          >

            <div className="flex flex-col md:flex-row gap-4 md:items-center md:justify-between">

              <input
                type="text"
                placeholder="Search by ID, name, blood group, phone..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                className="w-full md:w-2/3 px-4 py-3 rounded-lg
                           border border-gray-300 outline-none
                           focus:ring-2 focus:ring-red-400"
              />

              <button
                onClick={handleReport}
                className="px-6 py-3 rounded-lg bg-gray-800
                           text-white font-semibold
                           hover:bg-gray-900 transition"
              >
                Generate Report
              </button>

            </div>

          </div>

          {/* ================= ERROR ================= */}

          {error && (
            <div className="bg-red-100 text-red-700 p-4 rounded-lg mb-6">
              {error}
            </div>
          )}

          {/* ================= DONOR TABLE ================= */}

          <div
            className="bg-white/90 backdrop-blur-md rounded-2xl
                       shadow-xl overflow-hidden"
          >

            <div className="p-6 border-b">
              <h3 className="text-xl font-bold text-red-950">
                Donor Information
              </h3>

              <p className="text-gray-500 mt-1">
                {filteredDonors.length} donor(s) displayed
              </p>
            </div>

            {loading ? (
              <div className="p-10 text-center text-gray-500">
                Loading donors...
              </div>
            ) : filteredDonors.length === 0 ? (
              <div className="p-10 text-center text-gray-500">
                No donors found.
              </div>
            ) : (
              <div className="overflow-x-auto">

                <table className="w-full text-left">

                  <thead className="bg-red-100">

                    <tr>

                      <th className="px-5 py-4 font-semibold">
                        ID
                      </th>

                      <th className="px-5 py-4 font-semibold">
                        User ID
                      </th>

                      <th className="px-5 py-4 font-semibold">
                        Name
                      </th>

                      <th className="px-5 py-4 font-semibold">
                        Age
                      </th>

                      <th className="px-5 py-4 font-semibold">
                        Gender
                      </th>

                      <th className="px-5 py-4 font-semibold">
                        Blood Group
                      </th>

                      <th className="px-5 py-4 font-semibold">
                        Phone
                      </th>

                      <th className="px-5 py-4 font-semibold">
                        Address
                      </th>

                      <th className="px-5 py-4 font-semibold">
                        Status
                      </th>

                      <th className="px-5 py-4 font-semibold">
                        Actions
                      </th>

                    </tr>

                  </thead>

                  <tbody>

                    {filteredDonors.map((donor) => (

                      <tr
                        key={donor.id}
                        onClick={() => setSelectedDonor(donor)}
                        className={`border-t cursor-pointer transition ${
                          selectedDonor?.id === donor.id
                            ? "bg-red-100"
                            : "hover:bg-gray-50"
                        }`}
                      >

                        <td className="px-5 py-4">
                          {donor.id}
                        </td>

                        <td className="px-5 py-4">
                          {donor.user_id}
                        </td>

                        <td className="px-5 py-4 font-semibold">
                          {donor.name}
                        </td>

                        <td className="px-5 py-4">
                          {donor.age}
                        </td>

                        <td className="px-5 py-4">
                          {donor.gender}
                        </td>

                        <td className="px-5 py-4">

                          <span
                            className="px-3 py-1 rounded-full
                                       bg-red-100 text-red-700
                                       font-semibold"
                          >
                            {donor.blood_group}
                          </span>

                        </td>

                        <td className="px-5 py-4">
                          {donor.phone}
                        </td>

                        <td className="px-5 py-4 min-w-[180px]">
                          {donor.address}
                        </td>

                        <td className="px-5 py-4">

                          {donor.status === "Active" ? (

                            <span
                              className="px-3 py-1 rounded-full
                                         bg-green-100 text-green-700
                                         font-semibold"
                            >
                              Active
                            </span>

                          ) : (

                            <span
                              className="px-3 py-1 rounded-full
                                         bg-gray-200 text-gray-700
                                         font-semibold"
                            >
                              Inactive
                            </span>

                          )}

                        </td>

                        <td className="px-5 py-4">

                          <div className="flex flex-col gap-2">

                            {/* EDIT */}

                            <button
                              onClick={() => handleEdit(donor)}
                              className="px-4 py-2 rounded-lg
                                         bg-blue-600 text-white
                                         font-semibold
                                         hover:bg-blue-700 transition"
                            >
                              Edit
                            </button>

                            {/* ACTIVATE / DEACTIVATE */}

                            <button
                              onClick={() =>
                                handleStatusChange(donor)
                              }
                              className={`px-4 py-2 rounded-lg
                                text-white font-semibold transition
                                ${
                                  donor.status === "Active"
                                    ? "bg-red-600 hover:bg-red-700"
                                    : "bg-green-600 hover:bg-green-700"
                                }`}
                            >
                              {donor.status === "Active"
                                ? "Deactivate"
                                : "Activate"}
                            </button>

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

        {/* ================= EDIT MODAL ================= */}

        {editingDonor && (

          <div
            className="fixed inset-0 z-50 bg-black/50
                       flex items-center justify-center p-4"
          >

            <div
              className="bg-white rounded-2xl shadow-2xl
                         w-full max-w-3xl max-h-[90vh]
                         overflow-y-auto"
            >

              {/* MODAL HEADER */}

              <div
                className="flex items-center justify-between
                           p-6 border-b"
              >

                <div>
                  <h2 className="text-2xl font-bold text-gray-800">
                    Edit Donor
                  </h2>

                  <p className="text-gray-500 mt-1">
                    Donor ID: {editingDonor.id}
                  </p>
                </div>

                <button
                  onClick={() => setEditingDonor(null)}
                  className="text-2xl text-gray-500
                             hover:text-red-600"
                >
                  ✕
                </button>

              </div>

              {/* EDIT FORM */}

              <form
                onSubmit={handleUpdate}
                className="p-6"
              >

                <div className="grid grid-cols-1 md:grid-cols-2 gap-5">

                  {/* NAME */}

                  <div>
                    <label className="block font-semibold mb-2">
                      Name
                    </label>

                    <input
                      type="text"
                      name="name"
                      value={editForm.name}
                      onChange={handleEditChange}
                      className="w-full px-4 py-3 border
                                 rounded-lg focus:ring-2
                                 focus:ring-red-400 outline-none"
                      required
                    />
                  </div>

                  {/* AGE */}

                  <div>
                    <label className="block font-semibold mb-2">
                      Age
                    </label>

                    <input
                      type="number"
                      name="age"
                      value={editForm.age}
                      onChange={handleEditChange}
                      className="w-full px-4 py-3 border
                                 rounded-lg focus:ring-2
                                 focus:ring-red-400 outline-none"
                      required
                    />
                  </div>

                  {/* GENDER */}

                  <div>
                    <label className="block font-semibold mb-2">
                      Gender
                    </label>

                    <select
                      name="gender"
                      value={editForm.gender}
                      onChange={handleEditChange}
                      className="w-full px-4 py-3 border
                                 rounded-lg outline-none"
                    >
                      <option value="">
                        Select Gender
                      </option>

                      <option value="Male">
                        Male
                      </option>

                      <option value="Female">
                        Female
                      </option>

                      <option value="Other">
                        Other
                      </option>

                    </select>
                  </div>

                  {/* BLOOD GROUP */}

                  <div>
                    <label className="block font-semibold mb-2">
                      Blood Group
                    </label>

                    <select
                      name="blood_group"
                      value={editForm.blood_group}
                      onChange={handleEditChange}
                      className="w-full px-4 py-3 border
                                 rounded-lg outline-none"
                    >
                      <option value="">
                        Select Blood Group
                      </option>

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

                  {/* PHONE */}

                  <div>
                    <label className="block font-semibold mb-2">
                      Phone
                    </label>

                    <input
                      type="text"
                      name="phone"
                      value={editForm.phone}
                      onChange={handleEditChange}
                      className="w-full px-4 py-3 border
                                 rounded-lg outline-none"
                    />
                  </div>

                  {/* DOB */}

                  <div>
                    <label className="block font-semibold mb-2">
                      Date of Birth
                    </label>

                    <input
                      type="date"
                      name="date_of_birth"
                      value={editForm.date_of_birth}
                      onChange={handleEditChange}
                      className="w-full px-4 py-3 border
                                 rounded-lg outline-none"
                    />
                  </div>

                  {/* ADDRESS */}

                  <div className="md:col-span-2">

                    <label className="block font-semibold mb-2">
                      Address
                    </label>

                    <textarea
                      name="address"
                      value={editForm.address}
                      onChange={handleEditChange}
                      rows="3"
                      className="w-full px-4 py-3 border
                                 rounded-lg outline-none"
                    />

                  </div>

                  {/* EMERGENCY CONTACT */}

                  <div>

                    <label className="block font-semibold mb-2">
                      Emergency Contact
                    </label>

                    <input
                      type="text"
                      name="emergency_contact"
                      value={editForm.emergency_contact}
                      onChange={handleEditChange}
                      className="w-full px-4 py-3 border
                                 rounded-lg outline-none"
                    />

                  </div>

                  {/* COMMUNICATION */}

                  <div>

                    <label className="block font-semibold mb-2">
                      Communication Preferences
                    </label>

                    <input
                      type="text"
                      name="communication_preferences"
                      value={
                        editForm.communication_preferences
                      }
                      onChange={handleEditChange}
                      className="w-full px-4 py-3 border
                                 rounded-lg outline-none"
                    />

                  </div>

                </div>

                {/* BUTTONS */}

                <div className="flex justify-end gap-4 mt-8">

                  <button
                    type="button"
                    onClick={() => setEditingDonor(null)}
                    className="px-6 py-3 rounded-lg
                               bg-gray-200 text-gray-700
                               font-semibold hover:bg-gray-300"
                  >
                    Cancel
                  </button>

                  <button
                    type="submit"
                    className="px-6 py-3 rounded-lg
                               bg-red-600 text-white
                               font-semibold hover:bg-red-700"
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

export default TotalDonor;