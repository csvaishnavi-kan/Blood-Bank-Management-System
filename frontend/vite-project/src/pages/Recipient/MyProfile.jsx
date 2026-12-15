import { useEffect, useState } from "react";
import api from "../../services/api";

function MyProfile() {
  const [recipient, setRecipient] = useState(null);
  const [editMode, setEditMode] = useState(false);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  useEffect(() => {
    const fetchProfile = async () => {
      try {
        const response = await api.get("/recipients/me");
        setRecipient(response.data);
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

    setRecipient({
      ...recipient,
      [name]: value,
    });
  };

  const handleSave = async () => {
    try {
      setError("");
      setMessage("");

      const response = await api.put(`/recipients/${recipient.id}`, {
        name: recipient.name,
        age: Number(recipient.age),
        gender: recipient.gender,
        blood_group: recipient.blood_group,
        phone: recipient.phone,
        address: recipient.address,
        date_of_birth: recipient.date_of_birth,
      });

      setRecipient(response.data.recipient);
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

  if (error && !recipient) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <p className="text-red-600 font-semibold">
          {error}
        </p>
      </div>
    );
  }

  if (!recipient) {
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

        {/* Header */}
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
                Recipient Dashboard
              </p>
            </div>

          </div>
        </header>

        {/* Main */}
        <main className="px-6 py-8">

          <h1 className="text-4xl font-bold text-white text-center mb-6 drop-shadow-lg">
            My Profile
          </h1>

          {/* Profile Card */}
          <div className="w-full max-w-6xl mx-auto bg-white/30 backdrop-blur-md rounded-2xl shadow-2xl overflow-hidden">

            {/* Profile Banner */}
            <div className="relative h-48 overflow-hidden bg-transparent">

              {/* Recipient Information */}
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
                    {recipient.name}
                  </h2>

                  <p className="text-gray-600 font-medium mt-1">
                    🩸 Blood Recipient
                  </p>
                </div>

              </div>

              {/* Blood Group */}
              <div className="absolute right-8 bottom-7 flex items-center gap-3">

                <img
                  src="/blood-drop.png"
                  alt="Blood Group"
                  className="w-16 h-16 object-contain"
                />

                <div>
                  <p className="text-3xl font-bold text-red-600">
                    {recipient.blood_group}
                  </p>

                  <p className="text-red-500 font-semibold">
                    Blood Group
                  </p>
                </div>

              </div>

            </div>

            {/* Personal Information */}
            <div className="p-6">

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
                    className="px-5 py-2 bg-blue-600 text-white
                               rounded-lg font-semibold
                               hover:bg-blue-700 transition"
                  >
                    Edit Profile
                  </button>
                )}

              </div>

              {message && (
                <p className="mb-5 text-green-700 font-semibold text-center">
                  {message}
                </p>
              )}

              {error && (
                <p className="mb-5 text-red-700 font-semibold text-center">
                  {error}
                </p>
              )}

              {/* Information Grid */}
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
                      value={recipient.name || ""}
                      onChange={handleChange}
                      className="w-full mt-1 border border-gray-300
                                 rounded-lg px-3 py-2"
                    />
                  ) : (
                    <p className="text-lg font-semibold text-gray-800">
                      {recipient.name}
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
                      value={recipient.date_of_birth || ""}
                      onChange={handleChange}
                      className="w-full mt-1 border border-gray-300
                                 rounded-lg px-3 py-2"
                    />
                  ) : (
                    <p className="text-lg font-semibold text-gray-800">
                      {recipient.date_of_birth || "Not provided"}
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
                      value={recipient.age || ""}
                      onChange={handleChange}
                      className="w-full mt-1 border border-gray-300
                                 rounded-lg px-3 py-2"
                    />
                  ) : (
                    <p className="text-lg font-semibold text-gray-800">
                      {recipient.age}
                    </p>
                  )}

                </div>

                {/* Phone */}
                <div className="bg-gray-50 rounded-xl p-4 border border-gray-100">

                  <p className="text-sm text-gray-500">
                    Phone Number
                  </p>

                  {editMode ? (
                    <input
                      type="text"
                      name="phone"
                      value={recipient.phone || ""}
                      onChange={handleChange}
                      className="w-full mt-1 border border-gray-300
                                 rounded-lg px-3 py-2"
                    />
                  ) : (
                    <p className="text-lg font-semibold text-gray-800">
                      {recipient.phone}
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
                      value={recipient.gender || ""}
                      onChange={handleChange}
                      className="w-full mt-1 border border-gray-300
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
                      {recipient.gender}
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
                      value={recipient.address || ""}
                      onChange={handleChange}
                      className="w-full mt-1 border border-gray-300
                                 rounded-lg px-3 py-2"
                    />
                  ) : (
                    <p className="text-lg font-semibold text-gray-800">
                      {recipient.address}
                    </p>
                  )}

                </div>

              </div>

              {/* Buttons */}
              {editMode && (
                <div className="flex justify-center gap-4 mt-6">

                  <button
                    onClick={handleSave}
                    className="px-8 py-3 bg-green-600 text-white
                               rounded-lg font-semibold
                               hover:bg-green-700 transition"
                  >
                    Save Changes
                  </button>

                  <button
                    onClick={() => window.location.reload()}
                    className="px-8 py-3 bg-gray-600 text-white
                               rounded-lg font-semibold
                               hover:bg-gray-700 transition"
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