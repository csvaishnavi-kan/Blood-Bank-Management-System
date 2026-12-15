import { useEffect, useState } from "react";
import api from "../../services/api";

function MyProfile() {
  const [donor, setDonor] = useState(null);
  const [editMode, setEditMode] = useState(false);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  useEffect(() => {
    const fetchProfile = async () => {
      try {
        const response = await api.get("/donors/me");
        setDonor(response.data);
      } catch (error) {
        console.error(error);

        if (error.response) {
          setError(error.response.data.message);
        } else {
          setError("Unable to connect to the server.");
        }
      }
    };

    fetchProfile();
  }, []);

  const handleChange = (e) => {
    const { name, value } = e.target;

    setDonor({
      ...donor,
      [name]: value,
    });
  };

  const handleSave = async () => {
    try {
      setError("");
      setMessage("");

      const response = await api.put(`/donors/${donor.id}`, {
        name: donor.name,
        age: Number(donor.age),
        gender: donor.gender,
        blood_group: donor.blood_group,
        phone: donor.phone,
        address: donor.address,
        date_of_birth: donor.date_of_birth,
        emergency_contact: donor.emergency_contact,
        communication_preferences:
          donor.communication_preferences,
      });

      setDonor(response.data.donor);
      setEditMode(false);
      setMessage("Profile updated successfully!");

    } catch (error) {
      console.error(error);

      if (error.response) {
        setError(error.response.data.message);
      } else {
        setError("Unable to connect to the server.");
      }
    }
  };

  if (error && !donor) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <p className="text-red-600 font-semibold">
          {error}
        </p>
      </div>
    );
  }

  if (!donor) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <p className="text-xl font-semibold">
          Loading profile...
        </p>
      </div>
    );
  }

  return (
    <div
      className="min-h-screen bg-cover bg-center bg-fixed"
      style={{
        backgroundImage: "url('/dashboard-card-bg.png')",
      }}
    >
      <div className="min-h-screen bg-black/30">

        {/* Header - KEEPING YOUR EXISTING HEADER */}
        <header className="bg-white/20 backdrop-blur-md border-b border-white/30 px-3 py-3">
          <div className="flex items-center gap-10">

            <img
              src="/logo.png"
              alt="Blood Bank Logo"
              className="w-24 h-12 object-contain scale-180"
            />

            <div>
              <h1 className="text-2xl font-bold text-white">
                Revia Blood Bank
              </h1>

              <p className="text-sm text-white/70">
                Donor Dashboard
              </p>
            </div>

          </div>
        </header>

        {/* ========================= */}
        {/* MY PROFILE */}
        {/* ========================= */}

        <main className="px-6 py-8">

          {/* Page Heading */}
          <h1 className="text-4xl font-bold text-white text-center mb-6 drop-shadow-lg">
            My Profile
          </h1>

          {/* Main Profile Card */}
          <div className="w-full max-w-6xl mx-auto bg-white/30 backdrop-blur-md rounded-2xl shadow-2xl overflow-hidden">

            {/* ========================= */}
            {/* PROFILE BANNER */}
            {/* ========================= */}

            <div
              className="relative h-48 overflow-hidden bg-transparent"
            >


              {/* ========================= */}
              {/* PROFILE INFORMATION */}
              {/* ========================= */}

              <div className="absolute left-8 bottom-5 flex items-center gap-5">

                {/* Profile Image */}
                <div
                  className="w-32 h-32 rounded-full
                             bg-blue-100 border-4 border-white
                             shadow-xl flex items-center justify-center"
                >
                  <span className="text-6xl">
                    👤
                  </span>
                </div>

                {/* Name */}
                <div>

                  <h2 className="text-3xl font-bold text-gray-800">
                    {donor.name}
                  </h2>

                  <p className="text-gray-600 font-medium mt-1">
                    🩸 Regular Blood Donor
                  </p>

                </div>

              </div>

              {/* ========================= */}
              {/* BLOOD GROUP */}
              {/* ========================= */}

              {/* Blood Group */}
              <div className="absolute right-8 bottom-7 flex items-center gap-3">

                <img
                  src="/blood-drop.png"
                  alt="Blood Drop"
                  className="w-20 h-20 object-contain"
                />

                <div>
                  <p className="text-3xl font-bold text-red-600">
                    {donor.blood_group}
                  </p>

                  <p className="text-red-500 font-semibold">
                    Blood Group
                  </p>
                </div>

              </div>

            </div>

            {/* ========================= */}
            {/* PERSONAL INFORMATION */}
            {/* ========================= */}

            <div className="p-6">

              {/* Section Header */}
              <div
                className="flex items-center justify-between
                           border-b border-gray-200
                           pb-3 mb-5"
              >

                <h2 className="text-2xl font-bold text-gray-800">
                  👤 Personal Information
                </h2>

                {!editMode && (
                  <button
                    onClick={() => {
                      setMessage("");
                      setEditMode(true);
                    }}
                    className="px-5 py-2 bg-blue-600
                               text-white rounded-lg
                               font-semibold
                               hover:bg-blue-700
                               transition"
                  >
                     Edit Profile
                  </button>
                )}

              </div>

              {/* Success Message */}
              {message && (
                <p className="mb-5 text-green-700 font-semibold text-center">
                  {message}
                </p>
              )}

              {/* Error Message */}
              {error && (
                <p className="mb-5 text-red-700 font-semibold text-center">
                  {error}
                </p>
              )}

              {/* ========================= */}
              {/* INFORMATION GRID */}
              {/* ========================= */}

              <div className="grid grid-cols-1 md:grid-cols-2 gap-3">

                {/* Full Name */}
                <div className="bg-gray-50 rounded-xl p-4 border border-gray-100">

                  <p className="text-sm text-gray-500">
                    Full Name
                  </p>

                  {editMode ? (
                    <input
                      type="text"
                      name="name"
                      value={donor.name || ""}
                      onChange={handleChange}
                      className="w-full mt-1
                                 border border-gray-300
                                 rounded-lg px-3 py-2"
                    />
                  ) : (
                    <p className="text-lg font-semibold text-gray-800">
                      {donor.name}
                    </p>
                  )}

                </div>

                {/* Date of Birth */}
                <div className="bg-gray-50 rounded-xl p-4 border border-gray-100">

                  <p className="text-sm text-gray-500">
                    Date of Birth
                  </p>

                  {editMode ? (
                    <input
                      type="date"
                      name="date_of_birth"
                      value={donor.date_of_birth || ""}
                      onChange={handleChange}
                      className="w-full mt-1
                                 border border-gray-300
                                 rounded-lg px-3 py-2"
                    />
                  ) : (
                    <p className="text-lg font-semibold text-gray-800">
                      {donor.date_of_birth || "Not provided"}
                    </p>
                  )}

                </div>

                {/* Age */}
                <div className="bg-gray-50 rounded-xl p-4 border border-gray-100">

                  <p className="text-sm text-gray-500">
                    Age
                  </p>

                  {editMode ? (
                    <input
                      type="number"
                      name="age"
                      value={donor.age || ""}
                      onChange={handleChange}
                      className="w-full mt-1
                                 border border-gray-300
                                 rounded-lg px-3 py-2"
                    />
                  ) : (
                    <p className="text-lg font-semibold text-gray-800">
                      {donor.age}
                    </p>
                  )}

                </div>

                {/* Phone Number */}
                <div className="bg-gray-50 rounded-xl p-4 border border-gray-100">

                  <p className="text-sm text-gray-500">
                    Phone Number
                  </p>

                  {editMode ? (
                    <input
                      type="text"
                      name="phone"
                      value={donor.phone || ""}
                      onChange={handleChange}
                      className="w-full mt-1
                                 border border-gray-300
                                 rounded-lg px-3 py-2"
                    />
                  ) : (
                    <p className="text-lg font-semibold text-gray-800">
                      {donor.phone}
                    </p>
                  )}

                </div>

                {/* Gender */}
                <div className="bg-gray-50 rounded-xl p-4 border border-gray-100">

                  <p className="text-sm text-gray-500">
                    Gender
                  </p>

                  {editMode ? (
                    <select
                      name="gender"
                      value={donor.gender || ""}
                      onChange={handleChange}
                      className="w-full mt-1
                                 border border-gray-300
                                 rounded-lg px-3 py-2"
                    >
                      <option value="">
                        Select Gender
                      </option>

                      <option value="Female">
                        Female
                      </option>

                      <option value="Male">
                        Male
                      </option>

                      <option value="Other">
                        Other
                      </option>
                    </select>
                  ) : (
                    <p className="text-lg font-semibold text-gray-800">
                      {donor.gender}
                    </p>
                  )}

                </div>

                {/* Address */}
                <div className="bg-gray-50 rounded-xl p-4 border border-gray-100">

                  <p className="text-sm text-gray-500">
                    Address
                  </p>

                  {editMode ? (
                    <input
                      type="text"
                      name="address"
                      value={donor.address || ""}
                      onChange={handleChange}
                      className="w-full mt-1
                                 border border-gray-300
                                 rounded-lg px-3 py-2"
                    />
                  ) : (
                    <p className="text-lg font-semibold text-gray-800">
                      {donor.address}
                    </p>
                  )}

                </div>

                {/* ========================= */}
                {/* COMMUNICATION PREFERENCE */}
                {/* ONE SINGLE FIELD */}
                {/* ========================= */}

                <div className="md:col-span-2 bg-gray-50 rounded-xl p-4 border border-gray-100">

                  <p className="text-sm text-gray-500">
                    Communication Preference
                  </p>

                  {editMode ? (
                    <select
                      name="communication_preferences"
                      value={
                        donor.communication_preferences || ""
                      }
                      onChange={handleChange}
                      className="w-full mt-1
                                 border border-gray-300
                                 rounded-lg px-3 py-2"
                    >
                      <option value="">
                        Select Preference
                      </option>

                      <option value="Phone">
                        Phone
                      </option>

                      <option value="SMS">
                        SMS
                      </option>

                      <option value="Email">
                        Email
                      </option>

                    </select>
                  ) : (
                    <p className="text-lg font-semibold text-gray-800">
                      {donor.communication_preferences ||
                        "Not provided"}
                    </p>
                  )}

                </div>

              </div>

              {/* ========================= */}
              {/* BUTTONS */}
              {/* ========================= */}

              {editMode && (
                <div className="flex justify-center gap-4 mt-6">

                  <button
                    onClick={handleSave}
                    className="px-8 py-3
                               bg-green-600 text-white
                               rounded-lg font-semibold
                               hover:bg-green-700
                               transition"
                  >
                    Save Changes
                  </button>

                  <button
                    onClick={() => {
                      window.location.reload();
                    }}
                    className="px-8 py-3
                               bg-gray-600 text-white
                               rounded-lg font-semibold
                               hover:bg-gray-700
                               transition"
                  >
                    Cancel
                  </button>

                </div>
              )}

            </div>

          </div>

        </main>

      </div>
    </div>
  );
}

export default MyProfile;