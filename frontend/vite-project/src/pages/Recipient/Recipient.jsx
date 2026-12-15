import React, { useState } from "react";
import { useNavigate } from "react-router-dom";

function Recipient() {
  const navigate = useNavigate();

  // Notification state
  const [notifications] = useState(() => {
    const savedNotifications = localStorage.getItem(
      "recipientNotifications"
    );

    return savedNotifications
      ? JSON.parse(savedNotifications)
      : [
          {
            id: 1,
            title: "Blood Request Submitted",
            message:
              "Your blood request has been submitted successfully.",
            date: "29 September 2026",
            read: false,
          },
          {
            id: 2,
            title: "Request Update",
            message:
              "Your blood request is currently being processed.",
            date: "30 September 2026",
            read: false,
          },
        ];
  });

  const unreadCount = notifications.filter(
    (notification) => !notification.read
  ).length;

  return (
    <div
      className="min-h-screen bg-cover bg-center bg-fixed"
      style={{
        backgroundImage: "url('/donor.png')",
      }}
    >
      {/* Dark Overlay */}
      <div className="min-h-screen bg-black/30">

        {/* Header */}
        <header className="bg-white/20 backdrop-blur-md border-b border-white/30 px-8 py-4">
          <div className="flex items-center justify-between">

            {/* Logo and Title */}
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

            {/* Notification + Logout */}
            <div className="flex items-center gap-5">

              {/* Notification Bell */}
              <div
                className="relative cursor-pointer group"
                onClick={() =>
                  navigate("/recipient/notifications")
                }
              >
                <img
                  src="/notification.png"
                  alt="Notifications"
                  className="w-9 h-9 object-contain transition-transform duration-200 hover:scale-125"
                />

                {/* Unread Count */}
                {unreadCount > 0 && (
                  <span className="absolute top-0 right-0 min-w-5 h-5 px-1 flex items-center justify-center bg-red-600 text-white text-xs font-bold rounded-full">
                    {unreadCount}
                  </span>
                )}

                {/* Tooltip */}
                <span className="absolute right-0 top-11 hidden group-hover:block bg-black text-white text-xs px-3 py-1 rounded whitespace-nowrap">
                  Notifications
                </span>
              </div>

              {/* Logout */}
              <button
                    onClick={() => navigate("/logout")}
                      className="px-5 py-2 rounded-lg bg-red-600 text-white font-semibold hover:bg-red-700 transition"              >
                Logout
              </button>

            </div>

          </div>
        </header>

        {/* Main Content */}
        <main className="px-6 py-10">

          {/* Welcome */}
          <div className="max-w-6xl mx-auto mb-8">

            <h2 className="text-4xl font-bold text-white drop-shadow-lg">
              Welcome, Recipient!
            </h2>

            <p className="text-white/90 mt-2 text-lg">
              Request the blood you need quickly and easily.
            </p>

          </div>

          {/* Dashboard Cards */}
          <div className="max-w-6xl mx-auto grid grid-cols-1 md:grid-cols-2 gap-6">

            {/* My Profile */}
            <div
              className="bg-white/80 backdrop-blur-md rounded-2xl p-6
                         shadow-xl hover:scale-105 transition"
            >

              <div className="flex items-center gap-5">

                <div className="w-24 h-24 flex-shrink-0 flex items-center justify-center">
                  <div className="text-7xl">
                    👤
                  </div>
                </div>

                <div className="flex-1">

                  <h3 className="text-2xl font-bold text-gray-800">
                    My Profile
                  </h3>

                  <p className="text-gray-600 mt-2 text-lg">
                    View and update your recipient information.
                  </p>

                </div>

              </div>

              <button
                onClick={() => navigate("/recipient/profile")}
                className="mt-5 w-full bg-red-600 text-white py-3 rounded-lg
                           font-semibold text-lg hover:bg-red-700 transition"
              >
                View Profile
              </button>

            </div>

            {/* Request Blood */}
            <div
              className="bg-white/80 backdrop-blur-md rounded-2xl p-6
                         shadow-xl hover:scale-105 transition"
            >

              <div className="flex items-center gap-5">

                <div className="w-24 h-24 flex-shrink-0 flex items-center justify-center">
                  <img
                    src="/blood-drop.png"
                    alt="Request Blood"
                    className="w-20 h-20 object-contain"
                  />
                </div>

                <div className="flex-1">

                  <h3 className="text-2xl font-bold text-gray-800">
                    Request Blood
                  </h3>

                  <p className="text-gray-600 mt-2 text-lg">
                    Request the blood group you need.
                  </p>
                  
                </div>

              </div>

              <button
                onClick={() =>
                  navigate("/recipient/request-blood")
                }
                className="mt-5 w-full bg-red-600 text-white py-3 rounded-lg
                           font-semibold text-lg hover:bg-red-700 transition"
              >
                Request Blood
              </button>

            </div>

            {/* Blood Request History */}
            <div
              className="md:col-span-2 md:w-1/2 md:mx-auto
                         bg-white/80 backdrop-blur-md rounded-2xl p-6
                         shadow-xl hover:scale-105 transition"
            >

              <div className="flex items-center gap-5">

                <div className="w-24 h-24 flex-shrink-0 flex items-center justify-center">
                  <img src="/blood_request.png" 
                  alt="Blood Request" 
                  className="w-40 h-40 object-contain" />
                </div>

                <div className="flex-1">

                  <h3 className="text-2xl font-bold text-gray-800">
                    Blood Request History
                  </h3>

                  <p className="text-gray-600 mt-2 text-lg">
                    View your previous blood requests and their status.
                  </p>

                </div>

              </div>

              <button
                onClick={() =>
                  navigate("/recipient/request-history")
                }
                className="mt-5 w-full bg-red-600 text-white py-3 rounded-lg
                           font-semibold text-lg hover:bg-red-700 transition"
              >
                View History
              </button>

            </div>

          </div>

        </main>

      </div>
    </div>
  );
}

export default Recipient;