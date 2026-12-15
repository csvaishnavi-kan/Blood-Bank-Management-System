import { useEffect, useState } from "react";
import api from "../../services/api";

function Appointments() {
  const [donor, setDonor] = useState(null);

  const [formData, setFormData] = useState({
    donation_type: "",
    appointment_type: "scheduled",
    location_type: "",
    location_name: "",
    appointment_date: "",
    appointment_time: "",
  });

  const [appointments, setAppointments] = useState([]);

  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  useEffect(() => {
    fetchDonor();
  }, []);

  const fetchDonor = async () => {
    try {
      const response = await api.get("/donors/me");

      setDonor(response.data);

      fetchAppointments(response.data.id);
    } catch (error) {
      console.error(error);

      if (error.response) {
        setError(error.response.data.message);
      } else {
        setError("Unable to connect to the server.");
      }
    }
  };

  const fetchAppointments = async (donorId) => {
    try {
      const response = await api.get(
        `/appointments/donor/${donorId}`
      );

      setAppointments(response.data);
    } catch (error) {
      console.error(error);

      if (error.response) {
        setError(error.response.data.message);
      } else {
        setError("Unable to load appointments.");
      }
    }
  };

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
      const response = await api.post("/appointments/", {
        donor_id: donor.id,
        donation_type: formData.donation_type,
        appointment_type: formData.appointment_type,
        location_type: formData.location_type,
        location_name: formData.location_name,
        appointment_date: formData.appointment_date,
        appointment_time: formData.appointment_time,
      });

      setMessage(response.data.message);

      setFormData({
        donation_type: "",
        appointment_type: "scheduled",
        location_type: "",
        location_name: "",
        appointment_date: "",
        appointment_time: "",
      });

      fetchAppointments(donor.id);

    } catch (error) {
      console.error(error);

      if (error.response) {
        setError(error.response.data.message);
      } else {
        setError("Unable to connect to the server.");
      }
    }
  };

  const handleCancel = async (appointmentId) => {
    setMessage("");
    setError("");

    try {
      const response = await api.put(
        `/appointments/${appointmentId}/cancel`
      );

      setMessage(response.data.message);

      fetchAppointments(donor.id);

    } catch (error) {
      console.error(error);

      if (error.response) {
        setError(error.response.data.message);
      } else {
        setError("Unable to connect to the server.");
      }
    }
  };

  if (!donor && !error) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <p className="text-xl font-semibold">
          Loading appointments...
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
              className="w-24 h-12 object-contain scale-150"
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

        {/* Main */}
        <main className="flex flex-col items-center px-6 py-10">

          <h1 className="text-4xl font-bold text-[#fffdfe] mb-8">
            Appointments
          </h1>

          {/* Booking Form */}
          <div className="w-full max-w-3xl bg-white/70 backdrop-blur-md border-2 border-white rounded-2xl p-8 shadow-xl">

            <h2 className="text-3xl font-bold text-gray-800 text-center mb-6">
              Book Donation Appointment
            </h2>

            {message && (
              <p className="text-green-700 font-semibold text-center mb-5">
                {message}
              </p>
            )}

            {error && (
              <p className="text-red-600 font-semibold text-center mb-5">
                {error}
              </p>
            )}

            <form onSubmit={handleSubmit}>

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

              {/* Appointment Type */}
              <div className="mb-5">
                <label className="block text-xl font-semibold text-gray-700 mb-2">
                  Appointment Type
                </label>

                <select
                  name="appointment_type"
                  value={formData.appointment_type}
                  onChange={handleChange}
                  required
                  className="w-full border border-gray-300 rounded-lg px-4 py-3 text-lg bg-white/80"
                >
                  <option value="scheduled">
                    Scheduled
                  </option>

                  <option value="walk-in">
                    Walk-in
                  </option>

                  <option value="apheresis">
                    Apheresis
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
              <div className="mb-5">
                <label className="block text-xl font-semibold text-gray-700 mb-2">
                  Location Name
                </label>

                <input
                  type="text"
                  name="location_name"
                  value={formData.location_name}
                  onChange={handleChange}
                  placeholder="Enter location name"
                  required
                  className="w-full border border-gray-300 rounded-lg px-4 py-3 text-lg bg-white/80"
                />
              </div>

              {/* Date */}
              <div className="mb-5">
                <label className="block text-xl font-semibold text-gray-700 mb-2">
                  Appointment Date
                </label>

                <input
                  type="date"
                  name="appointment_date"
                  value={formData.appointment_date}
                  onChange={handleChange}
                  required
                  className="w-full border border-gray-300 rounded-lg px-4 py-3 text-lg bg-white/80"
                />
              </div>

              {/* Time */}
              <div className="mb-6">
                <label className="block text-xl font-semibold text-gray-700 mb-2">
                  Appointment Time
                </label>

                <input
                  type="time"
                  name="appointment_time"
                  value={formData.appointment_time}
                  onChange={handleChange}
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
                  Book Appointment
                </button>

              </div>

            </form>

          </div>

          {/* Existing Appointments */}
          <div className="w-full max-w-5xl mt-10 bg-white/70 backdrop-blur-md border-2 border-white rounded-2xl p-8 shadow-xl">

            <h2 className="text-3xl font-bold text-gray-800 text-center mb-6">
              My Appointments
            </h2>

            {appointments.length === 0 ? (
              <p className="text-center text-xl text-gray-700">
                No appointments found.
              </p>
            ) : (
              <div className="space-y-5">

                {appointments.map((appointment) => (
                  <div
                    key={appointment.appointment_id}
                    className="bg-white/80 rounded-xl p-5 shadow-md border border-gray-200"
                  >

                    <div className="grid grid-cols-1 md:grid-cols-2 gap-x-8 gap-y-3 text-lg">

                      <p>
                        <span className="font-bold">
                          Date:
                        </span>{" "}
                        {appointment.appointment_date}
                      </p>

                      <p>
                        <span className="font-bold">
                          Time:
                        </span>{" "}
                        {appointment.appointment_time}
                      </p>

                      <p>
                        <span className="font-bold">
                          Donation Type:
                        </span>{" "}
                        {appointment.donation_type}
                      </p>

                      <p>
                        <span className="font-bold">
                          Appointment Type:
                        </span>{" "}
                        {appointment.appointment_type}
                      </p>

                      <p>
                        <span className="font-bold">
                          Location:
                        </span>{" "}
                        {appointment.location_name}
                      </p>

                      <p>
                        <span className="font-bold">
                          Status:
                        </span>{" "}
                        {appointment.status}
                      </p>

                    </div>

                    {appointment.status !== "cancelled" && (
                      <div className="flex justify-center mt-5">

                        <button
                          onClick={() =>
                            handleCancel(
                              appointment.appointment_id
                            )
                          }
                          className="px-6 py-2 bg-red-600 text-white rounded-lg
                                     font-semibold hover:bg-red-700 transition"
                        >
                          Cancel Appointment
                        </button>

                      </div>
                    )}

                  </div>
                ))}

              </div>
            )}

          </div>

        </main>
      </div>
    </div>
  );
}

export default Appointments;