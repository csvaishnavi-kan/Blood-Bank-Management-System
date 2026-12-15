import React, { useCallback, useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import api from "../../services/api";

function Donation() {
  const navigate = useNavigate();

  const [donations, setDonations] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [approvalLoading, setApprovalLoading] = useState(null);
  const [rejectionLoading, setRejectionLoading] = useState(null);
  const [expiryDates, setExpiryDates] = useState({});
  const [activeFilter, setActiveFilter] = useState("all");
  const [searchTerm, setSearchTerm] = useState("");
  const [bloodGroupFilter, setBloodGroupFilter] = useState("all");
  const [selectedDonation, setSelectedDonation] = useState(null);
  const [rejectionDonation, setRejectionDonation] = useState(null);
  const [rejectionReason, setRejectionReason] = useState("");

  // Campus blood drive management
  const [drives, setDrives] = useState([]);
  const [drivesLoading, setDrivesLoading] = useState(true);
  const [driveError, setDriveError] = useState("");
  const [driveSuccess, setDriveSuccess] = useState("");
  const [selectedDrive, setSelectedDrive] = useState(null);
  const [driveRegistrations, setDriveRegistrations] = useState([]);
  const [registrationsLoading, setRegistrationsLoading] = useState(false);
  const [driveModalOpen, setDriveModalOpen] = useState(false);
  const [editingDriveId, setEditingDriveId] = useState(null);
  const [driveSaving, setDriveSaving] = useState(false);
  const [registrationUpdating, setRegistrationUpdating] = useState(null);
  const [driveForm, setDriveForm] = useState({
    drive_name: "", description: "", venue: "", start_date: "", end_date: "", status: "upcoming"
  });

  const fetchDrives = useCallback(async () => {
    setDrivesLoading(true);
    setDriveError("");
    try {
      const response = await api.get("/blood-drives/all");
      setDrives(Array.isArray(response.data?.drives) ? response.data.drives : []);
    } catch (err) {
      setDriveError(err.response?.data?.message || "Unable to load campus blood drives.");
    } finally {
      setDrivesLoading(false);
    }
  }, []);

  const fetchDriveRegistrations = async (drive) => {
    setSelectedDrive(drive);
    setRegistrationsLoading(true);
    setDriveError("");
    try {
      const response = await api.get(`/blood-drives/admin/${drive.drive_id}/registrations`);
      setDriveRegistrations(Array.isArray(response.data?.registrations) ? response.data.registrations : []);
    } catch (err) {
      setDriveRegistrations([]);
      setDriveError(err.response?.data?.message || "Unable to load registrations for this drive.");
    } finally {
      setRegistrationsLoading(false);
    }
  };

  const openCreateDrive = () => {
    setEditingDriveId(null);
    setDriveForm({ drive_name: "", description: "", venue: "", start_date: "", end_date: "", status: "upcoming" });
    setDriveModalOpen(true);
    setDriveError("");
  };

  const openEditDrive = (drive) => {
    setEditingDriveId(drive.drive_id);
    setDriveForm({
      drive_name: drive.drive_name || "", description: drive.description || "", venue: drive.venue || "",
      start_date: drive.start_date || "", end_date: drive.end_date || "", status: drive.status || "upcoming"
    });
    setDriveModalOpen(true);
    setDriveError("");
  };

  const saveDrive = async (event) => {
    event.preventDefault();
    setDriveSaving(true);
    setDriveError("");
    setDriveSuccess("");
    try {
      const payload = { ...driveForm };
      const response = editingDriveId
        ? await api.put(`/blood-drives/admin/${editingDriveId}`, payload)
        : await api.post("/blood-drives/admin/create", payload);
      setDriveSuccess(response.data?.message || "Blood drive saved successfully.");
      setDriveModalOpen(false);
      await fetchDrives();
    } catch (err) {
      setDriveError(err.response?.data?.message || "Unable to save blood drive.");
    } finally {
      setDriveSaving(false);
    }
  };

  const updateRegistration = async (registrationId, status) => {
    setRegistrationUpdating(registrationId);
    setDriveError("");
    setDriveSuccess("");
    try {
      const response = await api.put(`/blood-drives/admin/registrations/${registrationId}`, { status });
      setDriveSuccess(response.data?.message || "Registration status updated.");
      if (selectedDrive) await fetchDriveRegistrations(selectedDrive);
      await fetchDrives();
    } catch (err) {
      setDriveError(err.response?.data?.message || "Unable to update registration status.");
    } finally {
      setRegistrationUpdating(null);
    }
  };

  const fetchDonations = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      const response = await api.get("/donations/admin/all");
      const records = Array.isArray(response.data?.donations)
        ? response.data.donations
        : [];
      setDonations(records);

      setSelectedDonation((current) => {
        if (!current) return current;
        return records.find(
          (item) => item.donation_id === current.donation_id
        ) || null;
      });
    } catch (err) {
      setError(
        err.response?.data?.message || "Unable to load donation records."
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchDonations();
  }, [fetchDonations]);

  useEffect(() => {
    fetchDrives();
  }, [fetchDrives]);

  const pendingDonations = donations.filter(
    (donation) => donation.status === "pending"
  );
  const completedDonations = donations.filter(
    (donation) => donation.status === "completed"
  );
  const rejectedDonations = donations.filter(
    (donation) => donation.status === "rejected"
  );

  const completedUnits = completedDonations.reduce(
    (total, donation) => total + (Number(donation.quantity) || 0),
    0
  );

  const bloodGroups = useMemo(
    () => [...new Set(donations.map((item) => item.blood_group).filter(Boolean))].sort(),
    [donations]
  );

  const filteredDonations = useMemo(() => {
    const query = searchTerm.trim().toLowerCase();

    return donations.filter((donation) => {
      const matchesStatus =
        activeFilter === "all" || donation.status === activeFilter;
      const matchesBloodGroup =
        bloodGroupFilter === "all" || donation.blood_group === bloodGroupFilter;
      const matchesSearch =
        !query ||
        String(donation.donation_id ?? "").toLowerCase().includes(query) ||
        String(donation.donor_name ?? "").toLowerCase().includes(query) ||
        String(donation.donor_phone ?? "").toLowerCase().includes(query);

      return matchesStatus && matchesBloodGroup && matchesSearch;
    });
  }, [donations, activeFilter, bloodGroupFilter, searchTerm]);


  
  // Display only one row for each donor
  const uniqueDonations = useMemo(() => {
    const seenDonors = new Set();

    return filteredDonations.filter((donation) => {
      const donorKey = donation.donor_id;

      if (seenDonors.has(donorKey)) {
        return false;
      }

      seenDonors.add(donorKey);
      return true;
    });
  }, [filteredDonations]);


  const getMinimumExpiryDate = (donationDate) => {
    const today = new Date();
    const minimum = new Date(`${donationDate}T00:00:00`);
    minimum.setDate(minimum.getDate() + 1);
    const earliestDate = minimum > today ? minimum : today;
    return earliestDate.toISOString().split("T")[0];
  };

  const handleExpiryChange = (donationId, value) => {
    setExpiryDates((previous) => ({ ...previous, [donationId]: value }));
  };

  const handleApprove = async (donation) => {
    const donationId = donation.donation_id;
    const expiryDate = expiryDates[donationId];

    if (!expiryDate) {
      setError("Please select an expiry date before approval.");
      return;
    }

    setError("");
    setSuccess("");
    setApprovalLoading(donationId);

    try {
      const response = await api.put(
        `/donations/admin/${donationId}/approve`,
        { expiry_date: expiryDate }
      );

      setSuccess(
        response.data?.message ||
          `Donation #${donationId} approved successfully.`
      );

      setExpiryDates((previous) => {
        const updated = { ...previous };
        delete updated[donationId];
        return updated;
      });

      await fetchDonations();
    } catch (err) {
      setError(
        err.response?.data?.message || "Unable to approve donation."
      );
    } finally {
      setApprovalLoading(null);
    }
  };

  const openRejectionModal = (donation) => {
    setError("");
    setRejectionReason("");
    setRejectionDonation(donation);
  };

  const closeRejectionModal = () => {
    if (rejectionLoading !== null) return;
    setRejectionDonation(null);
    setRejectionReason("");
  };

  const handleReject = async () => {
    if (!rejectionDonation) return;

    const donationId = rejectionDonation.donation_id;
    const reason = rejectionReason.trim();

    if (!reason) {
      setError("Please enter a reason for rejecting this donation.");
      return;
    }

    setError("");
    setSuccess("");
    setRejectionLoading(donationId);

    try {
      const response = await api.put(
        `/donations/admin/${donationId}/reject`,
        { rejection_reason: reason }
      );

      setSuccess(
        response.data?.message ||
          `Donation #${donationId} rejected successfully.`
      );

      setRejectionDonation(null);
      setRejectionReason("");
      setSelectedDonation(null);
      await fetchDonations();
    } catch (err) {
      setError(
        err.response?.data?.message || "Unable to reject donation."
      );
    } finally {
      setRejectionLoading(null);
    }
  };

  const getStatusBadge = (status) => {
    const styles = {
      pending: "bg-amber-100 text-amber-800",
      completed: "bg-green-100 text-green-800",
      rejected: "bg-red-100 text-red-800",
    };
    const labels = {
      pending: "◷ Pending",
      completed: "✓ Completed",
      rejected: "⊗ Rejected",
    };

    return (
      <span
        className={`inline-flex whitespace-nowrap items-center rounded-full px-3 py-1 text-xs font-bold ${
          styles[status] || "bg-gray-100 text-gray-700"
        }`}
      >
        {labels[status] || status || "Unknown"}
      </span>
    );
  };

  const labTests = [
    ["HBsAg", "hbsag_result"],
    ["HIV", "hiv_result"],
    ["HCV", "hcv_result"],
    ["Syphilis", "syphilis_result"],
    ["Malaria", "malaria_result"],
    ["Antibody Screen", "antibody_screen_result"],
  ];

  const isDonationEligible = (donation) => {
    const screening = donation.screening;
    if (!screening) return false;

    const infectionTests = [
      "hbsag_result",
      "hiv_result",
      "hcv_result",
      "syphilis_result",
      "malaria_result",
    ];

    const allInfectionTestsPassed = infectionTests.every(
      (field) => screening[field] === "non-reactive"
    );

    return (
      screening.eligibility_status === "eligible" &&
      screening.deferral_status === "none" &&
      allInfectionTestsPassed &&
      screening.antibody_screen_result === "negative"
    );
  };

  const formatDate = (dateValue) => {
    if (!dateValue) return "Not recorded";
    const parsed = new Date(`${String(dateValue).slice(0, 10)}T00:00:00`);
    return Number.isNaN(parsed.getTime())
      ? "Not recorded"
      : parsed.toLocaleDateString("en-IN", {
          day: "2-digit",
          month: "short",
          year: "numeric",
        });
  };

  const formatDateTime = (dateValue) => {
    if (!dateValue) return "Not recorded";
    const parsed = new Date(String(dateValue).replace(" ", "T"));
    return Number.isNaN(parsed.getTime())
      ? formatDate(dateValue)
      : parsed.toLocaleString("en-IN", {
          day: "2-digit",
          month: "short",
          year: "numeric",
          hour: "2-digit",
          minute: "2-digit",
        });
  };

const donationTrendData = useMemo(() => {
  const grouped = {};

  donations.forEach((donation) => {
    if (!donation.donation_date) return;
    if (donation.status !== "completed" && donation.status !== "pending") return;

    const date = String(donation.donation_date).slice(0, 10);

    if (!grouped[date]) {
      grouped[date] = {
        date,
        completed: 0,
        pending: 0,
      };
    }

    const units = Number(donation.quantity) || 0;

    if (donation.status === "completed") {
      grouped[date].completed += units;
    } else if (donation.status === "pending") {
      grouped[date].pending += units;
    }
  });

  return Object.values(grouped)
    .sort((a, b) => a.date.localeCompare(b.date))
    .map((item) => ({
      ...item,
      total: item.completed + item.pending,
      label: new Date(`${item.date}T00:00:00`).toLocaleDateString(
        "en-IN",
        { day: "2-digit", month: "short" }
      ),
    }));
}, [donations]);

const maxTrend = Math.max(
  1,
  ...donationTrendData.map((day) => day.total)
);



const trendTotalUnits = donationTrendData.reduce(
  (sum, day) => sum + day.total,
  0
);

const trendDateCount = donationTrendData.length;
const hasTrendData = donationTrendData.length > 0;


  const selectStatus = (status) => {
    setActiveFilter(status);
    setSelectedDonation(null);
  };

  const detail = selectedDonation;
  const detailScreening = detail?.screening;
  const detailEligible = detail ? isDonationEligible(detail) : false;

  const eligibleCount = donations.filter(
    (donation) => isDonationEligible(donation)
  ).length;

  const screeningPendingCount = donations.filter(
    (donation) => !donation.screening
  ).length;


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

      <main className="mx-auto max-w-[1500px] space-y-5 px-3 py-5 sm:px-5 lg:px-7">
        {error && (
          <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm font-medium text-red-800">
            {error}
          </div>
        )}
        {success && (
          <div className="rounded-lg border border-green-200 bg-green-50 px-4 py-3 text-sm font-medium text-green-800">
            {success}
          </div>
        )}

        {/* SUMMARY CARDS */}
        <section className="grid grid-cols-1 gap-3 sm:grid-cols-2 xl:grid-cols-5">
          <div className="flex min-h-[104px] items-center gap-3 rounded-2xl border border-rose-100 bg-rose-50 px-4 py-3 shadow-sm">
            <div className="flex h-14 w-14 shrink-0 items-center justify-center rounded-full bg-rose-100 p-1">
            <img src="/total-donors.png" alt="Total Donors" className="h-full w-full object-contain rounded-full"/>
          </div>
            <div>
              <p className="text-sm font-bold text-gray-800">Total Donations</p>
              <p className="text-3xl font-extrabold text-gray-950">{donations.length.toLocaleString("en-IN")}</p>
              <p className="text-xs font-semibold text-rose-700">All records</p>
            </div>
          </div>

        <div className="flex min-h-[104px] items-center gap-3 rounded-2xl border border-green-100 bg-green-50 px-4 py-3 shadow-sm">

          {/* Icon */}
          <div className="flex h-14 w-14 shrink-0 items-center justify-center rounded-full bg-green-100 p-1">
            <img
              src="/donation-history.png"
              alt="Completed Donations"
              className="h-full w-full rounded-full object-contain"
            />
          </div>

          {/* Content */}
          <div>
            <p className="text-sm font-bold text-gray-800">Completed</p>
        
           <p className="text-3xl font-extrabold text-gray-950">
              {completedDonations.length.toLocaleString("en-IN")}
            </p>

            <p className="text-xs font-semibold text-green-700">
              Approved donations
            </p>
          </div>

        </div>

          <div className="flex min-h-[104px] items-center gap-3 rounded-2xl border border-amber-100 bg-amber-50 px-4 py-3 shadow-sm">
            <div className="flex h-14 w-14 shrink-0 items-center justify-center rounded-full bg-amber-100 p-1">
              <img src="/pending.png" alt="Pending Donations" className="h-full w-full object-contain rounded-full"/>
            </div>
            <div>
              <p className="text-sm font-bold text-gray-800">Pending</p>
              <p className="text-3xl font-extrabold text-gray-950">{pendingDonations.length.toLocaleString("en-IN")}</p>
              <p className="text-xs font-semibold text-amber-700">Awaiting review</p>
            </div>
          </div>

          <div className="flex min-h-[104px] items-center gap-3 rounded-2xl border border-red-100 bg-red-50 px-4 py-3 shadow-sm">
            <div className="flex h-14 w-14 shrink-0 items-center justify-center rounded-full bg-red-100 p-1">
              <img src="/rejected.png" alt="Rejected Donations" className="h-full w-full object-contain rounded-full"/>
            </div>

            <div>
              <p className="text-sm font-bold text-gray-800">Rejected</p>
              <p className="text-3xl font-extrabold text-gray-950">{rejectedDonations.length.toLocaleString("en-IN")}</p>
              <p className="text-xs font-semibold text-red-700">Not approved</p>
            </div>
          </div>
          <div className="flex min-h-[104px] items-center gap-3 rounded-2xl border border-purple-100 bg-purple-50 px-4 py-3 shadow-sm">
            <div className="flex h-14 w-14 shrink-0 items-center justify-center rounded-full bg-purple-100 p-1">
              <img src="/report-assests/Blood Drop and hemoglobin Icon.png" alt="Units Collected" className="h-full w-full rounded-full object-contain"/>
           </div>

           <div>
             <p className="text-sm font-bold text-gray-800">Units Collected</p>
             <p className="text-3xl font-extrabold text-gray-950">
               {completedUnits.toLocaleString("en-IN")}
             </p>
             <p className="text-xs font-semibold text-purple-700">
               Completed donation units
             </p>
           </div>
          </div>
        </section>

        {/* CAMPUS BLOOD DRIVE MANAGEMENT */}
        <section className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm sm:p-5">
          <div className="mb-4 flex flex-wrap items-start justify-between gap-3">
            <div>
              <p className="text-xs font-bold uppercase tracking-[0.16em] text-rose-700">Community outreach</p>
              <h2 className="mt-1 text-xl font-extrabold text-slate-900">Campus Blood Drive Management</h2>
              <p className="mt-1 text-sm text-slate-500">Manage campus events, donor registrations, attendance and completed collection units.</p>
            </div>
            <button type="button" onClick={openCreateDrive} className="rounded-lg bg-rose-700 px-4 py-2.5 text-sm font-bold text-white shadow-sm transition hover:bg-rose-800">+ Create blood drive</button>
          </div>

          {driveSuccess && <div className="mb-3 rounded-lg border border-green-200 bg-green-50 px-3 py-2 text-sm font-medium text-green-800">{driveSuccess}</div>}
          {driveError && <div className="mb-3 rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm font-medium text-red-800">{driveError}</div>}

          <div className="mb-4 grid grid-cols-1 gap-3 sm:grid-cols-3">
            <div className="rounded-xl bg-slate-50 p-3"><p className="text-xs font-semibold text-slate-500">Total drives</p><p className="mt-1 text-2xl font-extrabold text-slate-900">{drives.length}</p></div>
            <div className="rounded-xl bg-blue-50 p-3"><p className="text-xs font-semibold text-blue-700">Registered donors</p><p className="mt-1 text-2xl font-extrabold text-blue-900">{drives.reduce((sum, drive) => sum + (Number(drive.registrations_count) || 0), 0)}</p></div>
            <div className="rounded-xl bg-rose-50 p-3"><p className="text-xs font-semibold text-rose-700">Units collected</p><p className="mt-1 text-2xl font-extrabold text-rose-900">{drives.reduce((sum, drive) => sum + (Number(drive.units_collected) || 0), 0)}</p></div>
          </div>

          {drivesLoading ? (
            <div className="py-8 text-center text-sm text-slate-500">Loading campus blood drives...</div>
          ) : drives.length === 0 ? (
            <div className="rounded-xl border border-dashed border-slate-300 bg-slate-50 px-4 py-9 text-center"><p className="font-semibold text-slate-700">No campus blood drives yet</p><p className="mt-1 text-sm text-slate-500">Create a drive to start managing registrations and collected units.</p></div>
          ) : (
            <div className="grid grid-cols-1 gap-3 xl:grid-cols-2">
              {drives.map((drive) => {
                const statusClass = drive.status === "ongoing" ? "bg-green-100 text-green-800" : drive.status === "completed" ? "bg-slate-200 text-slate-700" : drive.status === "cancelled" ? "bg-red-100 text-red-700" : "bg-blue-100 text-blue-800";
                return (
                  <article key={drive.drive_id} className={`rounded-xl border p-4 transition ${selectedDrive?.drive_id === drive.drive_id ? "border-rose-400 bg-rose-50/40 ring-1 ring-rose-200" : "border-slate-200 bg-white hover:border-rose-200"}`}>
                    <div className="flex flex-wrap items-start justify-between gap-2">
                      <div className="min-w-0"><h3 className="font-bold text-slate-900">{drive.drive_name}</h3><p className="mt-1 text-sm text-slate-600">{drive.venue}</p></div>
                      <span className={`rounded-full px-2.5 py-1 text-xs font-bold capitalize ${statusClass}`}>{drive.status}</span>
                    </div>
                    {drive.description && <p className="mt-2 line-clamp-2 text-sm text-slate-500">{drive.description}</p>}
                    <p className="mt-3 text-xs font-medium text-slate-500">{formatDate(drive.start_date)} – {formatDate(drive.end_date)}</p>
                    <div className="mt-3 grid grid-cols-2 gap-2">
                      <div className="rounded-lg bg-slate-50 px-3 py-2"><p className="text-[11px] font-semibold text-slate-500">Registrations</p><p className="text-lg font-extrabold text-slate-900">{Number(drive.registrations_count) || 0}</p></div>
                      <div className="rounded-lg bg-rose-50 px-3 py-2"><p className="text-[11px] font-semibold text-rose-700">Collected units</p><p className="text-lg font-extrabold text-rose-900">{Number(drive.units_collected) || 0}</p></div>
                    </div>
                    <div className="mt-3 flex flex-wrap gap-2">
                      <button type="button" onClick={() => fetchDriveRegistrations(drive)} className="rounded-lg bg-slate-900 px-3 py-2 text-xs font-bold text-white hover:bg-slate-700">View registrations</button>
                      <button type="button" onClick={() => openEditDrive(drive)} className="rounded-lg border border-slate-300 px-3 py-2 text-xs font-bold text-slate-700 hover:bg-slate-50">Edit drive</button>
                    </div>
                  </article>
                );
              })}
            </div>
          )}

          {selectedDrive && (
            <div className="mt-5 overflow-hidden rounded-xl border border-slate-200">
              <div className="flex flex-wrap items-center justify-between gap-2 bg-slate-50 px-4 py-3">
                <div><h3 className="font-bold text-slate-900">Registrations · {selectedDrive.drive_name}</h3><p className="text-xs text-slate-500">Mark registered donors as attended or cancelled.</p></div>
                <button type="button" onClick={() => { setSelectedDrive(null); setDriveRegistrations([]); }} className="rounded-md px-2 py-1 text-sm font-semibold text-slate-500 hover:bg-slate-200">Close ×</button>
              </div>
              {registrationsLoading ? <p className="p-5 text-center text-sm text-slate-500">Loading registrations...</p> : driveRegistrations.length === 0 ? <p className="p-5 text-center text-sm text-slate-500">No registrations found for this drive.</p> : (
                <div className="overflow-x-auto"><table className="w-full min-w-[650px] text-left text-sm"><thead className="bg-white text-xs uppercase tracking-wide text-slate-500"><tr><th className="px-4 py-3">Donor</th><th className="px-4 py-3">Phone</th><th className="px-4 py-3">Blood group</th><th className="px-4 py-3">Status</th><th className="px-4 py-3">Update status</th></tr></thead><tbody className="divide-y divide-slate-100">{driveRegistrations.map((registration) => <tr key={registration.registration_id}><td className="px-4 py-3 font-semibold text-slate-900">{registration.donor_name || "Unknown"}<span className="block text-xs font-normal text-slate-500">Donor #{registration.donor_id}</span></td><td className="px-4 py-3 text-slate-600">{registration.phone || "—"}</td><td className="px-4 py-3">{registration.blood_group || "—"}</td><td className="px-4 py-3"><span className="rounded-full bg-slate-100 px-2.5 py-1 text-xs font-semibold capitalize text-slate-700">{registration.status}</span></td><td className="px-4 py-3"><select aria-label={`Update ${registration.donor_name} registration`} value={registration.status} disabled={registrationUpdating === registration.registration_id} onChange={(event) => updateRegistration(registration.registration_id, event.target.value)} className="rounded-lg border border-slate-300 bg-white px-2 py-1.5 text-xs outline-none focus:border-rose-500"><option value="registered">Registered</option><option value="attended">Attended</option><option value="cancelled">Cancelled</option></select></td></tr>)}</tbody></table></div>
              )}
            </div>
          )}
        </section>

        {/* CREATE / EDIT CAMPUS DRIVE */}
        {driveModalOpen && (
          <div className="fixed inset-0 z-[70] flex items-center justify-center bg-slate-950/60 p-3 backdrop-blur-sm" onClick={() => !driveSaving && setDriveModalOpen(false)} role="presentation">
            <form onSubmit={saveDrive} onClick={(event) => event.stopPropagation()} className="w-full max-w-xl space-y-4 rounded-2xl bg-white p-5 shadow-2xl">
              <div className="flex items-center justify-between"><div><h3 className="text-lg font-extrabold text-slate-900">{editingDriveId ? "Edit campus drive" : "Create campus drive"}</h3><p className="text-sm text-slate-500">Enter the event details below.</p></div><button type="button" disabled={driveSaving} onClick={() => setDriveModalOpen(false)} className="text-2xl text-slate-400 hover:text-slate-700">×</button></div>
              <div><label className="mb-1 block text-sm font-semibold text-slate-700">Drive name *</label><input required maxLength={150} value={driveForm.drive_name} onChange={(e) => setDriveForm({ ...driveForm, drive_name: e.target.value })} className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm outline-none focus:border-rose-500" placeholder="e.g. ABC College Blood Donation Camp" /></div>
              <div><label className="mb-1 block text-sm font-semibold text-slate-700">Venue *</label><input required maxLength={250} value={driveForm.venue} onChange={(e) => setDriveForm({ ...driveForm, venue: e.target.value })} className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm outline-none focus:border-rose-500" placeholder="Campus / building / location" /></div>
              <div><label className="mb-1 block text-sm font-semibold text-slate-700">Description</label><textarea rows={2} maxLength={1000} value={driveForm.description} onChange={(e) => setDriveForm({ ...driveForm, description: e.target.value })} className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm outline-none focus:border-rose-500" placeholder="Short event description" /></div>
              <div className="grid grid-cols-1 gap-3 sm:grid-cols-2"><div><label className="mb-1 block text-sm font-semibold text-slate-700">Start date *</label><input required type="date" value={driveForm.start_date} onChange={(e) => setDriveForm({ ...driveForm, start_date: e.target.value })} className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm" /></div><div><label className="mb-1 block text-sm font-semibold text-slate-700">End date *</label><input required type="date" min={driveForm.start_date || undefined} value={driveForm.end_date} onChange={(e) => setDriveForm({ ...driveForm, end_date: e.target.value })} className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm" /></div></div>
              {editingDriveId && <div><label className="mb-1 block text-sm font-semibold text-slate-700">Drive status</label><select value={driveForm.status} onChange={(e) => setDriveForm({ ...driveForm, status: e.target.value })} className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"><option value="upcoming">Upcoming</option><option value="ongoing">Ongoing</option><option value="completed">Completed</option><option value="cancelled">Cancelled</option></select></div>}
              <div className="flex justify-end gap-2 border-t border-slate-100 pt-3"><button type="button" disabled={driveSaving} onClick={() => setDriveModalOpen(false)} className="rounded-lg border border-slate-300 px-4 py-2 text-sm font-semibold text-slate-700">Cancel</button><button type="submit" disabled={driveSaving} className="rounded-lg bg-rose-700 px-4 py-2 text-sm font-bold text-white hover:bg-rose-800 disabled:opacity-60">{driveSaving ? "Saving..." : editingDriveId ? "Save changes" : "Create drive"}</button></div>
            </form>
          </div>
        )}

        {/* DONATION RECORDS */}
        <section className="w-full">
          <div className="min-w-0 rounded-2xl border border-gray-200 bg-white p-3 shadow-sm sm:p-4">
            <div className="mb-3 flex flex-wrap items-center justify-between gap-3">
              <h3 className="flex items-center gap-2 text-xl font-extrabold text-gray-950">
                <span className="text-2xl text-rose-800">☷</span>
                Donation Records
                <span className="text-sm font-semibold text-gray-500">({uniqueDonations.length})</span>
              </h3>
              <span className="rounded-lg bg-rose-800 px-3 py-2 text-sm font-semibold text-white">
                {pendingDonations.length} Pending Review
              </span>
            </div>

            {/* SEARCH AND FILTERS */}
            <div className="mb-3 grid grid-cols-1 gap-2 md:grid-cols-[minmax(220px,1.3fr)_minmax(150px,0.8fr)_minmax(150px,0.8fr)]">
              <input
                type="search"
                value={searchTerm}
                onChange={(event) => setSearchTerm(event.target.value)}
                placeholder="⌕  Search by donor name, ID, phone..."
                className="min-w-0 rounded-lg border border-gray-300 px-3 py-2.5 text-sm outline-none focus:border-rose-500 focus:ring-2 focus:ring-rose-100"
              />
              <select
                value={bloodGroupFilter}
                onChange={(event) => setBloodGroupFilter(event.target.value)}
                className="rounded-lg border border-gray-300 bg-white px-3 py-2.5 text-sm text-gray-800 outline-none focus:border-rose-500"
              >
                <option value="all">Blood Group: All</option>
                {bloodGroups.map((group) => (
                  <option key={group} value={group}>{group}</option>
                ))}
              </select>
              <select
                value={activeFilter}
                onChange={(event) => selectStatus(event.target.value)}
                className="rounded-lg border border-gray-300 bg-white px-3 py-2.5 text-sm text-gray-800 outline-none focus:border-rose-500"
              >
                <option value="all">Status: All</option>
                <option value="completed">Completed</option>
                <option value="pending">Pending</option>
                <option value="rejected">Rejected</option>
              </select>
            </div>

            {loading ? (
              <div className="py-12 text-center text-sm text-gray-600">
                Loading donation records...
              </div>
            ) : filteredDonations.length === 0 ? (
              <div className="rounded-xl bg-gray-50 py-12 text-center">
                <p className="font-semibold text-gray-700">No donation records found.</p>
                <p className="mt-1 text-sm text-gray-500">Try changing your search or filters.</p>
              </div>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full min-w-[760px] border-separate border-spacing-y-1 text-left text-sm">
                  <thead>
                    <tr className="bg-rose-100 text-gray-900">
                      <th className="rounded-l-lg px-3 py-2.5">#</th>
                      <th className="px-3 py-2.5">Donor Name</th>
                      <th className="px-3 py-2.5">Blood Group</th>
                      <th className="px-3 py-2.5">Units</th>
                      <th className="px-3 py-2.5">Donation Date</th>
                      <th className="px-3 py-2.5">Status</th>
                      <th className="rounded-r-lg px-3 py-2.5 text-center">Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {uniqueDonations.map((donation, index) => (
                      <tr
                        key={donation.donation_id}
                        className={`cursor-pointer transition ${
                          index % 2 === 0 ? "bg-white" : "bg-gray-50"
                        } hover:bg-rose-50`}
                        onClick={() => setSelectedDonation(donation)}
                      >
                        <td className="px-3 py-2.5 text-gray-600">{index + 1}</td>
                        <td className="px-3 py-2.5">
                          <p className="font-bold text-gray-900">{donation.donor_name || "Unknown"}</p>
                          <p className="text-xs text-gray-500">DON{String(donation.donation_id).padStart(6, "0")}</p>
                        </td>
                        <td className="px-3 py-2.5">
                          <span className="inline-flex min-w-14 justify-center rounded-full bg-rose-100 px-3 py-1 font-bold text-rose-800">
                            {donation.blood_group || "—"}
                          </span>
                        </td>
                        <td className="px-3 py-2.5 font-medium text-gray-800">
                          {donation.quantity ?? "—"} {Number(donation.quantity) === 1 ? "Unit" : "Units"}
                        </td>
                        <td className="px-3 py-2.5 whitespace-nowrap text-gray-700">{formatDate(donation.donation_date)}</td>
                        <td className="px-3 py-2.5">{getStatusBadge(donation.status)}</td>
                        <td className="px-3 py-2.5">
                          <div className="flex justify-center gap-2">
                            <button
                              type="button"
                              title="View donation"
                              onClick={(event) => {
                                event.stopPropagation();
                                setSelectedDonation(donation);
                              }}
                              className="rounded-full bg-gray-100 px-2.5 py-1.5 text-base text-gray-800 hover:bg-gray-200"
                            >
                              ◉
                            </button>
                            {donation.status === "pending" && (
                              <button
                                type="button"
                                title="Review donation"
                                onClick={(event) => {
                                  event.stopPropagation();
                                  setSelectedDonation(donation);
                                }}
                                className="rounded-full bg-gray-100 px-2.5 py-1.5 text-base text-gray-800 hover:bg-gray-200"
                              >
                                ✎
                              </button>
                            )}
                          </div>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>

        </section>

        {/* DONATION DETAILS MODAL */}
        {detail && (
          <div
            className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/60 p-3 backdrop-blur-sm sm:p-6"
            onClick={() => setSelectedDonation(null)}
            role="presentation"
          >
            <div
              className="flex max-h-[92vh] w-full max-w-3xl flex-col overflow-hidden rounded-2xl border border-rose-200 bg-white shadow-2xl"
              onClick={(event) => event.stopPropagation()}
              role="dialog"
              aria-modal="true"
              aria-labelledby="donation-details-title"
            >
            <div className="flex items-center justify-between bg-rose-800 px-4 py-3 text-white">
              <h3 id="donation-details-title" className="font-bold">Donation Details</h3>
              {detail && (
                <button
                  type="button"
                  onClick={() => setSelectedDonation(null)}
                  className="text-2xl leading-none text-white/90 hover:text-white"
                  aria-label="Close donation details"
                >
                  ×
                </button>
              )}
            </div>

            <div className="space-y-4 overflow-y-auto p-4 sm:p-5">
                <div className="flex items-center justify-between gap-3 border-b border-gray-100 pb-3">
                  <div className="flex min-w-0 items-center gap-3">
                    <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-full bg-rose-100 text-xl text-rose-800">♙</div>
                    <div className="min-w-0">
                      <p className="truncate font-bold text-gray-900">{detail.donor_name || "Unknown Donor"}</p>
                      <p className="text-xs text-gray-500">Donation #{detail.donation_id}</p>
                    </div>
                  </div>
                  {getStatusBadge(detail.status)}
                </div>

                <div className="space-y-2 text-sm">
                  {[
                    ["Blood Group", detail.blood_group || "Not recorded"],
                    ["Units Donated", `${detail.quantity ?? "—"} unit(s)`],
                    ["Donation Date", formatDateTime(detail.donation_date)],
                    ["Donation Type", detail.donation_type || "Not recorded"],
                    ["Location", detail.location_name || "Not recorded"],
                    ["Contact", detail.donor_phone || "Not available"],
                    ["Blood Bag ID", detail.blood_bag_id || "Not generated"],
                    ["Barcode", detail.barcode || "Not available"],
                  ].map(([label, value]) => (
                    <div key={label} className="grid grid-cols-[112px_12px_minmax(0,1fr)] gap-1">
                      <span className="text-gray-600">{label}</span>
                      <span className="text-gray-400">:</span>
                      <span className="break-words font-semibold text-gray-900">{value}</span>
                    </div>
                  ))}
                </div>

                {detail.status === "rejected" && (
                  <div className="rounded-xl border border-red-200 bg-red-50 p-3">
                    <h4 className="mb-1 text-sm font-bold text-red-800">
                      Rejection Reason
                    </h4>
                    <p className="whitespace-pre-wrap break-words text-sm text-red-900">
                      {detail.rejection_reason || "No rejection reason was recorded."}
                    </p>
                  </div>
                )}

                <div className="rounded-xl bg-blue-50 p-3">
                  <h4 className="mb-2 text-sm font-bold text-gray-900">Donor Screening</h4>
                  {!detailScreening ? (
                    <p className="text-sm text-orange-700">Screening has not been recorded.</p>
                  ) : (
                    <>
                      <div className="grid grid-cols-2 gap-x-3 gap-y-2 text-sm">
                        {[
                          ["Weight", `${detailScreening.weight ?? "Not recorded"} kg`],
                          ["Blood Pressure", detailScreening.blood_pressure || "Not recorded"],
                          ["Pulse Rate", detailScreening.pulse_rate ?? "Not recorded"],
                          ["Hemoglobin", detailScreening.hemoglobin ?? "Not recorded"],
                          ["Temperature", `${detailScreening.temperature ?? "Not recorded"} °C`],
                          ["Eligibility", detailScreening.eligibility_status || "Not recorded"],
                          ["Deferral", detailScreening.deferral_status || "Not recorded"],
                        ].map(([label, value]) => (
                          <div key={label}>
                            <p className="text-xs text-gray-500">{label}</p>
                            <p className="font-semibold text-gray-800">{value}</p>
                          </div>
                        ))}
                      </div>
                      {detailScreening.deferral_reason && (
                        <p className="mt-2 text-sm text-gray-700">
                          <span className="font-semibold">Deferral Reason:</span> {detailScreening.deferral_reason}
                        </p>
                      )}
                    </>
                  )}
                </div>

                <div>
                  <h4 className="mb-2 text-sm font-bold text-gray-900">Laboratory Results</h4>
                  <div className="space-y-2">
                    {labTests.map(([label, field]) => {
                      const result = detailScreening?.[field];
                      const acceptable =
                        field === "antibody_screen_result"
                          ? result === "negative"
                          : result === "non-reactive";

                      return (
                        <div key={field} className="flex items-center justify-between gap-2 rounded-lg bg-gray-50 px-3 py-2">
                          <span className="text-sm text-gray-700">{label}</span>
                          <span className={`rounded-full px-2 py-1 text-xs font-semibold ${
                            acceptable
                              ? "bg-green-100 text-green-700"
                              : result === "pending"
                                ? "bg-amber-100 text-amber-700"
                                : result
                                  ? "bg-red-100 text-red-700"
                                  : "bg-gray-200 text-gray-600"
                          }`}>
                            {result || "Not recorded"}
                          </span>
                        </div>
                      );
                    })}
                  </div>
                </div>

                {detail.status === "pending" && (
                  <div className="space-y-3 border-t border-gray-200 pt-3">
                    {!detailEligible && (
                      <p className="rounded-lg bg-orange-50 p-3 text-xs text-orange-800">
                        Approval is unavailable until screening, eligibility and all required laboratory results meet the configured requirements.
                      </p>
                    )}
                    <div>
                      <label className="mb-1 block text-sm font-semibold text-gray-700">
                        Blood Bag Expiry Date
                      </label>
                      <input
                        type="date"
                        min={getMinimumExpiryDate(detail.donation_date)}
                        value={expiryDates[detail.donation_id] || ""}
                        onChange={(event) =>
                          handleExpiryChange(detail.donation_id, event.target.value)
                        }
                        className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm outline-none focus:border-rose-500"
                      />
                    </div>
                    <div className="grid grid-cols-2 gap-2">
                      <button
                        type="button"
                        onClick={() => handleApprove(detail)}
                        disabled={
                          !detailEligible ||
                          !expiryDates[detail.donation_id] ||
                          approvalLoading === detail.donation_id ||
                          rejectionLoading === detail.donation_id
                        }
                        className="rounded-lg bg-green-600 px-3 py-2.5 text-sm font-bold text-white hover:bg-green-700 disabled:cursor-not-allowed disabled:opacity-50"
                      >
                        {approvalLoading === detail.donation_id ? "Approving..." : "✓ Approve"}
                      </button>
                      <button
                        type="button"
                        onClick={() => openRejectionModal(detail)}
                        disabled={
                          approvalLoading === detail.donation_id ||
                          rejectionLoading === detail.donation_id
                        }
                        className="rounded-lg bg-red-600 px-3 py-2.5 text-sm font-bold text-white hover:bg-red-700 disabled:cursor-not-allowed disabled:opacity-50"
                      >
                        {rejectionLoading === detail.donation_id ? "Rejecting..." : "× Reject"}
                      </button>
                    </div>
                  </div>
                )}
            </div>
            </div>
          </div>
        )}

        {/* REJECTION REASON MODAL */}
        {rejectionDonation && (
          <div
            className="fixed inset-0 z-[60] flex items-center justify-center bg-slate-950/60 p-3 backdrop-blur-sm sm:p-6"
            onClick={closeRejectionModal}
            role="presentation"
          >
            <div
              className="w-full max-w-lg rounded-2xl border border-red-200 bg-white shadow-2xl"
              onClick={(event) => event.stopPropagation()}
              role="dialog"
              aria-modal="true"
              aria-labelledby="rejection-modal-title"
            >
              <div className="flex items-center justify-between rounded-t-2xl bg-red-700 px-4 py-3 text-white">
                <div>
                  <h3 id="rejection-modal-title" className="font-bold">
                    Reject Donation
                  </h3>
                  <p className="mt-0.5 text-xs text-red-100">
                    Donation #{rejectionDonation.donation_id}
                    {" · "}
                    {rejectionDonation.donor_name || "Unknown Donor"}
                  </p>
                </div>
                <button
                  type="button"
                  onClick={closeRejectionModal}
                  disabled={rejectionLoading === rejectionDonation.donation_id}
                  className="text-2xl leading-none text-white/90 hover:text-white disabled:opacity-50"
                  aria-label="Close rejection dialog"
                >
                  ×
                </button>
              </div>

              <div className="space-y-3 p-4">
                <label
                  htmlFor="rejection-reason"
                  className="block text-sm font-semibold text-gray-800"
                >
                  Reason for rejection <span className="text-red-600">*</span>
                </label>
                <textarea
                  id="rejection-reason"
                  rows={4}
                  value={rejectionReason}
                  onChange={(event) => setRejectionReason(event.target.value)}
                  placeholder="Enter the reason for rejecting this donation..."
                  maxLength={2000}
                  disabled={rejectionLoading === rejectionDonation.donation_id}
                  className="w-full resize-y rounded-lg border border-gray-300 px-3 py-2.5 text-sm text-gray-900 outline-none focus:border-red-500 focus:ring-2 focus:ring-red-100 disabled:bg-gray-100"
                />
                <div className="flex items-center justify-between gap-3 text-xs text-gray-500">
                  <span>This reason will be saved with the donation record.</span>
                  <span>{rejectionReason.length}/2000</span>
                </div>

                <div className="flex justify-end gap-2 pt-2">
                  <button
                    type="button"
                    onClick={closeRejectionModal}
                    disabled={rejectionLoading === rejectionDonation.donation_id}
                    className="rounded-lg border border-gray-300 px-4 py-2.5 text-sm font-semibold text-gray-700 hover:bg-gray-50 disabled:opacity-50"
                  >
                    Cancel
                  </button>
                  <button
                    type="button"
                    onClick={handleReject}
                    disabled={
                      !rejectionReason.trim() ||
                      rejectionLoading === rejectionDonation.donation_id
                    }
                    className="rounded-lg bg-red-600 px-4 py-2.5 text-sm font-bold text-white hover:bg-red-700 disabled:cursor-not-allowed disabled:opacity-50"
                  >
                    {rejectionLoading === rejectionDonation.donation_id
                      ? "Rejecting..."
                      : "Confirm Rejection"}
                  </button>
                </div>
              </div>
            </div>
          </div>
        )}


{/* DASHBOARD ANALYTICS, SCREENING AND QUICK ACTIONS */}
<section className="grid grid-cols-1 items-start gap-3 xl:grid-cols-[minmax(0,1.8fr)_minmax(250px,1fr)_minmax(220px,0.85fr)]">

  {/* ANALYTICS AND TREND SUMMARY */}
  <div className="min-w-0 rounded-2xl border border-gray-200 bg-white p-2 shadow-sm">
    <div className="grid grid-cols-1 items-start gap-3 lg:grid-cols-[minmax(0,1.6fr)_minmax(155px,0.8fr)]">

      {/* ANALYTICS & SUPPLY TRENDS */}
      <div className="min-w-0 rounded-2xl border border-gray-200 bg-white p-3 shadow-sm">

        <div className="flex flex-wrap items-start justify-between gap-2">
          <div>
            <h3 className="flex items-center gap-2 text-lg font-extrabold text-gray-950">
              <span className="text-xl text-rose-700">⌁</span>
              Analytics &amp; Supply Trends
            </h3>
            <p className="mt-1 text-xs text-gray-600">
              Completed and pending donation units grouped by donation date
            </p>
          </div>

          <span className="rounded-full bg-rose-50 px-3 py-1 text-xs font-semibold text-rose-800">
            {trendDateCount} donation date{trendDateCount === 1 ? "" : "s"}
          </span>
        </div>

        {/* GRAPH */}
        {!hasTrendData ? (
          <div className="flex h-56 items-center justify-center text-center text-sm text-gray-500">
            No completed or pending donation data available to display.
          </div>
        ) : (
          <>
            <div className="mt-3 w-full pb-1">
              <div className="w-full">

                <div className="relative h-[165px] w-full border-b border-l border-gray-200 bg-gradient-to-b from-gray-50 to-white">

                  <div className="pointer-events-none absolute inset-0 flex flex-col justify-between">
                    {[0, 1, 2, 3].map((line) => (
                      <div
                        key={line}
                        className="w-full border-t border-dashed border-gray-200"
                      />
                    ))}
                  </div>

                  <svg
                    viewBox={`0 0 ${Math.max(600, donationTrendData.length * 76)} 220`}
                    preserveAspectRatio="none"
                    className="absolute inset-0 h-full w-full overflow-visible"
                    role="img"
                    aria-label="Completed and pending donation units by date with total activity trend line"
                  >
                    {donationTrendData.map((day, index) => {
                      const chartWidth = Math.max(600, donationTrendData.length * 76);
                      const slotWidth = chartWidth / donationTrendData.length;
                      const centerX = slotWidth * index + slotWidth / 2;

                      const completedHeight = (day.completed / maxTrend) * 160;
                      const pendingHeight = (day.pending / maxTrend) * 160;

                      const completedY = 190 - completedHeight;
                      const pendingY = 190 - pendingHeight;

                      const barWidth = Math.min(22, slotWidth * 0.25);

                      return (
                        <g key={day.date}>
                          <rect
                            x={centerX - barWidth - 2}
                            y={completedY}
                            width={barWidth}
                            height={completedHeight}
                            rx="3"
                            fill="#be123c"
                          >
                            <title>
                              {`${day.label}: ${day.completed} completed unit(s)`}
                            </title>
                          </rect>

                          <rect
                            x={centerX + 2}
                            y={pendingY}
                            width={barWidth}
                            height={pendingHeight}
                            rx="3"
                            fill="#f9a8d4"
                          >
                            <title>
                              {`${day.label}: ${day.pending} pending unit(s)`}
                            </title>
                          </rect>
                        </g>
                      );
                    })}

                    <polyline
                      points={donationTrendData.map((day, index) => {
                        const chartWidth = Math.max(600, donationTrendData.length * 76);
                        const x =
                          (chartWidth / donationTrendData.length) * index +
                          (chartWidth / donationTrendData.length) / 2;

                        const y = 190 - (day.total / maxTrend) * 160;

                        return `${x},${y}`;
                      }).join(" ")}
                      fill="none"
                      stroke="#2563eb"
                      strokeWidth="3"
                      strokeLinecap="round"
                      strokeLinejoin="round"
                    />

                    {donationTrendData.map((day, index) => {
                      const chartWidth = Math.max(600, donationTrendData.length * 76);
                      const x =
                        (chartWidth / donationTrendData.length) * index +
                        (chartWidth / donationTrendData.length) / 2;

                      const y = 190 - (day.total / maxTrend) * 160;

                      return (
                        <circle
                          key={`${day.date}-point`}
                          cx={x}
                          cy={y}
                          r="4"
                          fill="#2563eb"
                          stroke="white"
                          strokeWidth="2"
                        >
                          <title>
                            {`${day.label}: ${day.total} total unit(s)`}
                          </title>
                        </circle>
                      );
                    })}
                  </svg>
                </div>

                {/* GRAPH DATE LABELS */}
                <div
                  className="mt-2 grid gap-1 text-center"
                  style={{
                    gridTemplateColumns: `repeat(${donationTrendData.length}, minmax(0, 1fr))`
                  }}
                >
                  {donationTrendData.map((day) => (
                    <span
                      key={day.date}
                      className="truncate text-[10px] font-medium text-gray-500"
                      title={day.date}
                    >
                      {day.label}
                    </span>
                  ))}
                </div>
              </div>
            </div>
          </>
        )}

        {/* GRAPH LEGEND */}
        <div className="mt-4 flex flex-wrap items-center gap-x-5 gap-y-2 text-xs text-gray-700">
          <span className="flex items-center gap-1.5">
            <span className="h-3 w-3 rounded-sm bg-rose-700" />
            Completed units
          </span>

          <span className="flex items-center gap-1.5">
            <span className="h-3 w-3 rounded-sm bg-pink-300" />
            Pending units
          </span>

          <span className="flex items-center gap-1.5">
            <span className="h-[3px] w-4 rounded bg-blue-600" />
            Total donation activity
          </span>
        </div>

        {/* TOTAL UNITS IN TREND - BELOW GRAPH */}
        <div className="mt-5 w-full rounded-xl border border-blue-200 bg-blue-50 px-4 py-4">
          <div className="flex items-center justify-between gap-4">
            <div className="min-w-0">
              <p className="text-sm font-bold text-blue-800">
                Total Units in Trend
              </p>

              <p className="mt-1 text-xs text-blue-700">
                Completed + pending units across displayed dates
              </p>
            </div>

            <p className="shrink-0 text-3xl font-extrabold text-blue-900">
              {trendTotalUnits.toLocaleString("en-IN")}
            </p>
          </div>
        </div>

      </div>

      {/* TREND SUMMARY */}
      <div className="rounded-2xl border border-gray-200 bg-white p-3 shadow-sm">

        <h3 className="flex items-center gap-2 text-base font-extrabold text-gray-950">
          <span className="text-xl text-blue-700">▤</span>
          Trend Summary
        </h3>

        <p className="mt-1 text-xs text-gray-600">
          Donation record movement and collected units
        </p>

        <div className="mt-3 space-y-2">

          {/* COMPLETED */}
          <div className="rounded-xl bg-rose-50 p-2">
            <p className="text-xs font-semibold text-rose-800">
              Completed Donations
            </p>

            <div className="mt-1 flex items-end justify-between gap-2">
              <p className="text-2xl font-extrabold text-gray-950">
                {completedDonations.length.toLocaleString("en-IN")}
              </p>

              <p className="text-xs font-semibold text-rose-700">
                {completedUnits.toLocaleString("en-IN")} units collected
              </p>
            </div>
          </div>

          {/* PENDING */}
          <div className="rounded-xl bg-pink-50 p-2">
            <p className="text-xs font-semibold text-pink-800">
              Pending Donations
            </p>

            <p className="mt-1 text-2xl font-extrabold text-gray-950">
              {pendingDonations.length.toLocaleString("en-IN")}
            </p>

            <p className="text-xs text-pink-700">
              Awaiting review and approval
            </p>
          </div>

          {/* REJECTED */}
          <div className="rounded-xl bg-red-50 p-2">
            <p className="text-xs font-semibold text-red-800">
              Rejected Donations
            </p>

            <p className="mt-1 text-2xl font-extrabold text-gray-950">
              {rejectedDonations.length.toLocaleString("en-IN")}
            </p>

            <p className="text-xs text-red-700">
              Not included in collected units
            </p>
          </div>

        </div>
      </div>

    </div>
  </div>

  {/* SCREENING OVERVIEW */}
  <div className="rounded-2xl border border-gray-200 bg-white p-3 shadow-sm">

    <h3 className="flex items-center gap-2 text-base font-extrabold text-rose-800">
      <span className="text-xl">☑</span>
      Screening Overview
    </h3>

    <p className="mt-1 text-xs text-gray-600">
      Based on the screening records available
    </p>

    <div className="mt-3 grid grid-cols-2 gap-2">
      <div className="rounded-xl bg-green-50 p-3 text-center">
        <p className="text-xs font-semibold text-gray-600">Eligible</p>
        <p className="mt-1 text-2xl font-extrabold text-green-700">
          {eligibleCount}
        </p>
      </div>

      <div className="rounded-xl bg-amber-50 p-3 text-center">
        <p className="text-xs font-semibold text-gray-600">Screening Missing</p>
        <p className="mt-1 text-2xl font-extrabold text-amber-700">
          {screeningPendingCount}
        </p>
      </div>
    </div>

    <div className="mt-3 rounded-xl bg-rose-50 p-2">
      <p className="text-xs font-semibold text-rose-900">
        Donation status summary
      </p>

      <div className="mt-2 flex h-2 overflow-hidden rounded-full bg-gray-200">
        <div
          className="bg-green-500"
          style={{
            width: `${donations.length ? (completedDonations.length / donations.length) * 100 : 0}%`
          }}
        />

        <div
          className="bg-amber-400"
          style={{
            width: `${donations.length ? (pendingDonations.length / donations.length) * 100 : 0}%`
          }}
        />

        <div
          className="bg-red-500"
          style={{
            width: `${donations.length ? (rejectedDonations.length / donations.length) * 100 : 0}%`
          }}
        />
      </div>

      <div className="mt-2 flex flex-wrap gap-x-3 gap-y-1 text-[11px] text-gray-600">
        <span>Completed {completedDonations.length}</span>
        <span>Pending {pendingDonations.length}</span>
        <span>Rejected {rejectedDonations.length}</span>
      </div>
    </div>
  </div>

  {/* QUICK ACTIONS */}
  <div className="rounded-2xl border border-gray-200 bg-white p-3 shadow-sm">

    <h3 className="mb-2 flex items-center gap-2 text-base font-extrabold text-gray-950">
      <span className="text-xl text-amber-600">ϟ</span>
      Quick Actions
    </h3>

    <div className="space-y-1.5">
      <button
        type="button"
        onClick={() => selectStatus("pending")}
        className="w-full rounded-lg bg-green-50 px-3 py-2.5 text-left text-sm font-bold text-green-900 transition hover:bg-green-100"
      >
        ✓ Review Pending Donations
      </button>

      <button
        type="button"
        onClick={() => selectStatus("completed")}
        className="w-full rounded-lg bg-rose-50 px-3 py-2.5 text-left text-sm font-bold text-rose-900 transition hover:bg-rose-100"
      >
        ◉ View Completed Donations
      </button>

      <button
        type="button"
        onClick={() => selectStatus("rejected")}
        className="w-full rounded-lg bg-red-50 px-3 py-2.5 text-left text-sm font-bold text-red-900 transition hover:bg-red-100"
      >
        ⊗ View Rejected Donations
      </button>

      <button
        type="button"
        onClick={() => {
          setActiveFilter("all");
          setBloodGroupFilter("all");
          setSearchTerm("");
          setSelectedDonation(null);
        }}
        className="w-full rounded-lg bg-blue-50 px-3 py-2.5 text-left text-sm font-bold text-blue-900 transition hover:bg-blue-100"
      >
        ⌕ Clear Filters / View All
      </button>
    </div>
  </div>

</section>

      </main>
    </div>
    </div>
    
   );
 }

export default Donation;
