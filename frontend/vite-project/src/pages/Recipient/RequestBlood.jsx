import { useEffect, useState } from "react";
import api from "../../services/api";

function RequestBlood() {
  const [recipient, setRecipient] = useState(null);

  const [formData, setFormData] = useState({
  blood_group: "",
  quantity: "",
  required_date: "",
  hospital_name: "",
  medical_reason: "",
  urgency: "Normal",
});

  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  useEffect(() => {
    const fetchRecipient = async () => {
      try {
        const response = await api.get("/recipients/me");

        setRecipient(response.data);

        setFormData((previous) => ({
          ...previous,
          blood_group: response.data.blood_group || "",
        }));
      } catch (error) {
        console.error(error);

        if (error.response) {
          setError(error.response.data.message);
        } else {
          setError("Unable to connect to the server.");
        }
      }
    };

    fetchRecipient();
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

    try {
      await api.post("/blood-requests/",
        {
  recipient_id: recipient.id,
  blood_group: formData.blood_group,
  quantity: Number(formData.quantity),
  required_date: formData.required_date,
  hospital_name: formData.hospital_name,
  medical_reason: formData.medical_reason,
  urgency: formData.urgency,
})

      setMessage("Blood request created successfully!");

      setFormData({
        blood_group: recipient.blood_group || "",
        quantity: "",
        required_date: "",
        hospital_name: "",
        medical_reason: "",
        urgency: "Normal",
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

  if (!recipient && !error) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <p className="text-xl font-semibold">
          Loading...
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
        <main className="flex flex-col items-center px-6 py-10">

          <h1 className="text-4xl font-bold text-white mb-8 drop-shadow-lg">
            Request Blood
          </h1>

          <div
            className="w-full max-w-3xl
                       bg-white/90 backdrop-blur-md
                       rounded-2xl p-8 shadow-2xl"
          >

            <h2 className="text-3xl font-bold text-gray-800 text-center mb-7">
              Blood Request Form
            </h2>

            {message && (
              <p className="mb-5 text-center text-green-600 font-semibold text-lg">
                {message}
              </p>
            )}

            {error && (
              <p className="mb-5 text-center text-red-600 font-semibold text-lg">
                {error}
              </p>
            )}

            <form onSubmit={handleSubmit}>

              {/* Blood Group */}
              <div className="mb-5">

                <label className="block text-gray-700 font-semibold mb-2">
                  Blood Group
                </label>

                <select
                  name="blood_group"
                  value={formData.blood_group}
                  onChange={handleChange}
                  required
                  className="w-full border border-gray-300
                             rounded-lg px-4 py-3
                             focus:outline-none focus:ring-2
                             focus:ring-red-500"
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

              {/* Quantity */}
              <div className="mb-5">

                <label className="block text-gray-700 font-semibold mb-2">
                  Quantity
                </label>

                <input
                  type="number"
                  name="quantity"
                  value={formData.quantity}
                  onChange={handleChange}
                  min="1"
                  required
                  placeholder="Enter required quantity"
                  className="w-full border border-gray-300
                             rounded-lg px-4 py-3
                             focus:outline-none focus:ring-2
                             focus:ring-red-500"
                />

              </div>


              {/* Hospital Name */}
              <div className="mb-5">
                <label className="block text-gray-700 font-semibold mb-2">
                 Hospital Name
                </label>

               <input
                 type="text"
                  name="hospital_name"
                  value={formData.hospital_name}
                 onChange={handleChange}
                 required
                 placeholder="Enter hospital name"
                 className="w-full border border-gray-300 rounded-lg px-4 py-3 focus:outline-none focus:ring-2 focus:ring-red-500"
                />
              </div>

              {/* Medical Reason */}
              <div className="mb-5">
               <label className="block text-gray-700 font-semibold mb-2">
                  Medical Reason
               </label>

                <textarea
                  name="medical_reason"
                  value={formData.medical_reason}
                 onChange={handleChange}
                 required
                 rows="3"
                 placeholder="Explain why blood is required"
                  className="w-full border border-gray-300 rounded-lg px-4 py-3 focus:outline-none focus:ring-2 focus:ring-red-500"
                />
              </div>

              {/* Urgency Level */}
              <div className="mb-7">
                <label className="block text-gray-700 font-semibold mb-2">
                  Urgency Level
                </label>

               <select
                 name="urgency"
                 value={formData.urgency}
                 onChange={handleChange}
                 required
                 className="w-full border border-gray-300 rounded-lg px-4 py-3 focus:outline-none focus:ring-2 focus:ring-red-500"
               >
                 <option value="Normal">Normal</option>
                 <option value="Urgent">Urgent</option>
                 <option value="Emergency">Emergency</option>
               </select>
              </div>


              {/* Required Date */}
              <div className="mb-7">

                <label className="block text-gray-700 font-semibold mb-2">
                  Required Date
                </label>

                <input
                  type="date"
                  name="required_date"
                  value={formData.required_date}
                  onChange={handleChange}
                  required
                  className="w-full border border-gray-300
                             rounded-lg px-4 py-3
                             focus:outline-none focus:ring-2
                             focus:ring-red-500"
                />

              </div>

              {/* Submit */}
              <button
                type="submit"
                className="w-full bg-red-600
                           text-white py-3 rounded-lg
                           font-semibold text-lg
                           hover:bg-red-700 transition"
              >
                Submit Blood Request
              </button>

            </form>

          </div>

        </main>

      </div>
    </div>
  );
}

export default RequestBlood;