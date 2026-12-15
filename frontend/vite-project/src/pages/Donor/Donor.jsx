import React, { useState } from "react";
import { useNavigate } from "react-router-dom";

function Donor() {
  const navigate = useNavigate();

  // Sample notifications
  const [notifications, setNotifications] = useState(() => {
  const savedNotifications = localStorage.getItem(
    "donorNotifications"
  );

  return savedNotifications
    ? JSON.parse(savedNotifications)
    : [
        {
          id: 1,
          title: "Appointment Confirmed",
          message:
            "Your blood donation appointment has been confirmed.",
          date: "29 September 2026",
          read: false,
        },
        {
          id: 2,
          title: "Blood Donation",
          message:
            "Thank you for your contribution to saving lives.",
          date: "28 September 2026",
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
      {/* Dark overlay */}
      <div className="min-h-screen bg-black/30">

        {/* Header */}
        <header className="bg-white/20 backdrop-blur-md border-b border-white/30 px-8 py-4">
          <div className="flex items-center justify-between">

            {/* Logo / Title */}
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
                  Reiva Blood Bank
                </h1>

                <p className="text-sm text-white/80">
                  Donor Dashboard
                </p>
              </div>

            </div>

            {/* Notification + Logout */}
            <div className="flex items-center gap-8">

              {/* Notification */}
                <div className="relative group">

                  {/* Bell */}
                  <button
                    type="button"
                    onClick={() => navigate("/donor/notifications")}
                    className="relative hover:scale-110 transition cursor-pointer"
                  >
                    <img
                      src="/notification.png"
                      alt="Notifications"
                      className="w-10 h-10 object-contain"
                    />

                    {/* Notification Count */}
                    {unreadCount > 0 && (
                      <span
                        className="absolute top-0 right-0
                                   min-w-5 h-5 px-1
                                   flex items-center justify-center
                                   bg-red-600 text-white
                                   text-xs font-bold
                                   rounded-full"
                      >
                        {unreadCount}
                      </span>
                    )}
                  </button>

                  {/* Simple Hover Tooltip */}
                  <div
                    className="absolute right-0 top-12
                               bg-black/80 text-white
                               text-sm px-3 py-2
                               rounded-lg whitespace-nowrap
                               opacity-0 invisible
                               group-hover:opacity-100
                               group-hover:visible
                               transition-all duration-200
                               z-50"
                  >
                    Notifications
                  </div>

</div>

              {/* Logout */}
              <button
                  onClick={() => navigate("/logout")}
                      className="px-5 py-2 rounded-lg bg-red-600 text-white font-semibold hover:bg-red-700 transition"
              >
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
              Welcome, Donor!
            </h2>

            <p className="text-white/90 mt-2 text-lg">
              Your contribution can help save lives.
            </p>

          </div>

          {/* Dashboard Cards */}
<div className="max-w-6xl mx-auto grid grid-cols-1 md:grid-cols-2 gap-6">

  {/* My Profile */}
  <div
    className="bg-white/80 backdrop-blur-md rounded-2xl p-6 shadow-xl
               hover:scale-105 transition"
  >

    {/* Icon + Content */}
    <div className="flex items-center gap-5">

      {/* Icon */}
      <div className="w-24 h-24 flex-shrink-0 flex items-center justify-center">
        <div className="text-7xl">
          👤
        </div>
      </div>

      {/* Text */}
      <div className="flex-1">

        <h3 className="text-2xl font-bold text-gray-800">
          My Profile
        </h3>

        <p className="text-gray-600 mt-2 text-lg">
          View and update your donor information.
        </p>

      </div>

    </div>

    {/* Button */}
    <button
      onClick={() => navigate("/donor/profile")}
      className="mt-5 w-full bg-red-600 text-white py-3 rounded-lg
                 font-semibold text-lg hover:bg-red-700 transition"
    >
      View Profile
    </button>

  </div>


  {/* Donate Blood */}
  <div
    className="bg-white/80 backdrop-blur-md rounded-2xl p-6 shadow-xl
               hover:scale-105 transition"
  >

    {/* Icon + Content */}
    <div className="flex items-center gap-5">

      {/* Blood Drop Image */}
      <div className="w-24 h-24 flex-shrink-0 flex items-center justify-center">
        <img
          src="/blood-drop.png"
          alt="Blood Drop"
          className="w-20 h-20 object-contain"
        />
      </div>

      {/* Text */}
      <div className="flex-1">

        <h3 className="text-2xl font-bold text-gray-800">
          Donate Blood
        </h3>

        <p className="text-gray-600 mt-2 text-lg">
          Schedule your next blood donation.
        </p>

      </div>

    </div>

    {/* Button */}
    <button
      onClick={() => navigate("/donor/donate-blood")}
      className="mt-5 w-full bg-red-600 text-white py-3 rounded-lg
                 font-semibold text-lg hover:bg-red-700 transition"
    >
      Donate Blood
    </button>

  </div>


  {/* Donation History */}
  <div
    className="bg-white/80 backdrop-blur-md rounded-2xl p-6 shadow-xl
               hover:scale-105 transition"
  >

    {/* Icon + Content */}
    <div className="flex items-center gap-5">

      {/* Icon */}
      <div className="w-24 h-24 flex-shrink-0 flex items-center justify-center">
        <img
          src="/donation-history.png"
          alt="Donation History"
          className="w-24 h-24 object-contain"
        />
      </div>

      {/* Text */}
      <div className="flex-1">

        <h3 className="text-2xl font-bold text-gray-800">
          Donation History
        </h3>

        <p className="text-gray-600 mt-2 text-lg">
          View your previous blood donations.
        </p>

      </div>

    </div>

    {/* Button */}
    <button
      onClick={() => navigate("/donor/donation-history")}
      className="mt-5 w-full bg-red-600 text-white py-3 rounded-lg
                 font-semibold text-lg hover:bg-red-700 transition"
    >
      View History
    </button>

  </div>


  {/* Appointments */}
  <div
    className="bg-white/80 backdrop-blur-md rounded-2xl p-6 shadow-xl
               hover:scale-105 transition"
  >

    {/* Icon + Content */}
    <div className="flex items-center gap-5">

      {/* Icon */}
      <div className="w-24 h-24 flex-shrink-0 flex items-center justify-center">
        <img
          src="/appointment.png"
          alt="Appointments"
          className="w-24 h-24 object-contain"
        />
      </div>

      {/* Text */}
      <div className="flex-1">

        <h3 className="text-2xl font-bold text-gray-800">
          Appointments
        </h3>

        <p className="text-gray-600 mt-2 text-lg">
          Manage your blood donation appointments.
        </p>

      </div>

    </div>

    {/* Button */}
    <button
      onClick={() => navigate("/donor/appointments")}
      className="mt-5 w-full bg-red-600 text-white py-3 rounded-lg
                 font-semibold text-lg hover:bg-red-700 transition"
    >
      Appointments
    </button>

  </div>

</div>
        </main>

      </div>
    </div>
  );
}

export default Donor;