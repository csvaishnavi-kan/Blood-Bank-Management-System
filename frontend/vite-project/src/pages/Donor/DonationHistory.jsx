import { useEffect, useState } from "react";
import api from "../../services/api";

function DonationHistory() {
  const [donor, setDonor] = useState(null);
  const [donations, setDonations] = useState([]);
  const [error, setError] = useState("");

  useEffect(() => {
    const fetchDonationHistory = async () => {
      try {
        // Get logged-in donor
        const donorResponse = await api.get("/donors/me");
        const donorData = donorResponse.data;

        setDonor(donorData);

        // Get donor's donation history
        const donationResponse = await api.get(
          `/donations/donor/${donorData.id}`
        );

        setDonations(donationResponse.data.donations || []);
      } catch (error) {
        console.error(error);

        if (error.response) {
          setError(error.response.data.message);
        } else {
          setError("Unable to connect to the server.");
        }
      }
    };

    fetchDonationHistory();
  }, []);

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

          <h1 className="text-4xl font-bold text-[#f8f2f3] mb-8">
            Donation History
          </h1>

          <div className="w-full max-w-5xl bg-white/70 backdrop-blur-md border-2 border-white rounded-2xl p-8 shadow-xl">

            <h2 className="text-3xl font-bold text-gray-800 text-center mb-8">
              My Blood Donations
            </h2>

            {/* Error */}
            {error && (
              <p className="text-red-600 font-semibold text-center mb-5">
                {error}
              </p>
            )}

            {/* Loading */}
            {!donor && !error && (
              <p className="text-center text-xl font-semibold">
                Loading donation history...
              </p>
            )}

            {/* No donations */}
            {donor && donations.length === 0 && !error && (
              <p className="text-center text-xl text-gray-700">
                No donation history found.
              </p>
            )}

            {/* Donation cards */}
            {donations.length > 0 && (
              <div className="space-y-5">

                {donations.map((donation) => (
                  <div
                    key={donation.id}
                    className="bg-white/80 rounded-xl p-5 shadow-md border border-gray-200"
                  >

                    <div className="grid grid-cols-1 md:grid-cols-2 gap-x-8 gap-y-3 text-lg">

                      <p>
                        <span className="font-bold">
                          Donation Date:
                        </span>{" "}
                        {donation.donation_date}
                      </p>

                      <p>
                        <span className="font-bold">
                          Blood Group:
                        </span>{" "}
                        {donation.blood_group}
                      </p>

                      <p>
                        <span className="font-bold">
                          Quantity:
                        </span>{" "}
                        {donation.quantity}
                      </p>

                      <p>
                        <span className="font-bold">
                          Donation Type:
                        </span>{" "}
                        {donation.donation_type}
                      </p>

                      <p>
                        <span className="font-bold">
                          Location Type:
                        </span>{" "}
                        {donation.location_type}
                      </p>

                      <p>
                        <span className="font-bold">
                          Location:
                        </span>{" "}
                        {donation.location_name}
                      </p>

                      <p>
                        <span className="font-bold">
                          Status:
                        </span>{" "}
                        {donation.status}
                      </p>

                    </div>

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

export default DonationHistory;