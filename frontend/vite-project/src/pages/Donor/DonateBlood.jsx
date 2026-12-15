import { useEffect, useState } from "react";
import api from "../../services/api";

function DonateBlood() {
  const [donor, setDonor] = useState(null);

  const [formData, setFormData] = useState({
    donation_date: "",
    quantity: "",
    donation_type: "",
    location_type: "",
    location_name: "",
  });

  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  useEffect(() => {
    const fetchDonor = async () => {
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

    fetchDonor();
  }, []);

  const handleChange = (e) => {
    const { name, value } = e.target;

    setFormData({
      ...formData,
      [name]: value,
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    setMessage("");
    setError("");

    if (!donor) {
      setError("Donor profile not found.");
      return;
    }

    try {
      const response = await api.post("/donations/", {
        donor_id: donor.id,
        blood_group: donor.blood_group,
        quantity: Number(formData.quantity),
        donation_date: formData.donation_date,
        donation_type: formData.donation_type,
        location_type: formData.location_type,
        location_name: formData.location_name,
      });

      setMessage(response.data.message);

      setFormData({
        donation_date: "",
        quantity: "",
        donation_type: "",
        location_type: "",
        location_name: "",
      });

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
          Loading donor information...
        </p>
      </div>
    );
  }

  return (
    <div
      className="min-h-screen bg-cover bg-center bg-fixed overflow-x-hidden"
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
                Blood Bank
              </h1>

              <p className="text-sm text-white/70">
                Donor Dashboard
              </p>
            </div>

          </div>
        </header>

        {/* Donate Blood */}
        <main className="flex flex-col items-center px-6 py-10">

          <h1 className="text-4xl font-bold text-[#f5eef0] mb-8">
            Donate Blood
          </h1>

          <div className="w-full max-w-3xl bg-white/50 backdrop-blur-md border-2 border-white rounded-2xl p-8 shadow-xl">

            <h2 className="text-3xl font-bold text-gray-800 text-center mb-6">
              Blood Donation
            </h2>

            {/* Success */}
            {message && (
              <p className="text-green-700 font-semibold text-center mb-5">
                {message}
              </p>
            )}

            {/* Error */}
            {error && (
              <p className="text-red-600 font-semibold text-center mb-5">
                {error}
              </p>
            )}

            {/* Donor Blood Group */}
            <div className="mb-5">
              <label className="block text-xl font-semibold text-gray-700 mb-2">
                Blood Group
              </label>

              <input
                type="text"
                value={donor.blood_group}
                readOnly
                className="w-full border border-gray-300 rounded-lg px-4 py-3 text-lg bg-gray-200"
              />
            </div>

            <form onSubmit={handleSubmit}>

              {/* Donation Date */}
              <div className="mb-5">
                <label className="block text-xl font-semibold text-gray-700 mb-2">
                  Donation Date
                </label>

                <input
                  type="date"
                  name="donation_date"
                  value={formData.donation_date}
                  onChange={handleChange}
                  required
                  className="w-full border border-gray-300 rounded-lg px-4 py-3 text-lg bg-white/80"
                />
              </div>

              {/* Quantity */}
              <div className="mb-5">
                <label className="block text-xl font-semibold text-gray-700 mb-2">
                  Quantity
                </label>

                <input
                  type="number"
                  name="quantity"
                  value={formData.quantity}
                  onChange={handleChange}
                  min="1"
                  step="1"
                  placeholder="Enter quantity"
                  required
                  className="w-full border border-gray-300 rounded-lg px-4 py-3 text-lg bg-white/80"
                />
              </div>

              {/* Donation Type */}
              <div className="mb-5">
                <label className="block text-xl font-semibold text-gray-700 mb-2">
                  Donation Type
                </label>

                <select
                  name="donation_type"
                  value={formData.donation_type}
                  onChange={handleChange}
                  required
                  className="w-full border border-gray-300 rounded-lg px-4 py-3 text-lg bg-white/80"
                >
                  <option value="">
                    Select Donation Type
                  </option>

                  <option value="Whole Blood">
                    Whole Blood
                  </option>

                  <option value="Plasma">
                    Plasma
                  </option>

                  <option value="Platelets">
                    Platelets
                  </option>
                </select>
              </div>

              {/* Location Type */}
              <div className="mb-5">
                <label className="block text-xl font-semibold text-gray-700 mb-2">
                  Location Type
                </label>

                <select
                  name="location_type"
                  value={formData.location_type}
                  onChange={handleChange}
                  required
                  className="w-full border border-gray-300 rounded-lg px-4 py-3 text-lg bg-white/80"
                >
                  <option value="">
                    Select Location Type
                  </option>

                  <option value="blood_bank_branch">
                    Blood Bank Branch
                  </option>

                  <option value="mobile_blood_drive">
                    Mobile Blood Drive
                  </option>
                </select>
              </div>

              {/* Location Name */}
              <div className="mb-6">
                <label className="block text-xl font-semibold text-gray-700 mb-2">
                  Location Name
                </label>

                <input
                  type="text"
                  name="location_name"
                  value={formData.location_name}
                  onChange={handleChange}
                  placeholder="Enter donation location"
                  required
                  className="w-full border border-gray-300 rounded-lg px-4 py-3 text-lg bg-white/80"
                />
              </div>

              {/* Submit */}
              <div className="flex justify-center">

                <button
                  type="submit"
                  className="px-10 py-3 bg-red-600 text-white rounded-lg
                             font-semibold text-xl hover:bg-red-700 transition"
                >
                  Record Donation
                </button>

              </div>

            </form>

          </div>

        </main>
      </div>
    </div>
  );
}

export default DonateBlood;