import React, { useEffect, useState } from "react";
import api from  "../../services/api";
import {
  PieChart,
  Pie,
  Cell,
  Tooltip,
  ResponsiveContainer,
} from "recharts";
import { useNavigate } from "react-router-dom";


function Admin() {

  const navigate = useNavigate();

  const [dashboardData, setDashboardData] = useState({
    total_donors: 0,
    total_recipients: 0,
    total_requests: 0,
    blood_stock: []
});
  const [completedDonations, setCompletedDonations] = useState(0);


  useEffect(() => {
  const fetchCompletedDonations = async () => {
    try {
      const response = await api.get("/donations/admin/all");

      const donations = response.data.donations || [];

      const completed = donations.filter(
        (donation) =>
          donation.status?.toLowerCase() === "completed"
      );

      setCompletedDonations(completed.length);
    } catch (error) {
      console.error(
        "Error fetching completed donations:",
        error.response?.data || error.message
      );
    }
  };

  fetchCompletedDonations();
}, []);

  useEffect(() => {
      const fetchDashboardData = async () => {
          try {
              const response = await api.get("/admin/dashboard");

              setDashboardData(response.data);

          } catch (error) {
              console.error(
                  "Error fetching admin dashboard:",
                  error.response?.data || error.message
              );
          }
      };

      fetchDashboardData();
  }, []);

  useEffect(() => {
    const fetchBloodStock = async () => {
      try {
        const response = await api.get("/blood-stock/");

        const fullNames = {
          "A+": "A Positive",
          "A-": "A Negative",
          "B+": "B Positive",
          "B-": "B Negative",
          "AB+": "AB Positive",
          "AB-": "AB Negative",
          "O+": "O Positive",
          "O-": "O Negative",
        };

        const formattedData = (response.data.blood_stock || []).map((item) => ({
        name: item.blood_group,
        fullName: fullNames[item.blood_group],
        value: Number(item.quantity),
      }));

        setBloodStockData(formattedData);
      } catch (error) {
        console.error(
          "Error fetching blood stock:",
          error.response?.data || error.message
        );
      }
    };

    fetchBloodStock();
  }, []);

    const [bloodStockData, setBloodStockData] = useState([
      { name: "A+", fullName: "A Positive", value: 0 },
      { name: "A-", fullName: "A Negative", value: 0 },
      { name: "B+", fullName: "B Positive", value: 0 },
      { name: "B-", fullName: "B Negative", value: 0 },
      { name: "AB+", fullName: "AB Positive", value: 0 },
      { name: "AB-", fullName: "AB Negative", value: 0 },
      { name: "O+", fullName: "O Positive", value: 0 },
      { name: "O-", fullName: "O Negative", value: 0 },
    ]);

    const COLORS = [
      "#ef4444",
      "#3b82f6",
      "#22c55e",
      "#f59e0b",
      "#8b5cf6",
      "#ec4899",
      "#06b6d4",
      "#f97316",
    ];

    const totalBloodStock = bloodStockData.reduce(
      (total, item) => total + item.value,
      0
    );

  return (
    <div
      className="min-h-screen bg-cover bg-center bg-fixed"
      style={{ backgroundImage: "url('/donor.png')" }}
    >
      <div className="min-h-screen bg-black/30">

        {/* ================= HEADER ================= */}
        <header className="bg-white/20 backdrop-blur-md border-b border-white/30 px-8 py-4">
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

                <p className="text-sm text-white/80">
                  Admin Dashboard
                </p>
              </div>

            </div>

            {/* Logout */}
            <button
              className="px-5 py-2 rounded-lg bg-red-600 text-white
                         font-semibold hover:bg-red-700 transition"
            >
              Logout
            </button>

          </div>
        </header>


        {/* ================= MAIN ================= */}
        <main className="px-6 py-10">

          {/* Welcome */}
          <div className="max-w-6xl mx-auto mb-8">

            <h2 className="text-4xl font-bold text-white drop-shadow-lg">
              Welcome, Admin!
            </h2>

            <p className="text-white/90 mt-2 text-lg">
              Manage and monitor the blood bank system.
            </p>

          </div>


          {/* ================= DASHBOARD AREA ================= */}
          <div className="max-w-7xl mx-auto grid grid-cols-1 lg:grid-cols-2 gap-8">


            {/* ================================================= */}
            {/* LEFT SIDE - ADMIN CARDS */}
            {/* ================================================= */}

            <div className="flex flex-col gap-6">

            {/* TOTAL DONORS */}
              <div
                onClick={() => navigate("/admin/donors")}
                className="bg-white/80 backdrop-blur-md rounded-2xl p-6
                shadow-xl hover:scale-105 transition cursor-pointer"
              >
                <div className="flex items-center gap-5">

                  <img
                    src="/total-donors.png"
                    alt="Total Donors"
                    className="w-30 h-30 object-contain"
                  />

                  <div>
                    <h3 className="text-xl font-bold text-gray-800">
                      Total Donors
                    </h3>

                    <p className="text-3xl font-bold text-red-600 mt-2">
                      {dashboardData.total_donors}
                    </p>
                  </div>

                </div>
              </div>

              {/* TOTAL RECIPIENTS */}
                <div
                  onClick={() => navigate("/admin/recipients")}
                  className="bg-white/80 backdrop-blur-md rounded-2xl p-6
                             shadow-xl hover:scale-105 transition cursor-pointer"
                >

                <div className="flex items-center gap-5">

                  <img src="/total_r.png"
                    alt="Total Recipients"
                    className="w-30 h-30 object-contain"
                  />

                  <div>

                    <h3 className="text-xl font-bold text-gray-800">
                      Total Recipients
                    </h3>

                    <p className="text-3xl font-bold text-red-600 mt-2">
                      {dashboardData.total_recipients}
                    </p>

                  </div>

                </div>

              </div>

              
              {/* BLOOD STOCK */}
                <div
                  onClick={() => navigate("/admin/blood-stock")}
                  className="bg-white/80 backdrop-blur-md rounded-2xl p-6
                             shadow-xl hover:scale-105 transition cursor-pointer"
                >

                  <div className="flex items-center gap-5">

                    <img
                      src="/blood-drop.png"
                      alt="Blood Drop"
                      className="w-30 h-30 object-contain"
                    />

                    <div>

                      <h3 className="text-xl font-bold text-gray-800">
                        Blood Stock
                      </h3>

                      <p className="text-3xl font-bold text-red-600 mt-2">
                        {totalBloodStock}
                      </p>

                    </div>

                  </div>

                </div>



              {/* BLOOD REQUESTS */}
  
              <div
                onClick={() => navigate("/admin/blood-requests")}
                className="bg-white/80 backdrop-blur-md rounded-2xl p-6
                           shadow-xl hover:scale-105 transition cursor-pointer"
              >
              

                <div className="flex items-center gap-5">

                  <img src="/blood_request.png" 
                  alt="Blood Request" 
                  className="w-30 h-30 object-contain" />

                  <div>

                    <h3 className="text-2xl font-bold text-gray-800">
                      Blood Requests
                    </h3>

                    <p className="text-3xl font-bold text-red-600 mt-2">
                      {dashboardData.total_requests}
                    </p>

                  </div>

                </div>

              </div>


                  {/* DONATIONS */}
                  <div
                    onClick={() => navigate("/admin/donations")}
                    className="bg-white/80 backdrop-blur-md rounded-2xl p-6
             shadow-xl hover:scale-105 transition cursor-pointer"
                  >
                    <div className="flex items-center gap-5">

                      <img
                        src="/donation.png"
                        alt="Donations"
                        className="w-30 h-30 object-contain"
                      />

                      <div>
                        <h3 className="text-xl font-bold text-gray-800">
                          Donations
                        </h3>

                        <p className="text-3xl font-bold text-red-600 mt-2">
                          {completedDonations}
                        </p>

                        <p className="text-sm text-gray-600">
                          Completed Donations
                        </p>
                      </div>

                    </div>
                  </div>


              {/* APPOINTMENTS */}
              <div
                className="bg-white/80 backdrop-blur-md rounded-2xl p-6
                           shadow-xl hover:scale-105 transition"
              >

                <div className="flex items-center gap-5">

                  <img
                    src="/appointment.png"
                    alt="Appointments"
                    className="w-30 h-30 object-contain"
                  />

                  <div>

                    <h3 className="text-xl font-bold text-gray-800">
                      Appointments
                    </h3>

                    <p className="text-3xl font-bold text-red-600 mt-2">
                      0
                    </p>

                  </div>

                </div>

              </div>

            </div>


            {/* ================================================= */}
            {/* RIGHT SIDE - BLOOD BAG */}
            {/* ================================================= */}

            <div
              className="bg-white/90 backdrop-blur-md rounded-2xl p-6
                         shadow-xl lg:-mt-28"
            >

              <h2 className="text-2xl font-bold text-gray-800 text-center">
                Blood Stock Distribution
              </h2>

              <p className="text-gray-600 text-center mt-2">
                Current blood stock available by blood group
              </p>


              {/* BLOOD BAG AREA */}
              <div className="flex justify-center mt-8">

                <div className="relative w-full max-w-xl">


                  {/* BLOOD BAG */}
                  <div
                    className="
                      bg-white
                      border-4
                      border-gray-400
                      rounded-t-4xl
                      rounded-b-[70px]
                      shadow-2xl
                      p-6
                      relative
                      overflow-hidden
                    "
                  >

                    {/* ================= PIE CHART ================= */}

                  <div className="mt-8 bg-white rounded-2xl p-8 shadow-xl">

                    <div className="w-full h-[460px] mt-4">
                        <div className="-translate-y-19 h-full">


                      <ResponsiveContainer width="100%" height="100%">
                        <PieChart>

                          <Pie
                            data={bloodStockData}
                            dataKey="value"
                            nameKey="name"
                            cx="50%"
                            cy="50%"
                            outerRadius={230}
                            label={({ name, percent }) =>
                              percent > 0
                                ? `${name} ${(percent * 100).toFixed(1)}%`
                                : ""
                            }
                            labelLine={false}
                         >

                            {bloodStockData.map((entry, index) => (
                              <Cell
                                key={`pie-cell-${index}`}
                                fill={COLORS[index % COLORS.length]}
                              />
                            ))}

                          </Pie>

                          <Tooltip
                            formatter={(value, name) => {

                              const percentage =
                                totalBloodStock > 0
                                  ? ((value / totalBloodStock) * 100).toFixed(1)
                                : "0.0";

                              const fullNames = {
                                "A+": "A Positive",
                                "A-": "A Negative",
                                "B+": "B Positive",
                                "B-": "B Negative",
                                "AB+": "AB Positive",
                                "AB-": "AB Negative",
                                "O+": "O Positive",
                                "O-": "O Negative",
                              };

                              return [
                                `${value} units (${percentage}%)`,
                                fullNames[name],
                              ];
                            }}
                          />


                        </PieChart>
                      </ResponsiveContainer>

                    </div>
                    </div>

                  </div>

                    {/* BAG HEADER */}
                    <div>
                      <br />

                    </div>


                    {/* BLOOD GROUPS */}
                    <div className="space-y-4">

                      {bloodStockData.map((item, index) => {

                        const percentage =
                          totalBloodStock > 0
                            ? (item.value / totalBloodStock) * 100
                            : 0;

                        return (
                          <div
                            key={item.name}
                            className="group"
                            title={`${item.fullName}: ${item.value} units (${percentage.toFixed(
                              1
                            )}%)`}
                          >

                            {/* NAME + UNITS + PERCENTAGE */}
                            <div className="flex items-center justify-between mb-1">

                              <div className="flex items-center gap-2">

                                <span
                                  className="w-3 h-3 rounded-full"
                                  style={{
                                    backgroundColor:
                                      COLORS[index % COLORS.length],
                                  }}
                                ></span>

                                <span className="font-semibold text-gray-800">
                                  {item.fullName}
                                </span>

                              </div>


                              <div className="flex items-center gap-3">

                                <span className="text-sm font-semibold text-gray-600">
                                  {item.value} units
                                </span>

                                <span
                                  className="text-sm font-bold"
                                  style={{
                                    color:
                                      COLORS[index % COLORS.length],
                                  }}
                                >
                                  {percentage.toFixed(1)}%
                                </span>

                              </div>

                            </div>


                            {/* BATTERY STYLE BAR */}
                            <div
                              className="
                                w-full
                                h-4
                                bg-gray-200
                                rounded-full
                                overflow-hidden
                                border
                                border-gray-300
                              "
                            >

                              <div
                                className="
                                  h-full
                                  rounded-full
                                  transition-all
                                  duration-500
                                  group-hover:brightness-110
                                "
                                style={{
                                  width: `${percentage}%`,
                                  backgroundColor:
                                    COLORS[index % COLORS.length],
                                }}
                              ></div>

                            </div>

                          </div>
                        );
                      })}

                    </div>


                    {/* TOTAL BLOOD STOCK */}
                    <div className="mt-7 pt-4 border-t border-gray-300">

                      <div className="flex items-center justify-between">

                        <span className="font-bold text-gray-800">
                          Total Blood Stock
                        </span>

                        <span className="text-xl font-bold text-red-600">
                          {totalBloodStock} units
                        </span>

                      </div>

                    </div>

                  </div>

                </div>

              </div>

            </div>

          </div>

        </main>

      </div>
    </div>
  );
}

export default Admin;