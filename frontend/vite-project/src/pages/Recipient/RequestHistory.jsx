import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import api from "../../services/api";

function RequestHistory() {
  const navigate = useNavigate();

  const [requests, setRequests] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const fetchRequestHistory = async () => {
      try {
        const response = await api.get("/blood-requests/");
        setRequests(response.data);
      } catch (error) {
        console.error(error);

        if (error.response) {
          setError(error.response.data.message || "Unable to load request history.");
        } else {
          setError("Unable to connect to the server.");
        }
      } finally {
        setLoading(false);
      }
    };

    fetchRequestHistory();
  }, []);

  const getStatusStyle = (status) => {
    switch (status?.toLowerCase()) {
      case "approved":
        return "bg-green-100 text-green-700";

      case "rejected":
        return "bg-red-100 text-red-700";

      case "completed":
        return "bg-blue-100 text-blue-700";

      default:
        return "bg-yellow-100 text-yellow-700";
    }
  };

  return (
    <div
      className="min-h-screen bg-cover bg-center bg-fixed"
      style={{ backgroundImage: "url('/dashboard-card-bg.png')" }}
    >
      <div className="min-h-screen bg-black/30">

        {/* Header */}
        <header className="bg-white/20 backdrop-blur-md border-b border-white/30 px-8 py-4">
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

                <p className="text-sm text-white/80">
                  Recipient Dashboard
                </p>
              </div>
            </div>

            <button
              onClick={() => navigate("/recipient")}
              className="px-5 py-2 rounded-lg bg-red-600 text-white font-semibold hover:bg-red-700 transition"
            >
              Back
            </button>

          </div>
        </header>

        {/* Main */}
        <main className="px-6 py-10">

          <div className="max-w-6xl mx-auto">

            <h2 className="text-4xl font-bold text-white drop-shadow-lg">
              Blood Request History
            </h2>

            <p className="text-white/90 mt-2 text-lg">
              View all your blood requests and their current status.
            </p>

            {/* Content Card */}
            <div className="mt-8 bg-white/95 backdrop-blur-md rounded-2xl shadow-xl p-6">

              {loading && (
                <p className="text-center text-gray-600 py-10">
                  Loading request history...
                </p>
              )}

              {!loading && error && (
                <div className="text-center py-10">
                  <p className="text-red-600 font-medium">
                    {error}
                  </p>
                </div>
              )}

              {!loading && !error && requests.length === 0 && (
                <div className="text-center py-10">
                  <p className="text-gray-600 text-lg">
                    No blood requests found.
                  </p>

                  <button
                    onClick={() => navigate("/recipient/request-blood")}
                    className="mt-5 px-6 py-3 bg-red-600 text-white rounded-lg font-semibold hover:bg-red-700 transition"
                  >
                    Request Blood
                  </button>
                </div>
              )}

              {!loading && !error && requests.length > 0 && (
                <div className="overflow-x-auto">

                  <table className="w-full border-collapse">

                    <thead>
                      <tr className="border-b border-gray-200">

                        <th className="text-left py-4 px-4 text-gray-700">
                          Blood Group
                        </th>

                        <th className="text-left py-4 px-4 text-gray-700">
                          Quantity
                        </th>

                        <th className="text-left py-4 px-4 text-gray-700">
                          Required Date
                        </th>

                        <th className="text-left py-4 px-4 text-gray-700">
                          Status
                        </th>

                      </tr>
                    </thead>

                    <tbody>
                      {requests.map((request) => (
                        <tr
                          key={request.id}
                          className="border-b border-gray-100 hover:bg-gray-50"
                        >

                          <td className="py-4 px-4">
                            <span className="font-bold text-red-600">
                              {request.blood_group}
                            </span>
                          </td>

                          <td className="py-4 px-4 text-gray-700">
                            {request.quantity}
                          </td>

                          <td className="py-4 px-4 text-gray-700">
                            {request.required_date}
                          </td>

                          <td className="py-4 px-4">
                            <span
                              className={`px-3 py-1 rounded-full text-sm font-semibold ${getStatusStyle(
                                request.status
                              )}`}
                            >
                              {request.status}
                            </span>
                          </td>

                        </tr>
                      ))}
                    </tbody>

                  </table>

                </div>
              )}

            </div>

          </div>

        </main>

      </div>
    </div>
  );
}

export default RequestHistory;